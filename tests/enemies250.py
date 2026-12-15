"""Compare baseline and current loadouts; exercise all enemy types in isolated Chromium fixtures."""
from pathlib import Path
from subprocess import check_output
from playwright.sync_api import sync_playwright

base='b53e58067e48bf5b40b7bccc80db582e7fc1faf3'
def original(path):
    return check_output(['git','show',base+':'+path],text=True)

with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    def new_page(old):
        p=b.new_page(service_workers='block')
        p.route('https://**/*',lambda route:route.abort())
        if old:
            for f in ['index.html','garage.js','missions.js','expansion.js']:
                p.route('http://127.0.0.1:8123/'+('' if f=='index.html' else f+'*'),
                        lambda r,req,f=f:r.fulfill(body=original(f),content_type='text/html; charset=utf-8' if f.endswith('html') else 'application/javascript'))
        p.goto('http://127.0.0.1:8123/')
        return p
    old=new_page(True)
    page=new_page(False)
    repro="""()=>{
      stage=152;let seed=152;
      Math.random=()=>(seed=seed*16807%2147483647)/2147483647;init();
      const shots=[],orig=specialFire;
      specialFire=(e,p)=>{
        const n=B.length;orig(e,p);
        if(e.k===9&&B.length-n===2)shots.push([clock,dist(...B.slice(-2))])
      };
      for(let i=0;i<800&&p.alive&&!shots.length;i++)update(.025);
      specialFire=orig;
      return [document.title,shots,B.filter(b=>b.owner.k===9).length]
    }"""
    before,after=[p.evaluate(repro) for p in (old,page)]
    print('152 twin shot, time, separation, survivors:',before,after)
    assert before[2]==0 and after[2]==2
    perf="""()=>{
      walls=[];let data=[];
      for(let active=0;active<5;active++)for(let speed=0;speed<=7;speed++)
      for(let shells=0;shells<=3;shells++)for(let reload=0;reload<=3;reload++){
        const stats=garage.stats({version:2,active,shells:[active],levels:[0,speed,shells,reload,0,0,0]});
        B=[];clock=0;p=Object.assign(tank(100,100,-1),stats);
        const times=[];
        for(let i=0;i<350;i++){
          clock=i/200;const count=B.length;fire(p);
          if(B.length>count)times.push(i);
        }
        data.push([B.length,B[0].vx,B[0].n,stats.reload,times]);
      }
      return data
    }"""
    a,c=[p.evaluate(perf) for p in (old,page)]
    assert a==c and len(a)==640
    print('640 configurations: shot speed, reload, actual fire ticks, simultaneous shots, bounces match 2.4.1')
    page.reload()
    print(page.evaluate("""()=>{
      const check=(x,msg)=>{if(!x)throw Error(msg)};
      stage=125;init();walls=[];mode='solo';running=false;
      const spawn=k=>{
        const e=tank(180,250,k);
        e.t=0;prepareEnemy(e);e.cool=0;E=[e];B=[];M=[];
        p=tank(480,250,-1);p2=null;
        return e;
      };
      const kinds=new Set(missionMaps.flatMap(m=>m.enemies.slice(0,-2).map(t=>t[2])));
      check(kinds.size===28,'solo roster');
      for(let k=0;k<28;k++){
        const e=spawn(k);
        update(.01);
        check(B.length||e.warning||e.lock,'attack '+k);
        if(k===12)check(B.length===2&&B[0].vy*B[1].vy<0&&e.hp===2,'heavy');
        for(let i=0;i<10&&e.alive;i++)kill(e,{owner:p,x:e.x-30,y:e.y});
        check(!e.alive,'rear '+k);
      }
      let e=spawn(10);
      walls=[{x:250,y:225,w:50,h:50,kind:'wood'}];
      const ally=tank(365,250,12);prepareEnemy(ally);ally.speed=0;E.push(ally);
      specialFire(e,p);check(e.lock&&!B.length,'sniper warning');specialFire(e,p);
      B.push({x:325,y:250,vx:0,vy:0,owner:p,age:0,n:0,sm:0});
      for(let frame=0;frame<34;frame++)update(.025);
      check(!p.alive&&ally.hp===1&&B.length===2,'sniper through wall, bullet, armor and tank');
      walls=[];
      e=spawn(14);specialFire(e,p);p.y+=90;
      advanceShot(B[0],.1);check(B[0].vy>0&&B[0].vy<13,'turn rate');
      B[0].age=1.5;const vy=B[0].vy;advanceShot(B[0],.1);check(vy===B[0].vy,'timeout');
      for(const k of [15,16]){
        e=spawn(k);specialFire(e,p);const parent=B[0];parent.age=1.2;
        advanceShot(parent,.02);
        check(parent.dead&&B.length===(k===15?4:9),'split');
        e=spawn(k);specialFire(e,p);
        B.push({...B[0],owner:p,vx:-175});
        update(.01);check(B.length===0,'intercept parent');
      }
      e=spawn(17);specialFire(e,p);
      walls=[{x:250,y:225,w:50,h:50,kind:'wood'}];
      advanceAbility(e,p,1.5);advanceAbility(e,p,.1);
      check(p.alive&&e.beam>0&&e.x===180,'beam blocked');
      walls=[];advanceAbility(e,p,.05);check(!p.alive,'beam hit');
      e=spawn(18);E.push(tank(500,400,1));kill(e,{owner:p});check(e.alive,'shield');
      kill(e,{owner:E[1]});check(!e.alive,'friendly fire');
      e=spawn(18);kill(e,{owner:p});check(!e.alive,'last shield');
      e=spawn(19);specialFire(e,p);check(e.warning>0&&!B.length,'hidden warning');
      advanceAbility(e,p,1.2);check(B[0].invisible,'hidden shot');
      e=spawn(20);kill(e,{owner:p,x:200,y:250});check(e.alive,'spiked front');
      p.x=220;specialFire(e,p);advanceAbility(e,p,1.2);advanceAbility(e,p,.025);
      check(!p.alive,'rush hit');
      e=spawn(21);specialFire(e,p);check(e.speed===108&&B.length===3,'scatter');
      e=spawn(22);let shot={x:196,y:250,vx:-180,vy:0,owner:p};kill(e,shot);
      check(e.alive&&shot.vx>0&&shot.owner===e,'reflect');
      e=spawn(23);B=[{x:220,y:250,owner:p}];advanceAbility(e,p,.01);
      check(B[0].dead,'intercept');B=[{x:220,y:250,owner:p}];advanceAbility(e,p,.01);
      check(!B[0].dead,'guard window');
      e=spawn(24);specialFire(e,p);p.y+=60;advanceAbility(e,p,2);check(p.alive,'mortar dodge');
      specialFire(e,p);advanceAbility(e,p,2);check(!p.alive,'mortar hit');
      e=spawn(25);kill(e);check(E.filter(t=>t.alive&&t.mini).length===2,'minis');
      e=spawn(26);p.x=350;specialFire(e,p);check(p.jammedUntil>clock,'jam');
      e=spawn(27);ally.x=230;ally.hp=1;E.push(ally);
      for(let j=0;j<3;j++){ally.hp=1;specialFire(e,p);check(ally.hp===(j===2?1:2),'repair limit')}
      return '28 attacks and rear damage, armor, weak points and special counters OK';
    }"""))
    b.close()
