'use strict';

// Enemy-only statistics. Indices 14–27 follow the field guide.
const reinforcements=[
  ['#577e48',60,148,0,1],['#af6546',57,167,0,3],['#5667ae',48,144,0,8],
  ['#ce425a',45,0,0,0],['#296b71',45,155,1,1],['#805996',53,152,0,1],
  ['#a43a29',65,0,0,0],['#3f879f',108,175,0,3],['#ad8136',45,159,1,1],
  ['#427353',49,175,0,1],['#735850',46,0,0,0],['#467f86',58,169,0,1],
  ['#a05388',55,154,0,1],['#568d68',51,156,0,1]
];

function advanceSniper(b,dt){
  const count=Math.ceil(dt*365/2)||1;
  b.struck??=[];
  const actors=[p,p2,...E];
  for(let i=0;i<count;i++){
    b.x+=b.vx*dt/count;b.y+=b.vy*dt/count;
    if(b.x<12||b.x>788||b.y<12||b.y>488){b.dead=true;break}
    actors.forEach((t,id)=>{
      if(t?.alive&&t!==b.owner&&!b.struck.includes(id)&&dist(t,b)<17){
        b.struck.push(id);kill(t,b);
      }
    });
  }
}

// Aim decisions only. Once a shot exists, all collision and damage rules apply.
function allyInLane(e,target,angle=e.t,lateral=0){
  const dx=Math.cos(angle),dy=Math.sin(angle);
  const range=Math.min(180,dist(e,target));
  return E.some(other=>{
    if(other===e||!other.alive||other.k===18)return false;
    const x=other.x-e.x,y=other.y-e.y,along=x*dx+y*dy;
    return along>0&&along<range&&Math.abs(y*dx-x*dy-lateral)<19&&clearRoute(e,other,3,true);
  });
}

// Rotate the entire eight-way pattern, keeping count, spacing and speed.
// Only consider nearby visible allies at split time, never future movement.
function clusterOffset(b){
  const base=Math.atan2(b.vy,b.vx),step=Math.PI/4;
  const risks=[];
  for(const t of E){
    if(!t.alive||t.k===18||dist(t,b)>180||!clearRoute(b,t,3,true))continue;
    risks.push([Math.atan2(t.y-b.y,t.x-b.x)-base,dist(t,b),t===b.owner?2:1]);
  }
  let best=0,min=Infinity;
  for(const offset of [0,step/8,-step/8,step/4,-step/4,3*step/8,-3*step/8,step/2]){
    let score=0;
    for(const [bearing,r,weight] of risks){
      const a=bearing-offset;
      const gap=r*Math.abs(Math.sin(a-Math.round(a/step)*step));
      score+=weight*Math.max(0,42-gap);
    }
    if(score<min){min=score;best=offset}
    if(!score)break;
  }
  return best;
}

function enemyAction(e,target){
  const distance=dist(e,target);
  const visible=clearRoute(e,target,3,true);
  if(e.k===27){
    const ally=E.find(t=>t!==e&&t.gem==null&&t.alive&&t.hp<t.armor&&dist(e,t)<180);
    if(ally&&(e.repairs??0)<2){
      ally.hp++;e.repairs=(e.repairs||0)+1;e.cool=4;
      burst(ally.x,ally.y,'#72edb2',8);return;
    }
  }
  if(e.k===26 && distance<220 && visible){
    target.jammedUntil=clock+1.6;
    burst(target.x,target.y,'#db77d0',6);
  }
  if(e.k===24){
    if(E.some(t=>t.alive&&t.k!==18&&dist(t,target)<42)){e.cool=.3;return}
    e.mark={x:target.x,y:target.y};e.warning=1.65;e.cool=4.8;return;
  }
  if(!visible){e.cool=.3;return}
  if([17,19,20].includes(e.k)){
    e.sight=e.t;e.warning=e.k===17?1.45:1.1;e.cool=4;
    if(e.k===19)playTankSound('mine');
    return;
  }
  if(e.k===21){
    const angle=e.t;
    let lanes=0;
    for(const offset of [-.36,0,.36]){
      if(allyInLane(e,target,angle+offset))continue;
      lanes++;e.t=angle+offset;fire(e);
    }
    if(!lanes){e.cool=.3;return}
    e.t=angle;
  }else{
    if(allyInLane(e,target)){e.cool=.3;return}
    const shot=fire(e);
    if(shot&&(e.k===15||e.k===16)){
      shot.fuse=e.k===15?.72:1.05;
      shot.cluster=e.k===16;
    }
  }
  e.cool=e.k===26?4:2.8;
}

function beamRange(e){
  let length=0;
  while(length<900&&!blocked(e.x+length*Math.cos(e.sight),e.y+length*Math.sin(e.sight),2,true))length+=2;
  return length;
}
function advanceAbility(e,target,dt){
  if(e.k===18 && !e.exposed){
    e.shieldAge=(e.shieldAge||0)+dt;
    if(e.shieldAge>=12||!E.some(t=>t!==e&&t.alive))e.exposed=true;
  }
  if(e.k===23&&!(e.guard>clock)){
    const shot=B.find(b=>!b.dead&&b.owner?.k<0&&dist(b,e)<95&&clearRoute(b,e,3,true));
    if(shot){shot.dead=true;e.guard=clock+3;burst(shot.x,shot.y,'#bdffd4',9)}
  }
  if(e.warning>0){
    e.t=e.sight??e.t;
    e.warning-=dt;
    if(e.warning<=0){
      if(e.k===17)e.beam=.45;
      if(e.k===19){const b=fire(e);if(b)b.invisible=true}
      if(e.k===20)e.rush=.68;
      if(e.k===24){
        const hit=e.mark;delete e.mark;
        burst(hit.x,hit.y,'#ff963c',25);playTankSound('blast');
        for(const t of [p,p2,...E])if(t?.alive&&dist(t,hit)<42)kill(t,{blast:true,owner:e});
      }
    }
    return true;
  }
  if(e.beam>0){
    e.t=e.sight;e.beam-=dt;
    const length=beamRange(e);
    for(const t of [p,p2]){
      if(!t?.alive)continue;
      const dx=t.x-e.x,dy=t.y-e.y,c=Math.cos(e.sight),s=Math.sin(e.sight);
      const along=dx*c+dy*s;
      if(along>0&&along<length&&Math.abs(dx*s-dy*c)<17)kill(t);
    }
    return true;
  }
  if(e.rush>0){
    e.t=e.sight;e.rush-=dt;
    const speed=e.speed;e.speed=218;
    drive(e,Math.cos(e.t),Math.sin(e.t),dt);e.speed=speed;
    for(const t of [p,p2])if(t?.alive&&dist(t,e)<38&&front(e,t))kill(t);
    return true;
  }
  return false;
}

function advanceShot(b,dt){
  if((b.owner.k===14||b.homing)&&b.age<1.25){
    const target=[p,p2].filter(t=>t?.alive).sort((a,c)=>dist(a,b)-dist(c,b))[0];
    if(target){
      const a=Math.atan2(b.vy,b.vx),delta=Math.atan2(target.y-b.y,target.x-b.x)-a;
      const heading=a+clamp(Math.atan2(Math.sin(delta),Math.cos(delta)),-dt*.85,dt*.85);
      b.vx=148*Math.cos(heading);b.vy=148*Math.sin(heading);
    }
  }
  if(!b.fuse||b.age<b.fuse)return false;
  b.dead=true;
  // A direct hit remains possible, but never split on top of a player.
  if([p,p2].some(t=>t?.alive&&dist(t,b)<88))return true;
  const count=b.cluster?8:3,offset=b.cluster?clusterOffset(b):0;
  for(let j=0;j<count;j++){
    const angle=Math.atan2(b.vy,b.vx)+(b.cluster?offset+j*Math.PI/4:(j-1)*.5);
    const dx=Math.cos(angle),dy=Math.sin(angle),x=b.x+17*dx,y=b.y+17*dy;
    if(clearRoute(b,{x,y},3,true)&&!blocked(x,y,3,true))
      B.push({x,y,vx:dx*134,vy:dy*134,owner:b.owner,age:0,n:0,sm:0,fast:false});
  }
  return true;
}

function front(e,t){
  const a=e.rush>0?e.sight:e.a;
  return ((t.x-e.x)*Math.cos(a)+(t.y-e.y)*Math.sin(a))>dist(e,t)*.55;
}
function defend(t,source){
  if(t.k===18&&!t.exposed&&E.some(e=>e!==t&&e.alive)&&!(source?.owner?.k>=0)){
    burst(t.x,t.y,'#adebea',4);return true;
  }
  if(!source||source.blast||!front(t,source))return false;
  if(t.k===20)return true;
  if(t.k!==22||source.owner?.k===10)return false;
  source.vx*=-1;source.vy*=-1;source.owner=t;source.reflected=true;
  source.age=0;source.n=0;source.pierced=false;
  burst(t.x,t.y,'#ffd898',6);return true;
}

function divide(t){
  const sites=[];
  for(let i=0;i<16;i++){
    const angle=i*Math.PI/8;
    const q={x:t.x+34*Math.cos(angle),y:t.y+34*Math.sin(angle)};
    if(clearRoute(t,q,16)&&!blocked(q.x,q.y,16)&&
      ![p,p2,...E,...sites].some(e=>e?.alive&&e!==t&&dist(q,e)<(e.k<0?65:32))){
      sites.push(Object.assign(tank(q.x,q.y,25),{mini:true,speed:74,cool:2}));
      if(sites.length===2)break;
    }
  }
  // A corner or a nearby player can block the first ring. Use the nearest free
  // connected grid centers, never put a child on a player or inside a wall.
  if(sites.length<2){
    const cells=Array.from({length:135},(_,i)=>({x:50+i%15*50,y:50+Math.floor(i/15)*50}));
    for(const q of cells.sort((a,b)=>dist(a,t)-dist(b,t))){
      if(blocked(q.x,q.y,16)||[p,p2,...E,...sites].some(e=>e?.alive&&dist(q,e)<(e.k<0?95:32)))continue;
      sites.push(Object.assign(tank(q.x,q.y,25),{mini:true,speed:74,cool:2}));
      if(sites.length===2)break;
    }
  }
  E.push(...sites);
}

function abilityArt(t,g){
  g.save();
  if(t.jammedUntil>clock){
    g.fillStyle='#ca5094';g.fillRect(-15,-23,30,4);
  }
  if(t.k>=14||t.gem!=null){
    if(t.k===18&&t.exposed){
      g.save();g.rotate(t.t);g.strokeStyle='#ffab64';g.lineWidth=2;
      g.strokeRect(-8,-8,16,16);g.restore();
    }
    if(t.mark){
      g.beginPath();g.arc(t.mark.x-t.x,t.mark.y-t.y,42,0,7);
      g.fillStyle='#ec371636';g.fill();g.strokeStyle='#ab3212';g.stroke();
    }else if(t.warning>0||t.beam>0){
      g.rotate(t.sight);g.strokeStyle=t.beam>0?'#ff331b':'#b1281b';
      g.lineWidth=t.beam>0?6:2;
      if(!t.beam)g.setLineDash([6,5]);
      g.beginPath();g.moveTo(25,0);g.lineTo(t.k===20?150:beamRange(t),0);g.stroke();
      if(t.k===19){
        g.fillStyle='#ffe340';g.beginPath();g.arc(30,0,8,0,7);g.fill();
      }
    }
  }
  g.restore();
}
