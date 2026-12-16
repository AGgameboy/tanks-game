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
        target=old/'v241'/name
        target.parent.mkdir(exist_ok=True,parents=True)
        target.write_bytes(check_output(['git','show','b53e58067e48bf5b40b7bccc80db582e7fc1faf3:'+name]))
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
        run("""async v=>{for(let n=0;n<100;n++){if((await caches.keys()).join()==='tanks-game-shell-'+v && navigator.serviceWorker.controller)return;await new Promise(r=>setTimeout(r,50))}throw Error(await caches.keys())}""","250-fix217" if version=="250" else version)
        page.reload()
        page.context.set_offline(True)
        page.reload()
        assert page.title()=='TANKS '+'.'.join(version),page.title()
        assert run('missionMaps.length')=={'230':100,'240':200,'241':200,'250':300}[version]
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
    switch(old/'v241','241')
    assert run(slots)==snapshot and run(check_backup)==raw
    assert run('stage===151&&lives===5&&p.speed===128&&garage.available(loadSolo())===140')
    run('saveSolo(152,4,151)')
    snapshot=run(slots)
    switch(previous,'240')
    assert run(slots)==snapshot and run('stage===152&&lives===4')
    switch(old/'v241','241')
    assert run(slots)==snapshot and run(check_backup)==raw
    run('''()=>{
      const profile=loadSolo();profile.stage=1;profile.best=200;profile.style=[1,1,1,1];
      garage.change(profile,'part',0);garage.change(profile,'shell',4);writeSolo(profile);
      player=1;const other=loadSolo();other.best=70;other.stage=71;
      garage.change(other,'part',2);garage.change(other,'shell',2);writeSolo(other);player=0;
      localStorage.setItem('tanksStickSensitivity','31')
    }''')
    before=run(slots)
    assert run('[garage.available(loadSolo()),garage.available(JSON.parse(localStorage["tanksSolo.v240.player2"]))]')==[176,54]
    switch(Path.cwd(),'250')
    assert run(slots)==before and run(check_backup)==raw
    assert run("[1,2].map(i=>localStorage['tanksSolo.backup.v240.player'+i])")==before
    assert run('''stage===201&&lives===4&&garage.available(loadSolo())===184&&p.shell===4&&p.speed===125&&
      loadSolo().style.join('')==='111100'&&loadSolo(2).stage===71&&loadSolo(2).lives===1&&
      garage.available(loadSolo(2))===63&&loadSolo(2).garage.active===2&&
      localStorage.getItem('tanksStickSensitivity')==='31' ''')
    run('''()=>{let s=loadSolo();garage.change(s,'part',0);garage.change(s,'part',0);writeSolo(s);saveSolo(202,3,201)}''')
    switch(old/'v241','241')
    assert run(slots)==before and run('stage===1&&p.speed===131')
    switch(Path.cwd(),'250')
    assert run('stage===202&&lives===3&&p.speed===131&&points===173&&p.shell===4')
    assert run(slots)==before
    print('Migration: refunds 8+9, preserved shells, settings, originals, stage 201, idempotent reload OK')
    assert not errors,errors
    print('Both slots, snapshot, migration, rollback, raw restore and new progress OK')
    browser.close()
    server.shutdown()
