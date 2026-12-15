"""Seeded solo attempts using legal upgrades and live game logic; no edits to walls or enemies."""
from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(service_workers='block')
    page.route('https://**/*',lambda r:r.abort())
    page.goto('http://127.0.0.1:8123/')
    print("stage,attempt,seconds,shell")
    for n in (map(int,sys.argv[1:]) if len(sys.argv)>1 else range(1,301)):
        outcome=page.evaluate("""n=>{
          for(let attempt=1;attempt<=20;attempt++){
            const data=normalizeSolo({stage:n,best:n-1,lives:3});
            const shell=[1,4,1,4,0][(attempt-1)%5];
            garage.change(data,'shell',shell);
            for(const i of [3,3,3,2,1,1,0,0,2,1,1,1,0,1,0,1,2,0,0,0])garage.change(data,'part',i);
            writeSolo(data);
            let seed=n+attempt;
            Math.random=()=> (seed=seed*16807%2147483647)/2147483647;
            stage=n;lives=3;keys={};begin();$('deploy').click();
            for(let frame=0;frame<1100&&running;frame++){
              const targets=E.filter(e=>e.alive).sort((a,b)=>dist(a,p)-dist(b,p));
              const clear=targets.find(e=>clearRoute(p,e,3,true)&&!(e.k===18&&!e.exposed&&targets.length>1));
              const e=clear||targets[0];
              if(!e)break;
              p.t=Math.atan2(e.y-p.y,e.x-p.x);
              const distance=dist(e,p);
              if(clear&&(p.shell!==4||distance>75))fire(p);
              if(distance<80&&attempt>3&&p.shell!==4&&M.every(m=>dist(m,p)>96))plant(p);
              let angle=clear?p.t+(distance<135?Math.PI:0):pursuit(p,e);
              if(clear&&attempt>1)angle+=Math.sin(frame*.07+attempt)*1.55;
              if(attempt>5)angle+=Math.sin(frame*.12+attempt)*.85;
              if(attempt>10&&frame%100<28)angle=frame*.04+attempt;
              const dx=Math.cos(angle),dy=Math.sin(angle);
              keys={a:dx<-.39,d:dx>.39,w:dy<-.39,s:dy>.39};
              update(.025);
              if(!running&&p.alive&&loadSolo().best===n)return [attempt,(frame+1)/40,p.shell];
            }
          }
          return ['uncleared','','']
        }""",n)
        print(n,*outcome,sep=',',flush=True)
    browser.close()
