"""Tests for preparation exit and stale input. Optional port 8137 measures the baseline."""
import sys
from playwright.sync_api import sync_playwright
port=sys.argv[1] if len(sys.argv)>1 else '8123'
old=port=='8137'
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for width,height in [(844,390),(1024,768)]:
        page=b.new_page(is_mobile=True,has_touch=True,service_workers='block',viewport=dict(width=width,height=height))
        page.route('https://**/*',lambda r:r.abort())
        page.set_default_timeout(4000)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto('http://127.0.0.1:'+port+'/')
        run=page.evaluate
        tap=page.tap
        cdp=page.context.new_cdp_session(page)
        run("""()=>{
          for(const slot of [1,2]){
            const s=normalizeSolo({best:300,lives:slot,stage:199+slot,seen:[1,2],style:[1,1,1,1]});
            garage.change(s,'shell',1);garage.change(s,'part',0);
            localStorage.setItem(soloKey(slot),JSON.stringify(s))
          }
          renderSoloTitle()
        }""")
        tap('#player button[value="1"]')
        before=run("JSON.stringify(localStorage)")
        def press(dx=0,kind='tap'):
            r=page.locator('#brief .back').bounding_box()
            x,y=r['x']+r['width']/2,r['y']+r['height']/2
            def event(name,d=0):
                pts=[] if name in ('End','Cancel') else [dict(x=x+d,y=y)]
                cdp.send('Input.dispatchTouchEvent',dict(type='touch'+name,touchPoints=pts))
            event('Start')
            if dx:event('Move',dx)
            if kind=='hold':page.wait_for_timeout(710)
            if kind=='turn':run("window.dispatchEvent(new Event('orientationchange'))")
            if kind=='resize':run("window.dispatchEvent(new Event('resize'))")
            event('Cancel' if kind=='cancel' else 'End',dx)
            page.wait_for_timeout(180)
        tap('#extras');tap('#replay-stage');tap('#stage-list button[value="217"]');tap('#replay')
        print(width,run("[document.activeElement.id,document.activeElement.className,$('mission').textContent,$('life').textContent,$('prep-stage').textContent,stage,lives]"))
        if width==844:page.screenshot(path='review250/feedback217/'+port+'.png')
        if old:
            for dx in [0,8,11,13,20]:
                if not run("preparing"):tap('#start')
                press(dx)
                print(width,'drift',dx,'returned',run("!preparing"))
            page.close()
            continue
        run("window.samePage=true;window.exits=0;$('brief').addEventListener('close',()=>window.exits++)")
        assert run("""document.activeElement.id==='prep-title'&&$('life').textContent==='× 3'&&
            $('mission').textContent==='再挑戦 217'&&$('ammo').textContent==='290 PT'&&
            $('prep-balance').textContent==='290 PT'&&$('lineup').childElementCount===2&&
            $('equipment').children[1].getAttribute('aria-pressed')==='true'""")
        for dx,kind in [(20,'drag'),(0,'hold'),(0,'cancel'),(0,'turn'),(0,'resize')]:
            press(dx,kind)
            assert run('preparing&&exits===0'),kind
        run("document.querySelector('#brief .back').click()")
        assert run('preparing')
        def title():
            page.wait_for_function("!preparing&&!$('brief').open")
            assert run("""samePage&&stage===201&&lives===2&&player===1&&points===290&&p.shell===1&&
              mode==='solo'&&playMode==='campaign'&&!running&&!move&&!aim&&
              !$('player-picker').hidden&&!$('extras').hidden&&!$('title-settings').hidden&&
              $('mission').textContent==='STAGE 201'&&$('life').textContent==='× 2'""")
            assert run('JSON.stringify(localStorage)')==before
        press()
        title()
        for dx in [0,8,11,13,0]:
            tap('#start')
            press(dx)
            title()
        tap('#extras');tap('#endless')
        assert run("stage===1&&lives===3&&$('mission').textContent==='∞ 1 01'")
        page.keyboard.press('Tab')
        assert run("document.activeElement.matches('.back:focus-visible')")
        page.keyboard.press('Enter')
        title()
        for side in ['host','guest']:
            run("""side=>{
              mode=side;stage=217;lives=3;
              window.closes=0;window.destroys=0;
              const callbacks={};
              setup({open:true,on:(name,f)=>callbacks[name]=f,
                close:()=>{closes++;callbacks.close()},send:()=>{}});
              peer={destroy:()=>{destroys++}};
              window.late=()=>callbacks.data({kind:'prepare',roundId:500,stage:99,lives:3});
              openPreparation();lockedIn=true;renderPreparation()
            }""",side)
            tap('#brief .back')
            title()
            run('late()')
            assert run('closes===1&&destroys===1&&!conn&&!peer&&!preparing')
        page.wait_for_function('exits===9')
        page.reload()
        assert run("player===1&&lives===2&&stage===201&&points===290&&p.shell===1")
        assert run('JSON.stringify(localStorage)')==before
        assert not errors,errors
        print(width,'9 exits, drift 0/8/11/13, keyboard, stale events, campaign/replay/endless/host/guest, both slots OK')
        page.close()
    b.close()
