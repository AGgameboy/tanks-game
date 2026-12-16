'use strict';

const garage = (() => {
  const parts = [
    ['移動速度 +3', 4, 7], ['弾速 +5', 4, 7], ['同時弾数 +1', 9, 3],
    ['装填時間 −0.03秒', 5, 3], ['地雷数 +1', 8, 3],
    ['地雷設置間隔 −0.1秒', 4, 4], ['爆破半径 +5（自爆にも適用）', 5, 4]
  ];
  const shells = [
    ['通常', '反射1回', 0], ['高速', '速度+70・反射なし', 6],
    ['多重反射', '反射3回・速度−25', 7], ['貫通', '車両を1台貫通・同時弾数−2', 9],
    ['炸裂', '着弾半径45・自爆あり・反射なし・同時弾数−2', 10]
  ];
  const unlocked = progress => progress.best >= 24 || progress.legacy >= 24;
  const spent = (base,n) => base*n*(n+1)/2;
  // Direct 2.4 imports retain their original flat-price receipts. Only subsequent
  // levels use the progressive tariff, and resetting removes the receipts too.
  const receipt=(cost,n,old)=>spent(cost,n)-spent(cost,old)+cost*old;
  function normalize(best, raw) {
    const state = {version:2, levels:parts.map(()=>0), shells:[0], active:0};
    if (raw?.version !== 2 || best < 24) return state;
    let budget = best;
    parts.forEach(([,cost,max],i) => {
      const value = raw.levels?.[i];
      const old=Number.isInteger(raw.flat?.[i])&&raw.flat[i]>0&&raw.flat[i]<=value?raw.flat[i]:0;
      if (Number.isInteger(value) && value>0 && value<=max && receipt(cost,value,old)<=budget) {
        state.levels[i] = value;
        if(old)(state.flat??=parts.map(()=>0))[i]=old;
        budget -= receipt(cost,value,old);
      }
    });
    shells.forEach(([, ,cost],i) => {
      if (i && Array.isArray(raw.shells) && raw.shells.includes(i) && cost<=budget) {
        state.shells.push(i);
        budget -= cost;
      }
    });
    if (state.shells.includes(raw.active)) state.active = raw.active;
    return state;
  }
  function refund(g) {
    return g.levels.reduce((sum,v,i)=>sum+receipt(parts[i][1],v,g.flat?.[i]||0),0);
  }
  function available({best,legacy=0,garage:g}) {
    return earnedPT({best,legacy}) - refund(g)
      - g.shells.reduce((sum,i)=>sum+shells[i][2],0);
  }
  function upgradeOffer(progress,i) {
    const level=progress.garage.levels[i];
    const [,base,max]=parts[i];
    const price=base*(level+1);
    const full=level>=max;
    const shortage=Math.max(0,price-available(progress));
    return {price,full,shortage,disabled:full||shortage>0||!unlocked(progress)};
  }
  function change(progress,action,i) {
    if (!unlocked(progress) || !Number.isInteger(i)) return false;
    const g = progress.garage;
    if (action==='part' && parts[i] && !upgradeOffer(progress,i).disabled) {
      g.levels[i]++;
      return true;
    }
    if (action!=='shell' || !shells[i] || g.active===i) return false;
    if (!g.shells.includes(i)) {
      if (available(progress)<shells[i][2]) return false;
      g.shells.push(i);
    }
    g.active=i;
    return true;
  }
  function stats(raw) {
    const {levels:[drive,velocity,ammo,reload,mines,interval,radius],active} = normalize(300,raw);
    return {speed:125+3*drive, bullet:175+5*velocity+(active===1?70:active===2?-25:0),
      max:5+ammo-(active>=3?2:0), bounce:[1,0,3,1,0][active], shell:active,
      reload:.16-.03*reload, mineLimit:2+mines, interval:.55-.1*interval, radius:65+5*radius};
  }
  function render(list,balance,progress,act) {
    const g=progress.garage, coins=available(progress);
    balance.textContent='残高 '+coins+' PT ｜ 装備中 '+shells[g.active][0];
    list.replaceChildren();
    function row(label,button,disabled,action,i) {
      const section=document.createElement('section'), b=document.createElement('button');
      b.textContent=button;
      b.disabled=disabled;
      b.onclick=()=>act(action,i);
      section.dataset.group=action;section.append(label+' ',b);
      list.append(section);
    }
    parts.forEach(([label,,max],i)=>{
      const level=g.levels[i];
      const {price,full,shortage,disabled}=upgradeOffer(progress,i);
      const button=full?'MAX':shortage?price+' PT（あと'+shortage+' PT）':'強化 '+price+' PT';
      row(label,button,disabled,'part',i);
      const section=list.lastElementChild, meter=document.createElement('div');
      meter.className='meter';
      meter.setAttribute('role','meter');
      meter.setAttribute('aria-label',label);
      meter.setAttribute('aria-valuenow',level);
      meter.setAttribute('aria-valuemax',max);
      for(let j=0;j<max;j++){
        const bar=document.createElement('i');
        if(j<level)bar.className='on';
        meter.append(bar);
      }
      if(full)section.classList.add('full');
      section.append(meter);
    });
    shells.forEach(([name,desc,cost],i)=>{
      const owned=g.shells.includes(i);
      row(name+' ｜ '+desc,g.active===i?'装備中':owned?'装備':'購入・装備 '+cost+' PT',
        !unlocked(progress)||g.active===i||(!owned&&coins<cost),'shell',i);
    });
  }
  return {parts,shells,normalize,refund,available,unlocked,change,stats,render,loadout:progress=>progress.garage};
})();
