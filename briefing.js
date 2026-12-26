'use strict';

const guideData=[
  ['木製砲台','固定位置から単発射撃','遮蔽物から側面へ回る'],
  ['灰色巡回','低速で追跡','角で待ち受ける'],
  ['高速砲','高速弾を直射','横移動して避ける'],
  ['反射砲台','外周への跳弾を狙う','内壁を挟む'],
  ['紫機動','素早く移動し弾を避ける','退路に地雷を置く'],
  ['黄土工兵','距離を取りつつ地雷を設置','遠くから地雷を撃つ'],
  ['赤追撃','多重反射と短い射撃間隔','広い場所に誘う'],
  ['白迷彩','周期的に姿が消える','発射光を追う'],
  ['黒精鋭','高速移動・反射弾・地雷','狭い通路で迎撃'],
  ['紫二連装','左右の砲口から同時発射','長い距離で弾間を抜ける'],
  ['橙狙撃','予告線上の壁・弾・車両を貫通','線に直角に退避'],
  ['地雷車','近距離で地雷を置く','追わずに射撃'],
  ['青灰重装甲','耐久2・扇状の散弾','距離を取り二度当てる'],
  ['司令車','装甲半減で攻撃パターン変化','扇状射撃の隙を狙う'],
  ['追従','1.25秒だけ緩く追尾','壁の裏へ誘導'],
  ['三式','前方3方向に分裂','分裂前の親弾を撃つ'],
  ['クラスター','全周8方向に分裂','親弾を迎撃し距離を保つ'],
  ['ビーム','予告後に固定照射','木壁の裏へ退避'],
  ['特殊装甲','敵の攻撃のみ有効','敵弾を誘導。単独時または12秒で解除'],
  ['不可視弾','発光・音・予告線の後に透明弾','射線を横切らず離脱'],
  ['棘突撃','正面防御と直線突撃','側背面か地雷で攻撃'],
  ['高機動散弾','高速移動・扇状射撃','遮蔽から長距離で迎撃'],
  ['反射装甲','正面の直撃弾を反射','背面や爆風を狙う'],
  ['迎撃','近くの自機弾を1発迎撃','3秒以内に追撃'],
  ['迫撃砲','着弾円に遅延爆発','赤い円の外へ移動'],
  ['分裂','撃破されると小型2機に分裂','分裂後の射撃前に倒す'],
  ['妨害','近距離の射線内で装填時間が一時1.5倍','距離を取り遮蔽を使う'],
  ['修復','近い味方を1段階回復・最大2回','先に撃破する']
];
let preparing=false,lockedIn=false,guestReady=false,guestGear=null,roundId=0,guestStyle=null;
function registerEncounter(){
  const profile=loadSolo();
  const next=[...new Set([...profile.seen,...E.map(e=>e.k)])];
  const gemSeen=profile.gemSeen;
  const discovered=E.some(e=>e.gem!=null)&&!gemSeen.includes(stage);
  if(discovered)gemSeen.push(stage);
  if(discovered||next.length!==profile.seen.length)writeSolo({...profile,seen:next,gemSeen});
}
function icon(k,gem){
  const c=document.createElement('canvas');
  c.width=76;c.height=76;
  const ctx=c.getContext('2d');
  // Reuse the battle renderer without advancing AI or consuming randomness.
  drawTank({x:36,y:43,k,gem,color:types[k][0],a:0,t:0,alive:true,flash:0},ctx,true);
  return c;
}
function card(k,label,known=true,gem){
  const node=document.createElement('article');
  if(known)node.append(icon(k,gem));
  const text=document.createElement('div');
  const title=document.createElement('strong');
  title.textContent=known?(gems.specs[gem]?.name??guideData[k][0]):'未遭遇';
  const info=document.createElement('small');info.textContent=label;
  text.append(title,info);node.append(text);
  return node;
}
function showGuide(){
  const seen=loadSolo().seen;
  $('registered').textContent='登録 '+seen.length+' / 28';
  $('entries').replaceChildren(...guideData.map(([,ability,weakness],k)=>{
    const [,speed,bullet,bounce,max]=types[k];
    const known=seen.includes(k);
    const node=card(k,'No.'+String(k+1).padStart(2,'0'),known);
    if(known){
      const line=document.createElement('p');
      line.textContent='基礎速度 '+speed+'　弾速 '+bullet+'　反射 '+bounce+'　同時 '+max;
      const detail=document.createElement('p');detail.textContent=ability+'。'+weakness;
      node.lastChild.append(line,detail);
    }
    return node;
  }));
  const found=loadSolo().gemSeen;
  $('gem-entries').replaceChildren(...gems.specs.map((s,i)=>{
    const known=found.includes(s.stage);
    return card(13,'STAGE '+s.stage+(known?' · '+s.label+' · '+(i>=7?'合計':'')+'HP '+s.hp:''),known,i);
  }));
  $('codex').showModal();
}
function renderPreparation(){
  const profile=loadSolo();
  points=garage.available(profile);
  hud();
  $('prep-stage').textContent='STAGE '+stage;
  $('prep-balance').textContent=garage.available(profile)+' PT';
  const roster=missionMaps[stage-1].enemies;
  const counts=new Map();
  for(const [,,k] of mode==='solo'?roster.slice(0,-2):roster)counts.set(k,(counts.get(k)||0)+1);
  $('lineup').replaceChildren(...Array.from(counts,([k,n])=>{
    if(k!==13)return card(k,n+'機');
    const node=card(k,n+'機',true,gems.index(stage));
    if(stage===200){
      const canvas=node.firstChild;
      canvas.width=152;canvas.height=152;
      const ctx=canvas.getContext('2d');
      for(let j=0;j<3;j++)ctx.drawImage(icon(k,7+j),j===0?38:(j-1)*76,j===0?0:76);
      node.querySelector('strong').textContent='ダイヤモンド';
      canvas.setAttribute('aria-label','ダイヤモンド I・II・III');
    }
    return node;
  }));
  $('enemy-total').textContent=(roster.length-(mode==='solo'?2:0))+'機';
  $('brief').toggleAttribute('data-dense',counts.size>4);
  garage.shells.forEach(([name],i)=>{
    const button=$('equipment').children[i];
    const owned=profile.garage.shells.includes(i);
    const active=i===profile.garage.active;
    button.disabled=lockedIn||!owned;
    button.dataset.owned=String(owned);
    button.setAttribute('aria-pressed',String(active));
    button.querySelector('small').textContent=active?'✓ 装備中':owned?'選択可':'未購入';
  });
  $('upgrade').disabled=lockedIn;
  $('upgrade').textContent=garage.unlocked(profile)?'自機強化':'自機強化・外装';
  $('deploy').disabled=lockedIn;
  $('deploy').textContent=lockedIn?'相手の準備を待っています':mode==='solo'?'BATTLE START':'準備完了';
}
function openPreparation(){
  gameAudio.setTrack('prep');
  gems.reset();
  running=false;preparing=true;lockedIn=false;guestReady=false;guestGear=null;guestStyle=null;
  resetControls();updatePauseButton();renderPreparation();
  if(!$('brief').open){
    $('brief').showModal();
    $('prep-title').focus({preventScroll:true});
  }
  $('brief').scrollTop=0;
}
function begin(){
  if(mode==='guest')return;
  roundId++;
  openPreparation();
  if(mode==='host')sendBrief();
}
function closePreparation(){
  preparing=false;lockedIn=false;
  $('brief').close();
}
function sendBrief(){
  send({kind:'prepare',roundId,stage,lives});
}
function tryDeploy(){
  if(!preparing||!lockedIn||mode==='guest'||(mode==='host'&&!guestReady))return;
  closePreparation();
  startBattle();
  if(mode==='host')sendState();
}
function handlePreparation(d){
  if(d.kind==='gemImpact'){
    if(mode==='guest'&&!preparing)gems.impact(d);
    return true;
  }
  if(d.kind==='prepare'&&mode==='guest'){
    if(d.roundId>roundId){
      roundId=d.roundId;stage=d.stage;lives=d.lives;
      openPreparation();
    }
    return true;
  }
  if(d.kind==='ready'&&mode==='host'&&preparing&&d.roundId===roundId&&!guestReady){
    guestGear=d.gear;guestStyle=validStyle(d.style,d.rank);guestReady=true;tryDeploy();return true;
  }
  return false;
}
function leavePreparation(title){
  if(!preparing||running||!$('brief').open)return;
  returnTitle(title);
}
function returnTitle(title='TANKS!'){
  battleResults.reset();
  running=false;
  if(preparing)closePreparation();
  for(const dialog of document.querySelectorAll('dialog[open]'))dialog.close();
  gameAudio.pause(false);
  keys={};gems.reset();resetTankMotion();
  resetControls();
  releaseLandscape();
  // Invalidate late peer callbacks before closing the transport.
  const connection=conn, session=peer;
  conn=peer=null;
  mode='solo';playMode='campaign';wave=1;roundId=0;
  guestReady=false;guestGear=null;guestStyle=null;remote={};received=netTick=0;
  for(const name in tankSounds)tankSounds[name]=heardTankSounds[name]=0;
  if(connection||session)setTimeout(()=>{
    try{connection?.close?.()}catch{}
    try{session?.destroy?.()}catch{}
  },0);
  screenState=null;renderLifeRecovery();
  clearTimeout(rewardTimer);$('reward').hidden=true;
  $('heading').textContent=title;
  $('exit').style.display='none';
  $('start').style.display='';
  $('start').onclick=begin;
  $('online').style.display='';
  $('overlay').style.display='grid';
  for(const id of ['extras','title-settings'])$(id).hidden=false;
  gameAudio.movement(0);gameAudio.setTrack('home');
  updatePauseButton();renderSoloTitle();
  $('overlay').scrollTop=0;
}

function installBriefing(){
  const title=$('heading').textContent;
  $('brief').querySelector('.back').onclick=()=>leavePreparation(title);
  $('guide').onclick=showGuide;
  $('brief').oncancel=e=>e.preventDefault();
  garage.shells.forEach(([name],id)=>{
    const button=document.createElement('button');
    button.append(name+"弾",document.createElement('small'));
    button.onclick=()=>{
      if(!preparing||lockedIn||running||button.disabled)return;
      const profile=loadSolo();
      if(!profile.garage.shells.includes(id)||!garage.change(profile,'shell',id))return;
      if(writeSolo(profile))renderPreparation();
    };
    $('equipment').append(button);
  });
  // Suppress the click Safari may synthesize at the end of a drag.
  const panel=$('brief');
  let touch=null,dragged=false;
  panel.addEventListener('pointerdown',e=>{
    if(e.isPrimary){touch={id:e.pointerId,x:e.clientX,y:e.clientY};dragged=false}
    else dragged=true;
  });
  panel.addEventListener('pointermove',e=>{
    if(touch?.id===e.pointerId&&!e.target.closest('.back')&&Math.hypot(e.clientX-touch.x,e.clientY-touch.y)>10)dragged=true;
  });
  panel.addEventListener('pointercancel',()=>{dragged=true;touch=null});
  panel.addEventListener('click',e=>{
    if(dragged&&e.detail>0){e.preventDefault();e.stopImmediatePropagation()}
    touch=null;dragged=false;
  },true);
  $('upgrade').onclick=()=>{
    if(!preparing||lockedIn||running)return;
    renderGarage();$('garage-dialog').showModal();$('garage-dialog').scrollTop=0;
  };
  $('deploy').onclick=()=>{
    if(!preparing||lockedIn||running)return;
    lockedIn=true;renderPreparation();
    if(mode==='guest')send({kind:'ready',roundId,gear:garage.loadout(loadSolo()),style:loadSolo().style,rank:accessRank(loadSolo())});
    tryDeploy();
  };
}
