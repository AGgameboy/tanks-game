"""Run from repo root with the game on localhost:8123. Output goes to review241."""
import base64
import hashlib
import json
from pathlib import Path
from subprocess import check_output
from playwright.sync_api import sync_playwright

OUT = Path('review241')
OUT.mkdir(exist_ok=True)
BASE = '48e401d3880782966062356a5a21d653f5c9ed6b'
REFERENCE = 'c530d20852084f093283a97bcc145e31bf87bd52'

def source(rev, path):
    return check_output(['git','show',rev+':'+path],text=True)

def save(name, data):
    (OUT/name).write_bytes(base64.b64decode(data.split(',')[1]))

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    errors=[]
    def game(old=False):
        page=browser.new_page(service_workers='block')
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://**/*',lambda r:r.abort())
        if old:
            for path in ['index.html','expansion.js']:
                page.route('http://127.0.0.1:8123/'+('' if path=='index.html' else path+'*'),
                           lambda r,req,f=path:r.fulfill(body=source(BASE,f),content_type='text/html; charset=utf-8' if f.endswith('html') else 'application/javascript'))
        page.goto('http://127.0.0.1:8123/',timeout=5000)
        assert page.title()==('TANKS 2.4.0' if old else 'TANKS 2.4.1')
        return page

    page=game()
    old=game(True)
    # Use the legacy draw loop itself. With fast=false the old optional exhaust is absent.
    ref=source(REFERENCE,'index.html').split('for(let b of B){g.save();')[-1].split('g.restore()}}')[0]
    assert "quadraticCurveTo(9,0,2,3)" in ref
    result=page.evaluate("""ref=>{
      const legacy=new Function('g','b','g.save();'+ref+'g.restore()');
      const test=new Function('g','b','('+projectile.toString()+')(b)');
      const trails=new Function('g','b','('+projectileTrail.toString()+')(b)');
      const canvas=document.createElement('canvas');canvas.width=990;canvas.height=646;
      const ctx=canvas.getContext('2d');ctx.imageSmoothingEnabled=false;
      ctx.fillStyle='#201e1b';ctx.fillRect(0,0,990,646);
      function label(txt,x,y,color='#f6ead8',size=17){
        ctx.fillStyle=color;ctx.font='bold '+size+'px sans-serif';ctx.fillText(txt,x,y)
      }
      label('TANKS   /   SHELL COMPARISON',22,35,'#ffc369',22);
      label('2.3.0   ORIGINAL',196,78);label('2.4.1   BODY',466,78);label('2.4.1   IN FLIGHT',736,78);
      function render(fn,b,fx=false){
        const el=document.createElement('canvas');el.width=60;el.height=22;
        const d=el.getContext('2d',{willReadFrequently:true});
        if(fx)trails(d,b);
        fn(d,b);
        return el;
      }
      let cases=0,differences=0;
      for(const [i,labelText] of ['通常','高速','多重反射','貫通','炸裂','敵弾','敵弾・高速'].entries()){
        const b={x:43,y:10,age:.14,shell:i<5?i:undefined,owner:{k:i<5?-1:2},vx:1,vy:0,fast:i===1||i===6};
        const y=94+i*78;
        label(labelText,22,y+39);
        for(const [j,el] of [render(legacy,{...b,fast:false}),render(test,b),render(test,b,true)].entries()){
          ctx.fillStyle='#e2bf8e';ctx.fillRect(157+j*274,y,264,70);
          ctx.drawImage(el,199+j*274,y+2,180,66);
        }
        for(let k=0;k<16;k++)for(const shift of [0,.375]){
          const shot={...b,x:31+shift,y:10+shift,vx:Math.cos(k*Math.PI/8),vy:Math.sin(k*Math.PI/8)};
          const pixels=el=>el.getContext('2d').getImageData(0,0,60,22).data;
          const a=pixels(render(legacy,{...shot,fast:false})),d=pixels(render(test,shot));
          for(let j=0;j<a.length;j+=4)if(a[j]!==d[j]||a[j+1]!==d[j+1]||a[j+2]!==d[j+2]||a[j+3]!==d[j+3])differences++;
          cases++;
        }
      }
      return {cases,differences,png:canvas.toDataURL()};
    }""",ref)
    save('comparison.png',result.pop('png'))
    print('RGBA body and shadow vs 2.3.0:',result)
    assert result==dict(cases=224,differences=0)
    # Compare state every tick including number of Math.random calls and network snapshots.
    scenario="""()=>{
      const trace=[],bytes=[];
      let calls=0,seed=2026;
      Math.random=()=>{calls++;return (seed=seed*16807%2147483647)/2147483647};
      mode='host';clock=0;
      conn={open:true,send:packet=>{
        const {P,...state}=packet;
        if(!P.every(q=>Number.isFinite(q.x+q.y+q.life)))throw Error('invalid particle');
        bytes.push(JSON.stringify(packet).length);trace.push([calls,state]);
      }};
      for(let i=0;i<7;i++){
        stage=1;init();walls=[];lives=3;
        p.x=650;p.y=200;p2.x=600;p2.y=400;
        const shooter=i<5?p:tank(650,200,i===5?1:2);
        E=i<5?[tank(325,365,1)]:[shooter];
        if(i>=5){p.x=150;p.y=200}
        if(i<5)Object.assign(p,garage.stats({version:2,active:i,shells:[i]}));
        shooter.t=0;fire(shooter);
        for(let frame=0;frame<90;frame++){
          update(.02);draw(.02,frame*20);sendState();
        }
      }
      return {trace,peak:Math.max(...bytes)};
    }"""
    baseline=old.evaluate(scenario)
    new=page.evaluate(scenario)
    assert baseline['trace']==new['trace']
    print('630 ticks: identical RNG counts and non-particle host packets. State SHA256',
          hashlib.sha256(json.dumps(new['trace']).encode()).hexdigest())
    print('Peak JSON characters including visual particles (2.4.0 / 2.4.1):',baseline['peak'],new['peak'])
    image=page.evaluate("""()=>{
      const sheet=document.createElement('canvas');sheet.width=960;sheet.height=590;
      const out=sheet.getContext('2d');
      out.fillStyle='#24221e';out.fillRect(0,0,960,590);
      mode='solo';stage=1;conn=null;
      const names=['通常','高速','多重反射','貫通','炸裂','敵弾','敵弾・高速'];
      out.font='bold 17px sans-serif';out.fillStyle='#ffd58c';
      out.fillText('2.4.1    /    FLIGHT',155,30);out.fillText('AFTER WALL CONTACT',580,30);
      for(let i=0;i<7;i++){
        init();p.x=520;p.y=250;
        const t=i<5?p:tank(520,250,i===5?1:2);
        if(i>=5){p.x=100;p.y=250}
        E=i<5?[tank(80,100,0)]:[t];
        if(i<5)Object.assign(t,garage.stats({version:2,active:i,shells:[i]}));
        walls=[{x:725,y:225,w:50,h:50,kind:'wood'}];
        t.t=0;fire(t);
        const speed=t.bullet;
        let first=false,hit=false;
        out.fillStyle='#fff1db';out.fillText(names[i],20,84+i*77);
        const snap=(x,left)=>out.drawImage(c,left+26,257,200,36,x,41+i*77,400,72);
        for(let j=0;j<150;j++){
          update(.01);draw(.01,performance.now());
          if(!first&&B[0]?.x>668){
            first=true;snap(140,535);
            if(i===0&&!vapor.some(q=>q.max===.9&&q.color==='#f8f5ed'))throw Error('legacy smoke');
            if(i===1&&!vapor.some(q=>q.color==='#fff'))throw Error('white smoke');
            if(i>=2&&i<=4&&(P.length||vapor.length))throw Error('unexpected flight particle');
          }
          if(!hit&&(!B.length||B[0].vx<0)){
            hit=true;
            if(i===2&&!P.some(q=>q.color==='#82ecff'))throw Error('spark');
            if(i===4&&!P.some(q=>q.ring))throw Error('ring');
            for(let n=0;n<9;n++){update(.01);draw(.01,performance.now())}
            snap(550,568);break;
          }
        }
        if(!first||!hit)throw Error(names[i]+' contact');
      }
      return sheet.toDataURL();
    }""")
    save('motion.png',image)
    print('Flight and wall contact: 5 shells + ordinary and fast enemy shots PASS')
    assert page.evaluate('''()=>{
      mode='guest';running=true;vapor.length=0;
      B=[{x:200,y:100,shell:1,vx:0,vy:-245}];
      drawSmoke(.01);drawSmoke(.01);
      const once=vapor.length===1&&vapor[0].y===113;
      B=structuredClone(B);drawSmoke(.01);
      return once&&vapor.length===2;
    }''')
    print('Guest smoke follows velocity, one sample per snapshot PASS')
    assert not errors,errors
    browser.close()
