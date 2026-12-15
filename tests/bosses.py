"""Run the real game loop with a fixed-seed input bot. No enemy or terrain edits."""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(service_workers='block')
    page.route('https://**/*',lambda route:route.abort())
    page.goto('http://127.0.0.1:8123/')
    for number in [125,150,175,200,225,250,275,300]:
        print(page.evaluate("""n=>{
          const profile=loadSolo();profile.best=n-1;
          for(const i of [1,2,3,0,1,2,3,0,1,3,1])garage.change(profile,'part',i);
          garage.change(profile,'shell',1);writeSolo(profile);
          playMode='campaign';
          for(let attempt=1;attempt<=12;attempt++){
            let seed=n+attempt;
            Math.random=()=> (seed=seed*16807%2147483647)/2147483647;
            stage=n;lives=3;keys={};begin();$('deploy').click();
            const boss=E[0];
            if(boss.k!==13)throw Error('no boss');
            let damaged=false;
            for(let frame=0;frame<1800&&running;frame++){
              let targets=E.filter(e=>e.alive).sort((a,b)=>dist(a,p)-dist(b,p));
              const clear=targets.find(e=>clearRoute(p,e,3,true));
              const e=clear||targets[0];
              if(!e)break;
              p.t=Math.atan2(e.y-p.y,e.x-p.x);
              if(clear)fire(p);
              let angle=pursuit(p,e);
              if(clear)angle=p.t+(dist(e,p)<125?Math.PI:0);
              if(attempt>1&&clear)angle+=Math.sin(frame*.07+attempt)*1.4;
              const dx=Math.cos(angle),dy=Math.sin(angle);
              keys={a:dx<-.39,d:dx>.39,w:dy<-.39,s:dy>.39};
              update(.025);
              if(boss.alive&&boss.hp<=boss.armor/2)damaged=true;
              if(!running&&p.alive&&!boss.alive&&damaged&&loadSolo().best===n)
                return {stage:n,attempt,seconds:(frame+1)/40,hp:boss.armor,clear:screenState.h};
            }
          }
          throw Error('boss '+n);
        }""",number),flush=True)
    b.close()
