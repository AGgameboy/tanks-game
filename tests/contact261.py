"""Touch-to-fire timing on the isolated review site, using a fresh browser."""
import sys,json
from playwright.sync_api import sync_playwright
url=sys.argv[1]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(has_touch=True,is_mobile=True,viewport={'width':844,'height':390})
    page.route('**/*peerjs*',lambda r:r.abort())
    page.on('pageerror',lambda e:print(e))
    for n in [*range(1,14),28,34,39,43,47]:
        assert page.goto(url+'?stage='+str(n),wait_until='domcontentloaded').status==200
        run=page.evaluate
        assert run("preparing&&!running&&playMode==='replay'&&stage==="+str(n))
        run("""()=>{const orig=fire;
        $('deploy').addEventListener('click',()=>window.started=performance.now(),true);
        fire=(...args)=>{const q=orig(...args);if(q&&args[0]===p)window.ms=performance.now()-started;return q}
        }""")
        page.tap('#deploy')
        x,y=run("""()=>{const t=E.find(e=>clearRoute(p,e,3,true)),r=c.getBoundingClientRect();
          return [r.left+(t.x+26)*r.width/c.width,r.top+(t.y+26)*r.height/c.height]}""")
        page.touchscreen.tap(x,y)
        page.wait_for_function('window.ms>0',timeout=2000)
        print(n,round(run('ms')))
    b.close()
