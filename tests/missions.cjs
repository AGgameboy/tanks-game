const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const maps = vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../missions.js'), 'utf8') + '\nmissionMaps');
const gap = (a, b) => Math.hypot(
  Math.max(a[0] - b[0] - b[2], b[0] - a[0] - a[2], 0),
  Math.max(a[1] - b[1] - b[3], b[1] - a[1] - a[3], 0),
);
const inside = ([x, y, w, h], margin) => x >= 12 + margin && y >= 12 + margin &&
  x + w <= 788 - margin && y + h <= 488 - margin;
const signatures = new Set();
assert.equal(maps.length, 100);

for (const [i, map] of maps.entries()) {
  const label = 'Mission ' + (i + 1);
  const signature = map.walls.map(wall => wall.slice(0, 4).join()).sort().join('|');
  assert(!signatures.has(signature), label + ': repeated geometry');
  signatures.add(signature);
  assert.equal(map.spawns.length, 2, label);
  assert(map.enemies.length >= 4 && map.enemies.length <= 12, label);
  for (const [j, wall] of map.walls.entries()) {
    assert(wall.slice(0, 4).every(Number.isInteger) && wall[2] > 0 && wall[3] > 0, label);
    assert(['wall', 'soft', 'hole'].includes(wall[4]), label);
    assert(Math.min(wall[2],wall[3])===24 && Math.max(wall[2],wall[3])>=104,label+' malformed stroke');
    assert(inside(wall, 100), label + ': wall near perimeter ' + wall);
    for (const other of map.walls.slice(0, j)) assert(gap(wall, other) === 0 || gap(wall, other) >= 52, label + ': narrow passage');
  }
  const positions = [...map.spawns, ...map.enemies].map(([x, y]) => [x, y, 0, 0]);
  for (const [j, spawn] of positions.entries()) {
    assert(spawn.every(Number.isInteger) && inside(spawn, 20), label + ': spawn boundary');
    for (const other of positions.slice(0, j)) assert(gap(spawn, other) >= 48, label + ': overlapping spawns');
    for (const wall of map.walls) assert(gap(spawn, wall) >= 24, label + ': obstructed spawn');
  }
  for (const enemy of map.enemies) assert(Number.isInteger(enemy[2]) && enemy[2] >= 0 && enemy[2] <= 8, label);

  // Restrict centers to a 4 px grid with extra clearance so every edge
  // represents a continuous passage for the game's 16 px collision radius.
  const visited = new Set();
  const queue = [positions[0]];
  for (let k = 0; k < queue.length; k++) {
    const [x, y] = queue[k];
    const key = x + ',' + y;
    if (visited.has(key)) continue;
    visited.add(key);
    for (const [dx, dy] of [[4,0], [-4,0], [0,4], [0,-4]]) {
      const next = [x + dx, y + dy, 0, 0];
      if (inside(next, 20) && map.walls.every(wall => gap(next, wall) >= 22)) queue.push(next);
    }
  }
  for(let x=100;x<=700;x+=100) for(let y=100;y<=400;y+=100) assert(visited.has(x+","+y), label+" inaccessible sector");
  for (const [x, y] of positions) assert(visited.has(x + ',' + y), label + ': unreachable spawn ' + [x, y]);
}
console.log('100 unique missions pass geometry, clearance and reachability checks in solo and co-op.');
