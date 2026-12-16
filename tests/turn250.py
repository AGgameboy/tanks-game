"""Chromium mobile input and viewport emulation. No physical Safari claims."""
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h in [(844,390),(1024,768)]:
        page=browser.new_page(is_mobile=True,has_touch=True,service_workers='block',
                              viewport=dict(width=w,height=h))
        page.set_default_timeout(4000)
        page.route('https://**/*',lambda r:r.abort())
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto('http://127.0.0.1:8123/')
        run=page.evaluate
        client=page.context.new_cdp_session(page)

        def touch(kind,*points):
            client.send('Input.dispatchTouchEvent',dict(type='touch'+kind,
                        touchPoints=[dict(x=x,y=y,id=i+1) for i,(x,y) in enumerate(points)]))

        def swipe(x,y,dx,dy):
            touch('Start',(x,y))
            for i in range(1,5):
                touch('Move',(x+dx*i/4,y+dy*i/4))
            touch('End')

        def stable():
            page.wait_for_timeout(100)
            assert run('!scrollX&&!scrollY&&visualViewport.scale===1&&!getSelection().toString()')

        def measure():
            stable()
            r=page.locator('#field').bounding_box()
            assert run("""()=>[c,$('stick-pad'),document.querySelector('header')].every(el=>{
              const r=el.getBoundingClientRect();
              return !r.width||(r.x>=0&&r.y>=0&&r.right<=innerWidth+.1&&r.bottom<=innerHeight+.1)
            })""")
            # Inject actual client coordinates and measure the game's captured aim.
            x,y=r['x']+.73*r['width'],r['y']+.44*r['height']
            touch('Start',(x,y))
            delta=run('Math.hypot(aim.x-(c.width*.73-26),aim.y-(c.height*.44-26))')
            assert delta<.1,delta
            touch('Cancel')
            assert run('!aim&&!move')
            print('viewport',page.viewport_size,'field',r,'aim error',round(delta,4),'scroll',run('[scrollX,scrollY]'))

        run("""()=>{
          Object.defineProperty(screen.orientation,'lock',{value:()=>Promise.reject(Error('refused'))});
          writeSolo(normalizeSolo({best:200,stage:1,lives:4}));renderSoloTitle()
        }""")
        if w==844:
            page.set_viewport_size(dict(width=w,height=215))
            page.tap('#title-settings')
            run('gameMenu.scrollTop=0')
            swipe(w/2-145,160,0,-130)
            page.wait_for_timeout(900)
            assert run('gameMenu.scrollTop>0&&!scrollY')
            page.tap('#resume')
            page.set_viewport_size(dict(width=w,height=h))
            print('short landscape settings scroll OK')
        page.tap('#guide')
        swipe(w*.47,h*.65,0,-h*.35)
        page.wait_for_timeout(850)
        assert run("$('codex').scrollTop>0")
        page.tap('#codex button')
        page.tap('#start')
        for i in range(3):
            swipe(1,80,170,140)
            swipe(w-1,h-20,-190,-160)
        stable()
        assert run("preparing&&!running&&!$('brief').scrollTop")
        page.tap('#upgrade')
        swipe(w*.47,h*.68,0,-h*.32)
        page.wait_for_timeout(850)
        assert run("$('garage-dialog').scrollTop>0")
        page.tap('#garage-dialog form button')
        d=page.locator('#deploy').bounding_box()
        touch('Start',(d['x']+d['width']/2,d['y']+d['height']/2))
        run("window.dispatchEvent(new Event('orientationchange'))")
        stable()
        touch('End')
        assert run('preparing&&!running&&!lockedIn')
        print('release after flip did not deploy')
        page.tap('#deploy')
        run('E.forEach(e=>{e.cool=100;e.speed=0});walls=[]')
        measure()
        for ht in [h-65,h-110,h]:
            page.set_viewport_size(dict(width=w,height=ht))
            measure()
        run("document.body.style.cssText+=';--left:47px;--right:47px;--bottom:21px'")
        measure()
        assert run("c.getBoundingClientRect().right<=innerWidth-47&&c.getBoundingClientRect().bottom<=innerHeight-21")
        assert run("""['contextmenu','gesturestart','gesturechange','selectstart','touchmove'].every(k=>
          !c.dispatchEvent(new Event(k,{bubbles:true,cancelable:true})))""")
        for i in range(3):
            swipe(1,5,120,200)
            swipe(w-1,h-4,-120,-200)
        stable()
        r=page.locator('#field').bounding_box()
        x,y=r['x']+.72*r['width'],r['y']+.4*r['height']
        s=page.locator('#stick-pad').bounding_box()
        sx,sy=(s['x']+s['width']/2,s['y']+s['height']/2) if s else (r['x']+.12*r['width'],r['y']+.8*r['height'])
        touch('Start',(sx,sy),(x,y))
        touch('Move',(sx+22,sy),(x+75,y))
        assert run('!!(move&&aim)&&stickMotion()[0]>0')
        touch('Cancel')
        stable()
        assert run('!move&&!aim&&!B.length&&!M.length')
        touch('Start',(x-30,y),(x+30,y))
        for dx in (45,65,90,115):
            touch('Move',(x-dx,y),(x+dx,y))
        touch('Cancel')
        stable()
        assert run('!B.length&&!aim&&!move')
        print('two-finger spread cancelled, scale 1, zero shots')
        page.touchscreen.tap(x,y)
        assert run('B.length===1')
        page.touchscreen.tap(x,y)
        stable()
        touch('Start',(x,y))
        page.wait_for_timeout(530)
        touch('End')
        assert run('M.length===1')
        print('edge swipes, internal scrolling, two fingers, cancellation, taps and hold OK')
        touch('Start',(sx,sy),(x,y))
        page.set_viewport_size(dict(width=h,height=w))
        page.wait_for_function("gameMenu.open&&!turning")
        touch('End')
        assert run("!aim&&!move&&$('resume').disabled&&$('pause-status').textContent.includes('横向き')")
        state='[stage,lives,points,clock,p.x,p.y,B.length,M.length,JSON.stringify(loadSolo())]'
        frozen=run(state)
        page.keyboard.press('Escape')
        stable()
        assert run(state)==frozen
        page.set_viewport_size(dict(width=w,height=h))
        page.wait_for_function("gameMenu.open&&!turning&&!$('resume').disabled")
        stable()
        assert run(state)==frozen
        print('rotation preserved stage/lives/PT/time/position/shots/mines',frozen[:-1])
        if w==844:
            page.screenshot(path='review250/turn.png')
        page.tap('#resume')
        page.wait_for_function('t=>clock>t',arg=frozen[3])
        touch('Start',(sx,sy),(x,y))
        run("window.dispatchEvent(new Event('orientationchange'))")
        touch('End')
        stable()
        assert run("gameMenu.open&&!move&&!aim&&!turning")
        page.tap('#resume')
        page.reload()
        page.set_viewport_size(dict(width=h,height=w))
        stable()
        run("Object.defineProperty(screen.orientation,'lock',{value:undefined})")
        page.tap('#start')
        page.tap('#deploy')
        page.wait_for_function("gameMenu.open&&!turning")
        assert run("!move&&!aim&&$('resume').disabled")
        page.set_viewport_size(dict(width=w,height=h))
        page.wait_for_function("!turning&&!$('resume').disabled")
        stable()
        page.tap('#resume')
        assert run('running&&!gameMenu.open')
        print('portrait start with unsupported lock OK')
        assert not errors,errors
        print('180-degree event, rejected orientation lock and manual resume OK')
        page.close()
    browser.close()
