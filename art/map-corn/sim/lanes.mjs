// The corn field's rule: whoever is on foot takes a flattened lane whenever it brings them to the tank more easily.
// A metre on a lane counts as one metre, a metre anywhere else as `detour` metres. Walking down that one field finds the best mix of corn and lanes from everywhere,
// so nobody has to search, nobody can get trapped on a dead end, and nobody ever walks more than `detour` times their direct way.
export const LANES = {
  detour: 3.5,   // how much longer than the direct way a walk may get for the sake of a lane
  worth: 0.1,    // a lane has to save at least this share, otherwise they keep their own plan
  share: 1,      // how many of them follow lanes at all
  half: 3,       // m to each side of the car that go flat
  waves: 2,      // a cell is flat in the wave it was driven over and in the next one
  every: 1,      // s between two updates, and only if something changed
  least: .5,     // dm that a better way has to save per step. Smaller is more exact and slower, and changes ways by less than 1 %
};
const CELL = 3, NEVER = -99, BIG = 1e9;
export class Lanes {
  constructor(f, o = {}) { // f: the walking grid in 1 m cells, with x0, y0, w, h, z and tank (65535 = nobody gets there)
    this.o = {...LANES, ...o}; this.w = Math.floor(f.w/CELL); this.h = Math.floor(f.h/CELL); this.x0 = f.x0; this.y0 = f.y0; const n = this.w*this.h; this.z = new Float32Array(n); this.open = new Uint8Array(n); this.seed = [];
    for (let v = 0; v < this.h; v++) for (let u = 0; u < this.w; u++) { let k = 0, s = 0; for (let b = 0; b < CELL; b++) for (let a = 0; a < CELL; a++) { const i = (v*CELL + b)*f.w + u*CELL + a; if (f.tank[i] < 65535) { k++; s += f.z[i]; } } const j = v*this.w + u; this.open[j] = k >= 6 ? 1 : 0; this.z[j] = k ? s/k : 0; if (f.tank[(v*CELL + 1)*f.w + u*CELL + 1] === 0) { this.seed.push(j); this.open[j] = 1; this.z[j] = Number.isFinite(this.z[j]) ? this.z[j] : 10; } }
    this.last = new Int16Array(n).fill(NEVER); this.wave = 1; this.direct = this.field(null); this.way = null; this.dirty = false; this.at_ = 0; this.updates = 0;
  }
  at(x, y) { const u = Math.floor((x - this.x0)/CELL), v = Math.floor((y - this.y0)/CELL); return u < 0 || v < 0 || u >= this.w || v >= this.h ? -1 : v*this.w + u; }
  flat(i) { return this.wave - this.last[i] < this.o.waves; }
  newWave(n) { if (n === this.wave) return; this.wave = n; this.dirty = true; }
  // The car's wheels went from a to b on the ground
  drive(ax, ay, bx, by) {
    const l = Math.hypot(bx - ax, by - ay), n = Math.max(1, Math.ceil(l/1.5)), r = this.o.half;
    for (let k = 0; k <= n; k++) { const x = ax + (bx - ax)*k/n, y = ay + (by - ay)*k/n, u0 = Math.floor((x - r - this.x0)/CELL), u1 = Math.floor((x + r - this.x0)/CELL), v0 = Math.floor((y - r - this.y0)/CELL), v1 = Math.floor((y + r - this.y0)/CELL);
      for (let v = Math.max(0, v0); v <= Math.min(this.h - 1, v1); v++) for (let u = Math.max(0, u0); u <= Math.min(this.w - 1, u1); u++) { const dx = this.x0 + (u + .5)*CELL - x, dy = this.y0 + (v + .5)*CELL - y; if (dx*dx + dy*dy > r*r) continue; const i = v*this.w + u; if (!this.flat(i)) this.dirty = true; this.last[i] = this.wave; } }
  }
  update(t) { if (!this.dirty || t < this.at_) return; this.at_ = t + this.o.every; this.dirty = false; this.way = this.field(this.o.detour); this.updates++; }
  // Decimetres to the tank from every cell. more: what a metre away from the lanes counts
  field(more) {
    const {w, h, z, open} = this, D = new Float32Array(w*h).fill(BIG), B = []; for (const s of this.seed) { D[s] = 0; (B[0] ??= []).push(s); }
    const cost = i => more && !this.flat(i) ? more : 1;
    for (let d = 0; d < B.length; d++) { const l = B[d]; if (!l) continue; for (let k = 0; k < l.length; k++) { const i = l[k]; if (Math.round(D[i]) !== d) continue; const u = i % w, v = (i - u)/w, ci = cost(i);
      for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { if (!a && !b) continue; const x = u + a, y = v + b; if (x < 0 || y < 0 || x >= w || y >= h) continue; const j = y*w + x; if (!open[j] || a && b && (!open[v*w + x] || !open[y*w + u])) continue;
        const L = (a && b ? 42.43 : 30), rise = Math.abs(z[i] - z[j])*10; if (rise > .84*L + 3) continue; const c = D[i] + L*(1 + .8*rise/L)*(ci + cost(j))/2; if (c < D[j] - this.o.least) { D[j] = c; (B[Math.round(D[j])] ??= []).push(j); } } } B[d] = null; }
    return D;
  }
  // Is there a lane worth taking from here? Whoever is on one stays until it stops paying off
  wants(x, y, on) { if (!this.way) return false; const i = this.at(x, y); if (i < 0 || this.way[i] >= BIG || this.direct[i] < 200) return false; return this.way[i] < this.o.detour*this.direct[i]*(on ? .995 : 1 - this.o.worth); }
  // The way down from here, smoothed over the neighbours
  down(x, y, out) {
    const i = this.at(x, y), D = this.way, {w, h} = this; if (i < 0 || D[i] >= BIG) return false; const u = i % w, v = (i - u)/w; let best = 0, gx = 0, gy = 0;
    for (let b = -1; b <= 1; b++) for (let a = -1; a <= 1; a++) { const p = u + a, q = v + b; if (!a && !b || p < 0 || q < 0 || p >= w || q >= h) continue; const j = q*w + p; if (D[j] >= D[i] || a && b && (!this.open[v*w + p] || !this.open[q*w + u])) continue; const X = this.x0 + (p + .5)*CELL - x, Y = this.y0 + (q + .5)*CELL - y, l = Math.hypot(X, Y) || 1, g = (D[i] - D[j])/(a && b ? 1.4142 : 1); if (g > best) { best = g; gx = X/l; gy = Y/l; } }
    if (!best) return false; out.x = gx; out.y = gy; return true;
  }
}
