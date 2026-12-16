"""Serve two actual revisions under the same loopback origin in an ephemeral Chromium profile."""
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
import json,csv
old=Path('/tmp/base6')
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
        key='250-gem1' if root==old else '261-r2'
        run("async()=>{const reg=await navigator.serviceWorker.register('./sw.js',{updateViaCache:'none'});await reg.update()}")
        page.wait_for_function("key=>navigator.serviceWorker.controller&&caches.has('tanks-game-shell-'+key)",arg=key)
        page.reload()
        page.context.set_offline(True);page.reload()
        assert run('missionMaps.length')==(300 if root==old else 200)
        print(key,'offline boot OK')
        page.context.set_offline(False);page.reload()
    switch(old)
    page.tap('#extras');page.tap('#customize');page.screenshot(path='review261/old-fit.png');page.keyboard.press('Escape');page.keyboard.press('Escape')
    snapshots=run("""()=>{
      return [1,2].map(i=>{
        player=i-1;const s=normalizeSolo({best:i===1?124:300,stage:i===1?64:175,lives:i+2,
          seen:[1,13,27],gemSeen:i===1?[]:[125,175,300],style:[1,1,1,1]});
        for(const n of [0,0,2])garage.change(s,'part',n);
        garage.change(s,'shell',1);writeSolo(s);
        localStorage['tanksSolo.v240.player'+i]=JSON.stringify({best:70,stage:63,lives:2});
        return [localStorage[soloKey(i)],garage.available(s),localStorage['tanksSolo.v240.player'+i]]
      })
    }""")
    switch(new)
    def originals():
        assert run("""sn=>sn.every(([raw,,older],i)=>localStorage['tanksSolo.v250.player'+(i+1)]===raw&&
          localStorage['tanksSolo.backup.v250.player'+(i+1)]===raw&&localStorage['tanksSolo.v240.player'+(i+1)]===older)""",snapshots)
    originals()
    assert run("""sn=>sn.every(([raw,pts],i)=>{
      const s=loadSolo(i+1),o=JSON.parse(raw);return s.best===[24,200][i]&&s.stage===[16,75][i]&&s.lives===o.lives&&
        s.seen.join()===o.seen.join()&&s.gemSeen.join()===o.gemSeen.map(n=>n-100).join()&&
        garage.available(s)===pts&&s.style.join()===o.style.join()&&JSON.stringify(s.garage)===JSON.stringify(o.garage)
    })""",snapshots)
    print('v250 slots',run('[1,2].map(i=>{const s=loadSolo(i);return [s.stage,s.best,s.legacy,garage.available(s),s.lives,s.gemSeen]})'))
    print('prepaid',run("""()=>{
      const a=[];for(const n of [25,41,42,42,43]){
        const v=saveSolo(n+1,4,n);a.push([n,v,points]);
      }return a
    }"""))
    assert run("points===102&&loadSolo().best===43")
    run("player=1;saveSolo(152,2,151);player=0")
    current=run('[1,2].map(i=>localStorage[soloKey(i)])')
    switch(old);originals()
    run("""()=>{for(const i of [1,2]){
      player=i-1;saveSolo(1,1);localStorage[soloKey(i)]=localStorage['tanksSolo.backup.v250.player'+i]
    }}""")
    page.reload();originals()
    switch(new);originals()
    assert run('[1,2].map(i=>localStorage[soloKey(i)])')==current
    print('Restored v250 raw, v240 unchanged, v260 retained byte for byte')
    page.tap('#garage-open');page.screenshot(path='review261/garage.png');page.tap('#shell');page.screenshot(path='review261/shell.png')
    page.tap('#customize');page.screenshot(path='review261/fit.png')
    page.close()
    page=b.new_page(has_touch=True,service_workers='block',viewport={'width':844,'height':390})
    page.route('https://**/*',lambda r:r.abort());page.goto(url);run=page.evaluate
    page.tap('#start');page.tap('#upgrade');page.tap('#customize')
    assert run("$('fitting').open&&$('garage-list').querySelectorAll('button:enabled').length===0")
    page.reload()
    run("""()=>{for(let i of [1,2])localStorage['tanksSolo.v240.player'+i]=JSON.stringify({
      stage:49,best:100,lives:4,garage:{version:2,levels:[3,0,0,0,0,0,0],active:1,shells:[0,1]}})}""")
    page.reload()
    assert run("""[1,2].every(i=>{const s=loadSolo(i);return s.garage.levels[0]===3&&s.garage.active===1&&
      garage.available(s)===82&&garage.refund(s.garage)===12&&localStorage['tanksSolo.backup.v240.player'+i]===localStorage['tanksSolo.v240.player'+i]})""")
    page.tap('#garage-open');page.tap('#respec');page.tap('#confirm-refund')
    assert run("garage.available(loadSolo())===94&&garage.available(loadSolo(2))===82")
    print('Direct v240 import both slots, paid 12 refunded once, shell preserved')
    page.reload()
    rows=run("""()=>Array.from({length:301},(_,i)=>{
      const n=legacyBest(i),s=normalizeSolo({best:n,legacy:i});
      if(earnedPT(s)!==i||sourceIds[n-1]>i||sourceIds[n]<=i)throw Error(i);
      return [i,n,legacyStage(Math.min(i+1,300)),earnedPT(s),Math.max(0,i-budgetAt(n)),n===200?0:budgetAt(n+1)>i?budgetAt(n+1)-i:0];
    })""")
    with open('review261/migration.csv','w') as f:csv.writer(f,lineterminator='\n').writerows([['oldBest','best','mappedNextStage','paid','prepaid','nextReward']]+rows)
    print(run("""()=>{
      writeSolo(normalizeSolo({}));let sum=0;
      for(let n=1;n<=200;n++){
        const pt=saveSolo(n===200?1:n+1,3,n);
        if(pt!==(n<=50?3:1)||saveSolo(n===200?1:n+1,3,n)!==0)throw Error(n);
        sum+=pt;
        if(garage.unlocked(loadSolo())!==(n>=24))throw Error('unlock '+n);
      }
      for(const n of [24,25,49,50,51,74,75,199,200]){
        stage=n;begin();$('deploy').click();clearMission();
        if(n===200){if(screenState.h!=='ALL MISSIONS CLEAR')throw Error('final')}
        else{$('start').click();if(stage!==n+1||!preparing)throw Error(n);closePreparation()}
      }
      return {sum,points,transitions:'OK'}
    }"""))
    b.close()
server.shutdown()
