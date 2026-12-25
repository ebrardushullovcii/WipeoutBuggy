// Where surfers can walk, and how far every place is from the tank. Made once per map, then everybody just walks downhill on these numbers.
// heights-<map>.bin.gz is the ground of the Blender map, one height every 2 m, seen from above (so bridges and roofs, not what lies under them).
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib';
const DIR = import.meta.dirname, FAR = 65535;
export const GATES = 16;
const LAKE = {Coast: () => -0.02, Redwater: () => -99, Dam: w => w >= 15 ? -99 : w >= 11 ? 5 : w >= 7 ? 10 : w >= 4 ? 15 : 20}, WADE = 0.9; // they wade up to their hips
const cache = new Map();
// ground-<map>.bin.gz, made by the game's own tool, wins over heights-<map>.bin.gz. Everything little-endian: the letters WBGR, then int32 version 1, width, height, cell in cm, x0 and y0 in cm (the outer corner of cell 0, same axes as data/map_*.csv),
// the number of water stages. Then width*height heights as int16 in cm, width*height bytes (1 = something solid stands here or nothing at all), and for each water stage int32 first wave, int32 water height in cm and the walking distance to the tank as uint16 in 10 cm, 65535 = no way.
// Cell (column, row) is number row*width + column. Columns go along +X, rows along +Y.
export function groundFile(name) {
  const file = `ground-${name.toLowerCase()}.bin.gz`;
  const local = path.join(DIR, file);
  return fs.existsSync(local) ? local : path.join(DIR, '..', 'data', file);
}
function ground(f) {
  if (!f || !fs.existsSync(f)) return null; const b = zlib.gunzipSync(fs.readFileSync(f)); if (b.toString('latin1', 0, 4) !== 'WBGR' || b.readInt32LE(4) !== 1) throw new Error(f + ' is not a ground file this version can read');
  const [w, h, cell, x0, y0, stages] = [8, 12, 16, 20, 24, 28].map(i => b.readInt32LE(i)), n = w*h, z = new Float32Array(n), out = {w, h, cell: cell/100, x0: x0/100, y0: y0/100, z, stages: []}; for (let i = 0; i < n; i++) z[i] = b[32 + 2*n + i] ? NaN : b.readInt16LE(32 + 2*i)/100;
  for (let s = 0, p = 32 + 3*n; s < stages; s++, p += 8 + 2*n) out.stages.push({from: b.readInt32LE(p), water: b.readInt32LE(p + 4)/100, at: p + 8, buffer: b}); return out;
}
function heights(name) {
  const b = zlib.gunzipSync(fs.readFileSync(path.join(DIR, `heights-${name.toLowerCase()}.bin.gz`))), a = new Int16Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length));
  return {w: a[0], h: a[1], cell: a[2], x0: a[3], y0: a[4], z: Float32Array.from(a.subarray(5), v => v < -30000 ? NaN : v/100)};
}
function waterLevel(name, stages, wave) {
  // A round sets up roaming at wave zero, before the first wave starts.
  const stage = stages?.findLast(q => q.from <= wave) ?? stages?.[0];
  return (stage ? stage.water : LAKE[name](wave)) - WADE;
}
export class Fields {
  constructor(name, map, wave, ring, file = groundFile(name)) {
    Object.assign(this, ground(file) ?? heights(name)); this.map = map; this.level = waterLevel(name, this.stages, wave); this.ringR = ring; const n = this.w*this.h;
    this.dry = new Uint8Array(n); for (let i = 0; i < n; i++) this.dry[i] = this.z[i] > this.level ? 1 : 0;
    this.tank = this.spread(this.cellsAround(map.tank.x, map.tank.y, 12));
    // The ground they can really use: connected to the tank
    this.gates = []; for (let g = 0; g < GATES; g++) { const a = (g + 0.5)/GATES*2*Math.PI; let best = null, q = 1e9; for (let i = 0; i < n; i++) if (this.tank[i] < FAR) { const x = this.X(i), y = this.Y(i), dx = map.tank.x + Math.cos(a)*ring - x, dy = map.tank.y + Math.sin(a)*ring - y, d = dx*dx + dy*dy; if (d < q) { q = d; best = i; } } this.gates.push({a, x: this.X(best), y: this.Y(best), off: Math.sqrt(q), i: best, far: this.spread([best])}); }
  }
  X(i) { return this.x0 + (i % this.w + 0.5)*this.cell; } Y(i) { return this.y0 + (Math.floor(i/this.w) + 0.5)*this.cell; }
  at(x, y) { const u = Math.floor((x - this.x0)/this.cell), v = Math.floor((y - this.y0)/this.cell); return u < 0 || v < 0 || u >= this.w || v >= this.h ? -1 : v*this.w + u; }
  cellsAround(x, y, r) { const out = []; for (let i = 0; i < this.z.length; i++) if (Math.hypot(this.X(i) - x, this.Y(i) - y) < r) { this.dry[i] = 1; out.push(i); } return out; }
  link(a, b, L) { return this.dry[a] && this.dry[b] && Math.abs(this.z[a] - this.z[b]) <= Math.max(0.84*L, 0.35); }
  spread(seeds) { // Dijkstra in decimetres. Steep ground costs more, so they like the easy way
    const {w, h, z, cell} = this, D = new Uint16Array(w*h).fill(FAR), buckets = [], put = (i, d) => (buckets[d] ??= []).push(i); for (const s of seeds) { D[s] = 0; put(s, 0); }
    for (let d = 0; d < buckets.length; d++) { const l = buckets[d]; if (!l) continue; for (let k = 0; k < l.length; k++) { const i = l[k]; if (D[i] !== d) continue; const u = i % w, v = (i - u)/w;
      for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { if (!dx && !dy) continue; const a = u + dx, b = v + dy; if (a < 0 || b < 0 || a >= w || b >= h) continue; const j = b*w + a, L = dx && dy ? cell*1.4142 : cell; if (!this.link(i, j, L) || dx && dy && (!this.link(i, v*w + a, cell) || !this.link(i, b*w + u, cell))) continue;
        const c = d + Math.round(L*10*(1 + 0.8*Math.abs(z[i] - z[j])/L)); if (c < D[j] && c < FAR) { D[j] = c; put(j, c); } } } buckets[d] = null; }
    return D;
  }
  // The way down from here, smoothed over the neighbours so nobody walks in zigzags
  down(D, x, y, out) {
    const i = this.at(x, y); if (i < 0 || D[i] === FAR) return false; const {w} = this, u = i % w, v = (i - u)/w; let gx = 0, gy = 0;
    for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { if (!dx && !dy) continue; const a = u + dx, b = v + dy; if (a < 0 || b < 0 || a >= w || b >= this.h) continue; const j = b*w + a; if (D[j] >= D[i]) continue; const L = dx && dy ? 1.4142 : 1; if (!this.link(i, j, L*this.cell)) continue; const g = ((D[i] - D[j])/L)**2; gx += dx/L*g; gy += dy/L*g; }
    const l = Math.hypot(gx, gy); if (!l) return false; out.x = gx/l; out.y = gy/l; return true;
  }
}
// The lowest square next to this one. Its middle can always be reached, so whoever is stuck goes there
Fields.prototype.next = function (D, x, y, out) { const i = this.at(x, y); if (i < 0) return false; const {w} = this, u = i % w, v = (i - u)/w; let best = -1, m = D[i]; for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) { const a = u + dx, b = v + dy, j = b*w + a; if (!dx && !dy || a < 0 || b < 0 || a >= w || b >= this.h || D[j] >= m || !this.link(i, j, (dx && dy ? 1.4142 : 1)*this.cell)) continue; m = D[j]; best = j; } if (best < 0) return false; const X = this.X(best) - x, Y = this.Y(best) - y, l = Math.hypot(X, Y) || 1; out.x = X/l; out.y = Y/l; return true; };
export function fieldsFor(name, map, wave, ring) {
  const key = name + '/' + ring;
  // Only legacy height files need LAKE. Shared grids carry their own wave schedule.
  const fields = cache.get(key) ?? [];
  const hit = fields.find(f => f.level === waterLevel(name, f.stages, wave));
  if (hit) return hit;
  const field = new Fields(name, map, wave, ring);
  fields.push(field);
  cache.set(key, fields);
  return field;
}
