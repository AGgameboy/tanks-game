"""Accelerated moving-wall retention test, isolated profile, sampling one render per 6 updates."""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    for port,n in [(8160,275),(8123,175)]:
        p=b.new_page(service_workers='block')
        p.route('https://**/*',lambda r:r.abort())
        p.add_init_script("window.requestAnimationFrame=()=>0")
        p.goto(f'http://127.0.0.1:{port}/')
        session=p.context.new_cdp_session(p)
        p.evaluate("""n=>{
          stage=n;mode='host';init();
          let seed=14;Math.random=()=> (seed=seed*16807%2147483647)/2147483647;
          window.added=0;const orig=document.createElement.bind(document);
          document.createElement=(name,...args)=>{if(name==='canvas')added++;return orig(name,...args)};
          window.peaks=[0,0,0,0];
          window.round=()=>{
            init();gems.reset();
            for(let i=0;i<400;i++){
              if(i%10===0){p.t=i/31;fire(p);p2.t=i/29;fire(p2)}
              if(i%55===0)plant(p);
              if(i%15===0)kill(E[0]);
              update(.025);
              if(i%6===0)draw(.15,clock*1000);
              peaks=peaks.map((v,j)=>Math.max(v,[B.length,M.length,P.length,gems.count][j]));
            }
          }
        }""",n)
        for i in range(60):
            p.evaluate("round()")
            if i in (0,29,59):
                session.send('HeapProfiler.collectGarbage')
                print(p.title(),(i+1)*10,'sim seconds; peak bullets/mines/fx/shards, created canvases',p.evaluate('[peaks,added]'),'after GC',session.send('Runtime.getHeapUsage'),flush=True)
        p.close()
    b.close()
