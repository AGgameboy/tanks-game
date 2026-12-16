"""Read-only trial check in an ephemeral, logged-out mobile Chromium context."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import hashlib
url='https://ag-tanks-250-trial.fragrantheather6.chatgpt.site/'
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(service_workers='block',has_touch=True,is_mobile=True,viewport={'width':844,'height':390})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.add_init_script("""window.played=[];window.decoded=[];
      const start=AudioBufferSourceNode.prototype.start;
      AudioBufferSourceNode.prototype.start=function(...args){
        if(this.buffer&&[.255,.82].some(n=>Math.abs(n-this.buffer.duration)<.001))
          played.push([this.buffer.duration,this.context.state]);
        return start.apply(this,args);
      };
      const decode=AudioContext.prototype.decodeAudioData;
      AudioContext.prototype.decodeAudioData=function(data,ok,err){
        return decode.call(this,data,b=>{decoded.push(b.duration);ok(b)},err);
      };""")
    r=page.goto(url,wait_until='domcontentloaded')
    print(r.status,page.url,page.title(),flush=True)
    assert r.status==200 and page.url==url
    run=page.evaluate
    assert run("typeof gems==='object'&&gems.specs.length===10&&played.length===0&&decoded.length===0")
    for path in run("Array.from(document.scripts,s=>s.getAttribute('src')).filter(x=>x&&!x.startsWith('https'))")+['gem-hit.wav','gem-break.wav','sw.js']:
        status,digest=run("""async path=>{
          const r=await fetch(path);
          const hash=await crypto.subtle.digest('SHA-256',await r.arrayBuffer());
          return [r.status,Array.from(new Uint8Array(hash),x=>x.toString(16).padStart(2,'0')).join('')];
        }""",path)
        assert status==200 and digest==hashlib.sha256(Path(path.split('?')[0]).read_bytes()).hexdigest(),path
        print(path,status,digest)
    page.tap('#player button[value="1"]')
    page.wait_for_function('decoded.length===2',timeout=10000)
    page.tap('#extras');page.tap('#replay-stage');page.tap('#stage-list button[value="300"]');page.tap('#replay')
    assert run("preparing&&!running&&stage===300&&soloKey(2).startsWith('trial250.')")
    page.tap('#deploy')
    assert run("running&&E[0].gem===7&&E[0].hp===18")
    run("kill(E[0])")
    page.wait_for_timeout(320)
    run("()=>{const e=E[0];while(e.alive)kill(e);kill(e)}")
    page.wait_for_timeout(900)
    events=run('played')
    print('Stage 300',run("document.querySelector('#heading').textContent"),events)
    assert len(events)==18 and all(state=='running' and abs(t-(.82 if i==17 else .255))<.001 for i,(t,state) in enumerate(events))
    run("""()=>{const el=$('effects-volume');el.value=0;el.dispatchEvent(new Event('input'));gameAudio.gem('break')}""")
    assert run('played.length===18') and not errors,errors
    print('No login, tap unlock, manual deploy, hit ×17, break ×1, duplicate and mute suppressed OK')
    browser.close()
