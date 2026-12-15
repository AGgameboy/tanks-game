from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(service_workers='block',viewport={'width':1040,'height':720})
    page.route('https://**/*',lambda route:route.abort())
    page.goto('http://127.0.0.1:8123/')
    def snap(name):
        page.screenshot(path='review250/'+name+'.png')
    page.evaluate("""()=>{
        const s=loadSolo();s.best=199;s.stage=200;s.lives=5;
        for(let i=0;i<7;i++)for(let j=0;j<=(i===0?6:1);j++)garage.change(s,'part',i);
        s.style=[1,1,1,1];writeSolo(s);renderSoloTitle()
    }""")
    snap('title')
    page.click('#garage-open')
    snap('garage')
    page.keyboard.press('Escape')
    page.click('#extras')
    snap('modes')
    page.keyboard.press('Escape')
    page.click('#start');page.click('#deploy')
    page.wait_for_timeout(160)
    snap('boss200')
    page.evaluate("""()=>{
      for(let i=0;i<5;i++){
        const t=tank(60+150*i,50,-1);t.shell=i;t.bullet=i===1?250:170;
        fire(t);
      }
    }""")
    page.wait_for_timeout(140)
    snap('shells')
    page.set_viewport_size({'width':844,'height':390})
    page.evaluate("lives=1;stage=175;init()")
    page.wait_for_timeout(160)
    snap('mobile')
    page.set_viewport_size({'width':390,'height':844})
    page.reload()
    snap('portrait')
    b.close()
