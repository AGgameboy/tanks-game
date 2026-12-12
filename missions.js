// Seven columns by four rows. 3AC divides columns 3/4 over rows A-C.
// b1e divides rows 1/2 under columns b-e.
const missionPlans = [
  // Screening and split approaches
  '3BC e2g',
  '2AB 4CD e1f',
  'b2e 5BC',
  '2BC 5AB 5DD',
  '3AB 3DD d2f',
  'b1d d3g 2BC',
  // Gates
  '2AA 2CD 5AC c3d',
  'a1c e1g b3f',
  '3AC d1f 5CC f3g',
  '2BD 4AB 6BC c2c',
  'a2b d2g 3AA 5DD',
  '2AB d2e 5CD b3c f1g',
  // Courtyards and forts
  'b1f b3c e3f 1BC 6BC',
  'c1e c3e 2BC 5BB 6CD',
  'b1c e1f 1BC 6BC b3f 3BB',
  '3AB e2f 6AB b3e 1CC',
  '2AC c3e 5BC d1e 6DD',
  'a1b 2BC c3f 6BC d1f',
  // Galleries and bank shots
  'b1g a3f c2e',
  '2BC 4BC 6BC a2b e1f',
  'a1d c2g a3e 5AA',
  'b1f c2e b3f 3AA 4DD',
  '2AB 2DD 4AA 4CD 6BC c2c',
  'b1d d2f a3c e3g 1BB 6CC',
  // Interlocking chambers
  '2AC d2d 4BD f1g e3f',
  'a2b f2g 3AB 4CD b1c e3f',
  '1BC b1e 5BB c3g 3CC 6AA',
  '2BD d1d 4BC e3e 6AC a2a',
  'a1b 2BB d2e 5CC f3g b3d e1f',
  '2AC 5BD b1b c3d d1e f3f',
  // Labyrinths
  '1AC 3BD 5AC b2b d2d f2f',
  'a1e 5BB b2d 1CC b3f 6BC',
  '2AB b2b 3BD d3d 5BC e1f g2g',
  'b1g 1BB c2f 6CC b3e 3DD'
];

function buildMission(index) {
  const tier = Math.floor(index / missionPlans.length);
  const plan = missionPlans[index % missionPlans.length];
  const walls = [];
  const column = c => c.charCodeAt(0) - 97;
  const row = c => c.charCodeAt(0) - 65;
  // Each segment meets its neighbours at the junction. Keep individual
  // destructible panels short enough for a mine to open a local shortcut.
  let panel = 0;
  for (const [a,b,c] of plan.split(' ')) {
    const vertical = !isNaN(+a);
    const start = vertical ? row(b) : column(a);
    const end = vertical ? row(c) : column(c);
    for (let i = start; i <= end; i++) {
      const x = vertical ? 50 + 100*a : 50 + 100*i;
      const y = vertical ? 50 + 100*i : 50 + 100*b;
      const material = (panel++ + index*3 + tier) % 9;
      const protectSpawn = [42,50,73,74,76].includes(index+1);
      const kind = material === 1 ? 'soft' : !protectSpawn && index >= 20 && material === 5 ? 'hole' : 'wall';
      const left = vertical ? x-14 : i === 0 ? 12 : x;
      const top = vertical ? i === 0 ? 12 : y : y-14;
      const right = vertical ? x+14 : i === 6 ? 788 : x+100;
      const bottom = vertical ? i === 3 ? 488 : y+100 : y+14;
      walls.push([left, top, right-left, bottom-top, kind]);
    }
  }
  // Open a different flank on return visits, before scoring sight lines.
  for (let k=0;k<tier;k++) walls.splice((index*7+k+1+([42,74,76].includes(index+1)?2:0))%walls.length,1);
  // Flip the approach across different axes between campaigns.
  const project = (x,y) => [tier === 1 ? 800-x : x, tier === 2 ? 500-y : y];
  const spawns = [100,200].map(y => project(100, index%2 ? 500-y : y));
  const candidates = [];
  for (let x=300; x<=700; x+=100) for (let y=100; y<=400; y+=100) {
    const exposed = spawns.some(([sx,sy]) => {
      if (tier === 1) sx = 800-sx;
      if (tier === 2) sy = 500-sy;
      return !walls.some(([l,t,w,h,k]) => {
        if (k === 'hole') return false;
        for (let j=1; j<100; j++) {
          const u=sx+(x-sx)*j/100, v=sy+(y-sy)*j/100;
          if (u>=l && u<=l+w && v>=t && v<=t+h) return true;
        }
        return false;
      });
    });
    candidates.push({x,y,exposed});
  }
  const roster = index < 5 ? [0,1] : index < 15 ? [1,0,2] :
    index < 30 ? [1,2,3,0] : index < 50 ? [2,1,5,3,4] : [1,5,2,6,3,7,4];
  const count = index < 10 ? 2 : index < 35 ? 3 : 4 + Number(index%5 === 4);
  const enemies = [];
  const occupied = [];
  for (let j=0; j<count+2; j++) {
    const score = ({x,y,exposed}) => Math.min(350,...occupied.map(q=>Math.hypot(x-q.x,y-q.y)))
      + x/5 - 500*exposed + ((x/100*37+y/100*71)*(index+3)%113);
    candidates.sort((a,b)=>score(b)-score(a));
    const q = candidates.shift();
    occupied.push(q);
    const type = j >= count ? j-count : index>=59 && index%5===4 && j===0 ? 8 : roster[(index+j)%roster.length];
    enemies.push([...project(q.x,q.y),type]);
  }
  return {spawns,enemies,walls:walls.map(([x,y,w,h,k])=>{
    const [l,t]=project(x+w/2,y+h/2);
    return [l-w/2,t-h/2,w,h,k];
  })};
}
const missionMaps = Array.from({length:100}, (_,i)=>buildMission(i));
