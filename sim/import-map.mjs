// Copies road paths, tower sites and loot spots from the map project into data/.
// Use: node sim/import-map.mjs <folder of the map>, for example ../WipeoutBuggy-art/map-coast
import fs from 'node:fs'; import path from 'node:path';
const dir = process.argv[2]; if (!dir) { console.error('Give the map folder.'); process.exit(1); }
const out = path.join(import.meta.dirname, '..', 'data');
const layout = JSON.parse(fs.readFileSync(path.join(dir, 'work/layout.json')));
const drives = JSON.parse(fs.readFileSync(path.join(dir, 'work/drives.json')));
const len = p => p.slice(1).reduce((a, q, i) => a + Math.hypot(q[0]-p[i][0], q[1]-p[i][1], q[2]-p[i][2]), 0);
const r1 = v => Math.round(v * 10) / 10;
const names = ['Shipwreck', 'Beacon', 'Orchard', 'High Tide'];
let roads = 'Name,Map,Road,DisplayName,LengthM,BuggyDriveM\n', pts = 'Name,Map,Road,Point,X,Y\n';
layout.lines.forEach((l, i) => {
  roads += `Coast_${i+1},Coast,${i+1},${names[i] ?? 'Road ' + (i+1)},${r1(len(l))},${r1(len(drives[i]))}\n`;
  const L = len(l); let d = 0, next = 0, n = 0;
  l.forEach((p, k) => {
    if (k) d += Math.hypot(p[0]-l[k-1][0], p[1]-l[k-1][1], p[2]-l[k-1][2]);
    if (d >= next || k === l.length-1) { pts += `Coast_${i+1}_${String(n).padStart(2,'0')},Coast,${i+1},${n},${r1(p[0])},${r1(p[1])}\n`; n++; next = d + 5; }
  });
  console.log(names[i], r1(L), 'm');
});
// Group 0 is a single square. Squares that share a group are neighbours and can merge.
const groupOf = {}; (layout.groups ?? []).filter(g => g.squares.length > 1).forEach((g, i) => g.squares.forEach(q => groupOf[q] = i+1));
let sites = 'Name,Map,Site,X,Y,Group\n';
layout.plots.forEach((p, i) => sites += `Coast_Site_${String(i+1).padStart(2,'0')},Coast,${i+1},${r1(p[1])},${r1(p[2])},${groupOf[i+1] ?? 0}\n`);
let loot = 'Name,Map,DisplayName,X,Y\n';
layout.loot.forEach((p, i) => loot += `Coast_Loot_${String(i+1).padStart(2,'0')},Coast,${p[0]},${r1(p[1])},${r1(p[2])}\n`);
for (const [f, t] of [['map_roads', roads], ['map_road_points', pts], ['map_sites', sites], ['map_loot_spots', loot]]) fs.writeFileSync(path.join(out, f + '.csv'), t);
