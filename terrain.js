// Pre-render four grain variations per material. The top face follows the collision box.
const terrain = (() => {
  const tiles = new Map();
  function tile(kind, seed) {
    const canvas = document.createElement('canvas');
    canvas.width=canvas.height=64;
    const ctx=canvas.getContext('2d');
    ctx.translate(6,6);
    const random=()=> (seed=seed*16807%2147483647)/2147483647;
    const cork=kind==='soft', pit=kind==='hole';
    function face(inset,y,colors) {
      const gradient=ctx.createLinearGradient(0,y,18,y+46);
      colors.forEach((color,i)=>gradient.addColorStop(i/(colors.length-1),color));
      ctx.fillStyle=gradient;
      ctx.beginPath();
      ctx.roundRect(inset,y,50-2*inset,50-2*inset,5);
      ctx.fill();
    }
    if (pit) {
      face(0,0,['#60341e','#b97036','#ffdda0']);
      face(3,2,['#210e06','#351707','#82441f']);
      face(6,4,['#100706','#291208','#48220d']);
      return canvas;
    }
    ctx.shadowColor='#39180499';
    ctx.shadowOffsetY=3;
    ctx.shadowBlur=5;
    face(0,4,cork?['#55230d','#2b1107']:['#ba7234','#81421a']);
    ctx.shadowColor='transparent';
    face(0,0,cork?['#c7834a','#50220e']:['#fff1bc','#ffc47b','#9c551f']);
    face(1,1,cork?['#813e1e','#4e200d']:['#ffdf9d','#f2b56b','#e1984c']);
    ctx.clip();
    if (cork) {
      const colors=['#3c180c','#b96936','#8f4420','#55220c','#713115','#a45125'];
      for(let i=0;i<410;i++){
        const x=random()*50,y=random()*50,r=1+random()*2;
        ctx.fillStyle=colors[Math.floor(random()*colors.length)];
        ctx.beginPath();
        ctx.moveTo(x-r,y);ctx.lineTo(x,y-r);ctx.lineTo(x+r,y-r*.3);ctx.lineTo(x+r*.4,y+r);
        ctx.fill();
        ctx.fillStyle='#ffd39966';ctx.fillRect(x,y-r,r,.6);
      }
    } else {
      if(seed%2){ctx.translate(50,0);ctx.rotate(Math.PI/2)}
      for(let i=0;i<65;i++){
        const y=random()*50, bend=random()*7;
        ctx.strokeStyle=i%2?'#a3561b38':'#fff3b84d';
        ctx.lineWidth=.3+random()*.7;
        ctx.beginPath();ctx.moveTo(0,y);
        ctx.bezierCurveTo(18,y-bend,30,y+bend,50,y-2);ctx.stroke();
      }
    }
    return canvas;
  }
  return (g,walls)=>{
    for(const {x,y,kind,variant,open,origin} of walls){
      if(open)continue;
      const seed=variant ?? 1+((x*3+(kind==='slide'?(origin??y):y)*7)/50%4);
      const key=kind+seed;
      if(!tiles.has(key))tiles.set(key,tile(kind,seed));
      g.drawImage(tiles.get(key),x-6,y-6);
    }
  };
})();

// Keep the inner faces at world x=12/788 and y=12/488, including the corners.
const board = (() => {
  const canvas=document.createElement('canvas');
  canvas.width=852;
  canvas.height=552;
  const ctx=canvas.getContext('2d');
  ctx.fillStyle='#e1bf8e';
  ctx.fillRect(0,0,852,552);
  for(let i=0;i<1150;i++){
    const y=i*.48,x=i*137%1050-220;
    ctx.strokeStyle=i%3?'#8e542012':'#fff6cb42';
    ctx.lineWidth=.4+(i%7)*.14;
    ctx.beginPath();ctx.moveTo(x,y);
    ctx.bezierCurveTo(x+120,y+6*Math.sin(i*.03),x+210,y-4,x+340,y);
    ctx.stroke();
  }
  function block(x,y,w,h,i){
    ctx.save();
    ctx.translate(x,y);
    ctx.scale(w/50,h/54);
    terrain(ctx,[{x:0,y:0,kind:'wood',variant:i%4+1}]);
    ctx.fillStyle=['#74350840','#4d230d75','#fff5b218','#75301a24','#542c1580'][i%5];
    ctx.beginPath();ctx.roundRect(0,0,50,53,5);ctx.fill();
    ctx.restore();
  }
  for(const y of [0,514]){
    block(0,y,38,38,1);
    block(814,y,38,38,4);
    for(let i=0;i<20;i++)block(38+38.8*i,y,38.8,38,i+(y?3:0));
  }
  for(const x of [0,814]){
    for(let i=0;i<12;i++)block(x,38+i*476/12,38,476/12,i+(x?2:0));
  }
  return canvas;
})();
