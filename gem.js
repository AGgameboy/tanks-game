'use strict';
const gems=(()=>{
// Approved artwork, prototype lines 105–193.
const specs=[
 {stage:125,name:'水晶',hp:8,kind:'twin',label:'二連装・連続斉射',gem:['#456c77','#91b3bd','#d9f0f2','#f5ffff']},
 {stage:150,name:'アメジスト',hp:6,kind:'rapid',label:'高速機動・連射',gem:['#502777','#8650bc','#bf92ee','#f0d9ff']},
 {stage:175,name:'トパーズ',hp:8,kind:'bounce',label:'多重反射・地雷',gem:['#8c4d1b','#c48a28','#f6cc65','#fff1b7']},
 {stage:200,name:'アクアマリン',hp:10,kind:'ring',label:'全方位・三式弾',gem:['#176b83','#2ba6bf','#8be7ed','#d9ffff']},
 {stage:225,name:'エメラルド',hp:10,kind:'homing',label:'多連装追従弾',gem:['#115843','#27946b','#76dcac','#d2ffe4']},
 {stage:250,name:'サファイア',hp:11,kind:'cluster',label:'クラスター弾',gem:['#1e326a','#3e65c1','#91b9f9','#d7e8ff']},
 {stage:275,name:'ルビー',hp:12,kind:'beam',label:'ビーム・複合弾幕',gem:['#781735','#bf3654','#f47a91','#ffd6e3']},
 {stage:300,name:'ダイヤモンド I',hp:18,kind:'final1',label:'第1形態・重装甲',gem:['#53697a','#a1b7cc','#e2f5ff','#ffffff'],core:'#d1efff'},
 {stage:300,name:'ダイヤモンド II',hp:18,kind:'final2',label:'第2形態・機動',gem:['#675e87','#b0a5d6','#e1daf9','#ffffff'],core:'#d1abff'},
 {stage:300,name:'ダイヤモンド III',hp:18,kind:'final3',label:'第3形態・光線',gem:['#8a7560','#c9b990','#fff0d8','#ffffff'],core:'#ffe4ac'}
];
specs.forEach(s=>s.stage-=100);
const edge='#292824';
function rect(g,x,y,w,h,c,stroke=edge,r=1){g.fillStyle=c;g.beginPath();g.roundRect(x,y,w,h,r);g.fill();if(stroke){g.strokeStyle=stroke;g.lineWidth=1.1;g.stroke()}}
function path(g,p){g.beginPath();p.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.closePath()}
function poly(g,p,c,s=edge,sw=.9){g.fillStyle=c;path(g,p);g.fill();if(s){g.strokeStyle=s;g.lineWidth=sw;g.stroke()}}
function circle(g,x,y,r,c,s=edge){g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fillStyle=c;g.fill();if(s){g.strokeStyle=s;g.lineWidth=1.2;g.stroke()}}
const rgba=(col,a)=>{let n=parseInt(col.slice(1),16);return 'rgba('+[(n>>16)&255,(n>>8)&255,n&255,a].join(',')+')'};
function line(g,p,c,w=.65){g.beginPath();p.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.strokeStyle=c;g.lineWidth=w;g.lineJoin='round';g.stroke()}
function gem(g,p,palette,inset=.67,damage=0,highlight=0,seed=0){
 const [deep,mid,light,shine]=palette;
 const cx=p.reduce((n,a)=>n+a[0],0)/p.length,cy=p.reduce((n,a)=>n+a[1],0)/p.length;
 const q=p.map(([x,y])=>[cx+(x-cx)*inset,cy+(y-cy)*inset]);
 const xs=p.map(a=>a[0]),ys=p.map(a=>a[1]),left=Math.min(...xs),right=Math.max(...xs),top=Math.min(...ys),bottom=Math.max(...ys);
 const base=g.createLinearGradient(left,top,right,bottom);
 base.addColorStop(0,rgba(light,.78));base.addColorStop(.29,rgba(mid,.68));base.addColorStop(.72,rgba(deep,.70));base.addColorStop(1,rgba(mid,.64));
 poly(g,p,base,rgba(deep,.94),1.05);
 g.save();path(g,p);g.clip();
 // A cut crown around an inset translucent table; each plane refracts the board differently.
 for(let i=0;i<p.length;i++){
  let j=(i+1)%p.length,dx=p[j][0]-p[i][0],dy=p[j][1]-p[i][1],len=Math.hypot(dx,dy)||1;
  let lightness=(dx-dy)/len,grad=g.createLinearGradient(...p[i],...q[j]);
  if(lightness>0.25){grad.addColorStop(0,rgba(shine,.85));grad.addColorStop(.58,rgba(light,.60));grad.addColorStop(1,rgba(mid,.42))}
  else{grad.addColorStop(0,rgba(deep,.82));grad.addColorStop(.65,rgba(mid,.55));grad.addColorStop(1,rgba(light,.32))}
  poly(g,[p[i],p[j],q[j],q[i]],grad,rgba(shine,.31),.33);
 }
 const center=g.createLinearGradient(left,top,right,bottom);
 center.addColorStop(0,rgba(shine,.36));center.addColorStop(.45,rgba(light,.16));center.addColorStop(.52,rgba(shine,.40));center.addColorStop(1,rgba(mid,.43));
 poly(g,q,center,rgba(shine,.64),.42);
 // Internal, subtle triangular facets instead of bulky opaque ornament.
 const c1=[cx+(right-left)*.08,cy-(bottom-top)*.08],c2=[cx-(right-left)*.1,cy+(bottom-top)*.13];
 poly(g,[q[0],q[1],c1,c2],rgba(shine,.26),null);
 poly(g,[q[Math.floor(q.length/2)],q[(Math.floor(q.length/2)+1)%q.length],c2,c1],rgba(deep,.29),null);
 poly(g,[q[q.length-1],q[0],c2],rgba(light,.33),null);
 line(g,[p[0],p[1],p[2]],rgba(shine,.94),.8);
 line(g,[p[p.length-1],p[0]],rgba(shine,.53),.43);
 // Damage adds branching fractures; hit chips are drawn by the battle engine.
 const count=Math.min(9,Math.ceil(Math.max(0,damage)*9));
 const wave=(n)=>((Math.sin(n*91.345+seed*31.9)*28372.123)%1+1)%1;
 for(let i=0;i<count;i++){
  let orig=p[(i*3+seed)%p.length],toward=[cx+(wave(i*5+1)-.5)*(right-left)*.55,cy+(wave(i*5+2)-.5)*(bottom-top)*.55],m=[orig[0]*.55+toward[0]*.45+(wave(i*5+3)-.5)*2,orig[1]*.55+toward[1]*.45+(wave(i*5+4)-.5)*2];
  line(g,[orig,m,toward],rgba(deep,.70),.78);line(g,[[orig[0]+.42,orig[1]-.18],[m[0]+.42,m[1]-.18],[toward[0]+.42,toward[1]-.18]],rgba(shine,.88),.35);
  if(i>2)line(g,[m,[m[0]+(wave(i+17)-.5)*8,m[1]+(wave(i+33)-.5)*8]],rgba(shine,.78),.48);
 }
 if(highlight>0){g.fillStyle=rgba(shine,Math.min(.54,highlight));g.fillRect(left,top,right-left,bottom-top)}
 g.restore();
}
function metal(g,x,y,w,h){const d=g.createLinearGradient(0,y,0,y+h);d.addColorStop(0,'#95958d');d.addColorStop(.25,'#656861');d.addColorStop(.67,'#444740');d.addColorStop(1,'#30332f');rect(g,x,y,w,h,d,'#292b27',.65);line(g,[[x+.6,y+.7],[x+w-.5,y+.7]],'#bbbcb08a',.48)}
function tank(g,x,y,idx,scale=1,hullA=0,aim=hullA,damage=0,flash=0){
 const s=idx<0?{kind:'player'}:specs[idx],k=s.kind,light=k==='rapid'||k==='final2'||idx<0,heavy=['twin','cluster','final1'].includes(k);
 const h=light?12:heavy?19:16,L=idx<0?16:heavy?23:21;
 g.save();g.translate(x,y);g.scale(scale,scale);g.save();g.rotate(hullA);
 rect(g,-L-1,-h+2,L*2+4,h*2+2,'#211a1530',null,2);
 for(const ty of [-h,h-6]){rect(g,-L,ty,L*2,6,'#2b302e','#242723');for(let a=-L+2;a<L-2;a+=5){rect(g,a,ty+1,3.8,4,'#5e625b',null,.4);line(g,[[a+.3,ty+1.5],[a+3.3,ty+1.5]],'#8f908270',.45)}}
 const hull=[[-L+3,-h+4],[L-8,-h+4],[L-1,-h+9],[L-1,h-9],[L-8,h-4],[-L+3,h-4],[-L+1,h-7],[-L+1,-h+7]];
 if(idx<0){poly(g,hull,'#357b68');rect(g,-L+5,-h+5,L-2,1.5,'#ffffff45',null)}
 else{gem(g,hull,s.gem,.66,damage,flash,idx);if(k==='bounce'){for(let yy of [-4,4])circle(g,-L+5,yy,2.1,'#554e42');}if(['homing','final2'].includes(k)){for(let yy of [-h+6,h-10]){metal(g,-L+4,yy,9,4);}}if(heavy||idx===9){for(let yy of [-h+4,h-6]){for(let xx=-L+5;xx<L-8;xx+=10)rect(g,xx,yy,5,2,'#8c9187','#444941',.35);}}}
 g.restore();g.rotate(aim);
 const barrel=(len,w,yy=0,ang=0)=>{g.save();g.rotate(ang);metal(g,3,yy-w/2,len-3,w);rect(g,len-4,yy-w/2-.4,4.5,w+.8,'#343831','#262a26',.5);rect(g,len-1.5,yy-w/2+1,1.4,w-2,'#171c1a',null,.3);g.restore()};
 switch(k){
 case 'twin':case 'final1':for(let yy of [-6,6])barrel(35,7,yy);break;
 case 'rapid':barrel(32,4);metal(g,10,-4,12,8);break;
 case 'bounce':barrel(31,7);break;
 case 'ring':for(let a of [-.42,0,.42])barrel(30,5,0,a);break;
 case 'homing':case 'final2':for(let yy of [-8,0,8])barrel(31,6,yy);break;
 case 'cluster':barrel(30,13);metal(g,23,-7,8,14);break;
 case 'beam':case 'final3':barrel(34,10);for(let yy of [-7,7])barrel(25,3,yy);rect(g,23,-2,8,4,idx===6?'#eab49d':'#fff2c5',null,.6);break;
 default:barrel(25,5);
 }
 const turret=light?[[-11,-7],[4,-9],[11,-5],[11,5],[4,9],[-11,7]]:[[-13,-8],[-8,-12],[7,-12],[13,-7],[13,7],[7,12],[-8,12],[-13,8]];
 if(idx<0){poly(g,turret,'#357b68');rect(g,-8,-6,12,12,'#4b9b82',edge,1)}
 else{gem(g,turret,s.gem,.59,damage,flash,idx+2);if(s.core){const glow=g.createRadialGradient(0,0,0,0,0,7);glow.addColorStop(0,rgba(s.core,.86));glow.addColorStop(.4,rgba(s.core,.45));glow.addColorStop(1,rgba(s.core,0));g.fillStyle=glow;g.fillRect(-8,-8,16,16);poly(g,[[-4,-5],[3,-5],[6,0],[3,5],[-4,5],[-6,0]],rgba(s.core,.22),rgba('#ffffff',.77),.4)}}
 g.restore();
}
function chips(x,y,idx,big=false){
 let colors=specs[idx].gem,out=[],n=big?29:7;
 for(let i=0;i<n;i++){let a=(i*2.399963+idx*.47)%(Math.PI*2),v=big?42+(i*37%133):30+(i*13%51);out.push({x,y,vx:Math.cos(a)*v,vy:Math.sin(a)*v,a,spin:(i%2?1:-1)*(2+i%5),size:big?3+i%5:1.5+i%2.5,c:colors[i%4],edge:colors[0],t:0,life:big?.78+i%4*.14:.22+i%3*.09})}return out;
}
function drawChips(g,particles){for(const p of particles){g.save();g.translate(p.x+p.vx*p.t,p.y+p.vy*p.t);g.rotate(p.a+p.spin*p.t);g.globalAlpha=Math.max(0,1-p.t/p.life);poly(g,[[p.size,0],[-p.size*.4,-p.size*.52],[-p.size*.8,p.size*.52]],p.c,p.edge,.45);line(g,[[p.size,0],[-p.size*.4,-p.size*.52]],'#fffde9b0',.55);g.restore()}}

// Index in specs is also the appearance transmitted in the host snapshot.
const speeds=[46,96,52,40,55,42,62,52,108,68];
const cadence=[.64,.32,1.05,1.15,1.1,1.2,1,.64,1.1,1];
const index=n=>specs.findIndex(s=>s.stage===n);
function prepare(e,n){
  const i=index(n);
  Object.assign(e,{gem:i,hp:specs[i].hp,speed:speeds[i],pattern:0,max:32,bounce:0});
}
function start(e,target){
  if(dist(e,target)<95||!clearRoute(e,target,3,true)){e.cool=.2;return}
  const i=e.gem;
  e.sight=Math.atan2(target.y-e.y,target.x-e.x);
  if((i===6||i===9)&&e.pattern++%2===0){
    e.warning=.62;
    e.cool=1;
    return;
  }
  const spread=(count,gap,speed,bounce=0,extra={},shift=0)=>{
    for(let j=0;j<count;j++){
      const d=j-(count-1)/2,side=Math.sign(d)*shift;
      e.t=e.sight+d*gap;
      if(allyInLane(e,target,e.t,side))continue;
      e.bullet=speed;e.bounce=bounce;
      const shot=fire(e,side);
      if(shot)Object.assign(shot,extra);
    }
  };
  switch(i){
    case 0:case 7:spread(4,.28,260,i===7?2:0,{},3);break;
    case 1:spread(3,.29,320);break;
    case 2:
      spread(5,.32,235,3);
      if(M.length<8&&!M.some(m=>dist(m,e)<85))M.push({x:e.x,y:e.y,time:3,owner:e});
      break;
    case 3:
      spread(14,Math.PI/7,195,0,{},1);
      spread(1,0,160,0,{fuse:.7});break;
    case 4:case 8:
      spread(4,.54,148,0,{homing:true},2);
      if(i===8)spread(1,0,210,0,{fuse:.65,cluster:true});
      break;
    case 5:spread(3,.36,210,0,{fuse:.85,cluster:true});break;
    case 6:case 9:spread(i===6?5:7,.29,i===6?265:315,3);break;
  }
  e.t=e.sight;
  e.cool=i===6||i===9?.75:cadence[i];
}
function tick(e,target,dt){
  e.glint=Math.max(0,(e.glint||0)-dt);
  if(e.warning>0){
    e.t=e.sight;
    e.warning-=dt;
    if(e.warning<=0)e.beam=.32;
    return true;
  }
  if(e.beam>0)return advanceAbility(e,target,dt);
  return false;
}
let particles=[],serial=0,last=0;
function reset(){particles=[];last=serial=0}
function impact(d){
  if(d.roundId!==roundId||d.stage!==stage||!(d.id>last)||specs[d.gem]?.stage!==stage)return;
  last=d.id;
  particles=particles.concat(chips(d.x,d.y,d.gem,d.big)).slice(-96);
  gameAudio.gem(d.big?'break':'hit');
}
function damage(e){
  if(mode==='guest'||!e.alive||e.hp<=0)return;
  const d={kind:'gemImpact',stage,roundId,id:++serial,gem:e.gem,x:e.x,y:e.y,big:--e.hp===0};
  e.alive=!d.big;
  e.glint=.16;
  if(e.gem===7&&e.hp===12||e.gem===8&&e.hp===6){
    e.speed=speeds[++e.gem];e.pattern=0;e.cool=.6;
  }
  impact(d);
  if(mode==='host')send(d);
}
function draw(e,g,preview){
  tank(g,e.x,e.y,e.gem,1,e.a,e.t,preview?0:1-e.hp/e.armor,(e.glint||0)/.16);
  if(!preview){
    tankDetails(e,g);

  }
}
function fx(g,dt){
  for(const b of B)if(b.owner?.gem!=null&&b.cluster&&b.fuse>b.age){
    const t=b.fuse-b.age;
    g.save();g.strokeStyle='#b92318';g.lineWidth=2;g.setLineDash([5,4]);
    g.beginPath();g.arc(b.x+t*b.vx,b.y+t*b.vy,22+18*t,0,Math.PI*2);g.stroke();g.restore();
  }
  particles=particles.filter(q=>(q.t+=dt)<q.life);
  drawChips(g,particles);
}
return {specs,index,prepare,start,tick,damage,draw,fx,impact,reset,get count(){return particles.length}};
})();
