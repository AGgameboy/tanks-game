"""Run with python tests/browser.py against localhost:8123 (Playwright + Chromium)."""
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    page = browser.new_page(service_workers='block')
    page.route('https://**/*', lambda route: route.abort())
    page.on('pageerror', lambda err: print(err))
    page.goto('http://127.0.0.1:8123/')
    print(page.evaluate("""() => {
      const check=(ok,msg)=>{if(!ok)throw Error(stage+' '+msg)};
      let routes=0, failures=[],maxVisible=0;
      for(mode of ['solo','host'])for(stage=1;stage<=100;stage++){
        init();
        check(!!p2===(mode==='host'),'second player');
        check(E.length===missionMaps[stage-1].enemies.length-(p2?0:2),'count');
        for(const t of [p,p2].filter(Boolean)){const visible=E.filter(e=>clearRoute(e,t,3,true)).length; check(visible<=2,'opening fire');maxVisible=Math.max(maxVisible,visible)}
        update(.016);
        if(p2)continue;
        for(const enemy of E){
          if(!enemy.speed || clearRoute(enemy,p,16))continue;
          E=[enemy];routes++;
          for(let i=0;i<1000&&!clearRoute(enemy,p,16);i++){
            const angle=pursuit(enemy,p);
            drive(enemy,Math.cos(angle),Math.sin(angle),.05);
          }
          if(!clearRoute(enemy,p,16))failures.push(stage);
        }
      }
      mode='solo';stage=50;init();
      writeSolo({stage:50,lives:2,best:49});
      check(!garage.unlocked(loadSolo()),'early unlock');
      clearMission();
      check(loadSolo().stage===51 && garage.unlocked(loadSolo()),'unlock');
      mode='host';stage=100;init();clearMission();
      check(loadSolo().stage===51,'host save');
      mode='solo';stage=1;init();
      walls=[{x:150,y:12,w:28,h:200,soft:true,kind:'soft'}];
      E.forEach(e=>e.cool=10);
      p.x=100;p.y=100;p.t=0;fire(p);update(.14);
      check(B.some(b=>b.vx<0),'bounce');
      B=[];plant(p);p.y=350;M[0].time=0;update(.01);
      check(!walls.length && !M.length,'breach');
      check(!failures.length,'routing '+failures);
      return {routes,maxVisible};
    }"""))
    browser.close()
