"""Exercise the browser build on localhost:8123 using isolated saves."""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    opts = dict(pw.devices['iPhone 13 landscape'])
    opts.pop('default_browser_type',None)
    page = browser.new_page(service_workers='block',**opts)
    page.route('https://**/*',lambda route:route.abort())
    page.goto('http://127.0.0.1:8123/')
    assert page.title()=='TANKS 2.5.0' and page.locator('footer').is_visible() and 'v2.5.0' in page.locator('footer').inner_text()
    print(page.evaluate("""()=>{
      let checks=0;
      for(const [i,[,base,max]] of garage.parts.entries()){
        for(let level=0;level<=max;level++){
          const price=base*(level+1);
          for(const funds of [price-1,price]){
            const s=normalizeSolo({best:300});
            s.garage.levels[i]=level;
            s.best=base*level*(level+1)/2+funds;
            // Spend on unrelated upgrades to keep early levels unlocked.
            for(let j=0;s.best<24;j++){
              if(j===i)continue;
              s.garage.levels[j]=2;
              s.best+=3*garage.parts[j][1];
            }
            const list=document.createElement('div');
            garage.render(list,document.createElement('div'),s,()=>{});
            const btn=list.children[i].querySelector('button'), full=level===max;
            const blocked=full||funds<price;
            const before=JSON.stringify(s);
            if(btn.disabled!==blocked||btn.textContent!==(full?'MAX':blocked?price+' PT（あと1 PT）':'強化 '+price+' PT'))throw Error([i,level,btn.textContent]);
            if(garage.change(s,'part',i)===blocked)throw Error('mismatch');
            if(blocked?JSON.stringify(s)!==before:garage.available(s)!==0)throw Error('balance');
            checks++;
          }
        }
      }
      return checks+' price boundaries including MAX passed';
    }"""))
    page.evaluate("writeSolo(normalizeSolo({best:24,stage:25}));renderSoloTitle()")
    page.tap('#garage-open')
    button=page.locator('#garage-list button').first
    for price in [4,8,12]:
        assert button.is_enabled() and str(price)+' PT' in button.inner_text()
        button.tap()
    assert button.is_disabled() and button.inner_text()=='16 PT（あと16 PT）'
    page.reload()
    page.evaluate("writeSolo(normalizeSolo({best:28,stage:29,garage:{version:2,levels:[3]}}));renderSoloTitle()")
    page.tap('#start');page.tap('#upgrade')
    assert button.is_disabled() and button.inner_text()=='16 PT（あと12 PT）'
    page.screenshot(path='review250/price-shortage.png')
    assert page.evaluate("""()=>{
      const before=localStorage[soloKey(1)],s=loadSolo();
      document.querySelector('#garage-list button').click();
      return garage.available(s)===4&&!garage.change(s,'part',0)&&localStorage[soloKey(1)]===before
    }""")
    page.reload()
    assert page.evaluate('loadSolo().garage.levels[0]===3&&points===4')
    print('iPhone 13 landscape emulation: 2.5.0 title, preparation, 4 / 16 PT rejection and persisted balance passed')
    browser.close()
