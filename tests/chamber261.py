from playwright.sync_api import sync_playwright
from pathlib import Path
import base64
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(service_workers='block')
    page.route('https://**/*',lambda r:r.abort())
    page.add_init_script('window.requestAnimationFrame=()=>0')
    page.goto('http://127.0.0.1:8261/')
    result=page.evaluate("""()=>{
      let seed=17;Math.random=()=> (seed=seed*16807%2147483647)/2147483647;
      stage=47;mode='solo';clock=0;init();
      const start={x:400,y:200},target={x:550,y:200};
      function route(){
        const q=[[start,[]]],seen=new Set();
        for(const [pt,path] of q){
          const key=String.fromCharCode(64+pt.x/50)+pt.y/50;
          if(seen.has(key))continue;
          seen.add(key);
          if(dist(pt,target)===0)return [...path,key];
          for(const [dx,dy] of [[50,0],[0,50],[0,-50],[-50,0]]){
            const t={x:pt.x+dx,y:pt.y+dy};
            if(t.x>=50&&t.x<=750&&t.y>=50&&t.y<=450&&clearRoute(pt,t,17))q.push([t,[...path,key]]);
          }
        }
      }
      const image=()=>{draw(0,0);return c.toDataURL('image/jpeg',.95)};
      const closed=route(),before=image();
      if(clearRoute(start,E[1],3,true)||!clearRoute(p,E[0],3,true))throw Error('closed');
      animateWalls(3.5);
      const open=route(),after=image();
      if(!clearRoute(start,E[1],3,true)||closed.length<=open.length)throw Error('open');
      clock=0;init();
      for(let i=0;i<138;i++)update(.025);
      const mortar=E[1],live=image();
      return {closed,open,before,after,live,alive:p.alive,mortar:[mortar.x,mortar.y,mortar.alive],line:clearRoute(start,mortar,3,true)}
    }""")
    for key in ['before','after','live']:
        Path(f'review261/47-{key}.jpg').write_bytes(base64.b64decode(result.pop(key).split(',')[1]))
    print(result)
    assert result['alive'] and result['line'] and result['mortar'][2]
    b.close()
