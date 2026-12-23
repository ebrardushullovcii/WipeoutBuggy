// Copies road paths, tower squares and loot spots from a map into data/.
// Use: node sim/import-map.mjs <markers.json>. sim/read-map.py makes that file from the Blender map.
import fs from 'node:fs'; import path from 'node:path'; import { load } from './load.mjs';
const file = process.argv[2]; if (!file) { console.error('Give the file made by sim/read-map.py.'); process.exit(1); }
const out = path.join(import.meta.dirname, '..', 'data'), map = JSON.parse(fs.readFileSync(file)), old = load().map_roads;
const step = (p, q) => Math.hypot(q[0]-p[0], q[1]-p[1], q[2]-p[2]), len = p => p.slice(1).reduce((a, q, i) => a + step(p[i], q), 0), r1 = v => Math.round(v * 10) / 10, two = n => String(n).padStart(2, '0');
let roads = 'Name,Map,Road,DisplayName,LengthM,BuggyDriveM\n', pts = 'Name,Map,Road,Point,X,Y\n';
map.roads.forEach((r, i) => {
  // The map doesn't store how far the buggy drives to each ship, so that column keeps its value.
  roads += `Coast_${i+1},Coast,${i+1},${r.name},${r1(len(r.points))},${old.find(o => o.Road === i+1)?.BuggyDriveM ?? r1(len(r.points))}\n`;
  let d = 0, next = 0, n = 0;
  r.points.forEach((p, k) => { if (k) d += step(r.points[k-1], p); if (d >= next || k === r.points.length-1) { pts += `Coast_${i+1}_${two(n)},Coast,${i+1},${n},${r1(p[0])},${r1(p[1])}\n`; n++; next = d + 5; } });
});
// Group 0 is a single square. Squares that share a group are neighbours and can merge.
const sites = 'Name,Map,Site,X,Y,Group\n' + map.squares.map((s, i) => `Coast_Site_${two(i+1)},Coast,${i+1},${r1(s.x)},${r1(s.y)},${s.group}\n`).join('');
const loot = 'Name,Map,DisplayName,X,Y\n' + map.loot.map((l, i) => `Coast_Loot_${two(i+1)},Coast,${l.name},${r1(l.x)},${r1(l.y)}\n`).join('');
for (const [f, t] of [['map_roads', roads], ['map_road_points', pts], ['map_sites', sites], ['map_loot_spots', loot]]) fs.writeFileSync(path.join(out, f + '.csv'), t);
const sizes = Object.values(Object.groupBy(map.squares.filter(s => s.group), s => s.group)).map(g => g.length);
console.log(`${map.roads.length} roads, ${map.squares.length} squares (${map.squares.length - sizes.reduce((a, b) => a + b, 0)} single, ${sizes.length} groups of ${Math.min(...sizes)} to ${Math.max(...sizes)}), ${map.loot.length} loot spots, tank at ${map.tank.slice(0, 2).map(r1)}`);
