from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 p=b.new_page(service_workers='block');p.route('https://**/*',lambda r:r.abort());p.goto('http://127.0.0.1:8261/')
 p.on('console',lambda msg:print(msg.text))
 print(p.evaluate("""()=>{
   const check=(ok,msg)=>{if(!ok)throw Error(stage+' '+msg)};
   const start=n=>{stage=n;clock=0;init()};
   for(const n of [12,47]){
     start(n);const g=walls.find(w=>w.kind==='gate');
     check(!g.open,'closed');animateWalls(3.5);check(g.open,'opens');
     Object.assign(p,{x:g.x+25,y:g.y+25});animateWalls(2.6);check(g.open,'occupied');
     p.x=100;p.y=50;animateWalls(.1);check(!g.open,'closes');
   }
   start(39);const wall=walls.find(w=>w.kind==='slide'),y=wall.y;
   for(let i=0;i<100;i++)animateWalls(.025);check(wall.y>y+40,'slide');
   start(5);check(blocked(250,200,16)&&!blocked(250,200,3,true),'pit');
   start(34);p.t=0;fire(p);
   for(let i=0;i<50;i++)update(.025);
   check(!E[0].alive&&!walls.some(w=>w.kind==='chain'),'chain');
   for(const n of [13,43]){
     start(n);const s=walls.find(w=>w.kind==='soft');
     const count=walls.length;Object.assign(p,{x:s.x+25,y:s.y+(n===13?85:25)});
     if(n===43)p.x-=60;
     plant();breach(M[0],M[0].radius);check(walls.length<count,'cork');
   }
   for(const [n,x,y,k] of [[13,350,200,10],[23,300,350,10],[43,450,150,24]]){
     start(n);const t=E.find(e=>e.k===k),pos={x,y},w=walls.find(w=>w.kind==='soft');
     check(!clearRoute(pos,t,3,true),'covered');
     breach({x:w.x+25,y:w.y+25},65);
     check(clearRoute(pos,t,3,true),'new line');
   }
   for(const n of [32,39]){
     start(n);const e=E.find(e=>e.k===17);e.sight=Math.PI;
     const first=beamRange(e);
     for(let i=0;i<100;i++)animateWalls(.025);
     console.log(n,first,beamRange(e));check(first>300&&beamRange(e)<200,'beam cover');
   }
   start(12);const flank={x:350,y:350};
   check(!clearRoute(flank,E[1],3,true),'covered turret');
   animateWalls(3.5);check(clearRoute(flank,E[1],3,true),'exposed turret');
   return '12/47 gates, 39 slide, 5 pit, 34 chain, 13/23/43 optional cork, 12 turret, 32/39 beam cover OK'
 }"""))
