"""Check the externally hosted review copy in a clean context without authentication."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,hashlib
url=sys.argv[1] if len(sys.argv)>1 else 'https://ag-tanks-250-trial.fragrantheather6.chatgpt.site/261/'
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    p=b.new_page(has_touch=True,is_mobile=True,viewport={'width':844,'height':390})
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.add_init_script("""window.sfx=[];const play=AudioBufferSourceNode.prototype.start;
      AudioBufferSourceNode.prototype.start=function(...a){
        if(this.buffer)sfx.push(+this.buffer.duration.toFixed(3));return play.apply(this,a)
      }""")
    response=p.goto(url,wait_until='domcontentloaded')
    run=p.evaluate
    print(response.status,p.url,p.title(),flush=True)
    assert response.status==200 and p.title()=='TANKS 2.6.1'
    assert run("missionMaps.length===200&&loadSolo(1).best===0&&loadSolo(2).best===200&&soloKey(1).startsWith('trial261.')")
    for file in ['missions.js','gem.js','garage.js','art.js','expansion.js','terrain.js','reinforcements.js','gem-hit.wav','gem-break.wav']:
        sha=run("""async file=>{const r=await fetch(file);
          return Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',await r.arrayBuffer())),x=>x.toString(16).padStart(2,'0')).join('')
        }""",file+('?v=2.6.1' if file.endswith('.js') else ''))
        assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==sha,file
        print(file,sha)
    p.tap('#player button[value="1"]');p.tap('#extras');p.tap('#replay-stage')
    p.tap('#stage-list button[value="75"]');p.tap('#replay')
    assert run("preparing&&!running&&stage===75&&$('lineup').textContent.includes('トパーズ')")
    p.tap('#deploy')
    assert run("E[0].hp===8&&E[0].gem===2&&running")
    p.wait_for_timeout(600)
    run("()=>{while(E[0].alive)kill(E[0])}")
    assert run("sfx.filter(v=>v===.255).length===7&&sfx.filter(v=>v===.82).length===1")
    p.tap('#pause-button');p.tap('#return-to-title')
    assert run("!running&&player===1&&points===300&&$('heading').textContent.includes('2.6.1')")
    print('75 Topaz manual launch, 7 hits + 1 break, title OK')
    p.wait_for_function("navigator.serviceWorker.controller&&caches.has('trial261-shell-261-r2')",timeout=12000)
    p.context.set_offline(True);p.reload(wait_until='domcontentloaded')
    assert run("player===1&&missionMaps.length===200&&loadSolo().best===200")
    assert not errors,errors
    print('Offline shell and isolated progress OK')
    b.close()
