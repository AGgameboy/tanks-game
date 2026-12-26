"""Use a disposable profile and two revisions at the same origin."""
import json
import os
import tempfile
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

current = Path(__file__).resolve().parents[1]
base = Path(os.environ["TANKS_BASE"])
active = base

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **options):
        super().__init__(*args, directory=active, **options)

    def log_message(self, *_):
        pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
Thread(target=server.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{server.server_port}/"
options = {"executable_path": os.environ.get("TANKS_CHROMIUM", "/usr/bin/chromium"),
           "args": ["--no-sandbox"], "viewport":{"width":844,"height":390}, "has_touch":True}

def open_game(page):
    page.route("https://cdn.jsdelivr.net/**", lambda r: r.abort())
    page.goto(url)
    page.wait_for_function("typeof loadSolo==='function'")

def update(page, directory, cache):
    global active
    active = directory
    page.evaluate("async()=>{const r=await navigator.serviceWorker.ready; await r.update()}")
    page.wait_for_function("async name=>navigator.serviceWorker.controller && (await caches.keys()).includes(name)",arg=cache)
    page.reload()

def open_manager(page):
    page.get_by_role("button",name="設定",exact=True).click()
    page.locator("#open-device-save").click()

with sync_playwright() as pw, tempfile.TemporaryDirectory() as directory:
    context=pw.chromium.launch_persistent_context(directory, **options)
    page=context.pages[0]
    errors=[]
    page.on("pageerror",lambda error:errors.append(str(error)))
    open_game(page)
    page.evaluate("""() => {
      for (const [i,stage] of [[1,61],[2,101]]) {
        player=i-1;
        const p=normalizeSolo({stage, best:stage-1, lives:i+2, seen:[1,13,27], gemSeen:[25], style:[1,1,1,1,1,1]});
        garage.change(p,'part',0);garage.change(p,'shell',i);writeSolo(p);
      }
      localStorage.setItem('tanksStickSensitivity','31');
      localStorage.setItem('tanks-game.audio','{"music":25,"effects":45}');
    }""")
    original=page.evaluate("[1,2].map(n=>localStorage.getItem(soloKey(n)))")
    update(page,current,"tanks-game-shell-270-results-review3")
    assert page.locator("#save-migration").is_visible()
    page.reload()
    assert page.locator("#save-migration").is_visible()
    page.get_by_role("button",name="プレイヤー2",exact=True).click()
    identity=page.evaluate("deviceSave.profile().players[2].id")
    assert page.evaluate("loadSolo().stage===101")
    assert page.evaluate("[1,2].map(n=>localStorage.getItem(soloKey(n)))")==original
    page.reload()
    assert not page.locator("#save-migration").is_visible()
    assert page.evaluate("deviceSave.profile().players[2].id")==identity
    open_manager(page)
    page.locator("#device-name").fill("AG test")
    page.locator("#device-rename").click()
    with page.expect_download() as export:
        page.locator("#device-export").click()
    payload=json.loads(Path(export.value.path()).read_text())
    assert payload["player"]=={"id":identity,"name":"AG test"}
    assert payload["settings"]=={"music":25,"effects":45,"stick":31}
    with page.expect_download() as export:
        page.locator("#device-export-other").click()
    other=json.loads(Path(export.value.path()).read_text())
    assert other["progress"]==json.loads(original[0])
    assert other["player"]["id"]!=identity
    before=page.evaluate("JSON.stringify(localStorage)")
    page.locator("#device-file").set_input_files(dict(name="bad.json",mimeType="application/json",buffer=b'{"broken":'))
    page.wait_for_function("document.querySelector('#device-status').textContent.includes('JSON')")
    assert page.evaluate("JSON.stringify(localStorage)")==before
    invalid={**payload,"progress":{**payload["progress"],"stage":201}}
    page.locator("#device-file").set_input_files(dict(name="invalid.json",mimeType="application/json",buffer=json.dumps(invalid).encode()))
    page.wait_for_function("document.querySelector('#device-status').textContent.includes('装備')")
    assert page.evaluate("JSON.stringify(localStorage)")==before
    page.once("dialog",lambda d:d.dismiss())
    page.locator("#device-file").set_input_files(dict(name="cancel.json",mimeType="application/json",buffer=json.dumps(other).encode()))
    page.wait_for_timeout(250)
    assert page.evaluate("JSON.stringify(localStorage)")==before
    page.once("dialog",lambda d:d.accept())
    with page.expect_navigation():
        page.locator("#device-file").set_input_files(dict(name="other.json",mimeType="application/json",buffer=json.dumps(other).encode()))
    assert page.evaluate("loadSolo().stage===61 && deviceSave.recovery().current.progress.stage===101")
    assert page.evaluate("deviceSave.profile().players[1].id")==other["player"]["id"]
    assert page.evaluate("JSON.stringify(loadSolo(2))")==original[1]
    assert page.evaluate("saveSolo(62,2,61)===1&&saveSolo(62,2,61)===0")
    update(page,base,"tanks-game-shell-261-r3")
    assert page.evaluate("loadSolo().stage===62 && loadSolo().lives===2")
    update(page,current,"tanks-game-shell-270-results-review3")
    assert page.evaluate("loadSolo().stage===62 && loadSolo().lives===2")
    context.set_offline(True)
    page.reload()
    assert page.evaluate("loadSolo().stage===62 && missionMaps.length===200")
    assert not errors,errors
    context.close()
    context=pw.chromium.launch_persistent_context(directory, **options)
    open_game(context.pages[0])
    assert context.pages[0].evaluate("deviceSave.profile().players[1].id")==other["player"]["id"]
    context.close()
    browser=pw.chromium.launch(executable_path=options["executable_path"],args=options["args"])
    page=browser.new_page()
    open_game(page)
    assert page.evaluate("loadSolo().stage===1 && deviceSave.profile().players[1].id") not in (False,identity,other["player"]["id"])
    browser.close()
print("PASS: dual-slot migration, stable IDs, isolated profiles, settings, file export, invalid/cancelled restore, restore/backup, PT, rollback/re-update, service worker offline and browser restart")
