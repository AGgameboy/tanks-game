"""Browser integration checks for 2.5.0. Run against localhost:8123."""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(service_workers='block',has_touch=True)
    page.route('https://**/*',lambda r:r.abort())
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8123/')
    run=page.evaluate
    print(run("""()=>{
      const check=(ok,m)=>{if(!ok)throw Error(stage+' '+m)};
      check(lives===3,'initial');
      const life=[];
      for(stage=1;stage<=300;stage++){
        init();clearMission();
        const s=loadSolo();
        check(s.best===stage && garage.available(s)===stage,'PT');
        check(s.lives===(stage===300?3:Math.min(5,3+Math.floor(stage/10))),'cap');
        if([10,20,30].includes(stage))life.push(s.lives);
        check(!document.querySelector('#reward').hidden,'+1');
      }
      check(loadSolo().stage===1 && screenState.h==='ALL MISSIONS CLEAR','final');
      let data=loadSolo();
      const all={...data,best:478,garage:garage.normalize(300)};
      for(let i=0;i<7;i++){
        const [label,cost,limit]=garage.parts[i];
        for(let n=1;n<=limit;n++){
          const before=garage.available(all);
          check(garage.change(all,'part',i)&&before-garage.available(all)===cost*n,'price '+label);
        }
        check(!garage.change(all,'part',i),'cap');
      }
      for(let i=1;i<=4;i++)check(garage.change(all,'shell',i),'shell cost');
      check(garage.available(all)===0,'all prices');
      while(garage.change(data,'part',0)){}
      for(let i=1;i<=4;i++)check(garage.change(data,'shell',i),'shell cost');
      check(garage.available(data)===156,'economy');
      check(writeSolo(data)&&garage.available(loadSolo())===156,'persist');
      mode='host';stage=20;lives=4;init();clearMission();
      check(lives===5&&loadSolo().lives===3,'shared lives');
      kill(p);check(lives===5,'partner');kill(p2);check(lives===4,'both');
      mode='solo';stage=162;lives=1;init();kill(p);
      check(loadSolo().lives===3&&loadSolo().stage===1&&garage.available(loadSolo())===156,'game over');
      const before=garage.available(loadSolo());
      for(playMode of ['replay','endless']){
        stage=300;begin();$('deploy').click();clearMission();$('start').click();$('deploy').click();
        check(stage===(playMode==='endless'?1:300),'loop');
        kill(p);check(garage.available(loadSolo())===before&&loadSolo().stage===1,'save leak');
      }
      playMode='campaign';running=false;
      for(stage=101;stage<=300;stage++){
        init();
        const gate=walls.find(w=>w.kind==='gate');
        if(gate){
          animateWalls(3.5);check(gate.open&&!blocked(gate.x+25,gate.y+25,16),'gate open');
          const {x,y}=p;
          p.x=gate.x+25;p.y=gate.y+25;
          animateWalls(2.6);check(gate.open,'gate crush');
          Object.assign(p,{x,y});animateWalls(.025);check(!gate.open,'gate closed');
        }
        init();
        const wall=walls.find(w=>w.kind==='slide');
        if(wall){
          const sy=wall.y;p.x=wall.x+25;p.y=sy+75;
          for(let j=0;j<100;j++){
            animateWalls(.025);check(!blocked(p.x,p.y,16),'slider crush');
          }
          check(wall.y>sy,'slider movement');
        }
        init();
        const chain=walls.find(w=>w.kind==='chain');
        if(chain){
          const count=walls.length;
          chainBlast({x:chain.x+25,y:chain.y+25},1);
          for(let i=0;i<15;i++)update(.025);
          check(!walls.some(w=>w.kind==='chain') && walls.length<=count-2,'chain');
        }
      }
      stage=150;init();walls=[];p.x=350;p.y=250;
      for(let k=9;k<=13;k++){
        const e=tank(200,250,k);
        E=[e];B=[];M=[];prepareEnemy(e);specialFire(e,p);
        if(k===9)check(B.length===2,'twin');
        if(k===10){check(e.lock&&!B.length,'warning');specialFire(e,p);check(B[0].vx===365,'sniper')}
        if(k===11)check(M.length===1,'miner');
        if(k===12){kill(e);check(e.alive,'armor');kill(e);check(!e.alive,'armor break')}
        if(k===13){
          while(e.hp>Math.floor(e.armor/2))kill(e);
          B=[];specialFire(e,p);check(B.length>=2 && e.cool<2,'boss phase');
        }
      }
      return {life,remaining:garage.available(loadSolo()),stages:300,gimmicks:'OK',enemies:'OK'};
    }"""))
    page.reload()
    page.tap('#extras')
    page.tap('#replay-stage')
    assert page.locator('#stage-list button').count()==300
    page.tap('#stage-list button[value="175"]')
    page.tap('#customize')
    for part in ['color','camo','turret','track']:
        page.tap(f'[data-part="{part}"] button[value="1"]')
    page.tap('#equip')
    page.tap('#fitting form button')
    assert run("loadSolo().style.join('')==='111100' && p.speed===146")
    page.tap('#replay');page.tap('#deploy')
    assert run("stage===175&&playMode==='replay'&&running")
    page.reload()
    page.tap('#extras')
    page.tap('#endless');page.tap('#deploy')
    assert run("playMode==='endless'&&wave===1&&running")
    assert not errors,errors
    print('Replay, endless, 4 cosmetic controls and independent progress OK')
    browser.close()
