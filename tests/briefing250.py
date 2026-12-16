"""Exercise actual controls, save isolation and landscape layout."""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=b.new_page(service_workers='block',has_touch=True,viewport={'width':844,'height':390})
    page.route('https://**/*',lambda r:r.abort())
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8123/')
    run=page.evaluate
    def snap(name):
        page.screenshot(path='review250/'+name+'.png')
    page.tap('#guide')
    assert page.locator('#entries article').count()==28 and page.locator('#entries canvas').count()==0
    page.tap('#codex button')
    page.tap('#start')
    assert run("preparing&&!running&&$('upgrade').disabled&&loadSolo().seen.length===0")
    page.tap('#deploy')
    assert run('running&&loadSolo().seen.join()==="0"')
    run('kill(p)')
    page.tap('#start')
    assert run('preparing&&!running&&lives===2')
    page.reload()
    page.tap('#guide')
    assert page.locator('#entries canvas').count()==1
    page.tap('#codex button')
    page.tap('#player button[value="1"]')
    assert run('!loadSolo().seen.length')
    run("writeSolo(normalizeSolo({stage:25,best:24,lives:4}));renderSoloTitle()")
    page.tap('#start')
    page.tap('#upgrade')
    page.locator('#garage-list button').nth(0).tap()
    assert '8 PT' in page.locator('#garage-list button').first.inner_text()
    page.locator('#garage-list button').nth(8).tap()
    page.tap('#garage-dialog form button')
    assert run("loadSolo().garage.active===1&&points===14&&stage===25")
    page.tap('#equipment button:nth-child(1)')
    page.tap('#equipment button:nth-child(2)')
    page.tap('#deploy')
    assert run("running&&p.speed===128&&p.bullet===245&&p.shell===1")
    run("$('equipment').firstElementChild.click();$('upgrade').click()")
    assert run("loadSolo().garage.active===1&&!$('garage-dialog').open")
    page.reload()
    print(run("""()=>{
      for(const side of ['solo','host']){
        mode=side;
        for(stage=1;stage<=300;stage++){
          begin();
          const list=missionMaps[stage-1].enemies;
          const kinds=(mode==='host'?list:list.slice(0,-2)).map(e=>e[2]);
          const nodes=[...$('lineup').querySelectorAll('article')];
          if(nodes.length!==new Set(kinds).size||nodes.some((el,i)=>{
            const k=[...new Set(kinds)][i];
            return !el.querySelector('canvas')||el.querySelector('strong').textContent!==(k===13?gems.specs[gems.index(stage)].name.replace(' I',''):guideData[k][0])||
              parseInt(el.querySelector('small').textContent)!==kinds.filter(x=>x===k).length
          }))throw Error('roster '+stage)
          closePreparation();
        }
      }
      mode='solo';
      for(stage=1;stage<=300;stage++){init();registerEncounter()}
      if(loadSolo().seen.length!==28)throw Error('incomplete guide');
      const profile=loadSolo();
      profile.stage=279;profile.best=278;writeSolo(profile);renderSoloTitle();
      return '600 preparation rosters, manual start, retry, stage 25 purchase, battle lock and 28 guide entries OK';
    }"""))
    page.reload()
    snap('landscape-title')
    page.tap('#guide')
    assert page.locator('#entries canvas').count()==28
    run("$('codex').scrollTop=$('entries').scrollHeight")
    snap('guide')
    page.tap('#codex button')
    page.tap('#start')
    start=run('[clock,p.x,p.y,E[0].cool]')
    page.wait_for_timeout(1050)
    assert run('[clock,p.x,p.y,E[0].cool]')==start
    snap('briefing')
    assert run("$('brief').scrollWidth<=$('brief').clientWidth&&$('deploy').getBoundingClientRect().bottom<=innerHeight")
    page.tap('#deploy')
    page.wait_for_timeout(120)
    snap('battle')
    assert not errors,errors
    b.close()
