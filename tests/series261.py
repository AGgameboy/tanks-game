from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(is_mobile=True,has_touch=True,viewport={'width':844,'height':390})
    page.route('**/*peerjs*',lambda r:r.abort())
    url=sys.argv[1]+'?campaign=50'
    assert page.goto(url,wait_until='domcontentloaded').status==200
    run=page.evaluate
    assert run("preparing&&!running&&stage===1&&player===0&&soloKey(1).startsWith('trial261.series.')")
    page.tap('#deploy')
    assert run('running&&rewardsEnabled()')
    run('clearMission()')
    page.reload(wait_until='domcontentloaded')
    assert run('preparing&&!running&&stage===2')
    run("""()=>{for(let n=2;n<=50;n++){
       if(!preparing||running||stage!==n)throw Error(n);
       $('deploy').click();clearMission();$('start').click();
    }}""")
    assert run("stage===51&&preparing&&loadSolo().best===50&&points===150")
    print('Campaign 1-50 preparation, reload at 2, forced transitions to 51, 150 PT')
    page.goto(sys.argv[1]+'?stage=47',wait_until='domcontentloaded')
    assert run("player===1&&playMode==='replay'&&preparing&&stage===47&&loadSolo(1).best===0")
    print('Replay isolated from campaign')
    b.close()
