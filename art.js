'use strict';

// Keep the original four save indices. Body and barrel are appended.
// Each choice stores the required first-clear milestone, never a PT price.
const finishes=[
  ['color','塗装',[['#397bb5','青',0],['#238867','翡翠',5],['#773e3a','赤銅',125],['#39475e','紺',200],['#a28a57','砂色',300]]],
  ['camo','迷彩',[['solid','無地',0],['forest','森林',25]]],
  ['turret','砲塔',[['round','丸型',0],['square','角型',50],['angle','傾斜型',125],['oct','八角型',225]]],
  ['track','履帯',[['black','黒鉄',0],['brass','真鍮',100]]],
  ['body','車体',[['standard','標準',0],['light','軽装',75],['armor','装甲',150]]],
  ['barrel','砲身',[['standard','標準',0],['short','短型',125],['long','長型',175],['wide','太型',200]]]
];
function validStyle(raw,best){
  return finishes.map(([, ,choices],i)=>{
    const n=Array.isArray(raw)?raw[i]:0;
    return Number.isInteger(n)&&n>=0&&n<choices.length&&best>=choices[n][2]?n:0;
  });
}
function paint(t,style){
  // Keep the legacy co-op packet shape for standard hulls and barrels.
  t.style=style[4]||style[5]?style:style.slice(0,4);
  if(style[0])t.color=finishes[0][2][style[0]][0];
}

// Geometry from review250/tank-art-prototype.html. Canvas state only.
const drawGeometry=(()=>{
const dark='#302e2a', edge='#282722', metal='#55534c', glow='#e4d5ae';
const box=(g,x,y,w,h,fill,stroke=edge,r=0)=>{g.fillStyle=fill;g.strokeStyle=stroke;g.lineWidth=1.3;g.beginPath();g.roundRect(x,y,w,h,r);g.fill();if(stroke)g.stroke()};
const poly=(g,p,fill,stroke=edge)=>{g.fillStyle=fill;g.strokeStyle=stroke;g.lineWidth=1.3;g.beginPath();p.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));g.closePath();g.fill();if(stroke)g.stroke()};
const disk=(g,x,y,r,fill,stroke=edge)=>{g.fillStyle=fill;g.strokeStyle=stroke;g.lineWidth=1.3;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill();if(stroke)g.stroke()};
function barrel(g,length,w,c,y=0,angle=0,start=3){g.save();g.rotate(angle);box(g,start,y-w/2,length-start,w,c,edge,.6);g.restore()}
function turret(g,shape,c){if(shape==='round')disk(g,0,0,9,c);
 else if(shape==='angle')poly(g,[[-9,-7],[3,-9],[9,-4],[9,4],[3,9],[-9,7]],c);
 else if(shape==='oct')poly(g,[[-7,-9],[7,-9],[10,-5],[10,5],[7,9],[-7,9],[-10,5],[-10,-5]],c);
 else box(g,-9,-8,18,16,c,edge,shape==='square'?1:3)}
function render(g,x,y,k,scale,a,t,c,style={}){
 g.save();g.translate(x,y);g.scale(scale,scale);
 const slender=[2,4,21].includes(k)||k<0&&style.body==='light';
 const width=slender?12:15;
 g.save();g.rotate(a);g.fillStyle='#0002';g.fillRect(-15,-11,35,28);
 for(const y of [-width,width-5]){box(g,-17,y,34,6,style.track==='brass'?'#926525':dark,edge,1);for(let xx=-14;xx<17;xx+=5)box(g,xx,y+1,3.5,4,style.track==='brass'?'#b58a45':metal,null,.4)}
 if(slender)poly(g,[[-15,-8],[10,-8],[15,-5],[15,5],[10,8],[-15,8]],c);
 else if(k<0&&style.body==='armor'||[8,12,13,18,22].includes(k))poly(g,[[-15,-10],[11,-10],[16,-6],[16,6],[11,10],[-15,10]],c);
 else box(g,-15,-10,30,20,c,edge,1.2);
 box(g,-13,-9,22,2,'#ffffff35',null);
 if(k===7||k<0&&style.camo==='forest'){g.fillStyle='#24352b70';for(let j=-12;j<10;j+=9)g.fillRect(j,j%7-2,5,6)}
 if(k===5||k===11){for(let j=-6;j<=6;j+=6)disk(g,-11,j,2.6,k===5?metal:'#393e30')}
 if([8,12,13,18].includes(k)){for(const yy of [-9,6])box(g,-13,yy,25,3,metal,edge,.5)}
 if(k===18){box(g,-15,-10,3,20,glow);box(g,12,-10,3,20,glow)}
 if(k===22)poly(g,[[12,-11],[18,-7],[18,7],[12,11]],'#d3b46d');
 if(k===20){for(const yy of [-6,6])poly(g,[[13,yy-4],[25,yy],[13,yy+4]],'#ae4b36')}
 if(k===25){box(g,-15,-9,12,18,c);box(g,0,-9,15,18,c);box(g,-3,-8,3,16,dark,null)}
 if(k===26){box(g,-14,-7,6,14,metal);box(g,-17,-.9,9,1.6,dark);disk(g,-17,0,2,'#d1b0d4')}
 if(k===27){box(g,-14,-7,9,14,'#e7ded0');box(g,-12,-4,5,8,'#497f73');box(g,-11,-9,3,2,metal)}
 g.restore();
 g.save();g.rotate(t);
 const single=(len=26,w=6)=>barrel(g,len,w,c);
 switch(k){
 case 0:single(23,7);box(g,-10,-9,20,18,c);break;
 case 1:single();turret(g,'square',c);break;
 case 2:single(28,4);turret(g,'angle',c);break;
 case 3:single(25,7);turret(g,'oct',c);box(g,7,-8,3,16,glow);break;
 case 4:single(25,5);turret(g,'angle',c);break;
 case 5:single(24,5);turret(g,'round',c);break;
 case 6:single(27,8);turret(g,'oct',c);break;
 case 7:single(25,5);turret(g,'round',c);box(g,-6,-4,8,3,'#6b7770',null);break;
 case 8:single(28,6);turret(g,'oct',c);box(g,-6,-5,12,10,'#565550');break;
 case 9:for(const yy of [-5,5])barrel(g,27,5,c,yy);turret(g,'square',c);break;
 case 10:single(35,4);turret(g,'angle',c);box(g,18,-3,5,6,metal);break;
 case 11:single(22,5);turret(g,'square',c);break;
 case 12:for(const angle of [-.26,.26])barrel(g,27,6,c,0,angle);turret(g,'oct',c);break;
 case 13:for(const yy of [-5,5])barrel(g,26,7,c,yy);turret(g,'square',c);box(g,-7,-6,14,12,'#a95040');break;
 case 14:for(const yy of [-5,5]){barrel(g,25,7,c,yy);box(g,22,yy-3,3,6,metal)}turret(g,'square',c);break;
 case 15:for(const yy of [-6,0,6])barrel(g,25,4,c,yy);turret(g,'square',c);break;
 case 16:barrel(g,22,12,c);turret(g,'round',c);box(g,17,-6,6,12,metal);for(let yy=-3;yy<=3;yy+=3)disk(g,20,yy,1,dark,null);break;
 case 17:barrel(g,26,9,c);turret(g,'square',c);box(g,22,-7,6,14,metal);box(g,25,-4,2,8,'#aabfca',null);break;
 case 18:single(24,5);turret(g,'oct',c);box(g,-6,-5,12,10,'#75a7a5');break;
 case 19:single(25,5);turret(g,'angle',c);box(g,17,-5,9,10,'#4c3e5c');break;
 case 20:turret(g,'square',c);break;
 case 21:for(const angle of [-.36,0,.36])barrel(g,25,4,c,0,angle);turret(g,'angle',c);break;
 case 22:single(24,5);turret(g,'oct',c);break;
 case 23:single(22,5);turret(g,'round',c);for(const yy of [-8,8])disk(g,3,yy,3,'#b5c69d');break;
 case 24:barrel(g,19,12,c);turret(g,'square',c);box(g,14,-7,7,14,metal,edge,1);box(g,17,-4,3,8,dark,null);break;
 case 25:single(25,5);turret(g,'square',c);box(g,-2,-7,2,14,dark,null);break;
 case 26:single(25,5);turret(g,'round',c);box(g,-9,-3,4,6,'#cf9dbb');break;
 case 27:single(25,5);box(g,-3,-7,13,14,c,edge,2);break;
 default:single(style.barrel==='long'?29:style.barrel==='short'?22:26,style.barrel==='wide'?8:5);turret(g,style.turret||'round',c);
 }
 g.restore();g.restore();
}
return render;
})();

function drawTank(t,g=battleContext,preview=false){
  if(!preview&&!tankVisible(t))return;
  if(t.gem!=null)return gems.draw(t,g,preview);
  let style;
  if(t.k<0){
    style={};
    finishes.forEach(([key,,values],i)=>style[key]=values[t.style?.[i]??0]?.[0]);
  }
  g.save();
  if(t.mini){g.translate(t.x,t.y);g.scale(.72,.72);g.translate(-t.x,-t.y)}
  drawGeometry(g,t.x,t.y,t.k,1,t.a,t.t,t.color,style);
  if(t.flash>0){
    g.save();g.translate(t.x,t.y);g.rotate(t.t);g.fillStyle='#fff1a4';
    const flash=(x,y,r)=>{g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill()};
    if(t.k===9)for(const y of [-5,5])flash(29,y,4);
    else if(t.k===12)for(const a of [-.26,.26])flash(29*Math.cos(a),29*Math.sin(a),4);
    else flash(t.k===10?37:31,0,6);
    g.restore();
  }
  tankDetails(t,g);
  g.restore();
}

function installFitting(){
  const dialog=$('fitting'), canvas=$('paint-preview'), ctx=canvas.getContext('2d');
  let draft, saved, slot;
  function preview(){
    const locked=[];
    for(const section of $('styles').children){
      const i=Number(section.dataset.index);
      const [,name,values]=finishes[i], goal=values[draft[i]][2];
      if(accessRank(saved)<goal)locked.push(name+' '+legacyStage(goal)+'面');
      markChoice(section,draft[i]);
      for(const b of section.querySelectorAll('button')){
        const n=Number(b.value);
        b.lastChild.textContent=saved.style[i]===n?'装備中':b.dataset.locked==='true'?values[n][2]+'面で解放':'解放済み';
      }
    }
    const equipped=draft.every((v,i)=>v===saved.style[i]);
    $('fit-state').textContent=locked.length?'解放条件　'+locked.join('・'):equipped?'装備中':'試着中';
    $('equip').disabled=equipped||!!locked.length;
    ctx.clearRect(0,0,canvas.width,canvas.height);
    const sample={k:-1,x:0,y:0,a:-.22,t:-.52,color:'#397bb5',alive:true};
    paint(sample,draft);
    ctx.save();ctx.translate(176,137);ctx.scale(5,5);
    drawTank(sample,ctx,true);ctx.restore();
    canvas.setAttribute('aria-label',finishes.map(([,name,values],i)=>name+values[draft[i]][1]).join('、'));
  }
  $('customize').onclick=()=>{
    if(running||lockedIn||!$('garage-dialog').open)return;
    saved=loadSolo();slot=player;draft=saved.style.slice();
    $('styles').replaceChildren();
    for(const i of [4,2,5,3,0,1]){
      const [key,name,values]=finishes[i];
      const row=document.createElement('section'), title=document.createElement('strong');
      row.dataset.index=i;row.dataset.part=key;title.textContent=name;
      const group=document.createElement('div');
      group.className='choices';group.setAttribute('role','group');group.setAttribute('aria-label',name);
      values.forEach(([id,label,goal],n)=>{
        const b=document.createElement('button');
        b.value=n;b.dataset.locked=String(accessRank(saved)<goal);
        if(key==='color'){
          const swatch=document.createElement('i');swatch.style.background=id;b.append(swatch);
        }
        b.append(label,document.createElement('small'));
        b.onclick=()=>{draft[i]=n;preview()};
        group.append(b);
      });
      row.append(title,group);$('styles').append(row);
    }
    preview();dialog.showModal();$('styles').scrollTop=0;
  };
  $('equip').onclick=()=>{
    if(!dialog.open||running||lockedIn||slot!==player)return;
    const next=loadSolo();
    const style=validStyle(draft,accessRank(next));
    if(style.some((v,i)=>v!==draft[i]))return;
    next.style=style;
    if(!writeSolo(next)){$('fit-state').textContent='保存できませんでした';return}
    saved=next;preview();if(preparing)renderPreparation();else if(!screenState)renderSoloTitle();
  };
}
