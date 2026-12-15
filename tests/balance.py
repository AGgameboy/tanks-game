"""Eight seconds stationary per stage, same seed for one-hit and two-hit variants."""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(service_workers='block')
    page.route('https://**/*',lambda r:r.abort())
    page.goto('http://127.0.0.1:8123/')
    lines=page.evaluate("""()=>{
      const original=kill, results=[];
      for(stage=1;stage<=300;stage++){
        const row=[stage];
        for(const armor of [0,1]){
          let shield=armor,seed=stage+31,shots=0;
          Math.random=()=> (seed=seed*16807%2147483647)/2147483647;
          kill=(t,source)=>{if(t===p&&shield){shield--;return} original(t,source)};
          lives=3;init();
          for(let i=0;i<320&&p.alive;i++){
            update(.025);
            shots=Math.max(shots,B.length);
            if([p,...E].some(e=>e.alive&&blocked(e.x,e.y,16)))throw Error('AI collision '+stage);
          }
          row.push(+p.alive,shots);
        }
        results.push(row);
      }
      return results;
    }""")
    print('stage,survived,peak_shells,survived_armor,peak_shells_armor')
    for row in lines:
        print(*row,sep=',')
    browser.close()
