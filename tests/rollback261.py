"""Serve two actual revisions under the same loopback origin in an ephemeral Chromium profile."""
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
import json,csv
old=Path('/tmp/old8')
new=Path.cwd()
root=old
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(root),**kw)
    def log_message(self,*a):pass
    def do_GET(self):
        del self.headers['If-Modified-Since']
        super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(has_touch=True,viewport={'width':844,'height':390})
    page.route('https://**/*',lambda r:r.abort())
    url=f'http://127.0.0.1:{server.server_port}/'
    page.goto(url)
    run=page.evaluate
    def switch(directory):
        global root
        root=directory
        key='260-r2' if root==old else '261-r3'
        run("async()=>{const reg=await navigator.serviceWorker.register('./sw.js',{updateViaCache:'none'});await reg.update()}")
        page.wait_for_function("key=>navigator.serviceWorker.controller&&caches.has('tanks-game-shell-'+key)",arg=key)
        page.reload()
        page.context.set_offline(True);page.reload()
        assert run('missionMaps.length')==200
        print(key,'offline boot OK')
        page.context.set_offline(False);page.reload()
    switch(old)
    state="""()=>[1,2].map(i=>[localStorage[soloKey(i)],loadSolo(i),garage.available(loadSolo(i))])"""
    run("""()=>{for(let i=1;i<=2;i++){
      player=i-1;
      const s=normalizeSolo({best:i===1?75:200,stage:i===1?13:47,lives:i+1,seen:[1,13,27],gemSeen:[25,75],style:[1,1,1,1]});
      for(const n of [0,0,2])garage.change(s,'part',n);
      garage.change(s,'shell',1);writeSolo(s);
    }}""")
    snapshot=run(state)
    assert snapshot[0][0] and snapshot[1][0] and snapshot[0]!=snapshot[1]
    for root in [new,old,new]:
        switch(root)
        assert run(state)==snapshot
    print('Both raw and normalized slots + available PT identical on update, rollback and re-update')
    b.close()
server.shutdown()
