"""Stage settlement, reload, and restore through the Issue 10 save format."""
import os
from tempfile import TemporaryDirectory
from playwright.sync_api import sync_playwright

with sync_playwright() as pw, TemporaryDirectory() as profile:
    options = dict(executable_path=os.environ.get("TANKS_CHROMIUM", "/usr/bin/chromium"),
                   args=["--no-sandbox"], viewport={"width":844,"height":390},service_workers="block")
    b = pw.chromium.launch_persistent_context(profile,**options)
    p = b.pages[0]
    p.route("https://cdn.jsdelivr.net/**",lambda request:request.abort())
    errors=[]
    p.on("pageerror",lambda error:errors.append(str(error)))
    p.goto("http://127.0.0.1:8261/")
    result=p.evaluate("""() => {
      const check=(ok,label)=>{if(!ok)throw Error(label)};
      check(!loadSolo().results,'unmeasured new record');
      begin(); $('deploy').click();
      update(.016);
      const shot={owner:p};
      battleResults.shot(shot);battleResults.hit(shot,E[0]);battleResults.hit(shot,E[0]);
      battleResults.mine(p);
      for(const e of E)kill(e);
      clearMission();
      let saved=loadSolo();
      check(saved.results.clears===1 && saved.results.pt===3,'initial award');
      check(saved.results.shots===1 && saved.results.hits===1 && saved.results.mines===1,'counts');
      check(screenState.result.record && screenState.result.earned===3,'stage display');
      clearMission();
      check(loadSolo().results.clears===1,'repeat settlement');
      $('start').click(); $('deploy').click();
      kill(p);
      check(screenState.h==='TANK LOST' && lives===2 && screenState.result.lives===2,'defeat');
      $('start').click(); $('deploy').click();
      kill(p);
      $('start').click(); $('deploy').click();
      kill(p);
      check(screenState.h==='GAME OVER' && screenState.result.total.deaths===3,'game over summary');
      check(screenState.result.total.retries===2,'retry count');
      return deviceSave.snapshot(1);
    }""")
    p.reload()
    assert p.evaluate("loadSolo().results.deaths===3 && loadSolo().results.pt===3")
    p.evaluate("""backup=>{
      writeSolo({...loadSolo(),stage:200,best:199});
      stage=200;begin();$('deploy').click();
      clearMission();
      if(screenState.h!=='ALL MISSIONS CLEAR'||screenState.b!=='RESTART'||!screenState.result.total)throw Error('final');
      deviceSave.restore(backup,JSON.stringify(deviceSave.snapshot(1)));
    }""",result)
    p.reload()
    assert p.evaluate("loadSolo().results.deaths===3 && loadSolo().results.pt===3")
    p.evaluate("""() => {
      const before=loadSolo().results.perfect;
      begin();$('deploy').click();kill(p);
      $('start').click();$('deploy').click();clearMission();
      if(loadSolo().results.perfect!==before)throw Error('failed retry must not count as perfect');
    }""")
    persisted=p.evaluate("loadSolo().results")
    assert not errors,errors
    b.close()
    b=pw.chromium.launch_persistent_context(profile,**options)
    page=b.pages[0]
    page.route("https://cdn.jsdelivr.net/**",lambda request:request.abort())
    page.goto("http://127.0.0.1:8261/")
    assert page.evaluate("loadSolo().results")==persisted
    b.close()
print("PASS: individual clear, hit counted once, PT, duplicate settlement, defeat, retry, GAME OVER, final stage, reload, persistent profile restart, retry exclusion and JSON restore")
