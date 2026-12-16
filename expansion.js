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
  if(e.k===12||e.k===27)e.hp=2;
  if(e.k===13){
    e.boss=stage/25;
    gems.prepare(e,stage);
  }
  e.armor=e.hp;
}


function specialFire(e,target) {
  if(e.gem!=null)return gems.start(e,target);
  if(e.k>=14)return enemyAction(e,target);
  const clear=clearRoute(e,target,3,true);
  if(clear&&!e.boss&&e.k!==10){
    const unsafe=e.k===9 ? [-1,1].some(side=>allyInLane(e,target,e.t+side*.085,side*5))
      : e.k===12 ? [-.26,.26].some(a=>allyInLane(e,target,e.t+a)) : allyInLane(e,target);
    if(unsafe){e.cool=.3;return}
  }
  if(e.k===11 && dist(e,target)<260 && M.length<8){
    M.push({x:e.x,y:e.y,time:2.8,owner:e});
  }
  if(!clear && e.k!==10){e.cool=.35;return}
  if(e.k===10 && !e.lock){
    e.lock=true;e.cool=.85;e.sight=e.t;
    return;
  }
  if(e.lock){e.t=e.sight;e.lock=false}
  const angle=e.t;
  let spread=[0];
  if(e.k===12)spread=[-.26,.26];
  if(e.k===9)spread=[-.085,.085];
  for(const offset of spread){e.t=angle+offset;fire(e,e.k===9?Math.sign(offset)*5:0)}
  e.t=angle;
  e.cool=(e.k===10?2.7:2.25)*(missionMaps[stage-1].source>=176?.8:1);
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

function tankDetails(t,g){
  g.save();g.translate(t.x,t.y);
  if(t.armor){
    g.fillStyle='#261c17';g.fillRect(-18,-25,36,5);
    g.fillStyle=t.hp<=t.armor/2?'#ff6846':'#ffdc6a';
    for(let i=0;i<t.hp;i++)g.fillRect(-17+i*34/t.armor,-24,34/t.armor-1,3);
  }
  if(t.gem!=null||t.k>=14||t.jammedUntil>clock)abilityArt(t,g);
  if(t.k===10&&t.lock){
    g.rotate(t.sight);g.strokeStyle='#e7391da8';g.setLineDash([7,6]);
    g.beginPath();g.moveTo(36,0);g.lineTo(900,0);g.stroke();
  }
  if(t.boss){
    g.strokeStyle='#ffe196';g.lineWidth=1.5;
    g.strokeRect(-18,-25,36,5);
  }
  g.restore();
}

// Draw all trails before any shell, including on guest frames. Never consume game RNG.
function projectileTrail(b){
  const rocket=b.shell===1 || (b.shell==null && b.fast);
  if(!rocket && b.shell!==3)return;
  g.save();
  g.translate(b.x,b.y);
  g.rotate(Math.atan2(b.vy,b.vx));
  if(rocket){
    const tail=21+3*Math.sin(b.age*58);
    for(const [length,width,color] of [[tail,2.8,'#ff6719'],[tail*.74,1.8,'#ffcf39'],[11,1,'#fff9cf']]){
      g.fillStyle=color;
      g.beginPath();
      g.moveTo(-7,-width);
      g.lineTo(-length,0);
      g.lineTo(-7,width);
      g.fill();
    }
  }else{
    g.fillStyle='#ceefff75';
    g.fillRect(-36,-.5,29,1);
    g.fillStyle='#f5ffff';
    g.fillRect(-22,-.5,15,1);
  }
  g.restore();
}

// Common body and shadow from c530d20, independent of owner, speed and shell type.
function projectile(b){
  g.save();
  g.translate(b.x,b.y);
  g.rotate(Math.atan2(b.vy,b.vx));
  g.fillStyle='#0003';
  g.fillRect(-6,3,13,5);
  const grad=g.createLinearGradient(0,-3,0,3);
  grad.addColorStop(0,'#f7ebbe');
  grad.addColorStop(.45,'#bfa463');
  grad.addColorStop(1,'#6d5835');
  g.fillStyle=grad;
  g.beginPath();
  g.moveTo(-6,-3);
  g.lineTo(2,-3);
  g.quadraticCurveTo(9,0,2,3);
  g.lineTo(-6,3);
  g.closePath();
  g.fill();
  g.restore();
}

// Keep the longer legacy smoke local instead of retransmitting it in every P snapshot.
const vapor=[];
let lastGuestShots, smokeStage;
function drawSmoke(dt){
  if(smokeStage!==stage){
    vapor.length=0;
    smokeStage=stage;
  }
  // Each guest snapshot has a new bullet array. Sample each snapshot only once.
  if(mode==='guest' && lastGuestShots!==B){
    lastGuestShots=B;
    if(running)for(const b of B)smoke(b);
  }
  let count=0;
  for(const s of vapor){
    s.life-=dt;
    if(s.life<=0)continue;
    vapor[count++]=s;
    s.r+=dt*s.grow;
    g.globalAlpha=s.life/s.max*.7;
    g.fillStyle=s.color;
    g.beginPath();g.arc(s.x,s.y,s.r,0,7);g.fill();
  }
  vapor.length=count;
  g.globalAlpha=1;
}

function smoke(b){
  if(b.invisible || b.shell>=2 || vapor.length>=240)return;
  if(b.shell===1 || (b.shell==null && b.fast)){
    const offset=13/Math.hypot(b.vx,b.vy);
    vapor.push({x:b.x-b.vx*offset,y:b.y-b.vy*offset,r:2,life:.48,max:.48,color:'#fff',grow:8});
  }else{
    vapor.push({x:b.x,y:b.y,r:2,life:.9,max:.9,color:'#f8f5ed',grow:8});
  }
}

let rewardTimer;
function markChoice(group,value){
  for(const b of group.querySelectorAll('button'))
    b.setAttribute('aria-pressed',String(b.value===String(value)));
}

// Require a fresh press and release on the same control. Trusted zero-detail
// clicks also admit keyboard activation and assistive technology.
function guardChoices(){
  const targets='#brief .back,#upgrade,#garage-tabs button,#garage-open,#fitting button,#extras,#modes button,#stage-panel button,#player button,#stick-sensitivity button,#equipment button';
  let press=null;
  const cancel=()=>{press=null};
  document.addEventListener('pointerdown',e=>{
    const button=e.target.closest(targets);
    press=button&&e.isPrimary&&e.button===0&&!turning
      ?{button,id:e.pointerId,x:e.clientX,y:e.clientY,time:performance.now()}:null;
  },true);
  function track(e){
    if(!press)return;
    if(e.pointerId!==press.id||Math.hypot(e.clientX-press.x,e.clientY-press.y)>(press.button.matches('#brief .back')?14:10))return cancel();
    if(e.type==='pointerup'){
      if(performance.now()-press.time>600 ||
          !press.button.contains(document.elementFromPoint(e.clientX,e.clientY)))return cancel();
      press.released=true;
    }
  }
  document.addEventListener('pointermove',track,true);
  document.addEventListener('pointerup',track,true);
  for(const type of ['pointercancel','scroll','resize','orientationchange','blur','pagehide'])
    window.addEventListener(type,cancel,type!=='blur');
  screen.orientation?.addEventListener?.('change',cancel);
  window.visualViewport?.addEventListener('resize',cancel);
  document.addEventListener('click',e=>{
    const button=e.target.closest(targets);
    if(!button)return;
    const ok=e.isTrusted && (!e.detail || (press?.released && button===press.button));
    cancel();
    if(!ok){e.preventDefault();e.stopImmediatePropagation()}
  },true);
}

function installExtras(){
  guardChoices();
  installFitting();
  const panel=$('modes'), picker=$('stage-panel'), list=$('stage-list');
  let selected=0;
  function updateStage(best){
    $('replay-stage').disabled=!best;
    $('replay-stage').textContent='ステージ選択'+(selected?'　STAGE '+selected:best?'':'（未クリア）');
    $('replay').disabled=!selected;
  }
  $('extras').onclick=()=>{
    const data=loadSolo();
    selected=0;
    updateStage(data.best);
    panel.showModal();
    panel.scrollTop=0;
    $('mode-title').focus({preventScroll:true});
  };
  $('replay-stage').onclick=()=>{
    const best=loadSolo().best;
    if(!panel.open||!best||picker.open)return;
    const buttons=document.createDocumentFragment();
    for(let i=1;i<=best;i++){
      const b=document.createElement('button');
      b.value=i;b.textContent=i;
      b.setAttribute('aria-label','STAGE '+i);
      buttons.append(b);
    }
    list.replaceChildren(buttons);
    markChoice(list,selected);
    picker.showModal();
    $('stage-title').focus({preventScroll:true});
    list.scrollTop=0;
    if(selected)list.children[selected-1].scrollIntoView({block:'nearest'});
  };
  // Jump through long lists without tabbing through all 200 stages.
  list.onkeydown=e=>{
    if(e.altKey||e.ctrlKey||e.metaKey||e.shiftKey)return;
    const current=Number(e.target.value)-1;
    if(!Number.isInteger(current))return;
    const cols=getComputedStyle(list).gridTemplateColumns.split(' ').length;
    const last=list.children.length-1;
    const next={Home:0,End:last,ArrowLeft:current-1,ArrowRight:current+1,
      ArrowUp:current-cols,ArrowDown:current+cols}[e.key];
    if(!Number.isInteger(next))return;
    e.preventDefault();
    list.children[Math.min(last,Math.max(0,next))].focus();
  };
  list.onclick=e=>{
    const n=Number(e.target.closest('button')?.value);
    const best=loadSolo().best;
    if(!picker.open||!Number.isInteger(n)||n<1||n>best)return;
    selected=n;
    updateStage(best);
    picker.close();
    $('replay-stage').focus({preventScroll:true});
  };
  function launch(kind,n){
    panel.close();playMode=kind;wave=1;stage=n;lives=CFG.initialLives;begin();
  }
  $('replay').onclick=()=>{
    if(selected>=1&&selected<=loadSolo().best)launch('replay',selected);
  };
  $('endless').onclick=()=>launch('endless',1);
}
