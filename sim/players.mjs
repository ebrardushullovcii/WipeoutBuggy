// Simple but believable players. They see what a player sees: crowds, chests, XP on the ground, tower bars and prices.
import * as dustin from './dustin.mjs';
import { Round, DT } from './game.mjs'; import * as roam from './roam.mjs';
export const STYLES = {
  // towers: how many they end up with. chest / xp: how keen they are to drive to each. fight: how early they meet a crowd.
  car:   {towers: 18, perWave: 1.2, chest: 1.0,  xp: 0.35, fight: 1.0, types: {GiantFan: 1, LightningTower: 1, Freezer: 1, WaterCannon: 1}},
  mixed: {towers: 30, perWave: 2,    chest: 0.65, xp: 0.8,  fight: 0.7, types: {GiantFan: 0.8, LightningTower: 1, Freezer: 1, WaterCannon: 1}},
  tower: {towers: 35, perWave: 2.3,  chest: 0.22, xp: 1.2,  fight: 0.25, keepAway: 10, types: {GiantFan: 0.7, LightningTower: 1, Freezer: 0.9, WaterCannon: 1.1}},
};
const USEFUL = {MoreAtOnce: 1.2, BiggerArea: 1.15, FasterFiring: 1.15, LongerLasting: 0.8, Bounce: 1, CriticalHits: 1, SpeedIsPower: 1, AirTime: 0.85, GiantMode: 0.9, Lucky: 0.8, Magnet: 0.7, BigTank: 0.6, Armor: 0.75, ChainReaction: 1, LastStand: 0.6, WetSocks: 0.9, Grudge: 1, ShowOff: 0.9, Snacks: 0.8, CactusHug: 0.75};
/** So many different weapons the car can have in this wave, like FLoadout::WeaponsBy. */
const weaponsBy = (R, wave) => { const w = Math.max(wave, 1); return w < R.SecondWeaponWave ? 1 : R.NextWeaponWaves < 1 ? R.WeaponSlots : Math.min(R.WeaponSlots, 2 + Math.floor((w - R.SecondWeaponWave)/R.NextWeaponWaves)); };
const d2 = (a, b) => (a.x-b.x)**2 + (a.y-b.y)**2;
export class Brain {
  constructor(g, style, o = {}) {
    this.st = {...STYLES[style], ...o.style}; this.style = style; this.o = o; this.picks = []; this.rand = g.rand; this.nextDecision = 0; this.nextShop = 0; this.goal = null; this.log = [];
    const r = this.rand; this.path = {}; const kinds = this.kinds = g.d.towers.filter(t => t.Ready || o.types?.[t.Name]); for (const t of kinds) this.path[t.Name] = o.paths?.[t.Name] ?? (r() < 0.5 ? 'a' : 'b');
    this.likeW = {}; for (const w of g.d.weapons) this.likeW[w.Name] = 0.7 + 0.6*r(); this.likeE = {}; for (const e of g.d.effects) this.likeE[e.Name] = 0.7 + 0.6*r();
    this.likeT = {}; for (const t of kinds) this.likeT[t.Name] = (o.types ? (o.types[t.Name] ?? 0) : (this.st.types[t.Name] ?? 1)) * (0.5 + r());
    this.waitPlan = o.waitPlan ?? null; this.flat = o.waitAt ?? 0.5; this.first = o.first;
  }
  // How much of the next upgrade a tower must have saved before this player lets it save the rest too. A plan can differ for waves 1 to 5, 6 to 10 and 11 onward.
  get waitAt() { return this.waitPlan ? this.waitPlan[this.wave <= 5 ? 0 : this.wave <= 10 ? 1 : 2] : this.flat; }
  // A thoughtful player looks at how fast each tower saves: wait if it can pay alone within a wave, otherwise help.
  waits(g, tw, u = this.next(g, tw)) { if (!u) return false; const cost = this.cost(g, u), left = cost - tw.bar; if (left <= 0 || this.o.rush?.includes(g.wave + 1)) return false; if (this.o.fixed !== undefined || this.o.waitAt !== undefined || this.waitPlan) return tw.bar / cost >= this.waitAt; return left <= Math.max(tw.last ?? 0, tw.earned - (tw.mark ?? 0)) * (this.o.patience ?? 1); }
  // ---------- building ----------
  cost(g, u) { return g.d.tower_upgrades.find(x => x.Tower === u.tw.type && x.Path === g.d.tower[u.tw.type][u.p === 'a' ? 'PathA' : 'PathB'] && x.Tier === u.tw[u.p] + 1)?.XpCost ?? Infinity; }
  next(g, tw) {
    const m = this.path[tw.type], o = m === 'a' ? 'b' : 'a', cap = Math.min(6, this.o.maxTier?.[tw.type + '.' + m] ?? this.o.maxTierAll ?? 6);
    if (tw[m] >= 3 && tw[o] < Math.min(2, this.o.maxTierAll ?? 2) && !this.o.noOff) return {tw, p: o};
    if (tw[m] < cap) return {tw, p: m}; if (tw[o] < Math.min(2, this.o.maxTierAll ?? 2) && !this.o.noOff) return {tw, p: o}; return null;
  }
  // A beginner takes whatever is affordable, on either path
  either(g, tw) { const p = this.rand() < 0.5 ? 'a' : 'b', o = p === 'a' ? 'b' : 'a', fits = k => tw[k] < 6 && (tw[k] < 2 || tw[k === 'a' ? 'b' : 'a'] <= 2); return fits(p) ? {tw, p} : fits(o) ? {tw, p: o} : null; }
  // The tower's savings pay first. Returns what the player pays for the rest.
  missing(g, u) { return Math.max(0, this.cost(g, u) - u.tw.bar); }
  buy(g, u) { const cost = this.cost(g, u), pays = this.missing(g, u); g.xp -= pays; g.stats.spent += pays; g.stats.freeXp += cost - pays; g.stats[pays > 0 ? 'paid' : 'free']++; u.tw.bar = Math.max(0, u.tw.bar - cost); u.tw[u.p]++; g.refreshTowers(); }
  // Whatever the towers can pay alone. True when one of them could.
  payAlone(g) { let did = false; for (const tw of g.towers) for (let u; !tw.ko && (u = this.next(g, tw)) && this.missing(g, u) === 0; did = true) this.buy(g, u); return did; }
  site(g, type) {
    if (this.o.anySquare) { const l = g.map.sites.filter(s => s.from <= g.wave + (this.pause ? 1 : 0) && !g.towers.some(t => t.site === s)); return l[Math.floor(this.rand()*l.length)] ?? null; } // a beginner builds wherever there's room
    const range = g.d.tower_stats.find(s => s.Tower === type && s.Tier === 0 && s.Stat === 'Range')?.Value ?? 36, open = g.scale(Math.min(g.wave + 1, 999)).roads;
    if (g.roam && !g.roam.oldSite) return this.freeSite(g, type, range, open);
    const have = g.map.roads.map((_, r) => g.towers.filter(t => t.site.near[r].d < 25).length); let best = null, top = 0;
    for (const s of g.map.sites) { if (g.towers.some(t => t.site === s) || s.from > g.wave + (this.pause ? 1 : 0)) continue; let v = 0; for (let r = 0; r < open; r++) { const n = s.near[r]; if (n.d < range) { const p = n.s / g.map.roads[r].len; v += Math.sqrt(range*range - n.d*n.d) / range * (0.5 + p) / (0.6 + have[r]); } }
      if (this.o.neighbors && s.group && g.towers.some(t => t.site.group === s.group && t.type !== type && d2(t, s) < 500)) v *= 3; // wants to merge them later
      for (const t of g.towers) if (d2(t, s) < 1600 && t.type !== type) v *= 1.06; v *= 0.85 + 0.3*this.rand(); if (v > top) { top = v; best = s; } }
    return best;
  }
  // Without roads they look at where people walk and at what their towers already cover.
  freeSite(g, type, range, open) {
    const paths = roam.traffic(g, open), pts = paths.flat(), q2 = range*range, seen = pts.map(p => { let n = 0; for (const t of g.towers) if (d2(t, p) < (t.s.Range*t.reach)**2) n++; return p.late**(g.roam.siteLate ?? 6)/(g.roam.siteAgain ?? 2) / (1 + n/(g.roam.siteAgain ?? 2)); }); let best = null, top = 0;
    for (const s of g.sitesNow ?? g.map.sites) { if (g.towers.some(t => t.site === s) || s.from > g.wave + (this.pause ? 1 : 0)) continue; let v = 0; for (let i = 0; i < pts.length; i++) if (d2(pts[i], s) < q2) v += seen[i]; for (const t of g.towers) if (d2(t, s) < 1600 && t.type !== type) v *= 1.06; v *= 0.85 + 0.3*this.rand(); if (v > top) { top = v; best = s; } }
    return best;
  }
  shop(g) {
    this.wave = g.wave;
    if (this.o.noTowers) return; const cap = this.o.towerCap ?? this.st.towers;
    for (let i = 0; i < 40; i++) {
      let did = false;
      if (this.payAlone(g)) did = true;
      for (const tw of g.towers) if (tw.ko) { const c = g.d.tower[tw.type].BuildXp * g.R.RepairCostShare; if (g.xp >= c) { g.xp -= c; g.stats.repairXp = (g.stats.repairXp ?? 0) + c; tw.ko = false; tw.hp = g.d.tower[tw.type].Health; did = true; } }
      const want = this.want(g, cap); if (!want) { if (did) continue; break; }
      if (g.xp < (want.site ? want.cost : this.missing(g, want))) break;
      if (want.site) { g.xp -= want.cost; g.stats.spent += want.cost; g.build(want.type, want.site); } else { const f = want.tw.bar / want.cost, k = f < 0.25 ? 'early' : f < 0.6 ? 'middle' : 'late', c = (g.stats.payAt ??= {early: 0, middle: 0, late: 0}); c[k]++; this.buy(g, want); } this.saved = null;
    }
  }
  // Before each wave the game shows who is coming. How well does a kind of tower answer that? Around 1, and only for special surfers. New players look less.
  answer(g, type) {
    if (this.o.blind) return 1; const w = g.wave + 1; if (this.seen?.w !== w) { const rows = g.d.waves.filter(r => r.Mode === g.mode && r.Wave === w), all = rows.reduce((q, r) => q + r.Count, 0) || 1, part = f => rows.reduce((q, r) => q + (f(g.d.enemy[r.Enemy]) ? r.Count : 0), 0)/all; this.seen = {w, air: part(e => e?.Flies), rubber: part(e => e?.ShrugsOff > 0)}; }
    const {air, rubber} = this.seen, k = 0.4 + 0.8*g.skill(), HEAVY = {LightningTower: 1, Lighthouse: 1, RampTower: 0.7, Decoy: 0.6, Freezer: 0.5};
    return Math.max(0.2, 1 + k*(4*air*((g.d.tower[type].FlyerDamage ?? 1) - 1.2) + 3*rubber*((HEAVY[type] ?? 0) - 0.4)));
  }
  want(g, cap) {
    if (this.saved && (this.saved.site || !this.saved.tw.ko && (this.o.anyLoot || this.next(g, this.saved.tw)?.p === this.saved.p) && this.cost(g, this.saved) === this.saved.cost && !this.waits(g, this.saved.tw, this.saved))) return this.saved;
    const w = g.wave + 1, open = g.scale(w).roads, goal = Math.min(cap, 1 + w*this.st.perWave*Math.min(1, 15/g.scaling.length)), bare = !g.roam && [...Array(open).keys()].some(r => !g.towers.some(t => t.site.near[r].d < 25));
    if (g.towers.length < cap && (g.towers.length < goal || bare)) {
      let type = !g.towers.length && this.first ? this.first : null;
      if (!type) { const n = t => g.towers.filter(x => x.type === t).length; let top = -1; for (const t of this.kinds) { if (!this.likeT[t.Name]) continue; const v = this.likeT[t.Name] * this.answer(g, t.Name) / (1 + n(t.Name)) * (!g.towers.length && t.Name === 'GiantFan' && !this.o.types ? 0.2 : 1); if (v > top) { top = v; type = t.Name; } } }
      const site = this.site(g, type); if (site) return this.saved = {site, type, cost: g.d.tower[type].BuildXp};
    }
    let best = null, top = 0;
    for (const tw of g.towers) { if (tw.ko) continue; const u = this.o.anyLoot ? this.either(g, tw) : this.next(g, tw); if (!u) continue; if (this.waits(g, tw, u)) continue; const cost = this.cost(g, u), busy = 0.4 + tw.earned / 400, v = this.answer(g, tw.type) * busy * (1 + 0.5*tw[u.p]) / Math.sqrt(cost) * (0.7 + 0.6*this.rand()); if (v > top) { top = v; best = {...u, cost}; } }
    return this.saved = best;
  }
  between(g) { for (const tw of g.towers) { tw.last = tw.earned - (tw.mark ?? 0); tw.mark = tw.earned; } this.saved = null; this.pause = true; this.shop(g); this.pause = false; } // the lake falls right after a wave, so the next wave's squares are dry already
  think(g) { if (g.t >= this.nextShop) { this.nextShop = g.t + 14 - 6*g.skill(); this.shop(g); } }
  // ---------- driving ----------
  drive(g) {
    if (this.o.parked) return null;
    if (this.o.guard) { const p = this.o.guard, l = g.near(p, 40); g.car.circling = true; g.car.angle += DT_ANGLE; let x = p.x, y = p.y; if (l.length) { const e = g.first(l); x = e.x; y = e.y; } return {x: x + Math.cos(g.car.angle)*7, y: y + Math.sin(g.car.angle)*7}; }
    const c = g.car, t = g.t;
    if (this.mode === 'repair') { g.garage(); if (c.hp >= c.max*0.99 || t < c.busyUntil) this.mode = null; else return g.map.tank; }
    // With a crowd on a strong chain, players pull it away from the tank before it lets go.
    if (c.base.DragTime > 1 && this.o.pull !== false && c.hp > c.max*0.4) { let n = 0; for (const e of g.enemies) if (t < e.dragUntil) n++; if (n >= Math.max(3, c.base.DragMost*0.6)) { const k = g.map.tank, q = Math.sqrt(d2(c, k)) || 1; c.circling = false; return {x: c.x + (c.x-k.x)/q*40, y: c.y + (c.y-k.y)/q*40}; } }
    c.angle += DT_ANGLE; if (t >= this.nextDecision) { this.nextDecision = t + 1.1 - 0.7*g.skill(); this.decide(g); }
    c.circling = !!this.goal?.orbit; if (!this.goal) return null; if (this.goal.orbit) { const r = this.goal.orbit;
      if (g.habit.charge && c.hp > c.max*0.4) { const m = g.habit.charge, a = this.way ??= this.rand()*6.28, p = {x: this.goal.x + Math.cos(a)*m, y: this.goal.y + Math.sin(a)*m}; if (d2(p, c) < 25) this.way = a + Math.PI + (this.rand() - 0.5); return p; }
      return {x: this.goal.x + Math.cos(c.angle)*r, y: this.goal.y + Math.sin(c.angle)*r}; } return this.goal;
  }
  decide(g) {
    const c = g.car, st = this.st, t = g.t, v = g.carSpeed(), tank = g.map.tank; let best = null, top = 0; const offer = (s, goal) => { if (s > top) { top = s; best = goal; } };
    if (c.hp < c.max*0.4 && t + Math.sqrt(d2(c, tank))/v >= c.repairReady - 2) { this.mode = 'repair'; return; }
    const hurt = c.hp < c.max*0.35;
    // Nearly wrecked and the drive-thru isn't ready: most players keep their distance until it is. New players notice less often.
    if (hurt && this.rand() < 0.4 + 0.6*g.skill()) { let far = -1; for (let i = 0; i < 6; i++) { const a = this.rand()*6.28, q = 30 + 45*this.rand(), p = {x: tank.x + Math.cos(a)*q, y: tank.y + Math.sin(a)*q}; let m = 1e9; for (const e of g.enemies) m = Math.min(m, d2(e, p)); if (m > far) { far = m; best = p; } } this.goal = best; return; }
    for (const p of g.chests) { const eta = Math.sqrt(d2(p, c))/v; if (t + eta < p.until) offer(st.chest * (p.boss ? 6 : 3) / (1 + eta/8), p); }
    dustin.want(g, st, v, offer);
    // Crowds: the front group of each road
    let danger = g.roam && !g.roam.oldBrain ? this.crowds(g, offer, v, hurt) : 0;
    if (!g.roam || g.roam.oldBrain) for (let r = 0; r < g.map.roads.length; r++) {
      const len = g.map.roads[r].len; let front = -1; for (const e of g.enemies) if (e.road === r && !e.fly && !e.hidden && e.s > front) front = e.s; if (front < 0) continue; if (this.o.sees) { const q = g.map.roads[r], i = Math.min(len, Math.round(front)), p = {x: q.px[i], y: q.py[i]}; if (d2(p, c) > this.o.sees**2 && d2(p, g.map.tank) > 45*45) continue; }
      let x = 0, y = 0, n = 0, all = 0; for (const e of g.enemies) if (e.road === r && !e.fly) { all++; if (e.s > front - 30 && !e.offRoad) { x += e.x; y += e.y; n++; } } if (!n) continue;
      const p = front/len, late = p > 0.8 ? 3 : p > 0.6 ? 1.6 : 1; danger = Math.max(danger, late*n/20); const eta = Math.sqrt((x/n-c.x)**2 + (y/n-c.y)**2)/v;
      const backed = g.towers.some(tw => !tw.ko && d2(tw, {x: x/n, y: y/n}) < 900); const want = st.fight + (1 - st.fight) * (p > 0.72 ? 1.3 : backed ? 0.7 : 0.05); offer(want * late * Math.min(3, 0.6 + n/12) / (1 + eta/12) * (hurt ? 0.5 : 1), {x: x/n, y: y/n, orbit: hurt ? 13 : st.keepAway ?? 7});
    }
    const fl = g.enemies.filter(e => e.fly && d2(e, tank) < 8000); if (fl.length) { const at = fl.filter(e => d2(e, tank) < 1000); offer((0.5 + fl.length/8)*(st.fight*0.5 + 0.5) + (at.length ? (1 + g.skill())*(this.o.alarm ?? 0) : 0), {x: (at[0] ?? fl[0]).x, y: (at[0] ?? fl[0]).y, orbit: 5}); } // the game warns when somebody is at the tank
    if (g.melons && !this.o.missesArrows) for (const e of g.enemies) if (e.throwing) { offer((0.6 + 1.2*g.skill())*(0.4 + 0.6*st.fight), {x: e.x, y: e.y, orbit: 5}); } // an arrow shows where the melons come from
    if (st.fight > 0.5) for (const e of g.enemies) if (e.boss && !e.hidden) offer(1.2, {x: e.x, y: e.y, orbit: e.fly ? 5 : 10}); // a jump right next to a flying boss brings him down
    if (g.drops.length) for (let i = 0; i < 5; i++) { const p = g.drops[Math.floor(this.rand()*g.drops.length)]; let xp = 0; for (const o of g.drops) if (d2(o, p) < 225) xp += o.xp; const eta = Math.sqrt(d2(p, c))/v; if (t + eta < p.until) offer(st.xp * Math.min(3, xp/25) / (1 + eta/6) / (1 + danger*0.3), p); }
    if (st.fight < 1 && !g.towers.every(tw => !tw.ko)) for (const tw of g.towers) if (tw.ko && g.xp < 30) offer(1, tw);
    for (const tw of g.towers) if (tw.ko && d2(tw, c) < 100) { tw.near = (tw.near ?? 0) + 1.1 - 0.7*g.skill(); if (tw.near >= g.R.DriveRepairSeconds) { tw.ko = false; tw.near = 0; tw.hp = g.d.tower[tw.type].Health; } }
    // A decoy that is ready to be rammed, with a crowd in front of it
    for (const tw of g.towers) if (tw.s.RamSwing && !tw.ko && tw.spot && t + Math.sqrt(d2(tw, c))/v >= (tw.timers.ram ?? 0)) { const n = tw.spot.n; if (n > 3) offer((this.o.rams ?? 1) * (0.4 + 0.6*st.fight) * Math.min(3, 0.6 + n/12) / (1 + Math.sqrt(d2(tw, c))/v/8) * (hurt ? 0.4 : 1), {x: tw.spot.x, y: tw.spot.y}); }
    if (!best && this.o.sees) { if (!this.round || d2(this.round, c) < 200) { const a = Math.atan2(c.y-tank.y, c.x-tank.x) + 1.2, i = 55; this.round = {x: tank.x + Math.cos(a)*i, y: tank.y + Math.sin(a)*i}; } best = this.round; } // nobody in sight: a lap around the tank
    this.goal = best;
  }
  // Without roads: the group closest to the tank on each of eight sides, and the biggest crowd
  crowds(g, offer, v, hurt) {
    const c = g.car, st = this.st, t = g.map.tank, front = Array(8).fill(null), all = []; let danger = 0;
    for (const e of g.enemies) { if (e.fly || e.hidden || e.dead || this.o.sees && d2(e, c) > this.o.sees**2 && d2(e, t) > 45*45) continue; const l = roam.left(g, e), k = Math.floor((Math.atan2(e.y-t.y, e.x-t.x)/Math.PI/2 + 1)*8) % 8; all.push(e); if (!front[k] || l < front[k].l) front[k] = {e, l}; }
    if (all.length) { const e = g.cluster(c, 140, 16, 8); if (e && !e.fly) front.push({e, l: roam.left(g, e)}); }
    for (const f of front) { if (!f) continue; let x = 0, y = 0, n = 0; for (const e of all) if (d2(e, f.e) < 18*18) { x += e.x; y += e.y; n++; } x /= n; y /= n; const p = 1 - f.l/300, late = p > 0.8 ? 3 : p > 0.6 ? 1.6 : 1; danger = Math.max(danger, late*n/20); const eta = Math.sqrt((x-c.x)**2 + (y-c.y)**2)/v;
      const backed = g.towers.some(tw => !tw.ko && d2(tw, {x, y}) < 900), want = st.fight + (1 - st.fight)*(p > 0.72 ? 1.3 : backed ? 0.7 : 0.05); offer(want*late*Math.min(3, 0.6 + n/12)/(1 + eta/12)*(hurt ? 0.5 : 1), {x, y, orbit: hurt ? 13 : st.keepAway ?? 7}); }
    return danger;
  }
  // ---------- loot ----------
  pickLoot(g) {
    this.merge(g);
    const c = g.car, R = g.R, pool = [], nW = Object.keys(c.weapons).length, nE = Object.keys(c.effects).length, only = this.o.weapons;
    for (const w of g.d.weapons) { if (w.Kind === 'Super' || !w.Ready && !g.o.allWeapons && w.Name !== c.base.StartingWeapon || c.merged?.has(w.Name)) continue; if (only && !only.includes(w.Name)) continue; const l = c.weapons[w.Name]; if (l ? l < R.WeaponMaxLevel : nW < weaponsBy(R, g.wave)) pool.push({w: w.Name, l: l ?? 0}); }
    for (const e of g.d.effects) { if (this.o.noEffects || this.o.ban?.includes(e.Name)) continue; const l = c.effects[e.Name]; if (l ? l < R.EffectMaxLevel : nE < R.EffectSlots) pool.push({e: e.Name, l: l ?? 0}); }
    // The missing part of a super weapon you already have a weapon for is offered more often. Recipes that can't be finished yet don't count.
    const parts = new Set(); for (const s of g.d.super_weapons) if ((s.Ready || g.o.allWeapons) && !c.weapons[s.Name] && (c.weapons[s.Weapon1] || c.weapons[s.Weapon2])) for (const n of [s.Weapon1, s.Weapon2, s.EffectNeeded, ...(s.Effect2 && s.Effect2 !== 'None' ? [s.Effect2] : [])]) if (!c.weapons[n] && !c.effects[n]) parts.add(n);
    // Both weapons of a recipe owned: levels for them come more often. Recipes without the starting weapon get their own weight, so that not everyone ends up with the same one.
    const ready = g.d.super_weapons.filter(s => (s.Ready || g.o.allWeapons) && !c.weapons[s.Name]), pairs = new Set(ready.filter(s => c.weapons[s.Weapon1] && c.weapons[s.Weapon2]).flatMap(s => [s.Weapon1, s.Weapon2])), first = c.base.StartingWeapon;
    const others = new Set(ready.filter(s => s.Weapon1 !== first && s.Weapon2 !== first && (c.weapons[s.Weapon1] || c.weapons[s.Weapon2])).flatMap(s => [s.Weapon1, s.Weapon2, s.EffectNeeded, ...(s.Effect2 && s.Effect2 !== 'None' ? [s.Effect2] : [])]));
    const three = []; for (let i = 0; i < R.LootChoices && pool.length; i++) { const w = pool.map(o => o.l ? R.OwnedOfferWeight * (pairs.has(o.w) ? R.PairOfferWeight : 1) : parts.has(o.w ?? o.e) ? (others.has(o.w ?? o.e) ? R.OtherRecipeOfferWeight : R.RecipeOfferWeight) : 1); let x = this.rand() * w.reduce((a, b) => a+b, 0), k0 = 0; while (k0 < pool.length - 1 && (x -= w[k0]) > 0) k0++; const o = pool.splice(k0, 1)[0]; const u = this.rand(), k = c.s.Luck, [, ra, ep] = g.d.loot, pe = ep.BaseChance + ep.ChancePerLuck*k, pr = ra.BaseChance + ra.ChancePerLuck*k; o.n = u < pe ? ep.LevelsGiven : u < pe + pr ? ra.LevelsGiven : 1; three.push(o); }
    if (!three.length) { c.hp = Math.min(c.max, c.hp + 25); return; }
    const score = o => (o.w ? (o.l ? 1.1 + 0.08*o.l : nW < 3 ? 1.25 : 0.8) * this.likeW[o.w] : (USEFUL[o.e] ?? 1) * this.likeE[o.e] * (o.e === this.o.love ? 9 : 1) * (this.style === 'tower' && ['Magnet', 'Lucky', 'Armor'].includes(o.e) ? 1.3 : 1)) * (1 + 0.45*(o.n-1)) * (0.85 + 0.3*this.rand());
    // Aiming: a player who follows the "Leads to" hint. 'Any' goes for the recipe they are closest to.
    const have = s => (c.weapons[s.Weapon1] ?? 0) + (c.weapons[s.Weapon2] ?? 0) + (c.weapons[s.Weapon1] && c.weapons[s.Weapon2] ? 3 : 0) + (c.effects[s.EffectNeeded] || c.effects[s.Effect2] ? 2 : 0), open = g.d.super_weapons.filter(s => (s.Ready || g.o.allWeapons) && !c.weapons[s.Name] && !c.merged?.has(s.Weapon1) && have(s) > 0);
    const sup = this.o.aim === 'Any' ? open.reduce((a, b) => !a || have(b) > have(a) ? b : a, null) : this.o.aim && g.d.super_weapons.find(s => s.Name === this.o.aim), wants = o => sup && (o.w === sup.Weapon1 || o.w === sup.Weapon2 || (o.e === sup.EffectNeeded || o.e === sup.Effect2) && !o.l && !c.effects[sup.EffectNeeded] && !c.effects[sup.Effect2]) ? 5 : 1;
    // The card says when it completes a super weapon. Hardly anybody leaves that one.
    const after = (o, n) => o.w === n || o.e === n ? o.l + o.n : c.weapons[n] ?? c.effects[n] ?? 0, completes = o => open.some(s => after(o, s.Weapon1) >= R.WeaponMaxLevel && after(o, s.Weapon2) >= R.WeaponMaxLevel && Math.max(after(o, s.EffectNeeded), after(o, s.Effect2)) >= s.EffectLevelNeeded) ? 6 : 1;
    const o = this.o.anyLoot ? three[Math.floor(this.rand()*three.length)] : three.map(o => [o, score(o)*wants(o)*completes(o)]).reduce((a, b) => b[1] > a[1] ? b : a)[0]; if (o.w) c.weapons[o.w] = Math.min(R.WeaponMaxLevel, o.l + o.n); else c.effects[o.e] = Math.min(R.EffectMaxLevel, o.l + o.n);
    // Whatever has its last level and the effect of one of its merges has its mini evolution from now on.
    for (const s of g.d.super_weapons) if (this.key(c, s) >= (R.EvolutionEffectLevel ?? 1)) for (const w of [s.Weapon1, s.Weapon2]) if (c.weapons[w] >= R.WeaponMaxLevel) (c.evolved ??= {})[w] ??= g.t;
    this.picks.push(o.w ?? o.e); g.refreshCar();
  }
  key(c, s) { return Math.max(c.effects[s.EffectNeeded] ?? 0, c.effects[s.Effect2] ?? 0); }
  // Like FLoadout::CanMerge in the game: a chest merges two evolved weapons, but only once the second one has had its trick for a while. This player always says yes, to one merge per chest.
  merge(g) {
    if (g.o.noMerge) return;
    const c = g.car, since = s => Math.max(c.evolved?.[s.Weapon1] ?? Infinity, c.evolved?.[s.Weapon2] ?? Infinity);
    const s = g.d.super_weapons.find(s => c.weapons[s.Weapon1] && c.weapons[s.Weapon2] && !c.weapons[s.Name] && this.key(c, s) >= s.EffectLevelNeeded && g.t - since(s) >= (g.R.MergeWaitSeconds ?? 0));
    if (!s) return;
    delete c.weapons[s.Weapon1]; delete c.weapons[s.Weapon2]; c.weapons[s.Name] = 1; (c.merged ??= new Set()).add(s.Weapon1).add(s.Weapon2); g.refreshCar();
  }
}
const DT_ANGLE = DT * 1.6;
export function playRound(d, o) { const g = new Round(d, o); g.brain = new Brain(g, o.style ?? 'mixed', o.brain); return g.play(o.extraWaves ?? 0); }
