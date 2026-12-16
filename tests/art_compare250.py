"""Capture identical scenes on the pre-art checkout (:8134) and the working build (:8123)."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import base64
out=Path('review250/art')
out.mkdir(exist_ok=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for port,version in [(8134,'old'),(8123,'new')]:
        page=b.new_page(has_touch=True,is_mobile=True,service_workers='block',viewport={'width':844,'height':390})
        page.set_default_timeout(4000)
        page.route('https://**/*',lambda r:r.abort())
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto(f'http://127.0.0.1:{port}/')
        run=page.evaluate
        def snap(name):
            page.screenshot(path=out/f'{name}-{version}.png')
        run("""()=>{
          writeSolo(normalizeSolo({best:300,stage:300,lives:5,style:[1,1,1,1],seen:Array.from({length:28},(_,i)=>i)}));
          renderSoloTitle();
        }""")
        page.tap('#extras')
        if version=='new':page.tap('#customize')
        snap('style')
        page.reload()
        page.tap('#guide')
        assert page.locator('#entries canvas').count()==28
        run("$('codex').scrollTop=$('codex').scrollHeight")
        snap('guide')
        page.tap('#codex button')
        page.tap('#start')
        snap('brief')
        run("""()=>{
          let seed=100;
          Math.random=()=> (seed=seed*16807%2147483647)/2147483647;
          $('deploy').click();
          keys={};for(let i=0;i<55;i++)update(.025);
          draw(.025,performance.now());running=false;
        }""")
        snap('battle')
        uri=run("""()=>{
          const canvas=document.createElement('canvas');
          canvas.width=852;canvas.height=552;
          const ctx=canvas.getContext('2d');
          ctx.drawImage(board,0,0);
          ctx.translate(26,26);
          clock=0;
          const kinds=[2,4,21,9,12,13,15, 0,1,3,5,11,10,24, 6,7,8,14,16,17,19, 18,20,22,23,25,26,27];
          for(let r=0;r<4;r++)for(let col=0;col<7;col++){
            const x=40+col*112,y=40+r*115,k=kinds[r*7+col];
            terrain(ctx,[{x:x+12,y:y+53,w:50,h:50,kind:['wood','soft','hole'][col%3]}]);
            for(const [dx,a,t] of [[0,0,0],[56,.93,-.76]]){
              const unit=tank(x+dx,y,k);unit.a=a;unit.t=t;
              drawTank(unit,ctx);
            }
            ctx.fillStyle='#352719';ctx.font='bold 12px system-ui';ctx.textAlign='center';
            ctx.fillText(k+' '+guideData[k][0],x+28,y+43);
          }
          return canvas.toDataURL();
        }""")
        (out/f'roster-{version}.png').write_bytes(base64.b64decode(uri.split(',')[1]))
        assert not errors,errors
        print(version,'300 battle, briefing, 28 guide icons, fitting, 28 pairs on wood OK')
        page.close()
    b.close()
