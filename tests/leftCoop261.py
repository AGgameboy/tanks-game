"""Two Chromium tabs. Adapt the connection interface to a local BroadcastChannel."""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    context=browser.new_context(has_touch=True,is_mobile=True,viewport=dict(width=844,height=390),service_workers="block")
    host,guest=[context.new_page() for _ in range(2)]
    errors=[]
    for page in (host,guest):
        page.route('https://**/*',lambda route:route.abort())
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto('http://127.0.0.1:8261/')
        page.evaluate("""side=>{
          mode=side;
          const channel=new BroadcastChannel('local-game');
          setup({
            open:true,metadata:{best:200,style:[4,1,3,1,2,3]},
            send:d=>channel.postMessage(d),
            on:(name,fn)=>{
              if(name==='data')channel.onmessage=e=>fn(e.data);
              if(name==='open')fn();
            }
          });
        }""",'host' if page==host else 'guest')
    guest.wait_for_function('preparing')
    for n in [2,3,6,8,10,28,39,47]:
        host.evaluate("n=>{stage=n;lives=5;begin()}",n)
        guest.wait_for_function(f'preparing&&stage==={n}')
        guest.tap('#deploy')
        guest.wait_for_function('lockedIn')
        assert host.evaluate('!running')
        host.tap('#deploy')
        guest.wait_for_function(f'running&&stage==={n}')
        for page in [host,guest]:
            assert page.evaluate('JSON.stringify([[p.x,p.y],[p2.x,p2.y]])===JSON.stringify(missionMaps[stage-1].spawns)')
        print(n,'manual ready + A/B synchronized')
    assert not errors,errors
    browser.close()
