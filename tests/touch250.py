"""Exercise actual controls, save isolation and landscape layout."""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(service_workers='block',has_touch=True,is_mobile=True,viewport={'width':844,'height':390})
    page.route('https://**/*',lambda r:r.abort())
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8123/')
    run=page.evaluate
    page.tap('#start')
    assert run("!$('brief').querySelector('select')&&$('equipment').querySelectorAll(':disabled').length===4")
    page.tap('#brief .back')
    assert run("!preparing&&!running&&!$('brief').open")
    run("""()=>{
      let profile=loadSolo();profile.stage=279;profile.best=278;
      profile.garage.shells=[0,1,2,3,4];writeSolo(profile);renderSoloTitle()
    }""")
    page.tap('#start')
    run("mode='host';stage=1+missionMaps.map(m=>new Set(m.enemies.map(e=>e[2])).size).indexOf(Math.max(...missionMaps.map(m=>new Set(m.enemies.map(e=>e[2])).size)));renderPreparation()")
    for w,h in [(568,320),(667,375),(812,375),(390,844),(844,390)]:
        page.set_viewport_size(dict(width=w,height=h))
        size=run("""()=>{let d=$('brief');return [d.scrollHeight-d.clientHeight,d.scrollWidth-d.clientWidth,
        d.getBoundingClientRect().bottom, $('lineup').childElementCount]}""")
        print(w,h,size)
        assert size[:2]==[0,0] and size[2]<=h
    run("mode='solo';stage=279;renderPreparation()")
    cdp=page.context.new_cdp_session(page)
    def drag(selector,end):
        r=page.locator(selector).bounding_box()
        for kind,dx in [('touchStart',0),('touchMove',21),(end,None)]:
            pts=[] if dx is None else [dict(x=r['x']+r['width']/2+dx,y=r['y']+r['height']/2)]
            cdp.send('Input.dispatchTouchEvent',dict(type=kind,touchPoints=pts))
            if kind=='touchMove' and selector=='#stick-pad':
                assert run('!!move')
    drag('#equipment button:nth-child(2)','touchEnd')
    assert run("loadSolo().garage.active===0&&!scrollY&&!scrollX&&!$('brief').scrollTop&&!getSelection().toString()")
    for i in [1,2,3,4,0]:
        page.locator('#equipment button').nth(i).tap()
        assert run("loadSolo().garage.active")==i
        assert page.locator('#equipment [aria-pressed=true]').count()==1
    page.tap('#deploy')
    for end in ['touchEnd','touchCancel']:
        drag('#stick-pad',end)
        assert run('!move&&!scrollY&&!scrollX')
    assert not errors,errors
    print('Landscape, portrait, direct shell taps, drag, stick release/cancel OK')
