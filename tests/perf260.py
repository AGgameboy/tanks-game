"""Compare identical seeded workload with instrumentation installed only in test pages."""
from playwright.sync_api import sync_playwright
import json,statistics,math
def stats(a):
    a=sorted(a)
    return [round(statistics.mean(a),2),round(a[math.ceil(.95*len(a))-1],2),round(a[math.ceil(.99*len(a))-1],2),round(max(a),2),sum(x>50 for x in a)]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    print(b.version,'mean p95 p99 max count>50ms')
    for port in [8160,8123]:
        page=b.new_page(service_workers='block',viewport={'width':844,'height':390},has_touch=True)
        page.route('https://**/*',lambda r:r.abort())
        page.add_init_script("""window.realRAF=requestAnimationFrame.bind(window);
        window.requestAnimationFrame=fn=>fn.name==='loop'?0:realRAF(fn);
        window.long=[];new PerformanceObserver(list=>long.push(...list.getEntries().map(e=>e.duration))).observe({type:'longtask'});
        window.canvases=0;const create=document.createElement.bind(document);
        document.createElement=(key,...args)=>{if(key==='canvas')canvases++;return create(key,...args)}""")
        page.goto(f'http://127.0.0.1:{port}/')
        page.tap('#start');page.tap('#deploy')
        run=page.evaluate
        print(page.title())
        data=run("""async n=>{
          let seed=819,frames=[],sim=[],canvas=[],sync=[],storage=[],audio=[],peak=[0,0,0,0],prev;
          Math.random=()=> (seed=seed*16807%2147483647)/2147483647;
          const sample=()=>new Promise(r=>realRAF(r));
          mode='host';conn={open:true,send:packet=>JSON.stringify(packet)};
          const heap=performance.memory.usedJSHeapSize;
          const start=canvases;long.length=0;
          for(let i=0;i<480;i++){
            const now=await sample();if(prev)frames.push(now-prev);prev=now;
            if(i%120===0){stage=n;running=true;init();gems.reset();clock=0}
            if(i%12===0){p.t=i/80;fire(p)}
            if(i%60===0)plant(p);
            if(i%45===0&&E[0].alive)kill(E[0]);
            let t=performance.now();update(.025);sim.push(performance.now()-t);
            t=performance.now();draw(.025,now);canvas.push(performance.now()-t);
            if(i%3===0){t=performance.now();sendState();sync.push(performance.now()-t)}
            if(i%12===0){t=performance.now();loadSolo();storage.push(performance.now()-t);
              t=performance.now();gameAudio.gem('hit');audio.push(performance.now()-t)}
            peak=peak.map((v,j)=>Math.max(v,[B.length,M.length,gems.count,E.length][j]))
          }
          return {frames,sim,canvas,sync,storage,audio,peak,created:canvases-start,long:long.length,heapDelta:performance.memory.usedJSHeapSize-heap}
        }""",275 if port==8160 else 175)
        for k,v in data.items():print(k,stats(v) if isinstance(v,list) and len(v)>5 else v)
        page.close()
        page=b.new_page(service_workers='block',viewport={'width':844,'height':390},has_touch=True)
        page.route('https://**/*',lambda r:r.abort())
        page.add_init_script("""addEventListener('pointerup',e=>{if(e.target.id==='return-to-title')sessionStorage.tap=Date.now()},true)""")
        page.goto(f'http://127.0.0.1:{port}/')
        times=[]
        for i in range(20):
            page.tap('#start');page.tap('#deploy');page.tap('#pause-button');page.tap('#return-to-title')
            page.wait_for_function("typeof running!=='undefined'&&!running&&!document.querySelector('dialog[open]')&&document.querySelector('#start').offsetWidth>0")
            times.append(page.evaluate("Date.now()-sessionStorage.tap"))
        print('title',stats(times),times,flush=True)
        page.close()
    b.close()
