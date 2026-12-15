"""Exercise both releases in a single, isolated browser profile and origin."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from threading import Thread
from playwright.sync_api import sync_playwright

base = 'c530d20852084f093283a97bcc145e31bf87bd52'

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
    previous=old/"previous"
    for name in ['index.html','sw.js','terrain.js','garage.js','audio.js','missions.js','manifest.webmanifest','icons/tank-192.png','icons/tank-512.png']:
        target=old/name
        target.parent.mkdir(exist_ok=True)
        target.write_bytes(check_output(['git','show',base+':'+name]))
    for name in ['expansion.js','index.html','sw.js','terrain.js','garage.js','audio.js','missions.js','manifest.webmanifest','icons/tank-192.png','icons/tank-512.png']:
        target=previous/name
        target.parent.mkdir(exist_ok=True,parents=True)
        target.write_bytes(check_output(['git','show','48e401d3880782966062356a5a21d653f5c9ed6b:'+name]))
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
        assert run('missionMaps.length')==(200 if version!='230' else 100)
        assert run("typeof terrain==='function'")and run('!!p')
        page.context.set_offline(False)
        page.reload()
        print(version,'cache and offline boot OK')

    switch(old,'230')
    raw=run('''()=>{
      const s=loadSolo();Object.assign(s,{stage:1,best:100,lives:3});
      garage.change(s,'part',0);garage.change(s,'shell',1);writeSolo(s);
      player=1;writeSolo({stage:49,best:48,lives:1});player=0;
      return [1,2].map(i=>localStorage['tanksSolo.v230.player'+i]);
    }''')
    assert all(raw)
    switch(previous,'240')
    check_backup="[1,2].map(i=>localStorage['tanksSolo.backup.v230.player'+i])"
    assert run(check_backup)==raw
    assert run('''stage===101&&lives===3&&garage.available(loadSolo())===90&&p.speed===128&&p.bullet===245&&
        loadSolo(2).stage===49&&loadSolo(2).lives===1&&loadSolo(2).best===48''')
    run('saveSolo(151,5,150)')
    newer=run("localStorage['tanksSolo.v240.player1']")
    assert run("[1,2].map(i=>localStorage['tanksSolo.v230.player'+i])")==raw
    switch(old,'230')
    assert run('stage===1&&lives===3&&p.speed===128&&p.bullet===245')
    run('saveSolo(63,2,62)')
    assert run("localStorage['tanksSolo.v240.player1']")==newer
    run('''[1,2].forEach(i=>localStorage.setItem('tanksSolo.v230.player'+i,localStorage.getItem('tanksSolo.backup.v230.player'+i)))''')
    page.reload()
    assert run('stage===1&&lives===3&&p.speed===128')
    switch(previous,'240')
    assert run('stage===151&&lives===5&&p.speed===128&&garage.available(loadSolo())===140')
    assert run(check_backup)==raw
    slots="[1,2].map(i=>localStorage['tanksSolo.v240.player'+i])"
    snapshot=run(slots)
    assert all(snapshot)
    switch(Path.cwd(),'241')
    assert run(slots)==snapshot and run(check_backup)==raw
    assert run('stage===151&&lives===5&&p.speed===128&&garage.available(loadSolo())===140')
    run('saveSolo(152,4,151)')
    snapshot=run(slots)
    switch(previous,'240')
    assert run(slots)==snapshot and run('stage===152&&lives===4')
    switch(Path.cwd(),'241')
    assert run(slots)==snapshot and run(check_backup)==raw
    assert not errors,errors
    print('Both slots, snapshot, migration, rollback, raw restore and new progress OK')
    browser.close()
    server.shutdown()
