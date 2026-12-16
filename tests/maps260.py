"""Serve approved 2.5 at 8160 and working tree at 8123. Compare game state, not just source strings."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import base64,json
out=Path('review260')
def png(name,url):
    (out/(name+'.png')).write_bytes(base64.b64decode(url.split(',')[1]))
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    def openpage(port):
        p=b.new_page(service_workers='block',viewport={'width':844,'height':390},has_touch=True)
        p.route('https://**/*',lambda r:r.abort())
        p.add_init_script('window.requestAnimationFrame=()=>0')
        p.goto(f'http://127.0.0.1:{port}/')
        return p
    old=openpage(8160);new=openpage(8123)
    sample="""([first,last])=>{
      const snapshots=[];
      for(const side of ['solo','host']){
        mode=side;
        for(let n=first;n<=last;n++){
          let seed=17;Math.random=()=> (seed=seed*16807%2147483647)/2147483647;
          stage=n;clock=0;init();
          const get=()=>[walls,E.map(({gem,...e})=>e),B.map(({owner,...q})=>[E.indexOf(owner),q]),M.map(m=>[m.x,m.y,m.time]),p.alive];
          const start=JSON.stringify(get());
          for(let i=0;i<160&&p.alive;i++)update(.025);
          snapshots.push([missionMaps[n-1].delay,start,JSON.stringify(get())]);
        }
      }return snapshots
    }"""
    a=old.evaluate(sample,[125,300]);z=new.evaluate(sample,[25,200])
    diffs=[25+i%176 for i,(x,y) in enumerate(zip(a,z)) if (i%176==0 or i%176>=25) and x!=y]
    print('Only allowed differences solo/host',diffs,flush=True)
    assert diffs==[75,75]
    print('149 retained maps + crystal/amethyst: initial, delay, wall states, actor stats and 160 ticks match both modes')
    catalog=new.evaluate("""()=>{
      mode='solo';return missionMaps.map((m,i)=>{
        stage=i+1;init();
        if([p,...E].some(e=>blocked(e.x,e.y,16)))throw Error('overlap '+stage);
        return [stage,m.source,m.route?.type||'-',m.route?.dir||0,m.route?.y||0,E.map(e=>guideData[e.k][0]).join('・'),m.walls.length];
      })
    }""")
    (out/'maps.json').write_text(json.dumps(catalog,ensure_ascii=False))
    for page,n,name in [(old,175,'before75'),(new,75,'after75')]:
        png(name,page.evaluate("""n=>{mode='solo';stage=n;init();draw(0,0);return c.toDataURL()}""",n))
    # Probe actual line segments and interactions in an isolated mechanics fixture.
    for n,source,t,*_ in catalog[:50]:
        if t=='-':continue
        pair=new.evaluate("""n=>{
          stage=n;mode='solo';init();gems.reset();const {x,y,dir,type}=missionMaps[n-1].route;
          const pos=(dx,dy=0)=>({x:x+dx*dir,y:y+dy});
          const view=()=>{draw(.02,0);return c.toDataURL()};
          const check=(v,msg)=>{if(!v)throw Error(n+msg)};
          const start=view();
          const line=(dy=0)=>clearRoute(pos(-70,dy),pos(80,dy),3,true);
          if(type==='H'){
            check(!clearRoute(pos(-70),pos(70),16)&&line(),'pit');
            Object.assign(p,pos(-80));p.t=dir>0?0:Math.PI;
            const q=fire(p);for(let i=0;i<22;i++)update(.025);
            check(q&&(q.x-x)*dir>0,'shot');
          }else{
            check(!line(),'closed');
            if(type==='G'||type==='X'){
              animateWalls(3.5);check(line(),'gate');
              Object.assign(p,pos(0));animateWalls(2.6);check(line(),'crush');
              Object.assign(p,pos(-75));animateWalls(.1);check(!line(),'close');
              animateWalls(3.5);check(line(),'reopen');
            }
            if(type==='S'){
              for(let i=0;i<100;i++)animateWalls(.025);
              check(line(),'moving');
            }
            if(type==='C'){
              Object.assign(p,pos(-100));p.t=dir>0?0:Math.PI;fire(p);
              for(let i=0;i<33;i++)update(.025);
              check(!walls.some(w=>w.kind==='chain')&&line(),'chain');
            }
            if(type==='F'||type==='X'){
              const d=type==='X'?150:0;
              check(!clearRoute(pos(d-65),pos(d+65),3,true),'cork');
              Object.assign(p,pos(d-72));plant();const m=M[0];
              check(m.radius===65,'mine');breach(m,m.radius);M=[];
              check(clearRoute(pos(d-65),pos(d+65),3,true),'breach');
            }
          }
          return [start,view()];
        }""",n)
        if n in [1,2,3,4,6,20]:
            for i,url in enumerate(pair):png(t+str(i),url)
    print('48 tactical checks passed: closed/open, slide, pit, chain, mine breach and occupied gate')
    b.close()
