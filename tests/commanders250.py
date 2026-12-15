"""Check progression on each real map and dodge every volley in an isolated lane."""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(service_workers='block',viewport={'width':844,'height':390})
    page.route('https://**/*',lambda r:r.abort())
    page.goto('http://127.0.0.1:8123/')
    for n in [225,250,275,300]:
        print(page.evaluate("""n=>{
          const check=(ok,msg)=>{if(!ok)throw Error(n+' '+msg)};
          writeSolo(normalizeSolo({stage:n,best:n-1,lives:4}));
          stage=n;lives=4;begin();$('deploy').click();
          kill(p);check(lives===3&&loadSolo().lives===3&&loadSolo().best===n-1,'loss');
          $('start').click();check(preparing&&stage===n,'retry');$('deploy').click();
          check(E[0].hp===n/25-5,'armor');
          clearMission();
          check(loadSolo().best===n&&points===n&&lives===(n%10?3:4),'first clear');
          check(loadSolo().stage===(n===300?1:n+1),'next');
          stage=n;begin();$('deploy').click();clearMission();
          check(points===n,'duplicate PT');
          playMode='replay';begin();$('deploy').click();
          const saved=JSON.stringify(loadSolo());
          clearMission();check(JSON.stringify(loadSolo())===saved,'replay');
          playMode='campaign';
          let tests=0;
          for(const half of [false,true]){
            const spec=lateBosses[n/25-9],seq=half?spec.half:spec.open;
            seq.forEach((count,i)=>{
              stage=n;begin();$('deploy').click();
              const e=E[0];E=[e];walls=[];keys={};
              Object.assign(e,{x:200,y:250,pattern:i});
              Object.assign(p,{x:450,y:250});
              if(half)while(e.hp>Math.floor(e.armor/2))kill(e);
              e.pattern=i;
              specialFire(e,p);
              check(e.volley===count&&e.cool===spec.warning,'telegraph');
              const sight=e.sight;
              // Dodge wide fans by crossing all lanes, or stay in the central gap.
              for(let f=0;f<40*spec.warning-1;f++){
                keys={s:count%2===1&&p.y<310};
                update(.025);
                check(!B.length&&e.sight===sight&&e.x===200,'premature shot or tracking');
              }
              keys={};update(.025);if(!B.length)update(.025);
              check(B.length===count,'salvo');
              for(let f=0;f<60;f++)update(.025);
              check(p.alive,'dodge');tests++;
            });
          }
          writeSolo(normalizeSolo({stage:n,best:n-1,lives:4}));
          clearTimeout(rewardTimer);$('reward').hidden=true;
          let seed=n;Math.random=()=> (seed=seed*16807%2147483647)/2147483647;
          for(let attempt=0;attempt<12;attempt++){
            stage=n;lives=4;begin();$('deploy').click();
            for(let f=0;running&&f<800&&!E[0].volley;f++){
              const a=pursuit(p,E[0])+Math.sin(.05*f+attempt);
              keys=clearRoute(p,E[0],3,true)?{}:{a:Math.cos(a)<-.4,d:Math.cos(a)>.4,
                w:Math.sin(a)<-.4,s:Math.sin(a)>.4};
              update(.025);
            }
            if(running&&E[0].volley)break;
          }
          check(running&&E[0].volley,'live warning');
          const warning=!!E[0].volley;
          draw(0,performance.now());running=false;
          return {stage:n,lossRetryRewards:true,dodged:tests,liveWarning:warning}
        }""",n),flush=True)
        if n==300:
            page.screenshot(path='review250/commander300.png')
    b.close()
