"""Check rewards, attacks, damage events, beam cover and idle outcomes on the eight boss stages."""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(service_workers='block',viewport={'width':844,'height':390})
    page.route('https://**/*',lambda r:r.abort())
    page.goto('http://127.0.0.1:8123/')
    for n in range(125,301,25):
        print(page.evaluate("""n=>{
          const check=(ok,msg)=>{if(!ok)throw Error(n+' '+msg)};
          writeSolo(normalizeSolo({stage:n,best:n-1,lives:4}));
          stage=n;lives=4;begin();$('deploy').click();
          kill(p);check(lives===3&&loadSolo().lives===3&&loadSolo().best===n-1,'loss');
          $('start').click();check(preparing&&stage===n,'retry');$('deploy').click();
          check(E[0].hp===[8,6,8,10,10,11,12,18][n/25-5],'armor');
          clearMission();
          check(loadSolo().best===n&&points===n&&lives===(n%10?3:4),'first clear');
          check(loadSolo().stage===(n===300?1:n+1),'next');
          stage=n;begin();$('deploy').click();clearMission();
          check(points===n,'duplicate PT');
          playMode='replay';begin();$('deploy').click();
          const saved=JSON.stringify(loadSolo());
          clearMission();check(JSON.stringify(loadSolo())===saved,'replay');
          playMode='campaign';
          check(loadSolo().gemSeen.includes(n),'codex');
          const sounds=[];
          gameAudio.gem=k=>sounds.push(k);
          stage=n;begin();$('deploy').click();
          const e=E[0];E=[e];walls=[];keys={};
          Object.assign(e,{x:200,y:250});
          Object.assign(p,{x:550,y:250});
          check(!sounds.length&&!gems.count,'no phantom effect');
          const forms=[];
          while(e.alive){
            const i=e.gem;
            if(!forms.includes(i)){
              forms.push(i);
              B=[];M=[];specialFire(e,p);
              if(i===6||i===9){
                check(e.warning===.62&&!B.length,'warning');
                p.y+=75;
                for(let f=0;f<25;f++)gems.tick(e,p,.025);
                check(e.beam>0&&e.sight===0,'lock');
                gems.tick(e,p,.025);
                check(p.alive,'sidestep');
                p.y=250;walls=[{x:350,y:200,w:50,h:100,kind:'wood'}];
                gems.tick(e,p,.025);check(p.alive&&beamRange(e)<160,'cover');
                walls=[];e.beam=0;specialFire(e,p);
              }
              check(B.length===[4,3,5,15,4,3,5,4,5,7][i],'count '+i);
              if([2,6,9].includes(i))check(B.every(b=>b.n===3),'bounce');
              if(i===2)check(M[0].owner===e,'mine');
              if([4,8].includes(i)){
                const b=B[0],v=b.vx;b.age=.1;advanceShot(b,.02);
                check(b.vx!==v,'turn');b.age=1.25;
                const w=b.vx;advanceShot(b,.02);check(b.vx===w,'limit');
              }
              for(const b of B.filter(b=>b.fuse)){
                const size=B.length;
                b.age=b.fuse;b.x=350;
                check(advanceShot(b,.02)&&B.length===size+(b.cluster?8:3),'split');
              }
              draw(.01,performance.now());
            }
            const hp=e.hp;
            kill(e);
            check(e.hp===hp-1&&sounds.length===e.armor-e.hp&&sounds.at(-1)===(e.hp?'hit':'break'),'impact');
            check(gems.count>0&&gems.count<=96,'chips');
            if(n===300)check(e.gem===(e.hp>12?7:e.hp>6?8:9),'phase');
          }
          kill(e);check(sounds.length===e.armor,'duplicate');
          running=false;
          for(let f=0;f<60;f++)gems.fx(g,.05);
          check(!gems.count,'fade');
          mode='guest';gems.reset();
          const ev={kind:'gemImpact',roundId,stage,id:1,x:200,y:250,gem:e.gem,big:true};
          handlePreparation(ev);handlePreparation(ev);handlePreparation({...ev,roundId:roundId-1,id:2});
          check(gems.count===29&&sounds.length===e.armor+1,'network duplicate');
          mode='solo';
          let wins=0;
          for(let trial=0;trial<10;trial++){
            let seed=n+trial*991;Math.random=()=> (seed=seed*16807%2147483647)/2147483647;
            stage=n;lives=4;begin();$('deploy').click();
            for(let f=0;running&&f<1200;f++)update(.025);
            if(p.alive&&E.every(t=>!t.alive))wins++;
          }
          check(!wins,'idle win');
          return {stage:n,lossRetryRewards:true,forms,idleWins:wins};
        }""",n),flush=True)
    b.close()
