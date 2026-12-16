"""Exercise touch confirmation, persisted state and a simulated quota failure."""
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(has_touch=True,service_workers='block',viewport={'width':844,'height':390})
    page.route('https://**/*',lambda r:r.abort())
    page.goto('http://127.0.0.1:8123/')
    run=page.evaluate
    for slot in ['0','1']:
        page.tap(f'#player button[value="{slot}"]')
        run("""()=>{
          const s=normalizeSolo({best:300,stage:225,lives:4,style:[1,1,1,1],seen:[13,21]});
          for(const i of [0,1,0,2,3,4,5,6])garage.change(s,'part',i);
          for(const i of [2,3,4,1])garage.change(s,'shell',i);
          writeSolo(s);renderSoloTitle()
        }""")
        before=run('loadSolo()')
        assert run('garage.available(loadSolo())===221')
        page.tap('#garage-open')
        page.tap('#respec')
        assert '47 PT' in page.inner_text('#refund-value')
        page.screenshot(path='review250/refund.png')
        page.tap('#keep')
        assert run('loadSolo()')==before
        for guard in ['running','lockedIn']:
            page.tap('#respec')
            run(f"{guard}=true;$('confirm-refund').click();{guard}=false")
            assert run('loadSolo()')==before
        page.tap('#respec')
        page.tap('#confirm-refund')
        run("$('confirm-refund').click()")
        expected=run('loadSolo()')
        assert expected['garage']['levels']==[0]*7
        expected['garage']['levels']=before['garage']['levels']
        assert expected==before
        for i in range(5):
            run("""()=>{
              for(let i=0;i<3;i++)$('garage-list').querySelector('button').click();
              if(garage.available(loadSolo())!==244)throw Error('price');
              $('respec').click();$('confirm-refund').click()
            }""")
            assert run("garage.available(loadSolo())===268&&$('respec').disabled")
        page.reload()
        assert run('garage.available(loadSolo())===268')
        run("s=>localStorage.setItem(soloKey(player+1),JSON.stringify(s))",before)
        page.reload()
        assert run('loadSolo()')==before
        print('Slot',slot,'refund, cancel, lock, repeated purchases, reload, restoration OK')
    page.tap('#start')
    page.tap('#upgrade')
    page.tap('#respec')
    run("void (Storage.prototype.setItem=()=>{throw Error('quota')})")
    page.tap('#confirm-refund')
    assert run("saveWarning && points===221 && $('garage-balance').textContent.includes('未反映')")
    page.reload()
    assert run('loadSolo(1)')==before==run('loadSolo(2)')
    print('Write failure leaves both saves intact')
    b.close()
