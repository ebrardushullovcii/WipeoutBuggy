// The rough stage of the harness: whole rounds as plain numbers, with the simple simulation in sim/ and the same players and mixes as the exact stage.
// Surfers, towers and the car are only places and numbers here, in steps of a quarter second. mixes.py starts this, once per processor core.
// Use: node rough.mjs <repo> [file with one task per line, or they come in one by one]. Every finished round comes out as one line, with the same fields as from the exact stage.
import fs from 'node:fs'; import readline from 'node:readline'; import path from 'node:path'; import { pathToFileURL } from 'node:url';
const [repo, file] = process.argv.slice(2), from = f => import(pathToFileURL(path.join(repo, 'sim', f)).href);
const { load } = await from('load.mjs'), { Round, DT } = await from('game.mjs'), { Brain } = await from('players.mjs'), roam = await from('roam.mjs'), { flyMelons } = await from('specials.mjs'), { swingAtCar } = await from('attacks.mjs'), { guarded, runPools, runGuards, runMerged } = await from('more-towers.mjs'), { Fields } = await from('fields.mjs'), dustin = await from('dustin.mjs');

// ---------- what makes both stages agree ----------
const WALK = 0.96;
// In the game everybody stays on the road for now (ACrowd::FreeShare), and what the simple simulation says about roaming is only an offer.
const ROADS = {share: 0, type: {SmallSurfer: 0, TowerBreaker: 0}};
// How much stronger or weaker towers and weapons are than the simple simulation says, measured against the exact stage. Car stands for every weapon that isn't in there.
const MORE = {...JSON.parse(fs.readFileSync(path.join(import.meta.dirname, 'rough_strength.json')))};
// ---------- faster questions ----------
// Nobody walks to a gate, so the way to each of the 16 is never needed.
const whole = Fields.prototype.spread, NOWHERE = new Uint16Array(0); if (!ROADS.share) Fields.prototype.spread = function (seeds) { return seeds.length === 1 ? NOWHERE : whole.call(this, seeds); };
const CELL = 8, WIDE = 160, HALF = CELL*WIDE/2, place = v => Math.max(0, Math.min(WIDE - 1, Math.floor((v + HALF)/CELL)));
// Everybody has the same fields from the start. Fields that only some get later would make every question about them slow. The first one who comes ashore shows which there are.
const LATE = ['free', 'gate', 'leaveAt', 'sway', 'way', 'pack', 'tried', 'number', 'swing', 'back', 'been', 'look', 'slowWay', 'changed', 'grudge', 'grudgeAt', 'pricked', 'washed', 'weak', 'weakUntil', 'worn', 'wornUntil', 'cd', 'swings', 'trick', 'turns', 'waveAt', 'ring', 'home'];
let Foe; const foeLike = e => { const all = [...new Set([...Object.keys(e), ...LATE])]; return new Function('e', `${all.map(k => `this.${k} = e.${k};`).join(' ')} this.free ??= false; this.gate ??= -1;`); };
const SPECIAL = new Set(['MelonDad', ...Object.keys(roam.ROAM.aggro)]), DIR = {x: 0, y: 0}, SINE = Float64Array.from({length: 1025}, (_, i) => Math.sin(i/1024*2*Math.PI)), wave = a => { const k = a*(1024/(2*Math.PI)); return SINE[Math.round(k) & 1023]; };
class Rough extends Round {
  spawn(...a) { const o = super.spawn(...a), e = new (Foe ??= foeLike(o))(o); if (a[5]) Object.assign(e, a[5]); e.number = this.born = (this.born ?? 0) + 1; this.enemies[this.enemies.length - 1] = e; return e; }
  // Who is near? Asked for every shot, so everybody is sorted into squares once in every step. Whoever comes later in the step is asked one by one.
  sort() {
    const G = this.grid ??= {head: new Int32Array(WIDE*WIDE).fill(-1), next: new Int32Array(4096), x: new Float32Array(4096), y: new Float32Array(4096), who: [], used: []}, all = this.enemies; for (const c of G.used) G.head[c] = -1; G.used.length = 0;
    G.who = all.slice(); for (let i = all.length - 1; i >= 0; i--) { const e = all[i]; if (e.dead || e.hidden) continue; const c = place(G.y[i] = e.y)*WIDE + place(G.x[i] = e.x); if (G.head[c] < 0) G.used.push(c); G.next[i] = G.head[c]; G.head[c] = i; } G.t = this.t;
  }
  near(p, r) {
    const all = this.enemies, px = p.x, py = p.y, q = r*r, out = []; if (r > 90 || all.length < 30 || all.length > 4000) return super.near(p, r);
    if (!this.grid || this.grid.t !== this.t) this.sort(); const G = this.grid, w = r + 3, x0 = place(px - w), x1 = place(px + w), y1 = place(py + w);
    for (let cy = place(py - w); cy <= y1; cy++) for (let c = cy*WIDE + x0, end = cy*WIDE + x1; c <= end; c++) for (let i = G.head[c]; i >= 0; i = G.next[i]) { const x = G.x[i] - px, y = G.y[i] - py; if (x*x + y*y > q) continue; const e = G.who[i]; if (!e.dead) out.push(e); }
    for (let i = G.who.length; i < all.length; i++) { const e = all[i], x = e.x - px, y = e.y - py; if (x*x + y*y <= q && !e.dead && !e.hidden) out.push(e); } return out;
  }
  // Whoever the car went over in this step
  swept(x0, y0, r) {
    const c = this.car, dx = c.x - x0, dy = c.y - y0, l = dx*dx + dy*dy || 1e-9, out = []; if (l > 2500) return super.swept(x0, y0, r);
    for (const e of this.near({x: x0 + dx/2, y: y0 + dy/2}, r + Math.sqrt(l)/2)) { const f = Math.max(0, Math.min(1, ((e.x - x0)*dx + (e.y - y0)*dy)/l)), x = x0 + dx*f - e.x, y = y0 + dy*f - e.y; if (x*x + y*y < r*r) out.push(e); } return out;
  }
  // Where they walked, in squares of 6 m, for whoever plans with it
  watch() { const S = this.seen ??= {at: new Map(), sum: 0}; for (const e of this.enemies) { if (e.fly || e.dead || e.hidden) continue; const w = (1.5 - Math.min(300, roam.left(this, e))/300)**4, u = Math.round(e.x/6), v = Math.round(e.y/6), k = u*1000 + v, c = S.at.get(k); if (c) c.w += w; else S.at.set(k, {x: u*6, y: v*6, w}); S.sum++; } }
  step() { this.marked = false; this.turn = (this.turn ?? 0) + 1; if (this.brain.P.place === 'smart' && this.t % 2 === 0) this.watch(); const c = this.car; this.swingAt = 1.6*c.s.CarSize;
    this.t += DT; this.hitters = 0; if (this.queue.length && this.queue[0].t <= this.t) this.land(); while (this.chestPlan?.length && this.chestPlan[0].t <= this.t) { const p = this.chestPlan.shift(); this.chests.push({...p.spot, until: this.t + this.R.ChestSeconds, jump: true}); this.stats.chestsSeen++; }
    const all = this.enemies, n = all.length; for (let i = 0; i < n; i++) { const e = all[i]; if (!e.dead) this.moveEnemy(e); }
    if (this.rings.length) this.runRings(); if (this.melons) flyMelons(this); for (const tw of this.towers) this.runTower(tw); if (this.tornadoes.length) this.runTornadoes(); if (this.pools.length) runPools(this); if (this.guards.length) runGuards(this); if (this.merged.length) runMerged(this);
    dustin.step(this); this.moveCar(this.brain.drive(this)); this.music(); this.snowball(); this.runWeapons(); if (this.zones.length) this.runZones(); this.pickUp(); this.brain.think(this);
    // The fallen ones are only taken off the list once a second. Everybody who asks for someone passes them over anyway.
    if (n < 16 || (this.turn & 3) === 0) { let k = 0; for (const e of this.enemies) if (!e.dead) this.enemies[k++] = e; this.enemies.length = k; this.stats.peak = Math.max(this.stats.peak, k); } if (this.grid) this.grid.t = -1;
  }
  // Whoever is due comes ashore, in small groups that share one plan
  land() {
    while (this.queue.length && this.queue[0].t <= this.t && this.enemies.length < this.R.MostEnemiesAlive) {
      const g = this.queue.shift(), link = this.d.enemy[g.type].Kind === 'Chain' ? {next: 0, all: []} : null; let pack; for (let i = 0; i < g.k; i++) { if (i % (link ? 99 : this.roam.pack) === 0) pack = {}; const e = this.spawn(g.type, g.road, this.rand()*6, (this.rand() - 0.5)*10, this.wave, null, pack); if (link) { e.ring = link; link.all.push(e); } } if (link) this.rings.push(link);
    }
  }
  // Most surfers just walk. Everything that happens only now and then stays with the slower original.
  moveEnemy(e) {
    const t = this.t, b = e.b; if (e.boss || e.fly || e.target || e.hidden || e.lure || e.back !== undefined || t < e.dragUntil || t < e.dizzyUntil || t < e.lureUntil || t < e.aggroUntil || b.FirstTarget === 'Car' || !e.free && (e.offRoad || e.s >= e.leaveAt) || SPECIAL.has(e.type)) return super.moveEnemy(e);
    if (t < e.burnUntil) { this.hit(e, e.burn*DT, e.burnBy, false, true); if (e.dead) return; } if (t < e.stopUntil) return;
    // Whoever is far from the car takes one long step every other time. Nobody notices, and it saves a tenth of the time.
    const c = this.car, x0 = e.x - c.x, y0 = e.y - c.y, far = x0*x0 + y0*y0 > 1600; if (far && (this.turn + e.number & 1)) return;
    const long = far ? 2*DT : DT, v = b.Speed*WALK*(t < e.slowUntil ? 1 - e.slow : 1)*long; e.atk -= long;
    if (!far && b.CarDamage) { const x = x0, y = y0, q = b.AttackRange + this.swingAt; if (e.swing || x*x + y*y < q*q) swingAtCar(this, e); }
    if (this.guards.length && (e.guard || this.guardNear(e)) && guarded(this, e, v)) return;
    if (e.free) return this.stroll(e, v); const r = this.map.roads[e.road]; if (e.s < r.len - 2) { e.s += v; this.place(e); } else if (e.atk <= 0) { e.atk = b.AttackSeconds; this.hurtTank(b.TankDamage*this.force(e), e.type); }
  }
  guardNear(e) {
    const M = this.marks ??= new Uint8Array(WIDE*WIDE); if (!this.marked) { this.marked = true; M.fill(0); for (const g of this.guards) if (g.x !== undefined) { const x = place(g.x), y = place(g.y); for (let v = Math.max(0, y - 1); v <= Math.min(WIDE - 1, y + 1); v++) for (let u = Math.max(0, x - 1); u <= Math.min(WIDE - 1, x + 1); u++) M[v*WIDE + u] = 1; } }
    return M[place(e.y)*WIDE + place(e.x)];
  }
  // roam.walk for somebody without a tower in mind, with the way down looked up instead of worked out again for everybody
  stroll(e, v) {
    const f = this.field, k = this.map.tank, r = this.roam, G = e.gate >= 0 ? f.gates[e.gate] : null, tx = k.x - e.x, ty = k.y - e.y, q2 = tx*tx + ty*ty;
    if (q2 < 196) { if (e.atk <= 0) { e.atk = e.b.AttackSeconds; this.hurtTank(e.b.TankDamage*this.force(e), e.type); } return; }
    if (G) { const x = e.x - G.x, y = e.y - G.y; if (x*x + y*y < 196) return roam.walk(this, e, v); } if (e.slowWay) return roam.walk(this, e, v);
    if (this.t >= (e.look ?? 0)) { const o = e.been; if (o) { const x = e.x - o.x, y = e.y - o.y; e.slowWay = x*x + y*y < v*v*9; o.x = e.x; o.y = e.y; } else e.been = {x: e.x, y: e.y}; e.look = this.t + 3; if (e.slowWay) return roam.walk(this, e, v); }
    const D = G ? G.far : f.tank, i = f.at(e.x, e.y); let dx, dy; if (i >= 0) { const W = (G ?? f).ways ??= new Float32Array(2*D.length).fill(9); dx = W[2*i]; dy = W[2*i + 1]; if (dx === 9) { if (f.down(D, e.x, e.y, DIR)) { dx = DIR.x; dy = DIR.y; } else dx = dy = 5; W[2*i] = dx; W[2*i + 1] = dy; } } else dx = 5;
    if (dx === 5) { const l = Math.sqrt(q2) || 1; dx = tx/l; dy = ty/l; }
    const a = r.sway*wave(this.t*0.9 + e.sway) + 0.25*wave(this.t*0.4 + e.off*3), c = 1 - a*a/2 + a*a*a*a/24, s = a - a*a*a/6 + a*a*a*a*a/120; if (!this.tread(e, i, dx*c - dy*s, dx*s + dy*c, v)) this.tread(e, i, dx, dy, v);
  }
  tread(e, i, dx, dy, m) { const f = this.field, T = f.tank; while (m > 0) { const q = Math.min(m, 1.5), x = e.x + dx*q, y = e.y + dy*q, j = f.at(x, y); if (j < 0 || T[j] === 65535 && i >= 0 && T[i] < 65535) return false; e.x = x; e.y = y; i = j; m -= q; } return true; }
  hit(e, dmg, src, isCar, slow) { return super.hit(e, dmg*(isCar ? MORE[src] ?? MORE.Car : src?.more ?? 1), src, isCar, slow); }
  // Every tower has the same fields in the same order, however it was upgraded. That makes every look at them faster.
  refreshTowers() { super.refreshTowers(); const B = this.blank ??= {}; for (const t of this.towers) { t.charge ??= 0; t.more = MORE[t.type] ?? 1; t.s = {...B[t.type] ??= Object.fromEntries([...new Set(this.statRows[t.type].map(r => r.Stat))].map(k => [k, undefined])), ...t.s}; } }
  // Whoever stands on a line, asked for among those who are near its middle
  line(tw, to, len, width) { const dx = to.x - tw.x, dy = to.y - tw.y, l = Math.sqrt(dx*dx + dy*dy) || 1, h = (Math.max(l + 3, len) + 4)/2, all = this.enemies; if (h + width > 80) return super.line(tw, to, len, width); this.enemies = this.near({x: tw.x + dx/l*(h - 4), y: tw.y + dy/l*(h - 4)}, h + width + 4); const out = super.line(tw, to, len, width); this.enemies = all; return out; }
  look() {} // only counts what would be on the screen
  // The place with the most others around it, out of a few tries
  cluster(p, r, blast, tries = 8) { const l = this.near(p, r); let best = null, n = 0; for (let i = 0; i < tries && l.length; i++) { const e = l[Math.floor(this.rand()*l.length)], k = this.near(e, blast).length; if (k > n) { n = k; best = e; } } return best; }
  // ---------- what the report wants to know ----------
  kill(e, src, isCar) { const k = this.wave*10 + e.road, s = (this.sides ??= {})[k] ??= new Map(), who = isCar ? (src === 'Ram' ? 'ram' : 'car') : src; s.set(who, (s.get(who) ?? 0) + 1); super.kill(e, src, isCar); }
  startWave(n) { super.startWave(n); this.stood ??= []; const s = this.stats; this.began = {tank: this.tank, car: s.carLost ?? 0, kills: s.kills, t: this.t, xp: s.xpKill + s.xpDrop}; }
  hurtCar(x, by, e) { const h = this.car.hp; super.hurtCar(x, by, e); this.stats.carLost = (this.stats.carLost ?? 0) + Math.max(0, h - this.car.hp); }
}

// ---------- the player ----------
const FEW = 6, ROUND = 7;
const HOLDS = new Set(['Freezer', 'Whirlpool', 'Decoy', 'LifeguardPost', 'Signpost']), full = t => Math.max(t.a, t.b) >= 6, levels = t => t.a + t.b;
const d2 = (a, b) => (a.x - b.x)**2 + (a.y - b.y)**2, clamp = (v, a, b) => Math.max(a, Math.min(b, v));
/** The same choices as in Rounds.cpp, so both stages play the same mix. What the words mean is in docs/harness.md, "Who plays". */
class Player extends Brain {
  constructor(g, P, kinds) {
    super(g, 'mixed', {types: Object.fromEntries(kinds.map(k => [k, 1])), style: {towers: P.towers, perWave: P.per_wave, chest: P.chests, xp: P.stars, fight: P.fight, keepAway: P.keep_away}, paths: P.paths, anyLoot: P.cards === 'random'});
    this.P = P; this.kinds = g.d.towers.filter(t => kinds.includes(t.Name)); for (const k of kinds) { this.path[k] = P.paths[k]; this.likeT[k] = P.likes[k] ?? 1; }
  }
  free(g) { const now = g.wave + (this.pause ? 1 : 0), taken = new Set(g.towers.map(t => t.site)); return g.map.sites.filter(s => s.from <= now && !taken.has(s)); }
  coming(g) { const now = g.wave + 1; return this.soon?.w === now ? this.soon.l : (this.soon = {w: now, l: g.d.waves.filter(r => r.Mode === g.mode && r.Wave >= now && r.Wave < now + 3)}).l; }
  /** Whoever gets here on a road has just come past a tower with a place of its own, for example one that slows. As long as there is none, everything counts. */
  behind(g, s, open) {
    let any = false; for (const t of g.towers) { if (this.P.spots[t.type] === 'behind') continue; any = true; for (let r = 0; r < open; r++) { const a = t.site.near[r], b = s.near[r]; if (a.d < 25 && b.d < 25 && b.s - a.s >= 5 && b.s - a.s <= 50) return true; } } return !any;
  }
  site(g, type) {
    const P = this.P, holds = HOLDS.has(type), at = P.spots?.[type] ?? (holds ? P.hold_at : ''), close = holds ? P.hold_near : '', smart = P.place === 'smart', free = this.free(g); if (!free.length) return null;
    if (P.place === 'random') return free[Math.floor(g.rand()*free.length)];
    const range = Math.max(18, g.d.tower_stats.find(s => s.Tower === type && s.Tier === 0 && s.Stat === 'Range')?.Value ?? 36), roads = g.map.roads, threat = roads.map(() => 1), have = roads.map((_, r) => g.towers.reduce((q, t) => q + (t.site.near[r].d < 25 ? smart ? 1 + 0.5*levels(t) : 1 : 0), 0)); let open = g.scale(Math.max(1, g.wave)).roads;
    if (smart) { const sum = roads.map(() => 0); let whole = 0; for (const w of this.coming(g)) { const n = g.scale(w.Wave).roads, e = g.d.enemy[w.Enemy], all = w.Count*Math.sqrt(Math.max(1, e?.Health ?? 500)); whole += all; open = Math.max(open, n); if (w.Road) sum[w.Road - 1] += all; else for (let r = 0; r < n; r++) sum[r] += all/n; } if (whole) for (let r = 0; r < open; r++) threat[r] = sum[r]/whole*open; }
    // Somebody who plans remembers where they all came by, most of all close to the tank, and what already reaches that far.
    const cells = smart && g.seen?.sum > 400 ? [...g.seen.at.values()] : null; let worth, best = null, top = -1;
    if (cells) { const T = g.towers.map(t => [t.x, t.y, (t.s.Range*t.reach)**2, 1 + 0.25*levels(t)]); worth = cells.map(c => { let n = 0; for (const [x, y, r2, k] of T) if ((x - c.x)**2 + (y - c.y)**2 < r2) n += k; return c.w/(1 + n/2); }); }
    for (const s of free) {
      let v = 1e-4, along = 0, whole = 0; for (let r = 0; r < open; r++) { const n = s.near[r]; if (n.d >= range) continue; const covers = Math.sqrt(range*range - n.d*n.d)/range, p = n.s/roads[r].len; v += covers*(0.5 + p)*threat[r]/(0.6 + have[r]); along += covers*p; whole += covers; }
      if (cells) { v = 1e-4; for (let i = 0; i < cells.length; i++) if ((cells[i].x - s.x)**2 + (cells[i].y - s.y)**2 < range*range) v += worth[i]; }
      const p = whole ? along/whole : 0.5; if (at === 'start') v *= p < 0.4 ? 1 : 0.05*(1.2 - p); else if (at === 'end') v *= p > 0.65 ? 1 : 0.05*(0.2 + p); else if (at === 'middle') v *= p >= 0.4 && p <= 0.65 ? 1 : 0.05; else if (at === 'behind' && !this.behind(g, s, open)) v *= 0.05;
      const mates = g.towers.some(t => HOLDS.has(t.type) !== holds && d2(t, s) < 625); if (close === 'close') v *= mates ? 1 : 0.1; else if (close === 'apart') v *= mates ? 0.1 : 1; else if (smart && mates) v *= 1.25;
      v *= smart ? 0.95 + 0.1*g.rand() : 0.85 + 0.3*g.rand(); if (v > top) { top = v; best = s; }
    }
    return best;
  }
  // The group closest to the tank on each of eight sides, and the biggest crowd. Same as the original, but only asks those who are near
  crowds(g, offer, v, hurt) {
    const c = g.car, st = this.st, t = g.map.tank, front = Array(8).fill(null), all = g.enemies; let danger = 0;
    for (const e of all) { if (e.fly || e.hidden || e.dead) continue; const x = e.x - t.x, y = e.y - t.y, k = (x > 0 ? 1 : 0) + (y > 0 ? 2 : 0) + (Math.abs(x) > Math.abs(y) ? 4 : 0), f = front[k]; if (f && x*x + y*y > f.q*2.2) continue; const l = roam.left(g, e); if (!f) front[k] = {e, l, q: x*x + y*y}; else if (l < f.l) { f.e = e; f.l = l; f.q = x*x + y*y; } }
    const e = g.cluster(c, 140, 16, 8); if (e && !e.fly) front.push({e, l: roam.left(g, e)});
    for (const f of front) { if (!f) continue; let x = 0, y = 0, n = 0; for (const e of g.near(f.e, 18)) if (!e.fly) { x += e.x; y += e.y; n++; } if (!n) continue; x /= n; y /= n; const p = 1 - f.l/300, late = p > 0.8 ? 3 : p > 0.6 ? 1.6 : 1; danger = Math.max(danger, late*n/20); const eta = Math.sqrt((x - c.x)**2 + (y - c.y)**2)/v;
      const backed = g.towers.some(tw => !tw.ko && d2(tw, {x, y}) < 900), want = st.fight + (1 - st.fight)*(p > 0.72 ? 1.3 : backed ? 0.7 : 0.05); offer(want*late*Math.min(3, 0.6 + n/12)/(1 + eta/12)*(hurt ? 0.5 : 1), n < FEW && !hurt ? {x: f.e.x, y: f.e.y} : {x, y, orbit: hurt ? 13 : ROUND*(st.keepAway ?? 7)/7}); }
    return danger;
  }
  kind(g) {
    const P = this.P, K = this.kinds; if (P.next === 'random') return K[Math.floor(g.rand()*K.length)].Name; const many = {}, earned = {}; let whole = 0, best = null, top = -1, fly = 0, all = 0;
    for (const t of g.towers) { many[t.type] = (many[t.type] ?? 0) + 1; earned[t.type] = (earned[t.type] ?? 0) + t.earned; whole += t.earned; }
    if (P.next === 'fits') for (const w of this.coming(g)) { const e = g.d.enemy[w.Enemy]; if (!e) continue; all += w.Count*e.Health; if (e.Flies) fly += w.Count*e.Health; }
    for (const {Name: k} of K) {
      const n = many[k] ?? 0; let v = this.likeT[k]/(1 + n); if (!g.towers.length && (k === 'GiantFan' || HOLDS.has(k) || k === 'MaxVolume' || k === 'Bank')) v *= 0.2;
      if (P.next === 'fits') { if (n && whole > 0) v *= clamp(earned[k]/n/(whole/g.towers.length), 0.4, 2.5); if (all > 0 && fly/all > 0.08 && !n && (k === 'GiantFan' || k === 'LightningTower')) v *= 3; } if (v > top) { top = v; best = k; }
    }
    return best;
  }
  shop(g) {
    const P = this.P, random = P.order === 'random'; this.wave = g.wave;
    for (let i = 0; i < 60; i++) {
      for (const t of g.towers) { while (t.free) { const u = this.nextFree(g, t); t.free = 0; if (!u) break; t[u.p]++; g.stats.free++; g.fill(t); g.refreshTowers(); } if (t.ko) { const c = g.d.tower[t.type].BuildXp*g.R.RepairCostShare; if (g.xp >= c) { g.xp -= c; t.ko = false; t.hp = g.d.tower[t.type].Health; } } }
      const wave = (g.wave + 1)*pace(g), lean = wave < (P.lean ?? 0), goal = Math.min(P.towers, lean ? 3 : Math.floor(1 + wave*P.per_wave));
      if (g.towers.length < goal && (!random || !g.towers.length || g.rand() < 0.5)) {
        if (!this.plot || g.towers.some(t => t.site === this.plot.site)) { const type = this.kind(g), site = type && this.site(g, type); this.plot = site ? {type, site} : null; }
        if (this.plot) { const c = g.d.tower[this.plot.type].BuildXp; if (g.xp < c) break; g.xp -= c; g.stats.spent += c; g.build(this.plot.type, this.plot.site); this.plot = null; continue; }
      }
      const started = g.towers.filter(t => Math.max(t.a, t.b) > 3).length; let best = null, top = 0;
      for (const t of g.towers) {
        const on = Math.max(t.a, t.b) > 3; if (t.ko || t.free || !random && (this.waits(g, t) || !on && levels(t) >= 4 && started >= P.full)) continue; const u = random ? this.either(g, t) : this.next(g, t); if (!u) continue; const cost = this.cost(g, u); if (!isFinite(cost)) continue;
        const good = (0.8 + t.earned/800)*(1 + 0.5*t[u.p])/Math.sqrt(cost), v = random ? g.rand() + (g.xp >= cost) : lean || P.order === 'one' ? 100*levels(t) + t.earned/100 + 1 : P.order === 'good' ? good : good*(levels(t) < 4 ? 2 : 1); if (v > top) { top = v; best = {...u, cost}; }
      }
      if (!best || g.xp < best.cost) break; g.xp -= best.cost; g.stats.spent += best.cost; best.tw.bar = 0; best.tw[best.p]++; g.stats.paid++; g.refreshTowers();
    }
  }
  /** A planner likes levels for the weapons there are, the effect that finishes one of them, and new weapons only until there are enough. */
  pickLoot(g) {
    const P = this.P; if (P.cards !== 'plan') return super.pickLoot(g);
    const c = g.car, S = g.d.super_weapons, keys = this.keys ??= Object.fromEntries(g.d.weapons.map(w => [w.Name, new Set(S.filter(s => s.Weapon1 === w.Name || s.Weapon2 === w.Name).flatMap(s => [s.EffectNeeded, s.Effect2]).filter(e => e && e !== 'None'))])), own = Object.keys(c.weapons), isSuper = new Set(S.map(s => s.Name)), n = own.reduce((q, w) => q + (isSuper.has(w) ? 2 : 1), 0), effects = Object.keys(c.effects).length;
    const W = this.likeW, E = this.likeE; this.likeW = {...W}; this.likeE = {...E};
    for (const w in W) { const l = c.weapons[w] ?? 0; this.likeW[w] *= (l ? 1.5 + 0.25*l : n < P.weapons ? 1.6 : 0.25)*(P.wants.length ? P.wants.includes(w) ? 2.5 : l ? 0.8 : 0.4 : 1); }
    for (const e in E) { const l = c.effects[e] ?? 0, key = own.some(w => keys[w]?.has(e) && ![...keys[w]].some(k => c.effects[k])), wanted = P.wants.includes(e) || P.wants.some(w => keys[w]?.has(e)); this.likeE[e] *= (key ? 2.5 : l ? 0.6 : effects < 3 ? 0.5 : 0.1)*(P.wants.length ? wanted ? 2.5 : l ? 0.8 : 0.4 : 1); }
    super.pickLoot(g); this.likeW = W; this.likeE = E;
  }
  between(g) { this.count(g); super.between(g); }
  /** What every kind of tower did in this wave: how many stand, what they are worth with all their upgrades, and their damage. */
  work(g) {
    const P = this.prices ??= Object.fromEntries(g.d.tower_upgrades.map(u => [u.Tower + u.Path + u.Tier, u.XpCost])), was = this.was ??= {}, now = {}; for (const t of g.towers) { const i = g.d.tower[t.type], x = now[t.type] ??= [0, 0, 0]; x[0]++; x[1] += i.BuildXp; for (let k = 1; k <= t.a; k++) x[1] += P[t.type + i.PathA + k] ?? 0; for (let k = 1; k <= t.b; k++) x[1] += P[t.type + i.PathB + k] ?? 0; }
    for (const [k, x] of Object.entries(now)) { const all = g.stats.by[k] ?? 0; x[2] = Math.round(all - (was[k] ?? 0)); was[k] = all; } (g.work ??= []).push(now);
  }
  /** Towers, finished, half and low ones, evolved and merged weapons after every wave. */
  count(g) { if (!g.wave) return; const c = g.car, b = g.began, s = g.stats; (g.lost ??= []).push([R1((b.tank - g.tank)/g.tankMax*100), Math.round((s.carLost ?? 0) - b.car), s.kills - b.kills, Math.round(g.t - b.t), Math.round(s.xpKill + s.xpDrop - b.xp)]); const isSuper = g.d.super_weapons.filter(s => c.weapons[s.Name]).length, all = g.towers; (g.stood ??= []).push([g.wave, all.length, all.filter(full).length, all.filter(t => !full(t) && levels(t) >= 3).length, all.filter(t => levels(t) < 3).length, Object.keys(c.evolved ?? {}).filter(w => c.weapons[w]).length, isSuper]); this.work(g); }
}

// ---------- rounds ----------
// Every plan is made for 15 waves. With more of them, each one counts less.
const pace = g => (g.scale(1), Math.min(1, 15/g.scaling.length));
const d = load(), R1 = v => Math.round(v*10)/10, all0 = o => Object.fromEntries(Object.entries(o ?? {}).map(([k, v]) => [k, Math.round(v)]));
function round(task) {
  const P = task.play.player, kinds = task.play.state.kinds, g = new Rough(d, {map: task.map, difficulty: task.difficulty, seed: task.seed, skill: P.skill, garage: 'new', roam: ROADS}); g.brain = new Player(g, P, kinds);
  const r = g.play(0); if (r.over) g.brain.count(g); const st = r.stats, all = st.car + st.tower || 1, held = [0, 0, 0, 0], earned = {}, by = {}, tower = {};
  for (const [k, s] of Object.entries(g.sides ?? {})) { let n = 0, car = 0; const t = []; for (const [w, v] of s) { n += v; if (w === 'car' || w === 'ram') car += v; else if (w?.type) t.push(v); } if (Math.floor(k/10)*pace(g) < 8 || n < 40) continue; t.sort((a, b) => b - a); const a = (t[0] ?? 0)/n, b = (t[1] ?? 0)/n; held[0]++; held[1] += car/n >= 0.7; held[2] += a >= 0.7; held[3] += a < 0.7 && a + b >= 0.7; }
  for (const t of g.towers) { const e = earned[t.type] ??= [0, 0]; e[0]++; e[1] = Math.round(e[1] + t.earned); }
  for (const [k, v] of Object.entries(st.by)) (d.tower[k] || k === 'Other' ? tower : by)[k] = Math.round(v);
  const last = g.stood?.at(-1) ?? [0, 0, 0, 0, 0, 0, 0];
  return {result: r.won ? 'won' : r.over === 'car' ? 'car wrecked' : r.over === 'tank' ? 'tank burst' : r.over, won: r.won, wave: r.wave, seconds: Math.round(r.minutes*60), tank: R1(r.tank/g.tankMax*100), kills: st.kills, xp_earned: Math.round(st.xpKill + st.xpDrop), xp_left: Math.round(r.xp), repairs: st.repairs, chests: st.chests, speed: R1(st.speed/(st.drove || 1)),
    damage_by: by, tower_damage_by: tower, stood: last.slice(1), by_wave: (g.stood ?? []).map(x => x.slice(0, 3)), lost: g.lost ?? [], work: g.work ?? [], tank_lost_by: all0(st.tankBy), car_lost_by: all0(st.hurtBy), car_share: Math.round(st.car/all*1000)/1000, held, earned, towers: g.towers.map(t => [t.type, t.site.id, t.a, t.b, Math.round(t.earned)]), carries: {...r.weapons, ...r.effects}, evolved: Object.keys(g.car.evolved ?? {})};
}
if (process.argv[1] === import.meta.filename) for await (const line of readline.createInterface({input: file ? fs.createReadStream(file) : process.stdin})) {
  if (!line) continue; const {play, ...task} = JSON.parse(line), t0 = performance.now(); let r; try { r = round({...task, play}); } catch (e) { r = {result: 'broken', won: false, broken: true, notes: [String(e.stack).slice(0, 400)]}; }
  fs.writeSync(1, JSON.stringify({...task, ...r, took: Math.round(performance.now() - t0)/1000}) + '\n');
}
export { round, Rough, Player, d };
