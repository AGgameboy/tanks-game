"""Run from repository root against localhost:8123. Pass --capture to regenerate review/."""
import base64, sys, re
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page = browser.new_page(has_touch=True, viewport={'width':844,'height':390})
    page.route('https://**/*', lambda route: route.abort())
    errors=[]
    page.on('pageerror',lambda err:errors.append(err))
    page.goto('http://127.0.0.1:8123/')
    if '--capture' in sys.argv:
        folder=Path('review')
        folder.mkdir(exist_ok=True)
        intents=re.findall(r'// \d+ (.+)',Path('missions.js').read_text())
        assert len(intents)==100
        report=['# 100面の配置と攻略意図','座標は左上を (1,1) とする列・行。敵は列・行・種類の順で末尾2機が協力専用。画像はソロ開始時の実キャンバス。木・コルク・穴の位置は各画像と missions.js に記載。']
        for n,title in enumerate(intents,1):
            data,layout=page.evaluate("""n=>{
              stage=n;init();draw(0,performance.now());
              const pos=([x,y,...k])=>'('+[x/50,y/50,...k].join()+')';
              const m=missionMaps[n-1];
              return [c.toDataURL('image/webp',.93),'自機 '+m.spawns.map(pos).join(' ')+' ／ 敵 '+m.enemies.map(pos).join(' ')]
            }""",n)
            name=f'{n:03}.webp'
            (folder/name).write_bytes(base64.b64decode(data.split(',')[1]))
            report.extend([f'\n## {n}　{title}',layout,f'\n![{n}]({name})'])
        (folder/'README.md').write_text('\n'.join(report)+'\n')
        print('Captured 100 solo canvases')
    print(page.evaluate("""()=>{
      function check(ok,msg){if(!ok)throw Error(stage+' '+msg)}
      let counts={soft:0,hole:0,wood:0,gate:0,chain:0,slide:0,joins:0};
      for(stage=1;stage<=300;stage++){
        init();
        for(const w of walls){
          counts[w.kind]++;
          const x=w.x+25,y=w.y+25;
          check(blocked(x,y,16)&&blocked(x,y,3,true)===(w.kind!=='hole'),'collision');
          if(w.kind==='hole')continue;
          for(const v of walls){
            if(v.kind==='hole')continue;
            if(v.x===w.x+50&&v.y===w.y){check(blocked(w.x+50,w.y-2,3,true),'edge');counts.joins++}
            if(v.y===w.y+50&&v.x===w.x){check(blocked(w.x-2,w.y+50,3,true),'edge');counts.joins++}
          }
          if(w.soft){
            const before=walls;
            breach({x,y},1);
            check(!walls.includes(w)&&walls.length===before.length-1,'single cork');
            walls=before;
          }
        }
        p.x=50;p.y=50;p.t=Math.PI;fire(p);update(.08);
        check(B[0]?.vx>0,'bank');
      }
      mode='solo';stage=1;lives=2;init();clearMission();saveSolo(2,2,1);
      check(garage.available(loadSolo())===1,'duplicate reward');
      for(stage=2;stage<=23;stage++){init();clearMission()}
      check(!garage.unlocked(loadSolo()),'locked');
      init();clearMission();
      const s=loadSolo();
      check(s.stage===25&&garage.unlocked(s)&&garage.available(s)===24,'24');
      check(garage.change(s,'part',0)&&garage.change(s,'shell',1),'purchase');
      check(!garage.change(s,'shell',1)&&garage.available(s)===14,'duplicate');
      writeSolo(s);
      mode='host';stage=100;init();
      let packet;
      conn={open:true,send:d=>packet=structuredClone(d)};
      plant(p);fire(p2);sendState();conn=null;
      mode='guest';acceptState(packet);
      check(M[0].owner===p&&B[0].owner===p2&&p.speed===128&&p.shell===1&&walls.length===missionMaps[99].walls.length,'sync');
      mode='solo';
      for(let shell=0;shell<5;shell++){
        init();walls=[];
        Object.assign(p,garage.stats({version:2,active:shell,shells:[shell]}),{x:100,y:250,t:0});
        E=[tank(170,250,0),tank(205,250,0),tank(600,250,0)];
        fire(p);fire(p);check(B.length===1&&B[0].n===[1,0,3,1,0][shell],'reload');
        update(.65);
        check(!E[0].alive&&E[1].alive===(shell<3),'shell '+shell);
      }
      init();walls=[150,200].map(x=>({x,y:75,w:50,h:50,kind:'soft',soft:true}));
      p.x=100;p.y=100;plant();plant();check(M.length===1,'mine interval');
      p.y=300;M[0].time=0;update(.01);check(walls.length===1&&walls[0].x===200,'mine');
      return counts;
    }"""))
    page.reload()
    assert page.evaluate('p.speed===128&&p.bullet===245&&garage.available(loadSolo())===14')
    page.tap('#garage-open')
    assert page.locator('#garage-list section').count()==12
    page.keyboard.press('Escape')
    page.tap('#start'); page.tap('#deploy')
    page.evaluate('E.forEach(e=>e.cool=100);walls=[]')
    box=page.locator('#field').bounding_box()
    x,y=box['x']+box['width']*.7,box['y']+box['height']*.5
    page.touchscreen.tap(x,y)
    assert page.evaluate('B.length>0')
    client=page.context.new_cdp_session(page)
    def touch(kind,pts):
        client.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':pts})
    touch('touchStart',[dict(x=x,y=y)])
    page.wait_for_timeout(550)
    touch('touchEnd',[])
    assert page.evaluate('M.length===1')
    print('Rewards, reload, 5 shells, mine, state round trip and emulated touch passed')
    page.wait_for_function("navigator.serviceWorker.controller !== null")
    page.evaluate('navigator.serviceWorker.ready.then(()=>true)')
    page.context.set_offline(True)
    page.reload(wait_until='domcontentloaded')
    assert page.evaluate('missionMaps.length===300 && typeof terrain==="function" && p.speed===128')
    print('Offline shell passed (automatic registration on localhost)')
    assert not errors,errors
    browser.close()
