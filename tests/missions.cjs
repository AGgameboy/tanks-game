const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const maps = vm.runInNewContext(fs.readFileSync(__dirname+'/../missions.js','utf8')+';missionMaps');
assert.equal(maps.length,300);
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
  for(const [x,y] of [...spawns,...enemies])assert(seen.delete([x,y].join()),label);
  for(const [,,k] of enemies)assert(Number.isInteger(k)&&k>=0&&k<=27,label);
}
console.log(shapes.size,'unique arenas, connected 50px cells:',tiles);
const baseline = require('node:child_process').execFileSync('git', [
  'show','b53e58067e48bf5b40b7bccc80db582e7fc1faf3:missions.js'
],{encoding:'utf8'});
assert.equal(JSON.stringify(maps.slice(0,200)),JSON.stringify(vm.runInNewContext(baseline+';missionMaps')));
console.log('Stages 1–200 same as 2.4.1');
