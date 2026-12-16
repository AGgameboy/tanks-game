"""Seeded solo attempts using legal upgrades and live game logic; no edits to walls or enemies."""
from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(service_workers='block')
    page.route('https://**/*',lambda r:r.abort())
    page.goto('http://127.0.0.1:8123/')
    bosses=sys.argv[1:]==['--boss-sample']
    kite=sys.argv[1:]==['--ruby-dodge']
    print("stage,attempt,seconds,shell")
    stages=[275]*5 if kite else list(range(125,301,25))*10 if bosses else list(map(int,sys.argv[1:])) or range(1,301)
    for index,n in enumerate(stages):
        outcome=page.evaluate("""([n,sample,kite])=>{
          for(let attempt=1;attempt<=20;attempt++){
            const data=normalizeSolo({stage:n,best:n-1,lives:3});
            const shell=[1,4,1,4,0][(attempt-1)%5];
            if(sample<0 || sample>=5)garage.change(data,'shell',shell);
            for(const i of [3,3,3,2,1,1,0,0,2,1,1,1,0,1,0,1,2,0,0,0])if(sample<0 || sample>=5)garage.change(data,'part',i);
            writeSolo(data);
            let seed=n+attempt+Math.max(0,sample)*997;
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
              if(kite){
                if(clear&&e.gem===6)
                  angle=p.t+(attempt%2?1:-1)*(distance<170?2.5:distance>330?.7:1.55)+.4*Math.sin(frame*.06+attempt);
                const beam=E[0];
                if(beam.warning>0){
                  const a=beam.sight;
                  const side=(p.y-beam.y)*Math.cos(a)-(p.x-beam.x)*Math.sin(a);
                  angle=a+(side>=0?1:-1)*Math.PI/2;
                }
              }
              const dx=Math.cos(angle),dy=Math.sin(angle);
              keys={a:dx<-.39,d:dx>.39,w:dy<-.39,s:dy>.39};
              update(.025);
              if(!running&&p.alive&&loadSolo().best===n)return [attempt,(frame+1)/40,p.shell];
            }
          }
          return ['uncleared','','']
        }""",[n,index if kite else index//8 if bosses else -1,kite])
        print(n,*outcome,sep=',',flush=True)
    browser.close()
