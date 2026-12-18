const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const maps = vm.runInNewContext(fs.readFileSync(__dirname+'/../missions.js','utf8')+';missionMaps');
assert.equal(maps.length,200);
const shapes = new Set();
let tiles=0;
for(const [index,{walls,spawns,enemies}] of maps.entries()){
  const label='Mission '+(index+1);
  const blocked=new Set();
  for(const [x,y,w,h,k] of walls){
    assert(w===50 && h===50 && ['soft','hole','gate','slide','chain','wood'].includes(k),label);
    assert(x%50===25 && y%50===25 && x>=25 && x<=725 && y>=25 && y<=425,label);
    blocked.add([x+25,y+25].join());
  }
  assert.equal(blocked.size,walls.length,label);
  const signature=[...blocked].sort().join('|');
  assert(!shapes.has(signature),label);
  shapes.add(signature);
  const queue=[spawns[0]],seen=new Set([spawns[0].join()]);
  for(const [x,y] of queue){
    for(const pt of [[x+50,y],[x-50,y],[x,y-50],[x,y+50]]){
      const [a,b]=pt,key=pt.join();
      if(a<50||a>750||b<50||b>450||blocked.has(key)||seen.has(key))continue;
      seen.add(key);queue.push(pt);
    }
  }
  assert.equal(seen.size+walls.length,135,label);
  tiles+=seen.size;
  assert(spawns.length===2 && enemies.length>=3,label);
  assert(spawns.every(([x])=>x>=50 && x<=200),label+" must start in columns 1–4");
  for(const [x,y] of [...spawns,...enemies])assert(seen.delete([x,y].join()),label);
  for(const [,,k] of enemies)assert(Number.isInteger(k)&&k>=0&&k<=27,label);
}
console.log(shapes.size,'unique arenas, connected 50px cells:',tiles);
const baseline=require('node:child_process').execFileSync('git',['show','5d5a11bbd2a9c36a0c80463d5b97d67fd0ecf774:missions.js'],{encoding:'utf8'});
const old=vm.runInNewContext(baseline+';missionMaps');
for(let i=0;i<200;i++){
  assert.equal(maps[i].source,old[i].source);
  assert.equal(maps[i].delay,old[i].delay);
  if(i===24||i>=49)assert.equal(JSON.stringify(maps[i]),JSON.stringify(old[i]));
}
console.log('200 source IDs and delays, 152 protected maps identical');
