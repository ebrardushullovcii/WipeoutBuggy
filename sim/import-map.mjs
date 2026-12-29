// Copies road paths, tower squares and loot spots from a map into data/.
// Use: node sim/import-map.mjs <markers.json> [Coast]. Other maps keep their rows. Add the map to data/maps.csv yourself, with the tank position it prints.
// sim/read-map.py makes that file from the Blender map.
import fs from 'node:fs'; import path from 'node:path';
const [, , file, NAME = 'Coast'] = process.argv; if (!file) { console.error('Give the file made by sim/read-map.py.'); process.exit(1); }
const out = path.join(import.meta.dirname, '..', 'data'), map = JSON.parse(fs.readFileSync(file)), old = fs.readFileSync(path.join(out, 'map_roads.csv'), 'utf8').split('\n').slice(1).map(l => l.split(',')).map(c => ({Map: c[1], Road: +c[2], BuggyDriveM: +c[5], StartZ: c[6]})); // read without the usual checks, because a new map isn't complete yet
const step = (p, q) => Math.hypot(q[0]-p[0], q[1]-p[1], q[2]-p[2]), len = p => p.slice(1).reduce((a, q, i) => a + step(p[i], q), 0), r1 = v => Math.round(v * 10) / 10, two = n => String(n).padStart(2, '0');
let roads = 'Name,Map,Road,DisplayName,LengthM,BuggyDriveM,StartZ\n', pts = 'Name,Map,Road,Point,X,Y\n';
map.roads.forEach((r, i) => {
  // The map doesn't store how far the buggy drives to each ship, so that column keeps its value.
  // StartZ is the ground under the first point, where surfers come out. The coast keeps its 15, the height its roads were always looked for from.
  const was = old.find(o => o.Map === NAME && o.Road === i+1), startZ = NAME === 'Coast' ? was?.StartZ ?? 15 : Math.round(r.points[0][2] * 100) / 100;
  roads += `${NAME}_${i+1},${NAME},${i+1},${r.name},${r1(len(r.points))},${was?.BuggyDriveM ?? r1(len(r.points))},${startZ}\n`;
  let d = 0, next = 0, n = 0;
  r.points.forEach((p, k) => { if (k) d += step(r.points[k-1], p); if (d >= next || k === r.points.length-1) { pts += `${NAME}_${i+1}_${two(n)},${NAME},${i+1},${n},${r1(p[0])},${r1(p[1])}\n`; n++; next = d + 5; } });
});
// Group 0 is a single square. Squares that share a group are neighbours and can merge.
// What a special square gives is chosen by hand, so it stays with its number, see docs/special-squares.md.
const kinds = new Map(fs.readFileSync(path.join(out, 'map_sites.csv'), 'utf8').split('\n').slice(1).map(l => l.split(',')).map(c => [c[0], c[7] ?? '']));
const sites = 'Name,Map,Site,X,Y,Group,FromWave,Kind\n' + map.squares.map((s, i) => `${NAME}_Site_${two(i+1)},${NAME},${i+1},${r1(s.x)},${r1(s.y)},${s.group},${s.dry ?? 1},${kinds.get(`${NAME}_Site_${two(i+1)}`) ?? ''}\n`).join('');
const loot = 'Name,Map,DisplayName,X,Y\n' + map.loot.map((l, i) => `${NAME}_Loot_${two(i+1)},${NAME},${l.name},${r1(l.x)},${r1(l.y)}\n`).join('');
for (const [f, t] of [['map_roads', roads], ['map_road_points', pts], ['map_sites', sites], ['map_loot_spots', loot]]) {
  const file = path.join(out, f + '.csv'), others = fs.readFileSync(file, 'utf8').trimEnd().split('\n').slice(1).filter(l => l.split(',')[1] !== NAME), [head, ...rows] = t.trimEnd().split('\n');
  fs.writeFileSync(file, [head, ...(NAME === 'Coast' ? [...rows, ...others] : [...others, ...rows])].join('\n') + '\n');
}
const sizes = Object.values(Object.groupBy(map.squares.filter(s => s.group), s => s.group)).map(g => g.length);
console.log(`${map.roads.length} roads, ${map.squares.length} squares (${map.squares.length - sizes.reduce((a, b) => a + b, 0)} single, ${sizes.length} groups of ${Math.min(...sizes)} to ${Math.max(...sizes)}), ${map.loot.length} loot spots, tank at ${map.tank.slice(0, 2).map(r1)}`);
