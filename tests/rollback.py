"""Exercise both releases in a single, isolated browser profile and origin."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright

base = '547f26f2950e0f04399dcb3ad1221b93bcc5186b'

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args):
        super().__init__(*args, directory=str(root))
    def log_message(self, *args):
        pass
    def do_GET(self):
        # Files come from two checkouts, so timestamps do not identify versions.
        del self.headers["If-Modified-Since"]
        super().do_GET()
    def end_headers(self):
        self.send_header('Cache-Control','no-cache')
        super().end_headers()

with TemporaryDirectory() as tmp, sync_playwright() as pw:
    old = root = Path(tmp)
    for name in ['index.html','sw.js','garage.js','audio.js','missions.js','manifest.webmanifest','icons/tank-192.png','icons/tank-512.png']:
        target=old/name
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(check_output(['git','show',base+':'+name]))
    server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    Thread(target=server.serve_forever,daemon=True).start()
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page()
    page.route('https://**/*',lambda route:route.abort())
    errors=[]
    page.on('pageerror',lambda e:errors.append(e))
    page.goto(f'http://127.0.0.1:{server.server_port}/')
    run=page.evaluate

    def switch(directory,version):
        global root
        root=directory
        run("""async()=>{const r=await navigator.serviceWorker.register('./sw.js',{updateViaCache:'none'});await r.update()}""")
        run("""async v=>{for(let n=0;n<100;n++){if((await caches.keys()).join()==='tanks-game-shell-'+v && navigator.serviceWorker.controller)return;await new Promise(r=>setTimeout(r,50))}throw Error(await caches.keys())}""",version)
        page.reload()
        page.context.set_offline(True)
        page.reload()
        assert page.title()=='TANKS '+'.'.join(version),page.title()
        assert run('missionMaps.length===100 && typeof garage.stats==="function" && !!p')
        assert run("typeof terrain==='function'")== (version=='230')
        page.context.set_offline(False)
        page.reload()
        print(version,'cache and offline boot OK')

    switch(old,'220')
    raw=run("""()=>{
      writeSolo({stage:61,best:60,lives:2,garage:{selected:1,owned:[{id:1,levels:[1,1]}]}});
      player=1;writeSolo({stage:49,best:48,lives:1});player=0;
      return [localStorage['tanksSolo.player1'],localStorage['tanksSolo.player2']];
    }""")
    assert all(raw)
    switch(Path.cwd(),'230')
    check_backup="[1,2].map(i=>localStorage['tanksSolo.backup.v220.player'+i])"
    assert run(check_backup)==raw
    assert run("""stage===61&&lives===2&&garage.available(loadSolo())===60&&
        loadSolo(2).stage===49&&loadSolo(2).lives===1&&loadSolo(2).best===48""")
    assert run("""()=>{const s=loadSolo();return garage.change(s,'part',0)&&writeSolo(s)}""")
    run('saveSolo(62,1,61)')
    newer=run("localStorage['tanksSolo.v230.player1']")
    assert run("[1,2].map(i=>localStorage['tanksSolo.player'+i])")==raw
    switch(old,'220')
    assert run('stage===61&&lives===2&&p.speed===140&&p.bullet===171')
    run('saveSolo(63,3,62)')
    assert run("localStorage['tanksSolo.v230.player1']")==newer
    run("""[1,2].forEach(i=>localStorage.setItem('tanksSolo.player'+i,localStorage.getItem('tanksSolo.backup.v220.player'+i)))""")
    page.reload()
    assert run('stage===61&&lives===2&&p.speed===140')
    switch(Path.cwd(),'230')
    assert run('stage===62&&lives===1&&p.speed===128&&garage.available(loadSolo())===57')
    assert run(check_backup)==raw
    assert not errors,errors
    print('Both slots, snapshot, migration, rollback, raw restore and new progress OK')
    browser.close()
    server.shutdown()
