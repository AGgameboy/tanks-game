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
            open:true,metadata:{best:300,style:[4,1,3,1,2,3]},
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
    guest.keyboard.down('d')
    host.wait_for_function("remote.dx===1")
    for side in [guest,host]:
        side.keyboard.down('d')
        before=host.evaluate('clock')
        side.set_viewport_size(dict(width=390,height=844))
        side.wait_for_function("!$('turn-note').hidden&&!turning")
        side.keyboard.up('d')
        assert side.evaluate("!keys.d&&!move&&!aim&&!gameMenu.open")
        host.wait_for_function("remote.dx===0&&remote.dy===0")
        host.wait_for_function("t=>clock>t",arg=before)
        side.set_viewport_size(dict(width=844,height=390))
        side.wait_for_function("$('turn-note').hidden&&!turning")
        assert side.evaluate("!keys.d&&running&&stage===1")
    print('Both partner rotations: neutral guest input, local release, no shared pause OK')
    host.evaluate("stage=200;lives=5;begin()")
    guest.wait_for_function('preparing && stage===200')
    guest.click('#deploy')
    host.click('#deploy')
    guest.wait_for_function("stage===200&&lives===5&&E[0].hp===10&&p2.style.join('')==='413123'&&p2.color==='#a28a57'")
    guest.evaluate("action('mine')")
    host.wait_for_function('M.some(m=>m.owner===p2)',timeout=2000)
    guest.wait_for_function('M.some(m=>m.owner===p2)',timeout=2000)
    host.evaluate("kill(E[0]);terrainTime=3.5")
    guest.wait_for_function("E[0].hp===9&&walls.some(w=>w.open)",timeout=2000)
    for page in (host,guest):page.evaluate("window.impacts=[];gameAudio.gem=k=>impacts.push(k);void 0")
    for stage,hp in zip(range(125,301,25),[8,6,8,10,10,11,12,18]):
        host.evaluate("n=>{stage=n;lives=4;begin()}",stage)
        guest.wait_for_function(f'preparing&&stage==={stage}')
        guest.click('#deploy')
        guest.wait_for_function('lockedIn')
        assert guest.evaluate('!canRespec()')
        host.click('#deploy')
        guest.wait_for_function(f'running&&stage==={stage}&&E[0].hp==={hp}')
        host.evaluate("""()=>{
          const boss=E[0];
          kill(boss);
          boss.sight=.75;boss.warning=.62;boss.cool=1;sendState()
        }""")
        guest.wait_for_function(f'E[0].hp==={hp-1}&&E[0].warning>0&&E[0].sight===.75&&lives===4')
        for page in (host,guest):assert page.evaluate("impacts.join()")==",".join(["hit"]*(stage//25-4))
        print(stage,'host/guest HP, warning angle, impact, lives and ready lock OK')
    assert not errors,errors
    print('Two pages via BroadcastChannel: stage, partner, skins, mines, armor, lives and gate state OK')
    browser.close()
