"""Real canvas and input checks for cosmetics. Run from repo root on port 8123."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import base64
out=Path('review250/art')
out.mkdir(exist_ok=True)
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h in [(844,390),(1024,768)]:
        page=b.new_page(is_mobile=True,has_touch=True,service_workers='block',viewport=dict(width=w,height=h))
        page.set_default_timeout(4000)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('https://**/*',lambda r:r.abort())
        page.goto('http://127.0.0.1:8123/')
        run=page.evaluate
        if w==844:
            print(run("""()=>{
              const check=(ok,msg)=>{if(!ok)throw Error(msg)};
              const canvas=document.createElement('canvas');canvas.width=canvas.height=80;
              const ctx=canvas.getContext('2d',{willReadFrequently:true});
              function pixels(t){
                ctx.clearRect(0,0,80,80);
                drawTank(t,ctx);
                return canvas.toDataURL();
              }
              check(validStyle([1,1,1,1],100).join('')==='111100','legacy');
              check(validStyle([4,1,3,1,2,3],4).every(x=>!x),'locked');
              check(validStyle([-1,'1',.5,null,9,{}],300).every(x=>!x),'invalid');
              let gates=0;
              finishes.forEach(([, ,values],i)=>values.forEach(([, ,goal],n)=>{
                if(!n)return;
                const raw=[];raw[i]=n;
                check(validStyle(raw,goal-1)[i]===0&&validStyle(raw,goal)[i]===n,'threshold');
                gates++;
              }));
              const looks=new Set();walls=[];const original=p;
              for(let id=0;id<960;id++){
                let n=id;
                const style=finishes.map(([, ,v])=>{const j=n%v.length;n=Math.floor(n/v.length);return j});
                const t=Object.assign(tank(40,40,-1),garage.stats(loadSolo().garage),{a:.31,t:-.47});
                paint(t,style);looks.add(pixels(t));
                p=t;t.x=400;t.y=250;B=[];const shot=fire(t);
                check(shot&&Math.abs(shot.x-400-27*Math.cos(t.t))<1e-6&&
                  Math.abs(shot.y-250-27*Math.sin(t.t))<1e-6&&Math.abs(Math.hypot(shot.vx,shot.vy)-175)<1e-6&&
                  t.max===5&&t.reload===.16&&t.speed===125&&shot.shell===0&&shot.n===1,'performance');
              }
              p=original;B=[];
              check(looks.size===960,'distinct styles '+looks.size);
              clock=0;
              const ids=new Set(),icons=new Set(),rotated=new Set();
              for(let k=0;k<28;k++){
                const t=tank(40,40,k);
                const before=pixels(t);ids.add(before);
                t.a=.8;const body=pixels(t);check(body!==before,'hull '+k);
                t.t=-.54;const both=pixels(t);rotated.add(both);
                if(k!==20)check(body!==both,'turret '+k);
                const small=document.createElement('canvas');small.width=small.height=32;
                small.getContext('2d').drawImage(icon(k),0,0,32,32);icons.add(small.toDataURL());
                if(k===25){t.mini=true;check(pixels(t)!==both,'mini')}
                if(k===7){clock=1;check(!tankVisible(t),'hidden');t.flash=.1;check(tankVisible(t),'flash');clock=0}
              }
              check(ids.size===28&&icons.size===28&&rotated.size===28,'duplicates');
              let effects=0;
              for(const [k,fields] of [[10,{lock:true,sight:0}],[13,{warning:.62,sight:0}],
                [17,{warning:1,sight:0}],[17,{beam:1,sight:0}],[18,{exposed:true}],
                [19,{warning:1,sight:0}],[20,{warning:1,sight:0}],
                [24,{mark:{x:40,y:40}}],[-1,{jammedUntil:clock+1}],[13,{armor:7,hp:3}]]){
                const t=tank(40,40,k);if(fields.warning&&k===13)Object.assign(t,{gem:6,hp:12,armor:12});const before=pixels(t);
                Object.assign(t,fields);check(pixels(t)!==before,'missing effect '+k);effects++;
              }
              return {effects,gates,distinctFits:looks.size,full:ids.size,rotated:rotated.size,small:icons.size};
            }"""),flush=True)
        run("""()=>{
          for(const slot of [1,2]){
            const s=normalizeSolo({stage:151,lives:4,best:slot===1?150:300,seen:[3,13,27]});
            garage.change(s,'part',1);garage.change(s,'shell',1);
            s.style=[1,1,1,1];localStorage.setItem(soloKey(slot),JSON.stringify(s));
          }
          renderSoloTitle()
        }""")
        before=run('[loadSolo(1),loadSolo(2)]')
        page.tap('#extras');page.tap('#customize')
        assert run("!document.querySelector('select')&&$('equip').disabled&&$('styles').querySelectorAll('[aria-pressed=true]').length===6")
        print(w,'scroll/client',run("[$('styles').scrollHeight,$('styles').clientHeight]"))
        cdp=page.context.new_cdp_session(page)
        def event(kind,x,y):
            cdp.send('Input.dispatchTouchEvent',dict(type='touch'+kind,touchPoints=[] if kind in ['Cancel','End'] else [dict(x=x,y=y)]))
        def tap(part,n):
            page.tap(f'[data-part="{part}"] button[value="{n}"]')
        initial=run("$('paint-preview').toDataURL()")
        for kind in ['hold','drag','cancel','flip','resize']:
            box=page.locator('[data-part=body] button[value="1"]').bounding_box()
            x,y=box['x']+box['width']/2,box['y']+20
            event('Start',x,y)
            if kind=='hold':page.wait_for_timeout(720)
            if kind=='drag':event('Move',x+22,y)
            if kind=='flip':run("window.dispatchEvent(new Event('orientationchange'))")
            if kind=='resize':run("window.dispatchEvent(new Event('resize'))")
            event('Cancel' if kind=='cancel' else 'End',x,y)
            page.wait_for_timeout(120)
            assert run("$('paint-preview').toDataURL()")==initial,kind
        tap('turret',3)
        assert run("$('equip').disabled&&$('fit-state').textContent.includes('225')")
        if w==844:page.screenshot(path=out/'locks.png')
        page.tap('#fitting form button')
        assert run('[loadSolo(1),loadSolo(2)]')==before
        page.tap('#customize')
        assert run("$('paint-preview').toDataURL()")==initial
        tap('body',2);tap('turret',2);tap('barrel',1);tap('color',2)
        assert run("$('paint-preview').toDataURL()")!=initial
        assert run('[loadSolo(1),loadSolo(2)]')==before
        page.tap('#equip')
        assert run("loadSolo().style.join('')==='212121'&&points===140")
        page.reload();page.tap('#player button[value="1"]')
        page.tap('#extras');page.tap('#customize')
        tap('color',4);tap('body',2);tap('turret',3);tap('barrel',3)
        page.tap('#equip')
        assert run("loadSolo().style.join('')==='413123'&&points===290")
        page.screenshot(path=out/f'equipped-{w}.png')
        page.set_viewport_size(dict(width=h,height=w));page.wait_for_timeout(200)
        page.set_viewport_size(dict(width=w,height=h));page.wait_for_timeout(200)
        page.reload()
        after=run('[loadSolo(1),loadSolo(2)]')
        assert [s['style'] for s in after]==[[2,1,2,1,2,1],[4,1,3,1,2,3]]
        for n in range(2):
            after[n]['style']=before[n]['style']
        assert before==after and not errors,errors
        print(w,'touch, long press, drag, cancel, flip, resize, preview, equip, reload, PT, both slots OK',flush=True)
        page.close()
    b.close()
