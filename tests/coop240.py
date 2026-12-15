"""Two Chromium tabs. Adapt the connection interface to a local BroadcastChannel."""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    context=browser.new_context(service_workers="block")
    host,guest=[context.new_page() for _ in range(2)]
    errors=[]
    for page in (host,guest):
        page.route('https://**/*',lambda route:route.abort())
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.goto('http://127.0.0.1:8123/')
        page.evaluate("""side=>{
          mode=side;
          const channel=new BroadcastChannel('local-game');
          setup({
            open:true,metadata:{style:[1,1,1,1]},
            send:d=>channel.postMessage(d),
            on:(name,fn)=>{
              if(name==='data')channel.onmessage=e=>fn(e.data);
              if(name==='open')fn();
            }
          });
        }""",'host' if page==host else 'guest')
    guest.wait_for_function("preparing")
    host.click('#deploy')
    assert host.evaluate("!running")
    guest.click('#deploy')
    guest.wait_for_function('running&&p2&&stage===1',timeout=3500)
    host.evaluate("stage=200;lives=5;begin()")
    guest.wait_for_function('preparing && stage===200')
    guest.click('#deploy')
    host.click('#deploy')
    guest.wait_for_function('stage===200&&lives===5&&E[0].hp===7&&p2.style[0]===1')
    guest.evaluate("action('mine')")
    host.wait_for_function('M.some(m=>m.owner===p2)',timeout=2000)
    guest.wait_for_function('M.some(m=>m.owner===p2)',timeout=2000)
    host.evaluate("kill(E[0]);terrainTime=3.5")
    guest.wait_for_function("E[0].hp===6&&walls.some(w=>w.open)",timeout=2000)
    for stage in [225,250,275,300]:
        host.evaluate("n=>{stage=n;lives=4;begin()}",stage)
        guest.wait_for_function(f'preparing&&stage==={stage}')
        guest.click('#deploy')
        guest.wait_for_function('lockedIn')
        assert guest.evaluate('!canRespec()')
        host.click('#deploy')
        guest.wait_for_function(f'running&&stage==={stage}&&E[0].hp==={stage//25-5}')
        host.evaluate("""()=>{
          const boss=E[0];
          kill(boss);
          boss.sight=.75;boss.volley=3;boss.cool=1;sendState()
        }""")
        guest.wait_for_function(f'E[0].hp==={stage//25-6}&&E[0].volley===3&&E[0].sight===.75&&lives===4')
        print(stage,'host/guest HP, warning angle, volley, lives and ready lock OK')
    assert not errors,errors
    print('Two pages via BroadcastChannel: stage, partner, skins, mines, armor, lives and gate state OK')
    browser.close()
