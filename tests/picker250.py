"""Game dialog focus and explicit activation, with desktop and mobile Chromium."""
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for w,h in [(844,390),(1024,768),(1280,720)]:
        mobile=w<1200
        page=browser.new_page(service_workers='block',is_mobile=mobile,has_touch=mobile,viewport=dict(width=w,height=h))
        page.set_default_timeout(3500)
        page.route('https://**/*',lambda r:r.abort())
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto('http://127.0.0.1:8123/')
        run=page.evaluate
        click=page.tap if mobile else page.click
        click('#extras')
        assert run("!document.querySelector('select')&&$('replay-stage').disabled&&$('replay').disabled&&!$('endless').disabled")
        click('#customize')
        assert page.locator('#styles button[data-locked=true]').count()==14
        page.keyboard.press('Escape')
        page.keyboard.press('Escape')
        for best,count in [(4,6),(5,7),(24,7),(25,8),(50,9),(100,11),(300,20)]:
            run("best=>{writeSolo(normalizeSolo({stage:1,best,lives:4}));renderSoloTitle()}",best)
            click('#extras')
            click('#customize')
            assert page.locator('#styles button[data-locked=false]').count()==count
            click('#fitting form button')
            click('#modes form button')
        for i in range(10):
            click('#extras')
            assert run("document.activeElement.id==='mode-title'&&!$('stage-panel').open&&!$('stage-list').children.length")
            run("$('replay-stage').click()")
            assert run("!$('stage-panel').open")
            if i!=9:
                click('#modes form button')
        print(w,'10 openings, heading focus, 0 auto-opens, locks and disabled replay OK')
        if mobile:
            cdp=page.context.new_cdp_session(page)
            def touch(kind,x=0,y=0):
                pts=[] if kind in ('End','Cancel') else [dict(x=x,y=y)]
                cdp.send('Input.dispatchTouchEvent',dict(type='touch'+kind,touchPoints=pts))
            def center(selector):
                b=page.locator(selector).bounding_box()
                return b['x']+b['width']/2,b['y']+b['height']/2
            if w==844:
                page.screenshot(path='review250/modes.png')
            for kind in ['hold','cancel','drag','flip','resize']:
                x,y=center('#replay-stage')
                touch('Start',x,y)
                if kind=='hold':
                    page.wait_for_timeout(720)
                if kind=='drag':
                    touch('Move',x+28,y)
                if kind=='flip':
                    run("window.dispatchEvent(new Event('orientationchange'))")
                if kind=='resize':
                    run("window.dispatchEvent(new Event('resize'))")
                touch('Cancel' if kind=='cancel' else 'End')
                page.wait_for_timeout(120)
                assert run("$('modes').open&&!$('stage-panel').open"),kind
            page.set_viewport_size(dict(width=h,height=w))
            page.wait_for_timeout(160)
            assert run("!$('stage-panel').open&&$('modes').scrollWidth===$('modes').clientWidth")
            page.set_viewport_size(dict(width=w,height=h))
            page.wait_for_timeout(160)
            click('#replay-stage')
            assert run("document.activeElement.id==='stage-title'&&$('stage-list').children.length===300")
            if w==844:
                page.screenshot(path='review250/stage-list.png')
            for i in range(3):
                x,y=center('#stage-list')
                touch('Start',x,y+50)
                for dy in (25,0,-25,-50):
                    touch('Move',x,y+dy)
                touch('End')
                page.wait_for_timeout(160)
            page.wait_for_timeout(900)
            assert run("$('stage-list').scrollTop>0&&$('stage-panel').open&&$('replay').disabled&&!scrollY")
            page.set_viewport_size(dict(width=h,height=w))
            page.wait_for_timeout(160)
            assert run("$('stage-panel').open&&$('replay').disabled")
            page.set_viewport_size(dict(width=w,height=h))
            page.wait_for_timeout(160)
            click('#stage-panel form button')
            assert run("!$('stage-panel').open&&$('replay').disabled")
            print(w,'long press, drag, cancel, turn, resize, scroll, back OK')
        else:
            page.focus('#replay-stage')
            page.keyboard.press('Enter')
            assert run("document.activeElement.id==='stage-title'")
            page.keyboard.press('Escape')
            assert run("$('modes').open&&!$('stage-panel').open")
            page.focus('#replay-stage')
            page.keyboard.press('Space')
            page.focus('#stage-list button[value="1"]')
            for key,stage in [('End','300'),('ArrowLeft','299'),('Home','1')]:
                page.keyboard.press(key)
                assert run('document.activeElement.value')==stage
            page.keyboard.press('Enter')
            assert run("!$('stage-panel').open&&!$('replay').disabled&&!preparing")
            print('Desktop pointer, Enter, Space, Escape and focus OK')
        click('#replay-stage')
        click('#stage-list button[value="300"]')
        assert run("!preparing&&!running&&$('modes').open&&$('replay-stage').textContent.endsWith('300')")
        click('#replay')
        assert run("stage===300&&playMode==='replay'&&preparing")
        page.reload()
        click('#title-settings')
        click('#stick-sensitivity button[value="31"]')
        page.reload()
        assert run("stickRange===31&&loadSolo().best===300")
        click('#player button[value="1"]')
        page.reload()
        assert run("player===1&&loadSolo().best===0&&loadSolo(1).best===300")
        assert not errors,errors
        print(w,'stage 300, manual replay, sensitivity and independent saves OK')
        page.close()
    browser.close()
