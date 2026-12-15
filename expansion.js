'use strict';

// Only the host advances moving geometry. Replicas draw the wall state in the snapshot.
let terrainTime=0, lastPathUpdate=0;
function animateWalls(dt) {
  terrainTime+=dt;
  let changed=false;
  for(const w of walls) {
    if(w.kind!=='gate' && w.kind!=='slide') continue;
    const gate=w.kind==='gate';
    const open=terrainTime%6>3.4;
    if(gate && !!w.open===open) continue;
    w.origin ??= w.y;
    const goal=w.origin+25*(1-Math.cos(terrainTime*1.25));
    const next=gate?w.y:w.y+clamp(goal-w.y,-36*dt,36*dt);
    const overlaps=(t,r)=>t && Math.hypot(t.x-clamp(t.x,w.x,w.x+50),t.y-clamp(t.y,next,next+50))<r;
    if(!(gate&&open) && ([p,p2,...E].some(t=>t?.alive&&overlaps(t,17)) ||
        B.some(b=>overlaps(b,4)) || M.some(m=>overlaps(m,10))))continue;
    // Resume without jumping across a vehicle that previously blocked travel.
    w.y=next;
    if(gate){w.open=open;navigation=null}
    changed=true;
  }
  if(changed && (terrainTime<lastPathUpdate || terrainTime-lastPathUpdate>.20)){navigation=null;lastPathUpdate=terrainTime}
}

function chainBlast(center,radius) {
  for(const w of walls){
    if(w.kind!=='chain'||w.lit)continue;
    if(Math.hypot(center.x-clamp(center.x,w.x,w.x+50),center.y-clamp(center.y,w.y,w.y+50))>radius)continue;
    w.lit=true;
    M.push({x:w.x+25,y:w.y+25,time:.12,radius:69,chain:true});
  }
}

function prepareEnemy(e) {
  if(e.k===12)e.hp=2;
  if(e.k===13){
    e.boss=(stage-100)/25;
    e.hp=3+e.boss;
    e.pattern=0;
  }
  e.armor=e.hp;
}

function specialFire(e,target) {
  const clear=clearRoute(e,target,3,true);
  if(e.k===11 && dist(e,target)<260 && M.length<8){
    M.push({x:e.x,y:e.y,time:2.8,owner:e});
  }
  if(!clear){e.cool=.35;return}
  if(e.k===10 && !e.lock){
    e.lock=true;e.cool=.85;e.sight=e.t;
    return;
  }
  if(e.lock){e.t=e.sight;e.lock=false}
  const damaged=e.boss && e.hp<=Math.floor(e.armor/2);
  const angle=e.t;
  let spread=[0];
  if(e.k===9)spread=[-.085,.085];
  if(e.boss){
    const pattern=(e.pattern++ + e.boss)%3;
    spread=damaged ? [[-.3,0,.3],[-.18,.18],[-.4,-.13,.13,.4]][pattern]
                   : pattern===0?[-.14,.14]:[0];
    e.bullet=pattern===1?285:195;
    e.bounce=pattern===2?2:1;
    if(damaged && e.boss>=3 && M.length<8)M.push({x:e.x,y:e.y,time:3,owner:e});
  }
  for(const offset of spread){e.t=angle+offset;fire(e)}
  e.t=angle;
  e.cool=e.boss?(damaged?1.45:2.35):(e.k===10?2.7:2.25)*(stage>=176?.8:1);
}

function specialWall(w) {
  if(!['chain','gate','slide'].includes(w.kind))return;
  g.save();g.translate(w.x+25,w.y+25);
  g.strokeStyle='#43291d';g.lineWidth=3;
  if(w.kind==='gate'){
    g.fillStyle=w.open?'#226744':'#932f1d';
    for(const x of [-24,19])g.fillRect(x,-24,5,48);
    if(!w.open)for(let y=-15;y<=15;y+=10)g.fillRect(-20,y,40,4);
  } else if(w.kind==='slide'){
    g.beginPath();g.moveTo(-9,-6);g.lineTo(0,-15);g.lineTo(9,-6);
    g.moveTo(-9,6);g.lineTo(0,15);g.lineTo(9,6);g.stroke();
  } else {
    g.rotate(Math.PI/4);g.fillStyle=w.lit?'#fff':'#a6311d';
    g.fillRect(-14,-14,28,28);g.strokeRect(-14,-14,28,28);
    g.fillStyle='#ffd987';g.fillRect(-10,-2,20,4);g.fillRect(-2,-10,4,20);
  }
  g.restore();
}

function tankDetails(t){
  g.save();g.translate(t.x,t.y);
  if(t.armor){
    g.fillStyle='#261c17';g.fillRect(-18,-25,36,5);
    g.fillStyle=t.hp<=t.armor/2?'#ff6846':'#ffdc6a';
    for(let i=0;i<t.hp;i++)g.fillRect(-17+i*34/t.armor,-24,34/t.armor-1,3);
  }
  g.rotate(t.t);
  g.fillStyle='#29292d';
  if(t.k===9)for(const y of [-8,4])g.fillRect(5,y,22,4);
  if(t.k===10){
    g.fillRect(15,-2,21,4);
    if(t.lock){
      g.rotate(t.sight-t.t);g.strokeStyle='#e7391da8';g.setLineDash([7,6]);
      g.beginPath();g.moveTo(36,0);g.lineTo(900,0);g.stroke();
    }
  }
  if(t.k===11){
    for(let i=0;i<6;i++){g.rotate(Math.PI/3);g.fillRect(-2,4,4,10)}
  }
  if(t.k===12||t.boss||t.style?.[2]){
    g.strokeStyle=t.boss?'#ffe196':t.hp===1?'#c44b29':'#383737';
    g.lineWidth=3;g.strokeRect(-9,-9,18,18);
    if(t.boss){
      for(const y of [-10,6])g.fillRect(8,y,15,4);
      g.fillStyle='#ffe196';g.font='bold 12px sans-serif';g.fillText(t.boss,-4,4);
    }
  }
  g.restore();
}

function projectile(b){
  g.save();g.translate(b.x,b.y);g.rotate(Math.atan2(b.vy,b.vx));
  const type=b.shell??(b.fast?1:0);
  if(b.owner?.k>=0){
    g.strokeStyle='#bc2210';g.lineWidth=2;g.beginPath();g.arc(0,0,7,0,7);g.stroke();
  }
  g.fillStyle='#262322';
  if(type===4){
    g.beginPath();g.arc(0,0,6,0,7);g.fill();
    g.fillStyle='#ff8633';g.fillRect(-4,-4,3,3);
  } else {
    if(type===2){
      g.fillStyle='#68ceff88';g.beginPath();g.arc(0,0,8,0,7);g.fill();
    }
    if(type===1){
      g.fillStyle='#ff721a';g.beginPath();g.moveTo(-6,-4);g.lineTo(-21,0);g.lineTo(-6,4);g.fill();
      g.fillStyle='#fff39b';g.fillRect(-14,-1,9,2);
    }
    if(type===3){g.fillStyle='#e5f7ffbc';g.fillRect(-36,-1,35,2)}
    const len=[6,9,6,12][type],r=type===3?2:3.5;
    g.fillStyle=['#494b52','#a5411a','#168aca','#404953'][type];
    g.beginPath();g.moveTo(-len,-r);g.lineTo(len-4,-r);g.lineTo(len,0);
    g.lineTo(len-4,r);g.lineTo(-len,r);g.closePath();g.fill();
    g.fillStyle=type===2?'#baffff':'#fff';g.fillRect(-len+1,-r+1,len*2-5,1.5);
  }
  g.restore();
}

function smoke(b){
  if(b.shell===3||P.length>240)return;
  const rocket=b.shell===1||(!b.shell&&b.fast);
  const life=rocket?.48:.14;
  P.push({x:b.x,y:b.y,r:1.5,vx:0,vy:0,life,max:life,color:b.shell===2?'#9beaff':'#fff',grow:7});
}

let rewardTimer;
const awards=[
  ['車体色','青','翡翠',5],['迷彩','無地','森林',25],
  ['砲塔','丸型','角型',50],['履帯','黒鉄','真鍮',100]
];
function validStyle(raw,best){
  return awards.map((item,i)=>Number(best>=item[3]&&raw?.[i]===1));
}
function paint(t,style){
  t.style=style;
  if(style[0])t.color='#238867';
}

function installExtras(){
  const panel=$('modes'), stages=$('replay-stage');
  $('extras').onclick=()=>{
    const data=loadSolo();
    stages.replaceChildren();
    for(let i=1;i<=data.best;i++)stages.add(new Option('STAGE '+i,i));
    stages.disabled=$('replay').disabled=!data.best;
    if(!data.best)stages.add(new Option('未クリア',''));
    const form=$('styles');
    form.replaceChildren();
    awards.forEach(([part,base,alt,goal],i)=>{
      const label=document.createElement('label'),select=document.createElement('select');
      select.add(new Option(base,0));select.add(new Option(alt,1));
      select.value=data.style[i];select.disabled=data.best<goal;
      label.append(part,select,select.disabled?goal+'面で解放':'解放済み');
      form.append(label);
      select.onchange=()=>{
        const next=loadSolo();
        next.style[i]=Number(select.value);
        if(writeSolo(next))renderSoloTitle();
      };
    });
    panel.showModal();
  };
  function launch(kind,n){
    panel.close();playMode=kind;wave=1;stage=n;lives=CFG.initialLives;begin();
  }
  $('replay').onclick=()=>{
    const n=Number(stages.value);
    if(n>=1&&n<=loadSolo().best)launch('replay',n);
  };
  $('endless').onclick=()=>launch('endless',1);
}
