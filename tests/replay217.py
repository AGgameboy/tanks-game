"""Capture the actual two builds using a fixed simulation step, no player fire."""
import base64,subprocess
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    pages=[]
    for port in (8137,8123):
        page=b.new_page(service_workers='block')
        page.route('https://**/*',lambda r:r.abort())
        page.add_init_script('window.requestAnimationFrame=()=>0')
        page.goto('http://127.0.0.1:'+str(port)+'/')
        page.evaluate("""()=>{
          let seed=47514;
          Math.random=()=> (seed=seed*16807%2147483647)/2147483647;
          stage=217;playMode='replay';lives=3;clock=0;keys={};begin();$('deploy').click();
          const sheet=document.createElement('canvas');sheet.width=852;sheet.height=604;
          const ctx=sheet.getContext('2d');
          let f=0;
          window.capture=label=>{
            for(let i=0;i<2&&running;i++){
              keys={};keys['ddddwwaassaa'[Math.floor(f/20)%12]]=true;
              f++;update(.025);
            }
            draw(.05,performance.now());
            ctx.fillStyle='#30291f';ctx.fillRect(0,0,852,604);
            ctx.drawImage(c,0,52);
            ctx.fillStyle='#ffdd9e';ctx.font='bold 23px system-ui';
            ctx.fillText(label+'   /   217   /   '+(f*.025).toFixed(3)+' s',18,34);
            ctx.fillText(running?'敵 '+E.filter(e=>e.alive).length+' 機':screenState.h,590,34);
            return [f,sheet.toDataURL('image/jpeg',.93)]
          }
        }""")
        pages.append(page)
    proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate','40','-vcodec','mjpeg','-i','-','-vf',
        'tile=2x1,format=yuv420p','-r','20','-c:v','libx264','-crf','19','-movflags','+faststart',
        'review250/feedback217/compare.mp4'],stdin=subprocess.PIPE)
    for i in range(120):
        for page,label in zip(pages,['修正前','修正後']):
            frame,img=page.evaluate('label=>capture(label)',label)
            proc.stdin.write(base64.b64decode(img.split(',')[1]))
    proc.stdin.close()
    assert proc.wait()==0
    for page in pages:
        print(page.evaluate('[clock,E.map(t=>t.alive),running,screenState?.h]'))
    b.close()
