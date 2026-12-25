// Check the grid the simulation uses. "write" makes a local example from heights.
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { load } from './load.mjs';
import { getMap } from './game.mjs';
import { Fields, groundFile } from './fields.mjs';

const [name, write, extra] = process.argv.slice(2), d = load();
if (!Object.hasOwn(d.map, name) || (write !== undefined && write !== 'write') || extra !== undefined) {
  console.error('Usage: node sim/check-ground.mjs <' + Object.keys(d.map).join('|') + '> [write]');
  process.exit(2);
}
const map = getMap(d, name), slug = name.toLowerCase();
// Pass null to compare against heights even when a local override exists.
const fields = wave => new Fields(name, map, wave, 80, null);
if (write) {
  const file = path.join(import.meta.dirname, 'ground-' + slug + '.bin.gz');
  const f = fields(1), n = f.w * f.h;
  const waves = name === 'Dam' ? [[1, 20], [4, 15], [7, 10], [11, 5], [15, -99]] : [[1, name === 'Coast' ? -0.02 : -99]];
  const b = Buffer.alloc(32 + 3 * n + waves.length * (8 + 2 * n));
  b.write('WBGR');
  [1, f.w, f.h, f.cell * 100, f.x0 * 100, f.y0 * 100, waves.length].forEach((v, i) => b.writeInt32LE(Math.round(v), 4 + 4 * i));
  for (let i = 0; i < n; i++) {
    const no = Number.isNaN(f.z[i]);
    b.writeInt16LE(no ? 0 : Math.round(f.z[i] * 100), 32 + 2 * i);
    b[32 + 2 * n + i] = no ? 1 : 0;
  }
  waves.forEach(([wave, z], s) => {
    const g = fields(wave), p = 32 + 3 * n + s * (8 + 2 * n);
    b.writeInt32LE(wave, p);
    b.writeInt32LE(Math.round(z * 100), p + 4);
    for (let i = 0; i < n; i++) b.writeUInt16LE(g.tank[i], p + 8 + 2 * i);
  });
  fs.writeFileSync(file, zlib.gzipSync(b, {level: 9}));
  console.log('Wrote', file);
  process.exit(0);
}

function fail(message) {
  console.error(name + ': ' + message);
  process.exit(1);
}

const file = groundFile(name);
if (!fs.existsSync(file)) fail('Missing ' + path.basename(file));
const grid = zlib.gunzipSync(fs.readFileSync(file));
if (grid.length < 32 || grid.toString('latin1', 0, 4) !== 'WBGR' || grid.readInt32LE(4) !== 1)
  fail('Expected a WBGR v1 header');
const [w, h, cellCm, xCm, yCm, stages] = [8, 12, 16, 20, 24, 28].map(i => grid.readInt32LE(i));
const n = w * h, stride = 8 + 2 * n;
if (w < 1 || h < 1 || cellCm < 1 || stages < 1 || grid.length !== 32 + 3 * n + stages * stride)
  fail('Invalid WBGR dimensions or file size');
const cell = cellCm / 100, x0 = xCm / 100, y0 = yCm / 100;
const hasHeights = fs.existsSync(path.join(import.meta.dirname, 'heights-' + slug + '.bin.gz'));
const waves = d.wave_scaling.filter(row => row.Mode === map.info.WaveMode);
console.log(name + ': ' + w + ' x ' + h + ' cells of ' + cell + ' m, corner ' + x0 + ', ' + y0);

for (let stage = 0, p = 32 + 3 * n; stage < stages; stage++, p += stride) {
  const from = grid.readInt32LE(p), water = grid.readInt32LE(p + 4) / 100;
  const until = stage + 1 < stages ? grid.readInt32LE(p + stride) : Infinity;
  if (from >= until) fail('Water stages must be in wave order');
  // Roads can open between two changes of water level.
  const active = waves.filter(row => row.Wave < until);
  const open = active.length ? Math.max(...active.map(row => row.RoadsOpen)) : map.roads.length;
  const distance = i => grid.readUInt16LE(p + 8 + 2 * i);
  const landings = map.roads.map(road => {
    const x = Math.floor((road.px[0] - x0) / cell), y = Math.floor((road.py[0] - y0) / cell);
    const a = x >= 0 && x < w && y >= 0 && y < h ? distance(y * w + x) : 65535;
    if (a < 65535) return (a / 10).toFixed(0) + ' m';
    if (road.id <= open) fail('Open road ' + road.id + ' has no walkable path to the tank in the stage starting at wave ' + from);
    return 'closed';
  });
  const g = hasHeights ? fields(from) : null;
  let walkable = 0, far = 0, both = 0, off = 0;
  for (let i = 0; i < n; i++) {
    const a = distance(i);
    if (a === 65535) continue;
    walkable++;
    far = Math.max(far, a / 10);
    if (!g) continue;
    const j = g.at(x0 + (i % w + 0.5) * cell, y0 + (Math.floor(i / w) + 0.5) * cell);
    if (j >= 0 && g.tank[j] < 65535) {
      both++;
      off += Math.abs(a - g.tank[j]) / 10;
    }
  }
  const diff = both ? ', average difference to the simulation ' + (off / both).toFixed(1) + ' m' : '';
  console.log('  from wave ' + from + ', water at ' + water + ' m: ' + (walkable / n * 100).toFixed(0) +
    '% walkable, longest walk ' + far.toFixed(0) + ' m' + diff + '. Landing places: ' + landings.join(', '));
}
