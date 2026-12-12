// Each two-digit point is a bend (column, row). Spaces lift the pen.
// Keep the perimeter clear so both ends of each silhouette can be flanked.
const outlines = [
  // Long faces and hooks
  '3133', '214143', '223233 5161', '124243', '212343 5161',
  '3151 3252', '132321',
  '313353 5161', '1151 324243', '2123 425253',
  // Forks and ledges
  '1252 3233', '3133 3252', '11212242 5363', '21414262 3343', '13333252',
  '315153 4252', '212343 415152', '1141 323363', '21313252 4353', '2122 1242 516163',
  // Concave faces and offset cover
  '41212343', '31515333 1222', '113132 435352', '13232242 516162',
  '2123 2252 5153', '11414363 2232', '3141425253 1323', '21225251 3343',
  '112123 42525363', '31515262 122223',
  // Broad banks through the middle of the campaign
  '2131323353 5161', '113133 4262', '13333151 5253', '21313252 5262 4243',
  '3133 1232 516163', '1121225253', '212343 323151', '1141 22424363',
  '132321 32425251', '214143 4262 1222',
  // Staggered corners
  '113132424363', '21225253 3141 1323', '1323225251 4353', '12222141 536361',
  '11212343 325251', '213133 3262 5152', '12424161 2333 5253',
  '2131325262 1343 4243', '1131 2122525363 1323', '132322424151 536362',
  // Wide sweeps with a second line of cover
  '11313353 4252', '21414353 1222', '12223233 516163', '12424353 3141',
  '11212343 4161', '315153 122232', '13232141 5262', '1131335363 4151',
  '115152 223233', '212333 42525363',
  // Side banks and forks
  '125253 3233 3141', '113133 3262', '1121224243 5161', '21414262 3242 2333',
  '1333325251 6163', '315153 2252 1323', '212353 415152 1222', '114142 22323363',
  '21313252 435363 1113', '2122 1252 516163 2333',
  // Recesses and switchbacks
  '51212343 3242', '31515323 1222 6162', '11313242 43535262',
  '1323224241 516162', '112123 2252 515363', '11414363 223233',
  '314142525363 132321', '2122525161 2333', '11212333 42525363 3141',
  '3151526263 12222333',
  // Split sight lines
  '2131323353 516162 1112', '11313343 4161 5262', '1333315161 525363',
  '21313262 4243 1113', '313353 1232 516162',
  '1121225253 3141 1323', '21234353 323151 6162', '114142 22323353 5262',
  '13232131 32425251 6163', '21414353 4262 122223',
  // Final open arenas
  '113132424363 2122 5161', '21225253 3151 132333', '1323225251 435363 3141',
  '12222141 536361 3233', '11212343 32525161 6263', '21313343 3262 5152 1213',
  '12424161 132333 525363', '21313262 1343 4243 5152',
  '1131 2122525363 1323 4142', '13232242415161 536362 1121'
];

function buildMission(index) {
  const stage = index+1;
  const reverse = stage > 50;
  const outline = outlines[index];
  // Shift individual bends on the return pass, changing the bank angles.
  function point(code) {
    const col=Number(code[0]), row=Number(code[1]);
    const x=50+100*col, y=50+100*row;
    return reverse ? [800-x+(col%2?10:-10),500-y+(row===2?10:-10)] : [x,y];
  }
  const walls=[];
  for(const stroke of outline.split(' ')){
    const points=stroke.match(/../g).map(point);
    for(let i=1;i<points.length;i++){
      const [x,y]=points[i-1], [u,v]=points[i];
      const length=Math.abs(u-x)+Math.abs(v-y);
      const breach=stage>5 && length<=120 && (walls.length+stage)%3===0;
      walls.push([Math.min(x,u)-12,Math.min(y,v)-12,Math.abs(x-u)+24,Math.abs(y-v)+24,breach?'soft':'wall']);
    }
  }

  // Score both starting positions together. Prefer cover, then spread enemies
  // across distinct flanks so they don't all arrive at the same corner.
  const home=reverse?700:100;
  const options=[];
  for(let x=100;x<=700;x+=100)for(let y=100;y<=400;y+=100){
    if(Math.abs(x-home)<200)continue;
    const cover=[100,200,300,400].map(sy=>walls.some(([l,t,w,h])=>{
      const a=(l-home)/(x-home), b=(l+w-home)/(x-home);
      const start=Math.max(0,Math.min(a,b)), end=Math.min(1,Math.max(a,b));
      const p=sy+start*(y-sy), q=sy+end*(y-sy);
      return start<=end && Math.min(p,q)<=t+h && Math.max(p,q)>=t;
    }));
    options.push({x,y,cover});
  }
  const pairs=[[1,2],[0,1],[2,3],[0,2],[1,3]];
  const hidden=(q,pair)=>pair.every(i=>q.cover[i]);
  const strength=pair=>options.filter(q=>hidden(q,pair)).length;
  const pair=pairs.sort((a,b)=>strength(b)-strength(a))[0];
  const spawns=pair.map(i=>[home,100+i*100]);
  const roster=stage<=6?[0,1]:stage<=18?[1,2,0]:stage<=45?[1,5,2,0,3]:
    stage<=70?[1,4,2,5,3,7]:[2,5,6,1,7,4,3];
  const count=stage<=10?2:stage<=45?3:4;
  const enemies=[];
  for(let j=0;j<count+2;j++){
    const score=q=>Math.min(340,...enemies.map(([x,y])=>Math.hypot(x-q.x,y-q.y)))
      + Math.abs(home-q.x)/5 + (hidden(q,pair)?600:0)
      + ((q.x/100*37+q.y/100*71)*(index+3)%113);
    options.sort((a,b)=>score(b)-score(a));
    const {x,y}=options.shift();
    const type=j>=count?j-count:stage>=75 && stage%5===0 && j===0?8:roster[(index+j)%roster.length];
    enemies.push([x,y,type]);
  }
  const open=walls.length<=3 || strength(pair)<8;
  const delay=(stage>=32 && stage<=46 ? .85 : .25)+(open ? .4 : 0);
  return {spawns,walls,enemies,delay};
}
const missionMaps=Array.from({length:outlines.length},(_,i)=>buildMission(i));
