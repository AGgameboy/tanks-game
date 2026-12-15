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
    e.boss=(stage-100)/25;
    e.hp=e.boss<=4 ? 3+e.boss : lateBosses[e.boss-5].hp;
    e.pattern=0;
  }
  e.armor=e.hp;
}

// 225–300 share the commander's codex entry. Freeze aim and position
// throughout the warning so the visible lanes remain safe to dodge.
const lateBosses=[
  {hp:4,warning:1.25,open:[1,2],half:[2,3]},
  {hp:5,warning:1.15,open:[2,1],half:[3,2,3]},
  {hp:6,warning:1.05,open:[2,3],half:[4,2,3]},
  {hp:7,warning:1,open:[3,2,3],half:[4,3,2,4]}
];
const lanes=[[],[0],[-.24,.24],[-.38,0,.38],[-.57,-.19,.19,.57]];
function commanderFire(e,target){
  const spec=lateBosses[e.boss-5];
  const damaged=e.hp<=Math.floor(e.armor/2);
  if(!e.volley){
    if(!clearRoute(e,target,3,true)||dist(e,target)<90){e.cool=.25;return}
    const sequence=damaged?spec.half:spec.open;
    e.volley=sequence[e.pattern++ % sequence.length];
    e.sight=Math.atan2(target.y-e.y,target.x-e.x);
    e.t=e.sight;
    e.cool=spec.warning;
    return;
  }
  e.bounce=0;
  for(const offset of lanes[e.volley]){
    e.t=e.sight+offset;
    fire(e);
  }
  e.t=e.sight;
  e.volley=0;
  e.cool=damaged?1.1:1.75;
}

function specialFire(e,target) {
  if(e.boss>=5)return commanderFire(e,target);
  if(e.k>=14)return enemyAction(e,target);
  const clear=clearRoute(e,target,3,true);
  if(e.k===11 && dist(e,target)<260 && M.length<8){
    M.push({x:e.x,y:e.y,time:2.8,owner:e});
  }
  if(!clear && e.k!==10){e.cool=.35;return}
  if(e.k===10 && !e.lock){
    e.lock=true;e.cool=.85;e.sight=e.t;
    return;
  }
  if(e.lock){e.t=e.sight;e.lock=false}
  const damaged=e.boss && e.hp<=Math.floor(e.armor/2);
  const angle=e.t;
  let spread=[0];
  if(e.k===12)spread=[-.26,.26];
  if(e.k===9)spread=[-.085,.085];
  if(e.boss){
    const pattern=(e.pattern++ + e.boss)%3;
    spread=damaged ? [[-.3,0,.3],[-.18,.18],[-.4,-.13,.13,.4]][pattern]
                   : pattern===0?[-.14,.14]:[0];
    e.bullet=pattern===1?285:195;
    e.bounce=pattern===2?2:1;
    if(damaged && e.boss>=3 && M.length<8)M.push({x:e.x,y:e.y,time:3,owner:e});
  }
  for(const offset of spread){e.t=angle+offset;fire(e,e.k===9?Math.sign(offset)*5:0)}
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

function tankDetails(t,g){
  g.save();g.translate(t.x,t.y);
  if(t.armor){
    g.fillStyle='#261c17';g.fillRect(-18,-25,36,5);
    g.fillStyle=t.hp<=t.armor/2?'#ff6846':'#ffdc6a';
    for(let i=0;i<t.hp;i++)g.fillRect(-17+i*34/t.armor,-24,34/t.armor-1,3);
  }
  if(t.k>=14||t.jammedUntil>clock)abilityArt(t,g);
  if(t.volley){
    for(const offset of lanes[t.volley]){
      g.save();g.rotate(t.sight+offset);
      g.strokeStyle=t.cool<.35?'#fff3ae':'#a32015';
      g.lineWidth=3;g.setLineDash([10,6]);
      g.beginPath();g.moveTo(26,0);g.lineTo(960,0);g.stroke();
      g.restore();
    }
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

function markChoice(group,value){
  for(const b of group.querySelectorAll('button'))
    b.setAttribute('aria-pressed',String(b.value===String(value)));
}

// Require a fresh press and release on the same control. Trusted zero-detail
// clicks also admit keyboard activation and assistive technology.
function guardChoices(){
  const targets='#extras,#modes button,#stage-panel button,#player button,#stick-sensitivity button,#equipment button';
  let press=null;
  const cancel=()=>{press=null};
  document.addEventListener('pointerdown',e=>{
    const button=e.target.closest(targets);
    press=button&&e.isPrimary&&e.button===0&&!turning
      ?{button,id:e.pointerId,x:e.clientX,y:e.clientY,time:performance.now()}:null;
  },true);
  function track(e){
    if(!press)return;
    if(e.pointerId!==press.id||Math.hypot(e.clientX-press.x,e.clientY-press.y)>10)return cancel();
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
    const form=$('styles');
    form.replaceChildren();
    awards.forEach(([part,base,alt,goal],i)=>{
      const section=document.createElement('section'), title=document.createElement('strong');
      const note=document.createElement('small'), group=document.createElement('div');
      const locked=data.best<goal;
      title.append(part,note);
      note.textContent=locked?goal+'面で解放':'解放済み';
      group.className='choices';
      group.setAttribute('role','group');
      group.setAttribute('aria-label',part);
      [base,alt].forEach((name,value)=>{
        const b=document.createElement('button');
        b.value=value;b.textContent=name;b.disabled=locked;
        b.onclick=()=>{
          const next=loadSolo();
          if(next.best<goal||next.style[i]===value)return;
          next.style[i]=value;
          if(writeSolo(next)){markChoice(group,value);renderSoloTitle()}
        };
        group.append(b);
      });
      markChoice(group,data.style[i]);
      section.append(title,group);form.append(section);
    });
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
  // Jump through long lists without tabbing through all 300 stages.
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
