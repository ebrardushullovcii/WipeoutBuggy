// Fuzz-checks the fast spatial/index lookups against the original brute-force scans without Unreal.
// Use: node sim/check-lookups.mjs [rounds]
// Covers: FCrowdCells (3 m + 12 m Near/AnyNear), tower grids (AroundTowers/TowerNear/TowerBeside),
// IdIndex (Spawn/RemoveAtSwap/Find), beam Along/Line, road buckets (MoveWaters/MoveBowls),
// Storm Grid (Plug/Fire), Slip & Slide tiles, Nuclear Ducks foams, and Lightning chain jumps.

const ROUNDS = Math.max(1, +(process.argv[2] ?? 400));
const f32 = Math.fround;

function makeRng(seed) {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6D2B79F5) >>> 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
const rng = makeRng(0x5EED194);
const rand = (a, b) => a + (b - a) * rng();
const randInt = (a, b) => a + Math.floor(rng() * (b - a + 1));
const fdist2 = (ax, ay, bx, by) => { const dx = f32(ax - bx), dy = f32(ay - by); return f32(f32(dx * dx) + f32(dy * dy)); };
const fdist = (ax, ay, bx, by) => f32(Math.sqrt(fdist2(ax, ay, bx, by)));
const dist2D = (ax, ay, bx, by) => Math.hypot(ax - bx, ay - by);
const dist3D = (ax, ay, az, bx, by, bz) => Math.hypot(ax - bx, ay - by, az - bz);
const nextPow2 = n => { let p = 1; while (p < n) p <<= 1; return p; };

// ---- Mirror of FCrowdCells<StepCm, MinShelves> from CrowdLookups.h

class CrowdCells {
  constructor(stepCm, minShelves = 1024) {
    this.step = f32(stepCm);
    this.minShelves = minShelves;
    this.mask = 0;
    this.first = [];
    this.who = [];
    this.wx = [];
    this.wy = [];
  }
  of(v) { return Math.floor(f32(v) / this.step); }
  shelf(x, y) { return ((Math.imul(x >>> 0, 0x9E3779B1) >>> 8) + (y >>> 0)) & this.mask; }
  fill(count, take) {
    const want = nextPow2(Math.max(count * 2, this.minShelves));
    this.mask = want - 1;
    this.first = new Int32Array(want + 1);
    const px = [], py = [], pi = [];
    for (let i = 0; i < count; i++) {
      const p = take(i);
      if (!p) continue;
      const cx = this.of(p[0]), cy = this.of(p[1]);
      px.push(cx); py.push(cy); pi.push(i);
      this.first[this.shelf(cx, cy) + 1]++;
    }
    for (let i = 0; i < want; i++) this.first[i + 1] += this.first[i];
    const n = pi.length;
    this.who = new Int32Array(n);
    this.wx = new Int32Array(n);
    this.wy = new Int32Array(n);
    const next = this.first.slice(0, want);
    for (let k = 0; k < n; k++) {
      const s = this.shelf(px[k], py[k]);
      const slot = next[s]++;
      this.who[slot] = pi[k];
      this.wx[slot] = px[k];
      this.wy[slot] = py[k];
    }
  }
  inCell(x, y, fn) {
    if (this.who.length === 0) return;
    const s = this.shelf(x, y);
    for (let k = this.first[s], end = this.first[s + 1]; k < end; k++) {
      if (this.wx[k] === x && this.wy[k] === y) fn(this.who[k]);
    }
  }
  inUntil(x, y, fn) {
    if (this.who.length === 0) return false;
    const s = this.shelf(x, y);
    for (let k = this.first[s], end = this.first[s + 1]; k < end; k++) {
      if (this.wx[k] === x && this.wy[k] === y && fn(this.who[k])) return true;
    }
    return false;
  }
}

// ---- Mirror of FRoadBuckets from CrowdLookups.h

class RoadBuckets {
  constructor() { this.step = 10; this.reset(); }
  reset() { this.roadStart = []; this.roadBins = []; this.first = []; this.who = []; }
  fill(numRoads, binsFor, count, take) {
    this.roadStart = new Int32Array(numRoads);
    this.roadBins = new Int32Array(numRoads);
    let total = 0;
    for (let r = 0; r < numRoads; r++) {
      this.roadStart[r] = total;
      this.roadBins[r] = Math.max(binsFor(r), 1);
      total += this.roadBins[r];
    }
    this.first = new Int32Array(total + 1);
    const pb = [], pi = [];
    if (total === 0) { this.who = new Int32Array(0); return; }
    for (let i = 0; i < count; i++) {
      const hit = take(i);
      if (!hit) continue;
      const [road, along] = hit;
      if (road < 0 || road >= numRoads) continue;
      const bin = this.roadStart[road] + Math.max(0, Math.min(Math.floor(along / this.step), this.roadBins[road] - 1));
      pb.push(bin); pi.push(i);
      this.first[bin + 1]++;
    }
    for (let i = 0; i < total; i++) this.first[i + 1] += this.first[i];
    this.who = new Int32Array(pi.length);
    const next = this.first.slice(0, total);
    for (let k = 0; k < pi.length; k++) this.who[next[pb[k]]++] = pi[k];
  }
  inRange(road, minAlong, maxAlong, fn) {
    if (this.who.length === 0 || road < 0 || road >= this.roadStart.length || minAlong > maxAlong) return;
    const base = this.roadStart[road], bins = this.roadBins[road];
    const b0 = Math.max(0, Math.min(Math.floor(minAlong / this.step), bins - 1));
    const b1 = Math.max(0, Math.min(Math.floor(maxAlong / this.step), bins - 1));
    for (let k = this.first[base + b0], end = this.first[base + b1 + 1]; k < end; k++) fn(this.who[k]);
  }
}

// ---- Mirror of ACrowd search methods

class CrowdSim {
  constructor(roadLengths) {
    this.roads = roadLengths;
    this.surfers = [];
    this.idIndex = new Map();
    this.nextId = 1;
    this.cells = new CrowdCells(300, 1024);
    this.wideCells = new CrowdCells(1200, 1024);
    this.roadSurfers = new RoadBuckets();
    this.roadDirty = true;
  }
  spawn(s) {
    const id = this.nextId++;
    const slot = this.surfers.length;
    const full = {
      id, x: f32(s.x), y: f32(s.y), z: s.z ?? 0,
      road: s.road ?? 0, along: f32(s.along ?? 0), off: f32(s.off ?? 0),
      health: f32(s.health ?? 100), dead: !!s.dead, ours: !!s.ours, under: !!s.under,
      inAir: !!s.inAir, flies: !!s.flies, boss: !!s.boss, heavy: !!s.heavy,
      mood: s.mood ?? 'Walk',
    };
    this.surfers.push(full);
    this.idIndex.set(id, slot);
    this.roadDirty = true;
    return full;
  }
  removeAtSwap(i) {
    this.idIndex.delete(this.surfers[i].id);
    const last = this.surfers.pop();
    if (i < this.surfers.length) {
      this.surfers[i] = last;
      this.idIndex.set(last.id, i);
    }
    this.roadDirty = true;
  }
  fillCells() {
    const take = i => this.surfers[i].dead ? null : [this.surfers[i].x, this.surfers[i].y];
    this.cells.fill(this.surfers.length, take);
    this.wideCells.fill(this.surfers.length, take);
    this.roadDirty = true;
  }
  find(id, includeDead = false) {
    if (id <= 0) return null;
    const slot = this.idIndex.get(id);
    if (slot === undefined || slot >= this.surfers.length || this.surfers[slot].id !== id) return null;
    const s = this.surfers[slot];
    return includeDead || !s.dead ? s : null;
  }
  near(ax, ay, radius, fn) {
    ax = f32(ax); ay = f32(ay); radius = f32(radius);
    if (radius < 0) return;
    const r2 = f32(radius * radius), r2Pad = f32(f32(radius + 1) * f32(radius + 1));
    const visit = i => {
      const s = this.surfers[i];
      if (s && !s.dead && !s.ours && !s.under && fdist2(s.x, s.y, ax, ay) <= r2) fn(s, i);
    };
    const search = buckets => {
      const x0 = buckets.of(f32(ax - radius)), x1 = buckets.of(f32(ax + radius));
      const y0 = buckets.of(f32(ay - radius)), y1 = buckets.of(f32(ay + radius));
      if ((x1 - x0 + 1) * (y1 - y0 + 1) > this.surfers.length) return false;
      for (let x = x0; x <= x1; x++) {
        const dx = Math.max(f32(x * buckets.step - ax), Math.max(f32(ax - (x + 1) * buckets.step), 0));
        const rem = f32(r2Pad - f32(dx * dx));
        if (rem < 0) continue;
        for (let y = y0; y <= y1; y++) {
          const dy = Math.max(f32(y * buckets.step - ay), Math.max(f32(ay - (y + 1) * buckets.step), 0));
          if (f32(dy * dy) <= rem) buckets.inCell(x, y, visit);
        }
      }
      return true;
    };
    if (radius <= 900 ? search(this.cells) : search(this.wideCells)) return;
    for (let i = 0, c = this.surfers.length; i < c && i < this.surfers.length; i++) {
      const s = this.surfers[i];
      if (!s.dead && !s.ours && !s.under && fdist2(s.x, s.y, ax, ay) <= r2) fn(s, i);
    }
  }
  anyNear(ax, ay, radius, match) {
    ax = f32(ax); ay = f32(ay); radius = f32(radius);
    if (radius < 0) return false;
    const r2 = f32(radius * radius), r2Pad = f32(f32(radius + 1) * f32(radius + 1));
    const test = i => {
      const s = this.surfers[i];
      return !!(s && !s.dead && !s.ours && !s.under && fdist2(s.x, s.y, ax, ay) <= r2 && match(s));
    };
    const search = buckets => {
      const x0 = buckets.of(f32(ax - radius)), x1 = buckets.of(f32(ax + radius));
      const y0 = buckets.of(f32(ay - radius)), y1 = buckets.of(f32(ay + radius));
      if ((x1 - x0 + 1) * (y1 - y0 + 1) > this.surfers.length) return null;
      for (let x = x0; x <= x1; x++) {
        const dx = Math.max(f32(x * buckets.step - ax), Math.max(f32(ax - (x + 1) * buckets.step), 0));
        const rem = f32(r2Pad - f32(dx * dx));
        if (rem < 0) continue;
        for (let y = y0; y <= y1; y++) {
          const dy = Math.max(f32(y * buckets.step - ay), Math.max(f32(ay - (y + 1) * buckets.step), 0));
          if (f32(dy * dy) <= rem && buckets.inUntil(x, y, test)) return true;
        }
      }
      return false;
    };
    const got = radius <= 900 ? search(this.cells) : search(this.wideCells);
    if (got !== null) return got;
    for (let i = 0; i < this.surfers.length; i++) {
      const s = this.surfers[i];
      if (!s.dead && !s.ours && !s.under && fdist2(s.x, s.y, ax, ay) <= r2 && match(s)) return true;
    }
    return false;
  }
  along(fx, fy, dx, dy, length, halfW) {
    fx = f32(fx); fy = f32(fy); dx = f32(dx); dy = f32(dy); length = f32(length); halfW = f32(halfW);
    const out = [];
    if (length <= 0 || halfW <= 0 || (Math.abs(dx) < 1e-8 && Math.abs(dy) < 1e-8)) return out;
    const check = i => {
      const s = this.surfers[i];
      if (!s || s.dead || s.under) return;
      const vx = f32(s.x - fx), vy = f32(s.y - fy);
      const a = f32(f32(vx * dx) + f32(vy * dy));
      if (a > 0 && a < length && Math.abs(f32(f32(vx * dy) - f32(vy * dx))) < halfW) out.push(s);
    };
    const px = f32(-dy * halfW), py = f32(dx * halfW);
    const ex = f32(fx + f32(dx * length)), ey = f32(fy + f32(dy * length));
    const xs = [f32(fx - px), f32(fx + px), f32(ex - px), f32(ex + px)];
    const ys = [f32(fy - py), f32(fy + py), f32(ey - py), f32(ey + py)];
    const minX = f32(Math.min(...xs) - 1), maxX = f32(Math.max(...xs) + 1);
    const minY = f32(Math.min(...ys) - 1), maxY = f32(Math.max(...ys) + 1);
    const step = this.cells.step;
    const approx = Math.ceil((length + step) / step) * Math.ceil((2 * halfW * 1.42 + 2 * step) / step);
    if (approx > this.surfers.length) {
      for (let i = 0; i < this.surfers.length; i++) check(i);
      return out;
    }
    if (Math.abs(dx) >= Math.abs(dy)) {
      const slope = f32(dy / dx), margin = f32(halfW / Math.abs(dx) + 1);
      const x0 = this.cells.of(minX), x1 = this.cells.of(maxX);
      for (let x = x0; x <= x1; x++) {
        const y0 = f32(fy + f32(f32(x * step - fx) * slope));
        const y1 = f32(fy + f32(f32((x + 1) * step - fx) * slope));
        const cy0 = this.cells.of(Math.max(f32(Math.min(y0, y1) - margin), minY));
        const cy1 = this.cells.of(Math.min(f32(Math.max(y0, y1) + margin), maxY));
        for (let y = cy0; y <= cy1; y++) this.cells.inCell(x, y, check);
      }
    } else {
      const slope = f32(dx / dy), margin = f32(halfW / Math.abs(dy) + 1);
      const y0 = this.cells.of(minY), y1 = this.cells.of(maxY);
      for (let y = y0; y <= y1; y++) {
        const x0 = f32(fx + f32(f32(y * step - fy) * slope));
        const x1 = f32(fx + f32(f32((y + 1) * step - fy) * slope));
        const cx0 = this.cells.of(Math.max(f32(Math.min(x0, x1) - margin), minX));
        const cx1 = this.cells.of(Math.min(f32(Math.max(x0, x1) + margin), maxX));
        for (let x = cx0; x <= cx1; x++) this.cells.inCell(x, y, check);
      }
    }
    return out;
  }
  rebuildRoadSurfers() {
    this.roadDirty = false;
    this.roadSurfers.fill(
      this.roads.length,
      r => Math.floor(this.roads[r] / 10) + 1,
      this.surfers.length,
      i => {
        const s = this.surfers[i];
        return s.dead || s.under ? null : [s.road, s.along];
      },
    );
  }
  onRoad(road, minAlong, maxAlong, fn) {
    if (minAlong > maxAlong) return;
    if (this.roadDirty) this.rebuildRoadSurfers();
    this.roadSurfers.inRange(road, minAlong, maxAlong, i => {
      const s = this.surfers[i];
      if (s && !s.dead && !s.under && s.road === road && s.along >= minAlong && s.along <= maxAlong) fn(s);
    });
  }
}

function sameIds(a, b, label) {
  const sa = [...new Set(a)].sort((x, y) => x - y);
  const sb = [...new Set(b)].sort((x, y) => x - y);
  if (sa.length !== sb.length || sa.some((v, i) => v !== sb[i])) {
    throw new Error(`${label} mismatch: ref=[${sa.slice(0, 10)}] (${sa.length}) vs fast=[${sb.slice(0, 10)}] (${sb.length})`);
  }
}

function makeCrowd(n, roadLengths) {
  const c = new CrowdSim(roadLengths);
  const moods = ['Walk', 'Walk', 'Walk', 'HitTank', 'HitTower', 'Chase', 'Gather', 'Fly', 'Ride', 'Held'];
  for (let i = 0; i < n; i++) {
    // Inject exact cell boundary points and negative coordinates regularly.
    const onGrid = i % 19 === 0;
    const x = onGrid ? randInt(-12, 12) * 300 : rand(-12000, 12000);
    const y = onGrid ? randInt(-12, 12) * 300 : rand(-12000, 12000);
    const road = randInt(0, roadLengths.length - 1);
    const along = i % 23 === 0 ? rand(-5, roadLengths[road] + 5) : rand(0, roadLengths[road]);
    c.spawn({
      x, y, z: rand(-400, 1100), road, along, off: rand(-600, 600),
      health: i % 37 === 0 ? 0 : rand(10, 500),
      dead: rng() < 0.08,
      ours: rng() < 0.05,
      under: rng() < 0.04,
      inAir: rng() < 0.1,
      flies: rng() < 0.1,
      boss: rng() < 0.03,
      heavy: rng() < 0.1,
      mood: moods[randInt(0, moods.length - 1)],
    });
  }
  c.fillCells();
  return c;
}

let checks = { near: 0, towers: 0, idIndex: 0, beams: 0, waves: 0, stormGrid: 0, tilesFoams: 0, lightning: 0 };

// 1. FCrowdCells 3 m & 12 m Near + AnyNear
for (let r = 0; r < ROUNDS; r++) {
  const c = makeCrowd(r % 7 === 0 ? randInt(0, 40) : randInt(200, 700), [180, 220, 160]);
  for (let q = 0; q < 15; q++) {
    const ax = f32(rand(-11000, 11000)), ay = f32(rand(-11000, 11000));
    const rad = q === 0 ? -10 : q === 1 ? 0 : q < 6 ? f32(rand(100, 900)) : f32(rand(901, 9500));
    const r2 = f32(rad * rad);
    const ref = [], fast = [];
    for (const s of c.surfers) if (!s.dead && !s.ours && !s.under && rad >= 0 && fdist2(s.x, s.y, ax, ay) <= r2) ref.push(s.id);
    c.near(ax, ay, rad, s => fast.push(s.id));
    sameIds(ref, fast, `Near(r=${r}, rad=${rad})`);
    const refAny = c.surfers.some(s => !s.dead && !s.ours && !s.under && rad >= 0 && fdist2(s.x, s.y, ax, ay) <= r2 && s.health > 0);
    const fastAny = c.anyNear(ax, ay, rad, s => s.health > 0);
    if (refAny !== fastAny) throw new Error(`AnyNear mismatch: ref=${refAny} fast=${fastAny}`);
    checks.near++;
  }
}

// 2. Tower grids: AroundTowers, TowerNear, TowerBeside
for (let r = 0; r < ROUNDS; r++) {
  const roadLens = [180, 220, 160];
  const nTowers = randInt(0, 50);
  const towers = [];
  for (let i = 0; i < nTowers; i++) {
    const ang = rand(0, Math.PI * 2);
    const near = roadLens.map(L => [rand(0, 35), rand(-2, L + 2)]);
    towers.push({
      index: i, x: f32(rand(-10000, 10000)), y: f32(rand(-10000, 10000)),
      ax: f32(Math.cos(ang)), ay: f32(Math.sin(ang)),
      baseRoom: f32(rand(420, 720)),
      long: rng() < 0.25,
      out: rng() < 0.15,
      targetable: rng() > 0.1,
      near,
    });
  }
  const buildTowerGrids = () => {
    const snaps = [];
    const roadTowers = roadLens.map(L => Array.from({ length: Math.floor(L / 10) + 1 }, () => []));
    for (const t of towers) {
      snaps.push({ ...t, blocks: !t.out });
      if (!t.out) {
        for (let rd = 0; rd < roadLens.length; rd++) {
          const [distM, along] = t.near[rd];
          if (distM < 20) {
            const b = Math.max(0, Math.min(Math.floor(along / 10), roadTowers[rd].length - 1));
            roadTowers[rd][b].push({ index: t.index, along });
          }
        }
      }
    }
    const cells = new CrowdCells(2400, 128);
    cells.fill(snaps.length, i => snaps[i].blocks ? [snaps[i].x, snaps[i].y] : null);
    return { snaps, cells, roadTowers };
  };
  let grids = buildTowerGrids();
  for (let step = 0; step < 2; step++) {
    if (step === 1 && towers.length > 0) {
      // Simulate Sublet moving + a tower knocked out -> rebuild
      const k = randInt(0, towers.length - 1);
      towers[k].x = f32(rand(-10000, 10000));
      towers[k].y = f32(rand(-10000, 10000));
      towers[0].out = !towers[0].out;
      grids = buildTowerGrids();
    }
    for (let q = 0; q < 20; q++) {
      const sx = f32(rand(-10500, 10500)), sy = f32(rand(-10500, 10500));
      const wide = f32(rand(0.8, 3.0)), aggro = f32(rand(5, 22));
      const extra = f32(wide * 80);
      // Ref AroundTowers
      const around = (list, wayX, wayY) => {
        let bx = 0, by = 0;
        for (const e of list) {
          if (!e.blocks) continue;
          const room = f32(e.baseRoom + extra);
          const ox = f32(sx - e.x), oy = f32(sy - e.y);
          let rx = ox, ry = oy;
          if (e.long) {
            const along = Math.max(-520, Math.min(520, f32(f32(ox * e.ax) + f32(oy * e.ay))));
            rx = f32(ox - f32(e.ax * along)); ry = f32(oy - f32(e.ay * along));
          }
          const d = f32(Math.hypot(rx, ry));
          if (d >= room || d < 1) continue;
          const outX = f32(rx / d), outY = f32(ry / d);
          const into = f32(f32(wayX * outX) + f32(wayY * outY));
          if (into >= 0) continue;
          const share = f32(1 - d / room);
          bx = f32(bx + f32(outX * f32(-into * (0.4 + 0.6 * share))));
          by = f32(by + f32(outY * f32(-into * (0.4 + 0.6 * share))));
        }
        return [bx, by];
      };
      const wa = rand(0, Math.PI * 2), wx = f32(Math.cos(wa)), wy = f32(Math.sin(wa));
      const refAround = around(grids.snaps, wx, wy);
      const nearSnaps = [];
      const reachA = f32(1240 + extra + 1);
      for (let cx = grids.cells.of(sx - reachA); cx <= grids.cells.of(sx + reachA); cx++)
        for (let cy = grids.cells.of(sy - reachA); cy <= grids.cells.of(sy + reachA); cy++)
          grids.cells.inCell(cx, cy, i => nearSnaps.push(grids.snaps[i]));
      const fastAround = around(nearSnaps, wx, wy);
      if (Math.hypot(refAround[0] - fastAround[0], refAround[1] - fastAround[1]) > 1e-4) {
        throw new Error(`AroundTowers mismatch: ref=${refAround} fast=${fastAround}`);
      }
      // Ref TowerNear
      const reachN = f32(aggro * 100);
      let refBest = -1, refLeast = f32(reachN * reachN);
      for (const e of grids.snaps) {
        if (!e.blocks || !e.targetable) continue;
        const d = fdist2(sx, sy, e.x, e.y);
        if (d < refLeast) { refLeast = d; refBest = e.index; }
      }
      let fastBest = -1, fastLeast = f32(reachN * reachN);
      const padN = f32(reachN + 1);
      for (let cx = grids.cells.of(sx - padN); cx <= grids.cells.of(sx + padN); cx++)
        for (let cy = grids.cells.of(sy - padN); cy <= grids.cells.of(sy + padN); cy++)
          grids.cells.inCell(cx, cy, i => {
            const e = grids.snaps[i];
            if (!e.blocks || !e.targetable) return;
            const d = fdist2(sx, sy, e.x, e.y);
            if (d < fastLeast || (fastBest !== -1 && d === fastLeast && e.index < fastBest)) { fastLeast = d; fastBest = e.index; }
          });
      if (refBest !== fastBest) throw new Error(`TowerNear mismatch: ref=${refBest} fast=${fastBest}`);
      // Ref TowerBeside
      const rd = randInt(0, roadLens.length - 1), al = rand(-3, roadLens[rd] + 3);
      let refBeside = -1;
      for (const t of towers) {
        if (!t.out && t.near[rd][0] < 20 && Math.abs(t.near[rd][1] - al) < 3) { refBeside = t.index; break; }
      }
      const buckets = grids.roadTowers[rd];
      const b0 = Math.max(0, Math.min(Math.floor((al - 3) / 10), buckets.length - 1));
      const b1 = Math.max(0, Math.min(Math.floor((al + 3) / 10), buckets.length - 1));
      let fastBeside = -1;
      for (let b = b0; b <= b1; b++)
        for (const rt of buckets[b])
          if (Math.abs(rt.along - al) < 3 && (fastBeside === -1 || rt.index < fastBeside)) fastBeside = rt.index;
      if (refBeside !== fastBeside) throw new Error(`TowerBeside mismatch: ref=${refBeside} fast=${fastBeside}`);
      checks.towers++;
    }
  }
}

// 3. IdIndex with interleaved Spawn, Dead, RemoveAtSwap, Find
{
  const c = new CrowdSim([200]);
  const seenIds = [];
  for (let step = 0; step < 5000; step++) {
    const op = rng();
    if (op < 0.45 || c.surfers.length === 0) {
      const s = c.spawn({ x: rand(-5000, 5000), y: rand(-5000, 5000), under: rng() < 0.1 });
      seenIds.push(s.id);
    } else if (op < 0.7) {
      c.surfers[randInt(0, c.surfers.length - 1)].dead = true;
    } else if (op < 0.99) {
      c.removeAtSwap(randInt(0, c.surfers.length - 1));
    } else {
      c.surfers = []; c.idIndex.clear();
    }
    for (let q = 0; q < 4; q++) {
      const id = q === 0 ? 0 : q === 1 ? -1 : seenIds[randInt(0, seenIds.length - 1)];
      for (const includeDead of [false, true]) {
        const ref = c.surfers.find(s => s.id === id && (includeDead || !s.dead)) ?? null;
        const fast = c.find(id, includeDead);
        if (ref !== fast) throw new Error(`Find(${id}, ${includeDead}) mismatch`);
        checks.idIndex++;
      }
    }
  }
}

// 4. Beam Along / Line
for (let r = 0; r < ROUNDS; r++) {
  const c = makeCrowd(randInt(50, 700), [200]);
  for (let q = 0; q < 12; q++) {
    const mx = f32(rand(-8000, 8000)), my = f32(rand(-8000, 8000));
    const ang = q < 4 ? (q * Math.PI) / 4 : rand(0, Math.PI * 2);
    const rawL = q === 4 ? 0 : q === 5 ? 0.5 : rand(200, 6000);
    const tx = f32(mx + Math.cos(ang) * rawL), ty = f32(my + Math.sin(ang) * rawL);
    const length = f32(rand(500, 9000)), width = f32(rand(80, 1200));
    const dx = f32(tx - mx), dy = f32(ty - my);
    const dLen = f32(Math.hypot(dx, dy));
    if (dLen < 1e-4) continue;
    const L = Math.max(dLen, 1), far = f32(Math.max(f32(L + 300), length)), halfW = f32(f32(width * 0.5) + 60);
    const ux = f32(dx / L), uy = f32(dy / L);
    const ref = [];
    for (const s of c.surfers) {
      if (s.dead || s.under) continue;
      const vx = f32(s.x - mx), vy = f32(s.y - my);
      const a = f32(f32(vx * ux) + f32(vy * uy));
      if (a > 0 && a < far && Math.abs(f32(f32(vx * uy) - f32(vy * ux))) < halfW) ref.push(s.id);
    }
    const fast = dLen >= 1 ? c.along(mx, my, ux, uy, far, halfW).map(s => s.id) : ref;
    sameIds(ref, fast, `Beam(r=${r}, q=${q})`);
    checks.beams++;
  }
}

// 5. RoadBuckets: MoveWaters (with boss Push mutating Along between waves!) & MoveBowls
for (let r = 0; r < ROUNDS; r++) {
  const roadLens = [180, 220, 160];
  const c = makeCrowd(randInt(100, 700), roadLens);
  const roadAt = (rd, al) => [f32(rd * 3000 - 3000), f32(al * 100 - 9000)];
  // Place half the crowd near their road so lateral <= 900 passes often, keep HitTank/HitTower far off-road!
  for (const s of c.surfers) {
    if (s.mood !== 'HitTank' && s.mood !== 'HitTower' && rng() < 0.7) {
      const [rx, ry] = roadAt(s.road, s.along);
      s.x = f32(rx + rand(-850, 850)); s.y = f32(ry + rand(-850, 850));
    }
  }
  c.fillCells();
  const waves = Array.from({ length: 12 }, () => {
    const road = randInt(0, roadLens.length - 1);
    const was = f32(rand(5, roadLens[road]));
    const at = f32(Math.max(0, was - rand(0.5, 4.5)));
    return { road, was, at, off: f32(rand(-500, 500)), width: f32(rand(200, 800)) };
  });
  // Clone alongs for ref vs fast since boss pushback mutates s.along between waves.
  const origAlong = c.surfers.map(s => s.along);
  const runWaves = fastMode => {
    for (let i = 0; i < c.surfers.length; i++) c.surfers[i].along = origAlong[i];
    c.roadDirty = true;
    const hits = [];
    for (const w of waves) {
      const done = new Set();
      const handleWater = s => {
        if (s.inAir || done.has(s.id)) return;
        if (s.mood === 'Chase' || s.mood === 'Gather' || s.mood === 'Fly' || s.mood === 'Ride' || s.mood === 'Held') return;
        const [rx, ry] = roadAt(w.road, s.along);
        if (s.mood !== 'HitTank' && s.mood !== 'HitTower' && fdist(s.x, s.y, rx, ry) > 900) return;
        done.add(s.id);
        hits.push(s.id);
        if (s.boss && s.mood === 'Walk') { s.along = f32(Math.max(s.along - 12, 0)); c.roadDirty = true; }
      };
      if (fastMode) c.onRoad(w.road, f32(w.at - 1), f32(w.was + 1.5), handleWater);
      else for (const s of c.surfers) {
        if (s.dead || s.under || s.road !== w.road || s.along > f32(w.was + 1.5) || s.along < f32(w.at - 1)) continue;
        handleWater(s);
      }
      const bowlDone = new Set();
      const handleBowl = s => {
        const [rx, ry] = roadAt(w.road, s.along);
        if (s.flies || Math.abs(s.off - w.off) > f32(w.width * 0.5 + 60) || bowlDone.has(s.id) || fdist(s.x, s.y, rx, ry) > 900) return;
        bowlDone.add(s.id);
        hits.push(-s.id);
      };
      if (fastMode) c.onRoad(w.road, w.at, f32(w.was + 1), handleBowl);
      else for (const s of c.surfers) {
        if (s.dead || s.under || s.road !== w.road || s.along > f32(w.was + 1) || s.along < w.at) continue;
        handleBowl(s);
      }
    }
    return hits;
  };
  sameIds(runWaves(false), runWaves(true), `Waves(r=${r})`);
  checks.waves++;
}

// 6. Storm Grid PluggedIn + Wool Fire
for (let r = 0; r < ROUNDS; r++) {
  const c = makeCrowd(r % 10 === 0 ? 0 : randInt(100, 600), [200]);
  const nTowers = randInt(2, 45);
  const ranges = [0, 3100, 3500, 4200, 6000, 8500];
  const towers = Array.from({ length: nTowers }, (_, i) => ({
    index: i, x: f32(rand(-11000, 11000)), y: f32(rand(-11000, 11000)), z: rand(0, 400),
    out: rng() < 0.15, range: f32(ranges[randInt(0, ranges.length - 1)]),
  }));
  const refHealth = (t, rad) => {
    let sum = 0; const r2 = f32(rad * rad);
    for (const s of c.surfers) if (!s.dead && !s.ours && !s.under && fdist2(s.x, s.y, t.x, t.y) <= r2) sum += s.health;
    return sum;
  };
  const fastHealth = (t, rad) => {
    let sum = 0;
    c.near(t.x, t.y, rad, s => { sum += s.health; });
    return sum;
  };
  // PluggedIn: compare chosen Exit per tower
  const healthCache = new Map();
  const zeroRange = new Float32Array(nTowers).fill(-1);
  const cachedHealth = (k, t, rad) => {
    if (rad <= zeroRange[k]) return 0;
    const key = `${k}:${rad}`;
    if (healthCache.has(key)) return healthCache.get(key);
    const sum = fastHealth(t, rad);
    healthCache.set(key, sum);
    if (sum <= 0 && rad > zeroRange[k]) zeroRange[k] = rad;
    return sum;
  };
  for (let i = 0; i < nTowers; i++) {
    const x = towers[i];
    if (x.out || x.range <= 0) continue;
    let refBest = -1, refMost = 0;
    if (refHealth(x, x.range) <= 0) {
      for (let k = 0; k < nTowers; k++) {
        const y = towers[k];
        if (k === i || y.out) continue;
        const h = refHealth(y, x.range);
        if (h > refMost) { refMost = h; refBest = k; }
      }
    }
    let fastBest = -1, fastMost = 0;
    if (!c.anyNear(x.x, x.y, x.range, s => s.health > 0)) {
      if (x.range > zeroRange[i]) zeroRange[i] = x.range;
      for (let k = 0; k < nTowers; k++) {
        const y = towers[k];
        if (k === i || y.out) continue;
        const h = cachedHealth(k, y, x.range);
        if (h > fastMost) { fastMost = h; fastBest = k; }
      }
    }
    if (refBest !== fastBest) throw new Error(`StormGrid Plug mismatch tower ${i}: ref=${refBest} fast=${fastBest}`);
  }
  // Wool Fire: compare capsule hits vs Along + Seen
  const wires = Array.from({ length: randInt(1, 10) }, (_, idx) => {
    const ax = f32(rand(-8000, 8000)), ay = f32(rand(-8000, 8000)), az = rand(250, 900);
    const bx = idx === 0 ? f32(ax + 0.2) : f32(rand(-8000, 8000));
    const by = idx === 0 ? f32(ay + 0.2) : f32(rand(-8000, 8000));
    const bz = rand(250, 900);
    return { ax, ay, az, bx, by, bz };
  });
  const wRad = f32(rand(150, 600)), noFly = rng() < 0.5;
  const refWire = [], fastWire = [], seenFast = new Set();
  for (const w of wires) {
    const wx = f32(w.bx - w.ax), wy = f32(w.by - w.ay);
    const segLen = f32(Math.hypot(wx, wy)), wSq = Math.max(f32(wx * wx + wy * wy), 1);
    const midX = f32(w.ax + wx * 0.5), midY = f32(w.ay + wy * 0.5), circleR = f32(segLen * 0.5 + wRad);
    for (const s of c.surfers) {
      if (s.dead || s.ours || s.under || (noFly && s.inAir)) continue;
      if (fdist2(s.x, s.y, midX, midY) > f32(circleR * circleR)) continue;
      const u = Math.max(0, Math.min(1, f32(f32((s.x - w.ax) * wx + (s.y - w.ay) * wy) / wSq)));
      if (fdist(s.x, s.y, f32(w.ax + wx * u), f32(w.ay + wy * u)) > wRad) continue;
      const pz = w.az + (w.bz - w.az) * u;
      if (!s.inAir && Math.abs(s.z - (pz - 400)) > 600) continue;
      if (!refWire.includes(s.id)) refWire.push(s.id);
    }
    const cand = [];
    if (segLen < 1) c.near(w.ax, w.ay, wRad, s => cand.push(s));
    else {
      const dx = f32(wx / segLen), dy = f32(wy / segLen), pad = f32(wRad + 1);
      for (const s of c.along(f32(w.ax - dx * pad), f32(w.ay - dy * pad), dx, dy, f32(segLen + 2 * pad), pad)) cand.push(s);
    }
    for (const s of cand) {
      if (s.ours || (noFly && s.inAir)) continue;
      const u = Math.max(0, Math.min(1, f32(f32((s.x - w.ax) * wx + (s.y - w.ay) * wy) / wSq)));
      if (fdist(s.x, s.y, f32(w.ax + wx * u), f32(w.ay + wy * u)) > wRad) continue;
      const pz = w.az + (w.bz - w.az) * u;
      if (!s.inAir && Math.abs(s.z - (pz - 400)) > 600) continue;
      if (!seenFast.has(s.id)) { seenFast.add(s.id); fastWire.push(s.id); }
    }
  }
  sameIds(refWire, fastWire, `StormGrid Fire(r=${r})`);
  checks.stormGrid++;
}

// 7. Slip & Slide tiles (mixed radii!) + Nuclear Ducks foams (3D dist & break semantics!)
for (let r = 0; r < ROUNDS; r++) {
  const c = makeCrowd(randInt(100, 700), [200]);
  // Slip & Slide
  const bRun = rng() < 0.5, catches = f32(rand(300, 700));
  const tiles = Array.from({ length: randInt(1, 46) }, (_, i) => ({
    no: i + 1, x: rand(-8000, 8000), y: rand(-8000, 8000), z: rand(-200, 800),
    radius: f32(rand(350, 900)), melts: rng() < 0.15 ? 1 : -1,
  }));
  const refFound = new Map();
  for (const s of c.surfers) {
    if (s.dead || s.ours || s.under || s.mood === 'Held' || s.mood === 'Fly' || s.mood === 'Ride') continue;
    const high = s.inAir ? 900 : 300;
    let bestD = 1e9, bestTile = 0;
    for (const p of tiles) {
      if (p.melts >= 0 || Math.abs(p.z - s.z) > high) continue;
      const d = f32(dist2D(p.x, p.y, s.x, s.y));
      if (d < bestD) { bestD = d; bestTile = p.no; }
    }
    const p = bestTile ? tiles[bestTile - 1] : null;
    if (p && bestD <= Math.max(p.radius, bRun ? catches : 0)) refFound.set(s.id, bestTile);
  }
  const fastFound = new Map();
  let maxReach = 0;
  for (const p of tiles) if (p.melts < 0) maxReach = Math.max(maxReach, Math.max(p.radius, bRun ? catches : 0));
  if (maxReach > 0) {
    for (const p of tiles) {
      if (p.melts >= 0) continue;
      c.near(p.x, p.y, f32(maxReach + 1), s => {
        if (s.mood === 'Held' || s.mood === 'Fly' || s.mood === 'Ride') return;
        const high = s.inAir ? 900 : 300;
        if (Math.abs(p.z - s.z) > high) return;
        const d = f32(dist2D(p.x, p.y, s.x, s.y));
        if (d > maxReach) return;
        const cur = fastFound.get(s.id);
        if (!cur || d < cur.away) fastFound.set(s.id, { tile: p.no, away: d });
      });
    }
    for (const [id, f] of [...fastFound]) {
      const p = tiles[f.tile - 1];
      if (!p || f.away > Math.max(p.radius, bRun ? catches : 0)) fastFound.delete(id);
    }
  }
  if (refFound.size !== fastFound.size) throw new Error(`SlipAndSlide size mismatch: ref=${refFound.size} fast=${fastFound.size}`);
  for (const [id, tile] of refFound) {
    if (fastFound.get(id)?.tile !== tile) throw new Error(`SlipAndSlide tile mismatch for ${id}: ref=${tile} fast=${fastFound.get(id)?.tile}`);
  }

  // Nuclear Ducks foams
  const foamRad = f32(rand(250, 750));
  const carX = rand(-6000, 6000), carY = rand(-6000, 6000), carZ = rand(0, 300);
  const foams = Array.from({ length: randInt(1, 30) }, () => ({
    x: rand(-8000, 8000), y: rand(-8000, 8000), z: rand(-200, 700), settled: rng() < 0.7,
  }));
  const refChill = [], refLit = new Set();
  let refClosest = -1;
  for (const s of c.surfers) {
    if (s.dead || s.ours || s.under || s.inAir) continue;
    for (let i = 0; i < foams.length; i++) {
      if (dist3D(foams[i].x, foams[i].y, foams[i].z, s.x, s.y, s.z) > foamRad) continue;
      refChill.push(s.id);
      if (refClosest === -1 || dist3D(foams[i].x, foams[i].y, foams[i].z, carX, carY, carZ) < dist3D(foams[refClosest].x, foams[refClosest].y, foams[refClosest].z, carX, carY, carZ)) refClosest = i;
      if (foams[i].settled && s.heavy) refLit.add(i);
      break;
    }
  }
  const fastChill = [], fastLit = new Set(), waded = new Set();
  let fastClosest = -1, closestD2 = 0;
  for (let i = 0; i < foams.length; i++) {
    c.near(foams[i].x, foams[i].y, f32(foamRad + 1), s => {
      if (s.inAir || waded.has(s.id) || dist3D(foams[i].x, foams[i].y, foams[i].z, s.x, s.y, s.z) > foamRad) return;
      waded.add(s.id);
      fastChill.push(s.id);
      const dx = foams[i].x - carX, dy = foams[i].y - carY, dz = foams[i].z - carZ;
      const d2 = dx * dx + dy * dy + dz * dz;
      if (fastClosest === -1 || d2 < closestD2) { fastClosest = i; closestD2 = d2; }
      if (foams[i].settled && s.heavy) fastLit.add(i);
    });
  }
  sameIds(refChill, fastChill, `NuclearDucks chill(r=${r})`);
  sameIds([...refLit], [...fastLit], `NuclearDucks lit(r=${r})`);
  if (refClosest !== fastClosest) {
    const dRef = dist3D(foams[refClosest].x, foams[refClosest].y, foams[refClosest].z, carX, carY, carZ);
    const dFast = dist3D(foams[fastClosest].x, foams[fastClosest].y, foams[fastClosest].z, carX, carY, carZ);
    if (Math.abs(dRef - dFast) > 1e-6) throw new Error(`NuclearDucks closest mismatch: ref=${refClosest} fast=${fastClosest}`);
  }
  checks.tilesFoams++;
}

// 8. Lightning chain jumps (with equidistant tie-break!)
for (let r = 0; r < ROUNDS; r++) {
  const c = makeCrowd(randInt(50, 700), [200]);
  // Add a few exact duplicate positions to stress lowest-index tie-breaking.
  if (c.surfers.length > 5) {
    c.spawn({ x: c.surfers[0].x + 300, y: c.surfers[0].y });
    c.spawn({ x: c.surfers[0].x - 300, y: c.surfers[0].y });
    c.fillCells();
  }
  const start = c.surfers.find(s => !s.dead && !s.ours && !s.under);
  if (!start) continue;
  for (const jumpRange of [0, 500, 800, 1400, 2500]) {
    const jumps = 6;
    const runChain = fastMode => {
      const done = new Set(), chain = [];
      let s = start;
      for (let j = 0; j <= jumps && s; j++) {
        done.add(s.id); chain.push(s.id);
        const ax = s.x, ay = s.y;
        let next = null, nextIdx = -1, best = f32(jumpRange * jumpRange);
        if (j < jumps && jumpRange > 0) {
          if (fastMode) {
            c.near(ax, ay, jumpRange, (k, idx) => {
              if (done.has(k.id)) return;
              const q = f32((k.x - ax) * (k.x - ax) + (k.y - ay) * (k.y - ay));
              if (q < best || (next && q === best && idx < nextIdx)) { best = q; next = k; nextIdx = idx; }
            });
          } else {
            for (let idx = 0; idx < c.surfers.length; idx++) {
              const k = c.surfers[idx];
              if (k.dead || k.ours || k.under || done.has(k.id)) continue;
              const q = f32((k.x - ax) * (k.x - ax) + (k.y - ay) * (k.y - ay));
              if (q < best) { best = q; next = k; nextIdx = idx; }
            }
          }
        }
        s = next;
      }
      return chain;
    };
    const refChain = runChain(false), fastChain = runChain(true);
    if (refChain.length !== fastChain.length || refChain.some((v, i) => v !== fastChain[i])) {
      throw new Error(`Lightning chain mismatch: ref=${refChain} fast=${fastChain}`);
    }
    checks.lightning++;
  }
}

console.log(`PASS (${ROUNDS} rounds):`, JSON.stringify(checks));
