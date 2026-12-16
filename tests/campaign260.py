"""Seeded solo attempts using legal upgrades and live game logic; no edits to walls or enemies."""
from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(service_workers='block')
    page.route('https://**/*',lambda r:r.abort())
    page.goto('http://127.0.0.1:8123/')
    page.evaluate("""()=>{
      const original=kill;
      kill=(t,source)=>{
        if(t.alive&&t.k>=0&&(source?.owner===p||source?.blast&&window.chainTriggered))window.engaged=true;
        original(t,source);
      };
    }""")
    print('stage,attempt,seconds,shell')
    stages=list(map(int,sys.argv[1:])) or range(1,201)
    for index,n in enumerate(stages):
        outcome=page.evaluate("""n=>{
          for(let attempt=1;attempt<=50;attempt++){
            const data=normalizeSolo({stage:n,best:n-1,lives:3});
            const shell=[1,4,1,4,0][(attempt-1)%5];
            if(n>50&&n!==75)garage.change(data,'shell',shell);
            for(const i of [3,3,3,2,1,1,0,0,2,1,1,1,0,1,0,1,2,0,0,0])if(n>50&&n!==75)garage.change(data,'part',i);
            writeSolo(data);
            let seed=missionMaps[n-1].source+attempt;
            Math.random=()=> (seed=seed*16807%2147483647)/2147483647;
            window.engaged=false;window.chainTriggered=false;stage=n;lives=3;keys={};begin();$('deploy').click();
            const path=missionMaps[n-1].route;
            let planted=false;
            let dodgeUntil=0,safeY=0;
            const steer=(x,y)=>{keys={a:x<p.x-2,d:x>p.x+2,w:y<p.y-2,s:y>p.y+2}};
            for(let frame=0;frame<1600&&running;frame++){
              if(path&&E[0].k===10&&E[0].alive&&attempt%5!==0){
                if(E[0].lock&&frame>dodgeUntil){
                  dodgeUntil=frame+60+attempt%6*5;
                  safeY=p.y+(p.y>360?-1:p.y<140?1:attempt%2?1:-1)*105;
                }
                if(frame<dodgeUntil){steer(p.x,safeY);update(.025);continue}
              }
              if(path?.type==="H"&&E[0].k===10&&attempt%5!==0){
                const enemy=E[0];steer(path.x-path.dir*80, enemy.y);
                p.t=Math.atan2(enemy.y-p.y,enemy.x-p.x);
                if(clearRoute(p,enemy,3,true))fire(p);
                update(.025);
                if(window.engaged&&!running&&p.alive&&loadSolo().best===n)return [attempt,(frame+1)/40,p.shell];
                continue;
              }
              if(path&&frame<760&&attempt%5!==0){
                const {type,x,y,dir}=path;
                const breachX=type==='X'?x+150*dir:x;
                const soft=walls.find(w=>w.soft&&w.x===breachX-25&&w.y===y-25);
                const chain=walls.some(w=>w.x===x-25&&w.y===y-25&&w.kind==='chain');
                if(soft||chain||(!planted&&frame<150)){
                  if(soft&&planted){
                    const sign=(attempt%4===2?-1:1)*(y<250?1:-1);
                    const offset=86+(attempt%4)*22;
                    steer(breachX-dir*(type==='X'?75:120),y+sign*offset);
                    const mark=E.find(t=>t.mark)?.mark;
                    if(mark&&dist(mark,p)<72)steer(p.x,p.y-sign*80);
                    if(E.some(t=>t.lock)&&attempt%3)steer(p.x,p.y-sign*75);
                  }
                  else if(E[0].lock&&attempt%2===0&&soft)steer(p.x,y+(attempt%4===2?-90:90));
                  else if(Math.abs(p.y-y)>2)steer(p.x,y);
                  else if(soft){
                    steer(breachX-dir*65,y);
                    if(E[0].lock&&attempt%2===0)steer(p.x,y+72);
                    if(Math.abs(p.x-breachX)<76){plant(p);planted=true}
                  }else{
                    steer(x-dir*(type==="H"&&E[0].k===10?200:110),y);p.t=dir===1?0:Math.PI;if(chain)window.chainTriggered=true;if(chain||clearRoute(p,{x:x+dir*50,y},3,true))fire(p);
                  }
                  update(.025);
                  if(window.engaged&&!running&&p.alive&&loadSolo().best===n)return [attempt,(frame+1)/40,p.shell];
                  continue;
                }
              }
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
              if(attempt>20){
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
              if(window.engaged&&!running&&p.alive&&loadSolo().best===n)return [attempt,(frame+1)/40,p.shell];
            }
          }
          return ['uncleared','','']
        }""",n)
        print(n,*outcome,sep=',',flush=True)
    browser.close()
