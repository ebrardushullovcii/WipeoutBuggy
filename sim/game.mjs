// One round of Wipeout Buggy on a flat top-down map. No graphics, real positions, fixed time steps.
// All balance numbers come from data/. Constants in GUESS describe driving and crowds, which only the real game can measure.
import { bounce, carWith, garage, groundMap, surface, tuning } from './car.mjs';
import * as dustin from './dustin.mjs';
import { RUN, busy, runsBack, carAndTowers, guarded, merge, rescue, runGuards, runMerged, runPools } from './more-towers.mjs';
import { gap, swingAtCar } from './attacks.mjs'; import { ducksHitBack, fullest, grownBall, heaviest, pick, thickest } from './taste.mjs';
import * as roam from './roam.mjs'; import { flyMelons, rollsBack, throwsMelons } from './specials.mjs';
import { barSpeed, extras, favorite, guards, runExtras, surfOver, vip } from './car-extras.mjs';
export const DT = 0.25;
export const GUESS = {
  cruise: 0.76,        // average share of top speed over hills, in turns and while dodging. The ground slows the car on top of this
  pull: 0.75,          // share of the engine's acceleration left after hills, turns and easing off near top speed
  airShare: 0.34,      // share of driving time in the air on normal hills, for a car at jumpSpeed. A slower car flies shorter
  jumpSpeed: 15.8,     // average speed of a fully upgraded buggy, m/s
  airSeconds: 1.1,     // its average jump
  smallHop: 0.45,      // the shortest jump. Most are little longer than this and a few are much longer
  grip: 0.7,           // share of the tires' grip an average driver uses in a bend
  steer: 2.6,          // fastest the nose comes round, radians per second
  airSteer: 0.5,       // share of the possible steering in the air that people use
  corner: 5,           // braking before a sharp turn, m/s²
  driftSeconds: 2.8,   // an average drift
  cornerDrift: 0.35,   // drifting on the way somewhere, compared with circling a crowd
  tornadoDrift: 2,     // seconds in one drift, a bit over half a circle, that set off a Drift weapon
  laneHalfWidth: 5,    // surfers spread this far to each side of the road centre
  ramRadius: 1.6,      // how close a surfer must be to get rammed
  dodge: 0.5,          // share of surfers in the way that the driver steers around (average player)
  lineHits: 0.35,      // share of a crowd in its way that a boomerang really touches. From the first real rounds
  nextBounce: 0.88,    // chance that a beach ball finds the next surfer. From the first real rounds
  kitesAtTank: 0.4,    // share of a kite's hits on the tank that really land. In 24 real rounds of 23 December kites took 66 of the tank's 1,000 per round, here it was 178
  weaponAim: 1.3,      // the player points the car so front weapons catch more than their arc alone
};
const HILLS = {Redwater: 1.25}; // how much more time a car spends in the air than on the coast, from the drives in the map's README
const WIDTH = {Motorcycle: 0.6, MonsterTruck: 1.5, TowTruck: 1.25, IceCreamTruck: 1.25, Lawnmower: 0.8, BumperCar: 0.95, SwanBoat: 0.95, Dragster: 1.1, StretchLimo: 0.95, SnowCat: 1, PopcornHarvester: 1.15, RunawayPiano: 0.95, LostLuggage: 0.95, FlyingSaucer: 1}; // how wide the models are, against the buggy
// Ways to drive. air is how many more jumps, big how much longer they are, drift the share of circling a crowd that is spent drifting, charge how far they shoot through a crowd before they turn round, and dodge is added to the share of surfers the driver steers around.
export const HABITS = {normal: {air: 1, big: 1, drift: 0.3, dodge: 0}, stunts: {air: 1.5, big: 1.35, drift: 0.2, dodge: 0}, drifts: {air: 0.8, big: 1, drift: 0.65, dodge: 0}, rams: {air: 0.8, big: 1, drift: 0.2, dodge: -0.45, charge: 16}};
const D2 = (a, b) => (a.x-b.x)**2 + (a.y-b.y)**2;
const grew = (now, then) => Object.fromEntries(Object.entries(now).map(([k, v]) => [k, Math.round(v - (then[k] ?? 0))]).filter(([, v]) => v > 0));
const dist = (a, b) => Math.sqrt(D2(a, b));
export function rng(seed) { let a = seed >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

const TUNING = tuning(), GROUND = {}, SETTLED = bounce(TUNING, {Damping: 1}), surfaces = new Map(), loose = new Map();
const mapCache = new Map();
export function getMap(d, name) {
  if (mapCache.has(name)) return mapCache.get(name);
  const roads = d.map_roads.filter(r => r.Map === name).sort((a, b) => a.Road - b.Road).map(r => {
    const pts = d.map_road_points.filter(p => p.Map === name && p.Road === r.Road).sort((a, b) => a.Point - b.Point).map(p => ({x: p.X, y: p.Y}));
    let L = 0; const cum = [0]; for (let i = 1; i < pts.length; i++) cum.push(L += dist(pts[i], pts[i-1]));
    // One sample per metre of the length in map_roads.csv, so changing LengthM alone is enough.
    const n = Math.round(r.LengthM), px = new Float64Array(n+1), py = new Float64Array(n+1), nx = new Float64Array(n+1), ny = new Float64Array(n+1);
    let k = 1;
    for (let i = 0; i <= n; i++) {
      const t = i / n * L; while (k < pts.length-1 && cum[k] < t) k++;
      const f = (t - cum[k-1]) / (cum[k] - cum[k-1] || 1), a = pts[k-1], b = pts[k], l = dist(a, b) || 1;
      px[i] = a.x + (b.x-a.x)*f; py[i] = a.y + (b.y-a.y)*f; nx[i] = -(b.y-a.y)/l; ny[i] = (b.x-a.x)/l;
    }
    return {id: r.Road, len: n, px, py, nx, ny, drive: r.BuggyDriveM};
  });
  const m = d.map[name], sites = d.map_sites.filter(s => s.Map === name).map(s => ({id: s.Site, x: s.X, y: s.Y, group: s.Group, from: s.FromWave}));
  for (const s of sites) s.near = roads.map(r => { let best = 1e9, at = 0; for (let i = 0; i <= r.len; i++) { const q = (r.px[i]-s.x)**2 + (r.py[i]-s.y)**2; if (q < best) { best = q; at = i; } } return {d: Math.sqrt(best), s: at}; });
  const out = {roads, sites, chests: d.map_loot_spots.filter(l => l.Map === name).map(l => ({x: l.X, y: l.Y})), tank: {x: m.TankX, y: m.TankY}, info: m};
  mapCache.set(name, out); return out;
}

export class Round {
  constructor(d, o) {
    Object.assign(this, {d, o, R: d.rule, rand: rng(o.seed ?? 1), map: getMap(d, o.map ?? 'Coast'), mode: o.mode ?? d.map[o.map ?? 'Coast'].WaveMode, diff: d.difficulty[o.difficulty ?? 'Medium']});
    this.t = 0; this.enemies = []; this.drops = []; this.chests = []; this.towers = []; this.tornadoes = []; this.zones = []; this.queue = []; this.pools = []; this.guards = []; this.rings = []; this.landings = []; this.merged = [];
    this.xp = o.startXp ?? this.diff.StartXp; this.tankMax = this.tank = this.R.TankHealth; this.over = null; this.wave = 0;
    this.habit = HABITS[o.habit ?? 'normal'];
    this.stats = {car: 0, tower: 0, by: {}, xpKill: 0, xpDrop: 0, xpLost: 0, kills: 0, peak: 0, carHits: 0, hurtBy: {}, tankBy: {}, repairs: 0, knocked: 0, chests: 0, chestsSeen: 0, fired: {}, struck: {}, inAir: 0, rings: 0, ringsJumped: 0, ringsBroken: 0, on: {}, speed: 0, drove: 0, boosted: 0, drifted: 0, flips: 0, dragged: 0, chain: 0, dropsTaken: 0, knights: 0, lured: 0, free: 0, paid: 0, spent: 0, freeXp: 0, waves: []};
    const c = carWith(d, o.car ?? 'Buggy', garage(o.garage ?? 'new'));
    const drv = o.driver ? d.driver[o.driver === 'Kevin' ? d.drivers[Math.floor(this.rand()*9)].Name : o.driver] : null;
    this.car = {x: this.map.tank.x, y: this.map.tank.y - 26, v: 0, base: c, driver: drv, max: c.Health, weapons: {[c.StartingWeapon]: 1, ...o.startWeapons}, effects: {...o.startEffects}, timers: {}, airUntil: 0, landed: -9, nextAir: 5, bar: TUNING.StartBoost, boosting: false, drift: 0, laid: {}, chargeUntil: 0, flyUntil: 0, flyReady: 0, repairReady: 0, busyUntil: 0, goal: null, angle: 0, trail: [], airSeconds: GUESS.airSeconds, looseUntil: 0, dx: 0, dy: 1, extra: extras(this, d, o.car ?? 'Buggy')};
    this.landAt = GROUND[o.map ?? 'Coast'] ??= groundMap(o.map ?? 'Coast');
    if (!loose.has(c.Damping)) loose.set(c.Damping, Math.max(0, bounce(TUNING, c) - SETTLED)); this.car.loose = loose.get(c.Damping);
    const key = c.SoftGroundSlowdown + ' ' + c.SoftGroundGrip; if (!surfaces.has(key)) surfaces.set(key, Object.fromEntries(['Dirt', 'Grass', 'Sand', 'Mud', 'Water'].map(k => [k, surface(TUNING, c, k)]))); this.surfaces = surfaces.get(key);
    this.car.hp = this.car.max; this.refreshCar();
    this.beside = this.map.roads.map(() => []); roam.setup(this); dustin.setup(this);
    for (const k of Object.keys(this)) if (k in Round.prototype) throw new Error(`Round.${k} is a function and a value`);
  }
  // ---------- car numbers ----------
  refreshCar() {
    const c = this.car, s = {ExtraCount: 0, Area: 0, FireRate: 0, Duration: 0, ExtraHits: 0, ExtraHitShare: 0, CritChance: 0, CritDamage: 2.5, DamageAtTopSpeed: 0, AirDamage: 0, CrushDamage: 0, CarSize: 1, Luck: 0, PickupRadius: c.base.PickupRadius, BoostSeconds: c.base.BoostSeconds, BoostRefill: 0, DamageTaken: 0, ExplodeChance: 0, ExplodeHealthShare: 0, LowHealthDamage: 0, HitSlow: 0, GrudgePerHit: 0, GrudgeMost: 0, TrickReload: 0, TrickDamage: 0, SnackChance: 0, SnackHeal: 0, Thorns: 0};
    for (const [n, l] of Object.entries(c.effects)) { const e = this.d.effect[n]; s[e.Stat] += e['Level'+l]; if (e.Stat2 !== 'None') { const v = e['Stat2Level'+l]; if (e.Stat2 === 'BoostRefill') s.BoostRefill += v; else s[e.Stat2] = v; } }
    if (c.driver) { const k = c.driver; if (k.Op === 'Multiply') s[k.Stat] *= k.Value; else if (k.Op === 'Add') s[k.Stat] += k.Value; else s[k.Stat] = k.Value; }
    c.s = s; c.top = c.base.TopSpeed;
  }
  // Average speed on this ground. Boost is only slowed half as much by the ground, as in the game.
  carSpeed(ground = 'Dirt') { const c = this.car, k = this.surfaces[ground].TopSpeed, v = (c.boosting ? c.base.BoostSpeed*(1 + k)/2 : c.top*k) * (this.o.cruise ?? GUESS.cruise); return c.drift > 0 ? Math.min(v, TUNING.DriftHoldSpeed*c.top/TUNING.TopSpeed*(1 + k)/2) : v; }
  // Boost only comes from clean landings and from drifting, with the rewards the game uses. Holding the gas flips the car by itself on every jump that is long enough.
  addBoost(x) { const c = this.car; c.bar = Math.min(1, c.bar + x*(1 + c.s.BoostRefill)*(c.extra ? favorite(this) : 1)); }
  boostAndDrift(far) {
    const c = this.car, st = this.stats, has = p => Object.keys(c.weapons).some(w => this.d.weapon[w].Trigger === p), air = this.airborne();
    if (c.boosting) { c.bar -= DT/c.s.BoostSeconds; st.boosted += DT; if (c.bar <= 0) { c.bar = 0; c.boosting = false; } else if (far < 12 && !has('Boost')) c.boosting = false; }
    else if (c.bar >= 0.2 && (far > 25 || has('Boost') && this.near(c, 14).length > 4)) c.boosting = true;
    if (c.drift > 0) { if (!air) { c.drift += DT; this.addBoost(this.R.RoundBoostGain*0.8*TUNING.DriftBoostPerSecond*c.base.DriftBoost*DT); st.drifted += DT; } if (this.t >= c.driftEnd) { if (c.drift > 1.5) this.showOff(); c.drift = 0; } }
    else if (!air && c.v > 6) { const share = has('Drift') ? Math.max(0.55, this.habit.drift) : this.habit.drift; if (this.rand() < (c.circling && far < 12 ? 1 : GUESS.cornerDrift)*share/(1 - share)*DT/GUESS.driftSeconds) { c.drift = DT; c.driftEnd = this.t + GUESS.driftSeconds*(0.6 + 0.8*this.rand()); } }
  }
  land(air) {
    const c = this.car, s = this.skill(), T = TUNING, f0 = this.stats.flips, turns = air < T.FlipMinAir ? 0 : Math.max(1, Math.floor((air - 0.2)*T.FlipRate*1.45/6.283)), tries = this.habit.big > 1 ? 0.98 : 0.65 + 0.3*s; let got = 0;
    if (turns > 0 && this.rand() < tries) { if (this.rand() > 0.85 + 0.12*s) return; this.stats.flips += turns; got = turns*T.FlipReward*turns**(T.ComboPower - 1); }
    if (air > 0.7) got += T.AirReward*air; this.addBoost(this.R.RoundBoostGain*got*c.base.TrickBoost); if (this.stats.flips > f0) this.showOff();
  }
  showOff() { const c = this.car, n = c.s.TrickReload; if (!n || this.t < (c.showAt ?? 0)) return; c.showAt = this.t + 3; c.showUntil = this.t + 5; this.stats.shows = (this.stats.shows ?? 0) + 1; for (const w of Object.keys(c.weapons).sort((a, b) => (c.timers[b] ?? 0) - (c.timers[a] ?? 0)).slice(0, n)) c.timers[w] = this.t; }
  // ---------- enemies ----------
  spawn(type, road, s, off, wave, extra, pack) {
    const b = this.d.enemy[type], w = this.scale(wave), boss = b.Kind === 'Boss';
    const r = this.map.roads[road], hp = b.Health * (b.HealthGrows === false ? w.grow : w.hp) * (this.o.healthMult ?? 1) * (this.o.waveHealth?.[wave] ?? 1) * (boss ? this.diff.BossHealth : this.diff.EnemyHealth);
    const e = {b, type, road, s, off, x: 0, y: 0, hp, max: hp, xp: w.xp ?? 1, dmg: w.dmg * this.diff.EnemyDamage, boss, fly: b.Flies, downUntil: 0, slow: 0, slowUntil: 0, stopUntil: 0, stopRest: 0, frozenUntil: 0, wetUntil: 0, pushRest: 0, burn: 0, burnUntil: 0, burnBy: null, ctrl: null, ctrlUntil: 0, aggroUntil: 0, offRoad: false, atk: this.rand()*b.AttackSeconds, target: null, checked: null, dead: false, timer: 4, timer2: 0, dragUntil: 0, link: 0, dragHurt: 0, lureUntil: 0, lureRest: 0, hidden: false, brittle: 1, rammed: 0, smash: 0, smashBy: null, shatter: null, downTaken: 1, noBurst: false, lure: null, decoyUntil: 0, decoyRest: 0, lureStay: 0, guard: null, dizzyUntil: 0, litUntil: 0, litTaken: 1}; if (extra) Object.assign(e, extra);
    if (e.fly) { e.x = r.px[0] + off; e.y = r.py[0] + off; } else this.place(e);
    if (this.roam) roam.plan(this, e, pack ?? {}); this.enemies.push(e); return e;
  }
  place(e) { if (e.free) return; const r = this.map.roads[e.road], i = Math.max(0, Math.min(r.len, Math.round(e.s))); e.x = r.px[i] + r.nx[i]*e.off; e.y = r.py[i] + r.ny[i]*e.off; }
  scale(wave) {
    const rows = this.scaling ??= this.d.wave_scaling.filter(w => w.Mode === this.mode).sort((a, b) => a.Wave - b.Wave);
    if (wave <= rows.length) { const r = rows[wave-1]; return {hp: r.HealthMultiplier, dmg: r.DamageMultiplier, roads: r.RoadsOpen, chests: r.MapChests, xp: r.XpMultiplier ?? 1, count: 1, weapon: r.StartingWeaponLevel, grow: 1}; }
    const l = rows.at(-1), n = wave - rows.length; return {hp: l.HealthMultiplier * this.R.EndlessHealthGrowth**n, dmg: l.DamageMultiplier * this.R.EndlessDamageGrowth**n, roads: l.RoadsOpen, chests: l.MapChests, count: this.R.EndlessCountGrowth**n, grow: this.R.EndlessHealthGrowth**n};
  }
  startWave(n) {
    this.wave = n; this.snacks = 0; roam.newWave(this); dustin.newWave(this); const sc = this.scale(n), last = this.scaling.length;
    let rows;
    if (n <= last) rows = this.d.waves.filter(w => w.Mode === this.mode && w.Wave === n);
    else { // endless: five waves in turns, and later both bosses together
      const extra = n - last, step = (extra - 1) % this.R.EndlessBossEvery + 1, copy = this.d.endless_waves.find(e => e.Step === step).CopyOfWave; rows = this.d.waves.filter(w => w.Mode === this.mode && w.Wave === copy);
      if (step === this.R.EndlessBossEvery && extra >= this.R.EndlessBothBossesFrom) rows = [...rows, {...rows.find(w => w.Enemy === 'EndBoss'), Enemy: 'MidBoss', Road: 1, StartSecond: 14}]; }
    this.queue = [];
    for (const w of rows) {
      const type = w.Enemy === 'MidBoss' ? this.o.midBoss ?? this.map.info.MidBoss : w.Enemy === 'EndBoss' ? this.o.endBoss ?? this.map.info.EndBoss : w.Enemy;
      const boss = this.d.enemy[type].Kind === 'Boss', count = boss ? w.Count : Math.max(1, Math.round(w.Count * this.diff.EnemyCount * sc.count)), groups = Math.max(1, Math.ceil(count / w.GroupSize));
      const shift = Math.floor(this.rand() * sc.roads);
      for (let g = 0, left = count; g < groups; g++) {
        const k = Math.min(w.GroupSize, left); left -= k;
        this.queue.push({t: this.t + w.StartSecond + (groups > 1 ? g / (groups-1) * w.OverSeconds : 0), type, k, road: w.Road ? w.Road - 1 : (g + shift) % sc.roads});
      }
    }
    if (sc.weapon) { const w = this.car.base.StartingWeapon; if (this.car.weapons[w]) this.car.weapons[w] = Math.max(this.car.weapons[w], sc.weapon); }
    merge(this); this.queue.sort((a, b) => a.t - b.t); this.waveStart = this.t; this.car.shield = this.car.s.IgnoreFirstHit ? 1 : 0;
    for (const tw of this.towers) { tw.charge = 0; tw.released = false; }
    const spots = [...this.map.chests]; this.chestPlan = [];
    if (this.o.chests === false) return;
    const previous = this.scaling.slice(0, n - 1).reduce((sum, wave) => sum + wave.MapChests, 0) + Math.max(0, n - last - 1)*sc.chests;
    const stops = Math.round((previous + sc.chests)*this.R.MapChestShare) - Math.round(previous*this.R.MapChestShare);
    const boss = this.queue.find(group => this.d.enemy[group.type].Kind === 'Boss');
    if (boss) boss.carrier = true;
    // In the middle of the round a wave has more than one prize. Each part of the wave has its own carrier.
    const prizes = n >= this.R.PrizesFromWave && n <= this.R.PrizesToWave ? this.R.PrizesPerWave : 1, hunts = boss ? 0 : Math.max(0, Math.min(prizes - stops, this.queue.length));
    for (let h = 0; h < hunts; h++) {
      let carrier, strongest = -1;
      for (const group of this.queue.slice(Math.floor(this.queue.length*h/hunts), Math.floor(this.queue.length*(h + 1)/hunts))) {
        const enemy = this.d.enemy[group.type], hp = enemy.Health * (enemy.HealthGrows === false ? sc.grow : sc.hp);
        if (hp > strongest) { carrier = group; strongest = hp; }
      }
      if (carrier) carrier.carrier = true;
    }
    for (let i = 0; i < stops; i++) this.chestPlan.push({t: this.t + this.R.ChestFirstSecond + i*this.R.ChestEverySeconds, spot: spots.splice(Math.floor(this.rand()*spots.length), 1)[0]});
  }
  hit(e, dmg, src, isCar, burning) {
    if (e.dead || e.hidden) return 0;
    dmg *= Math.max(1, this.t < e.frozenUntil ? e.brittle : 1, this.t < e.litUntil ? e.litTaken : 1, this.t < (e.wornUntil ?? 0) ? e.worn : 1); // these don't add up, the strongest one counts
    if (e.b.Flies && this.t < e.downUntil) dmg *= e.downTaken ?? 1;
    if (e.type === 'BoardGiant' && this.t >= e.frozenUntil) { const m = this.d.bossMove.BoardGiant; dmg *= isCar ? (1 + m.FrontDamageTaken) / 2 + 0.1 : m.FrontDamageTaken + (1 - m.FrontDamageTaken) * (1 - m.ShieldDegrees/360) * 0.6; }
    if (e.type === 'SurferKing' && isCar) { const r = this.map.roads[e.road], i = Math.min(r.len - 1, Math.max(1, Math.round(e.s))); if ((r.px[i+1]-r.px[i-1])*(this.car.x-e.x) + (r.py[i+1]-r.py[i-1])*(this.car.y-e.y) < 0) dmg *= this.d.bossMove.SurferKing.PlugDamageTaken; }
    if (!isCar && src?.type && this.inAir(e)) dmg *= this.d.tower[src.type].FlyerDamage ?? 1; // not every tower is good at hitting kites
    if (e.b.WaterTaken !== undefined && (src?.type === 'WaterCannon' || src?.type === 'Whirlpool') && !e.washed) dmg *= e.b.WaterTaken; // he floats in his swim rings
    if (e.b.ShrugsOff && !isCar && !burning && !e.washed) dmg = Math.max(dmg*e.b.LeastDamage, dmg - e.b.ShrugsOff*e.max); // small hits bounce off rubber
    if (e.type === 'SurferKitchen' && this.R.ArmorLeast !== undefined && src) { const level = isCar ? this.car.weapons[src] : 0, done = isCar ? (level && level < this.R.WeaponMaxLevel && !this.d.super_weapons?.[src] ? (level - 1)/(this.R.WeaponMaxLevel - 1) : 1) : Math.min(1, Math.max(src.a, src.b)/this.R.ArmorTier); dmg *= this.R.ArmorLeast + (1 - this.R.ArmorLeast)*done; } // pots and pans: only upgrades get through
    if (e.type === 'KiteCaptain' && this.t >= e.downUntil) dmg *= this.d.bossMove.KiteCaptain.AirDamageTaken;
    const real = Math.min(e.hp, dmg); e.hp -= real;
    const who = isCar ? src : src?.type ?? 'Other', st = this.stats; st.by[who] = (st.by[who] ?? 0) + real; if (isCar) st.car += real; else st.tower += real;
    const xp = real / e.max * e.b.TowerXp * e.xp;
    if (!isCar && src) this.feed(src, xp);
    if (e.ctrl && e.ctrl !== src && this.t < e.ctrlUntil) this.feed(e.ctrl, xp * this.R.TowerAssistShare);
    if (isCar && e.b.TurnsOnCarChance > this.rand() && this.t < 1e9) { e.aggroUntil = this.t + this.R.AggroSeconds; }
    if (e.hp <= 1e-6) this.kill(e, src, isCar);
    return real;
  }
  // A tower saves what it earns, for any of its upgrades. Nothing is left to save for once both paths are done.
  feed(tw, xp) { if (tw.ko || tw.a + tw.b >= 6 + this.R.OffPathTiers) return; if (this.car.extra) xp *= barSpeed(this, tw); tw.bar += xp; tw.earned += xp; }
  kill(e, src, isCar) {
    e.dead = true; const b = e.b, worth = b.KillXp*e.xp*(this.car.extra ? vip(this, src) : 1); this.xp += worth; this.stats.xpKill += worth; this.stats.kills++;
    const star = b.DropXp*Math.max(1, b.DropChance*e.xp); if (this.rand() < b.DropChance*e.xp) if (isCar && (src === 'SeagullSwarm' || src === 'CrabBombers')) { this.xp += star; this.stats.xpDrop += star; } else this.drops.push({x: e.x, y: e.y, xp: star, until: this.t + this.R.XpDropSeconds});
    if (isCar && e.type === 'CarHunter') this.stats.knights++;
    if (isCar && this.car.s.SnackChance && (this.snacks ?? 0) < (this.R.SnackMost ?? 8) && this.rand() < this.car.s.SnackChance) { this.snacks = (this.snacks ?? 0) + 1; this.drops.push({x: e.x, y: e.y, xp: 0, snack: 1, until: this.t + this.R.XpDropSeconds}); }
    const chance = b.ChestChance * (e.type === 'SurferLeader' ? 1 : e.xp*this.R.LooseChestShare);
    const n = e.boss ? this.R.BossChests : this.rand() < chance || e.carrier ? 1 : 0;
    if (this.o.chests !== false) for (let i = 0; i < n; i++) { this.chests.push({x: e.x + i*3, y: e.y, until: this.t + (e.carrier ? this.R.CarrierSeconds : this.R.ChestSeconds), jump: false, boss: e.boss}); this.stats.chestsSeen++; }
    if (b.BurstInto !== 'None' && !e.noBurst) for (let i = 0; i < b.BurstCount; i++) { const k = this.spawn(b.BurstInto, e.road, Math.max(0, e.s + (this.rand()-0.5)*8), (this.rand()-0.5)*2*GUESS.laneHalfWidth, this.wave); if (k.fly) { k.x = e.x; k.y = e.y; } if (this.roam && k.leaveAt < 1e9) { k.x = e.x + (this.rand()-0.5)*6; k.y = e.y + (this.rand()-0.5)*6; k.leaveAt = 0; } }
    const s = this.car.s;
    if (isCar && s.ExplodeChance && this.rand() < s.ExplodeChance) this.blast(e, 4 * (1 + s.Area), e.max * s.ExplodeHealthShare, 'ChainReaction', true, true);
    if (this.t < e.frozenUntil && e.shatter) this.blast(e, e.shatter.r, e.max * e.shatter.share, e.shatter.by, false);
  }
  near(p, r) { const out = [], q = r*r, px = p.x, py = p.y, all = this.enemies; for (let i = 0; i < all.length; i++) { const e = all[i], x = e.x-px; if (x > r || x < -r) continue; const y = e.y-py; if (x*x + y*y <= q && !e.dead && !e.hidden) out.push(e); } return out; }
  blast(p, r, dmg, src, isCar, flyers = true) { for (const e of this.near(p, r)) if (flyers || !this.inAir(e)) this.hit(e, dmg, src, isCar); }
  inAir(e) { return e.fly && this.t >= e.downUntil; }
  push(e, m, tw) { if (this.t < e.pushRest || this.inAir(e) && tw?.type !== 'GiantFan') return; const p = m * e.b.PushTaken; if (p <= 0) return; e.pushRest = this.t + this.R.PushRestSeconds; if (e.fly) { const t = this.map.tank, l = dist(e, t) || 1; e.x += (e.x-t.x)/l*p; e.y += (e.y-t.y)/l*p; } else { roam.shove(this, e, p); if (!e.boss) this.down(e, Math.sqrt(2*p/15) + 0.42); } this.control(e, tw); }
  // Lies on the ground for a moment and can't hit anybody. A hit that was on its way is gone.
  down(e, sec) { e.stopUntil = Math.max(e.stopUntil, this.t + sec); e.atk = Math.max(e.atk, sec); e.swing = 0; }
  control(e, tw) { if (tw) { e.ctrl = tw; e.ctrlUntil = this.t + 3; } }
  stop(e, sec, tw, frozen, force) { if (e.boss && !force) { sec *= 0.1; } if (!force && this.t < e.stopRest) return; e.stopUntil = Math.max(e.stopUntil, this.t + sec); e.stopRest = e.stopUntil + this.R.StunRestSeconds; if (frozen) { e.frozenUntil = e.stopUntil; e.brittle = tw.s.FrozenDamageTaken ?? 1; e.shatter = tw.s.ShatterShare ? {share: tw.s.ShatterShare, r: tw.s.ShatterRadius, by: tw} : null; } this.control(e, tw); }
  chill(e, k, sec, tw, weak) { if (weak) { e.weakUntil = Math.max(e.weakUntil ?? 0, this.t + sec); e.weak = weak; } k = Math.min(this.R.MostSlow, k * e.b.SlowTaken); if (this.t >= e.slowUntil || k >= e.slow) { e.slow = k; e.slowUntil = this.t + sec; } this.control(e, tw); }
  ground(e, sec, taken) { if (!e.fly) return; if (e.type === 'KiteCaptain') sec = Math.min(sec, this.d.bossMove.KiteCaptain.DownSeconds); e.downUntil = Math.max(e.downUntil, this.t + sec); e.downTaken = Math.max(taken ?? 1, 1); }
  snowmen(tw, range) { if (tw.menFor !== tw.s) { tw.menFor = tw.s; tw.men = []; for (const [r, n] of tw.site.near.entries()) if (n.d < range) for (let k = 1; k <= tw.s.SnowmanCount; k++) { const m = this.map.roads[r], i = Math.min(m.len, Math.round(n.s + k*tw.s.SnowmanSpacing)); tw.men.push({x: m.px[i], y: m.py[i]}); } } return tw.men; }
  // How hard this one hits right now. Whoever freezes in a snowstorm hits half as hard.
  force(e) { return e.dmg * (this.t < (e.weakUntil ?? 0) ? e.weak : 1); }
  hurtTank(x, by) { this.tank -= x; this.stats.tankBy[by] = (this.stats.tankBy[by] ?? 0) + x; if (this.tank <= 0 && !this.over) this.over = 'tank'; }
  hurtCar(x, by, e) { const c = this.car; if (e && c.s.Thorns && this.t >= (e.pricked ?? 0)) { e.pricked = this.t + this.R.ThornRestSeconds; this.stop(e, 0.5); this.hit(e, e.max*c.s.Thorns*(e.boss ? this.R.ThornBossShare : 1), 'CactusHug', true); } if (this.t < c.flyUntil || this.t < (c.launchUntil ?? 0)) return; if (c.shield) { c.shield = 0; return; } ducksHitBack(this); c.hp -= x * Math.max(0.2, 1 + c.s.DamageTaken); this.stats.carHits += x; this.stats.hurtBy[by] = (this.stats.hurtBy[by] ?? 0) + x; if (c.hp <= 0 && rescue(this)) return; if (c.hp <= 0 && !this.over) this.over = 'car'; }
  hurtTower(tw, x) { if (tw.ko) return; tw.hp -= Math.min(x, this.d.tower[tw.type].Health*(this.R.TowerHitMost ?? 1e9))*(tw.s.DamageTaken ?? 1)*(tw.armor ?? 1)*(this.car.extra ? guards(this, tw) : 1); if (tw.hp <= 0) { tw.ko = true; this.stats.knocked++; } }
  moveEnemy(e) {
    const t = this.t, b = e.b, c = this.car;
    if (t < e.burnUntil) this.hit(e, e.burn*DT, e.burnBy, false, true); if (e.dead) return;
    if (t < e.dragUntil) { // on the chain: slides along behind the car and forgets what it was doing
      const n = 3 + e.link*0.7; e.x = c.x - c.dx*n; e.y = c.y - c.dy*n; e.offRoad = !e.fly; e.target = e.checked = null; if (c.v > 5) this.hit(e, e.dragHurt*DT, 'HarpoonChain', true); return; }
    if (e.boss) this.bossMoves(e); if (this.roam && !e.free && e.s >= e.leaveAt && !e.offRoad && !e.fly) roam.goFree(this, e); if (e.hidden) { e.s += b.Speed*DT; this.place(e); return; }
    if (t < e.stopUntil) return;
    const v = b.Speed * (t < e.slowUntil ? 1 - e.slow : 1) * DT * (e.fly && t < e.downUntil ? 0.6 : 1); e.atk -= DT; if (!e.boss) swingAtCar(this, e);
    if (e.back !== undefined && runsBack(this, e, v)) return; if (e.lure && busy(this, e, v)) return; if (t < e.dizzyUntil && !e.offRoad) { roam.shove(this, e, v*0.7); this.place(e); return; }
    // Following the music. They want ice cream, so they don't attack anyone meanwhile
    if (t < e.lureUntil) { const q = dist(e, c); if (q < c.base.LureRadius*1.6) { e.offRoad = true; e.target = null; if (q > 3) { e.x += (c.x-e.x)/q*Math.min(v, q); e.y += (c.y-e.y)/q*Math.min(v, q); } return; } e.lureUntil = 0; }
    // Chasing the car
    const wants = b.FirstTarget === 'Car' || t < e.aggroUntil;
    if (wants && b.CarDamage > 0 && !e.boss) {
      const q = dist(e, c);
      if (b.FirstTarget === 'Car' || q < this.R.AggroLeash) {
        e.offRoad = true;
        if (gap(this, e) > b.AttackRange - 0.5) { e.x += (c.x-e.x)/q*Math.min(v, q); e.y += (c.y-e.y)/q*Math.min(v, q); }
        return;
      }
    }
    if (e.boss && e.type !== 'SurfVan' && gap(this, e) < b.AttackRange && e.atk <= 0 && !this.airborne()) { e.atk = b.AttackSeconds; if (this.rand() < 0.35) this.hurtCar(b.CarDamage*this.force(e), e.type, e); }
    if (e.type === 'MelonDad' && throwsMelons(this, e)) return;
    if (e.fly) { // straight to the tank, or first over to another road
      if (e.way) { const q = dist(e, e.way); if (q > 4 && !(e.boss ? false : dist(e, this.map.tank) < (this.roam?.ring ?? 0))) { e.x += (e.way.x-e.x)/q*v; e.y += (e.way.y-e.y)/q*v; return; } e.way = null; }
      const q = dist(e, this.map.tank); if (q > 15) { e.x += (this.map.tank.x-e.x)/q*v; e.y += (this.map.tank.y-e.y)/q*v; e.s = 200 - q; } else if (e.atk <= 0) { e.atk = b.AttackSeconds; this.hurtTank(b.TankDamage*this.force(e)*(e.boss ? 1 : GUESS.kitesAtTank), e.type); } return;
    }
    if (e.free) { e.offRoad = false; if (this.guards.length && !e.target && guarded(this, e, v)) return; roam.walk(this, e, v); return; }
    const r = this.map.roads[e.road];
    if (e.offRoad) { const i = Math.round(Math.min(r.len, e.s)), p = {x: r.px[i], y: r.py[i]}, q = dist(e, p); if (q > 6) { e.x += (p.x-e.x)/q*v; e.y += (p.y-e.y)/q*v; return; } e.offRoad = false; }
    if (this.guards.length && !e.target && guarded(this, e, v)) return;
    // Attacking towers on the way
    if (e.target) { if (e.target.ko || false) { e.target = null; if (this.roam) e.offRoad = !e.boss; } else { if (this.roam && !e.boss) { const q = dist(e, e.target); if (q > 5.5) { e.x += (e.target.x-e.x)/q*v; e.y += (e.target.y-e.y)/q*v; return; } } if (e.atk <= 0) { e.atk = b.AttackSeconds; this.hurtTower(e.target, b.TowerDamage*this.force(e)); } return; } }
    if (this.roam) { if (roam.aggro(this, e)) return; } else if (b.TowerAttackChance > 0) for (const tw of this.beside[e.road]) { const n = tw.site.near[e.road]; if (!tw.ko && Math.abs(n.s - e.s) < 3 && e.checked !== tw) { e.checked = tw; if (this.rand() < b.TowerAttackChance) { e.target = tw; return; } } }
    if (e.s < r.len - 2) { e.s += v; this.place(e); } else if (e.atk <= 0) { e.atk = b.AttackSeconds; this.hurtTank(b.TankDamage*this.force(e), e.type); }
  }
  bossMoves(e) {
    const m = this.d.bossMove[e.type], c = this.car; e.timer -= DT; e.timer2 -= DT;
    if (m.DropEverySeconds && e.timer <= 0 && this.enemies.length < this.R.MostEnemiesAlive) { e.timer = m.DropEverySeconds; for (let i = 0; i < (m.AngryBelow && e.hp < e.max*m.AngryBelow ? m.AngryDropCount : m.DropCount); i++) this.spawn('Surfer', e.road, Math.max(0, e.s-3), (this.rand()-0.5)*8, this.wave); }
    if (m.ChargeEverySeconds && e.timer2 <= 0 && dist(e, c) < m.ChargeRange) { e.timer2 = m.ChargeEverySeconds; if (this.rand() < 0.45 - 0.3*this.skill()) this.hurtCar(m.ChargeDamage*e.dmg, 'Charge'); }
    if (m.SwitchRoadSeconds && e.way) e.timer = m.SwitchRoadSeconds;
    if (m.SwitchRoadSeconds && e.timer <= 0) { e.timer = m.SwitchRoadSeconds; const k = Math.floor(this.rand()*this.scale(this.wave).roads), r = this.map.roads[k], q = dist(e, this.map.tank) - m.SwitchForward; if (k !== e.road && q > 20) { let best = 1e9; for (let i = 0; i <= r.len; i += 4) { const gap = Math.abs(Math.hypot(r.px[i]-this.map.tank.x, r.py[i]-this.map.tank.y) - q); if (gap < best) { best = gap; e.way = {x: r.px[i], y: r.py[i]}; } } e.road = k; } }
    if (m.DiveEverySeconds && e.timer <= 0) { if (!e.hidden) { e.hidden = true; e.timer = m.DiveSeconds; } else { e.hidden = false; e.timer = m.DiveEverySeconds - m.DiveSeconds; const tw = this.towers.filter(k => !k.ko && (this.roam ? D2(k, e) < this.roam.aggro.SharkRider**2*2.25 : k.site.near[e.road].d < 30)).sort((a, b) => D2(a, e) - D2(b, e))[0]; if (tw) { e.s = Math.max(e.s, Math.min(e.s + 30, tw.site.near[e.road].s)); this.hurtTower(tw, m.PopTowerDamage*e.dmg); } } }
    const angry = m.AngryBelow && e.hp < e.max*m.AngryBelow;
    if (m.WaveEverySeconds && e.timer2 <= 0) { e.timer2 = angry ? m.AngryWaveEverySeconds : m.WaveEverySeconds; e.waveAt = this.t + m.WaveWarningSeconds; }
    if (e.waveAt && this.t >= e.waveAt) { // rolls down his road. Good players see it coming and jump or leave
      e.waveAt = 0; const from = e.s + m.WaveStartsAt, r = this.map.roads[e.road]; let hit = false; for (let q = from; q <= Math.min(r.len, from + m.WaveReach); q += 5) if (Math.hypot(c.x - r.px[Math.round(q)], c.y - r.py[Math.round(q)]) < m.WaveWidth/2) hit = true;
      if (hit && !this.airborne() && this.rand() < 0.75 - 0.5*this.skill()) this.hurtCar(m.WaveCarDamage*e.dmg, 'KingWave'); for (const tw of this.towers) if (D2(tw, e) < 625) this.hurtTower(tw, m.WaveTowerDamage*e.dmg); }
  }
  // The harpoon chain pulls whoever it hooks behind the car. When the time is up they have to walk back to their road.
  hook(e, seconds, damage) {
    const c = this.car; if (e.boss || e.dead || this.t < e.dragUntil) return;
    const link = this.enemies.reduce((n, o) => n + (this.t < o.dragUntil), 0); if (link >= c.base.DragMost) return;
    e.link = link; e.dragHurt = damage*this.R.DragDamageShare; e.dragUntil = this.t + seconds*c.base.DragTime; e.stopUntil = 0; if (e.fly) e.downUntil = Math.max(e.downUntil, e.dragUntil); this.stats.dragged++; this.stats.chain = Math.max(this.stats.chain, link + 1);
  }
  // On the tow truck, whoever hangs on the chain grabs others all along it, until it is full.
  snowball() {
    const c = this.car; if (!c.base.DragGrab || c.v < 5) return; const on = this.enemies.filter(e => this.t < e.dragUntil && !e.dead); if (!on.length || on.length >= c.base.DragMost) return;
    const left = Math.max(...on.map(e => e.dragUntil)) - this.t, long = 3 + on.length*0.7; for (const e of this.swept(c.x - c.dx*long, c.y - c.dy*long, c.base.DragGrab)) if (!this.inAir(e) && this.t >= e.dragUntil) this.hook(e, left/c.base.DragTime + 0.5, on[0].dragHurt/this.R.DragDamageShare);
  }
  music() {
    const c = this.car; if (!c.base.LureRadius || this.t % 0.5) return;
    for (const e of this.near(c, c.base.LureRadius)) if (!e.boss && !e.fly && e.b.FirstTarget === 'Tank' && this.t >= e.lureRest) { e.lureUntil = this.t + c.base.LureSeconds; e.lureRest = e.lureUntil + this.R.LureRestSeconds; this.stats.lured++; }
  }
  skill() { return this.o.skill ?? 0.5; }
  // ---------- towers ----------
  build(type, site) { const tw = {type, site, x: site.x, y: site.y, a: 0, b: 0, bar: 0, earned: 0, ko: false, cd: 0, timers: {}, built: this.t, charge: 0}; this.towers.push(tw); this.refreshTowers(); tw.hp = this.d.tower[type].Health; return tw; }
  refreshTowers() {
    this.beside = this.map.roads.map((_, i) => this.towers.filter(t => t.site.near[i].d < 20));
    this.statRows ??= Object.groupBy(this.d.tower_stats, r => r.Tower);
    for (const tw of this.towers) {
      // Like FGameData::TowerStats: an upgrade that sets a number gives way to an earlier one that took it further the same way from the plain tower.
      const info = this.d.tower[tw.type], s = {}, plain = {}, last = {};
      for (const r of this.statRows[tw.type]) if (r.Tier === 0 || r.Path === info.PathA && r.Tier <= tw.a || r.Path === info.PathB && r.Tier <= tw.b) {
        if (r.Op !== 'Set') s[r.Stat] = r.Op === 'Add' ? (s[r.Stat] ?? 0) + r.Value : (s[r.Stat] ?? 1) * r.Value;
        else if (r.Tier === 0) s[r.Stat] = r.Value;
        else {
          const was = last[r.Stat], usual = plain[r.Stat], v = r.Value;
          if (was !== undefined && usual !== undefined && (was > usual && v > usual && was > v || was < usual && v < usual && was < v)) continue;
          last[r.Stat] = s[r.Stat] = v;
        }
        if (r.Tier === 0) plain[r.Stat] = s[r.Stat];
      }
      tw.s = s;
    }
    for (const tw of this.towers) { tw.reach = 1; tw.rate = 1; tw.armor = 1; for (const h of this.towers) if (h !== tw && h.s.AllyRadius && dist(h, tw) <= h.s.AllyRadius) { if (h.s.AllyRange) tw.reach = Math.max(tw.reach, 1 + h.s.AllyRange); if (h.s.AllyFireRate) tw.rate = Math.max(tw.rate, 1 + h.s.AllyFireRate); if (h.s.AllyDamageTaken) tw.armor = Math.min(tw.armor, h.s.AllyDamageTaken); } }
    merge(this);
  }
  first(list, tw) { let best = null, m = 1e9; for (const e of list) { const left = this.roam ? roam.left(this, e) : e.fly ? dist(e, this.map.tank) : this.map.roads[e.road].len - e.s; if (left < m) { m = left; best = e; } } return best; }
  every(tw, key, sec) { if (this.t >= (tw.timers[key] ?? 0)) { tw.timers[key] = this.t + sec; return true; } return false; }
  runTower(tw) {
    if (tw.ko) return; const s = tw.s, t = this.t, range = s.Range * tw.reach; tw.cd -= DT * tw.rate;
    if (RUN[tw.type]) { if (t < (tw.hotUntil ?? 0)) tw.cd -= DT*tw.hot; return RUN[tw.type](this, tw, this.near(tw, range)); }
    const rate = tw.rate, steady = s.BeamRampPerSecond || s.BeamDps || s.IceRoadSlow || s.StormDps || s.BossFreezeSeconds;
    if (tw.type === 'GiantFan') tw.cd = Math.max(tw.cd, -1);
    if (tw.cd > 0 && !steady && !s.RoadFloodEvery && !s.TornadoEvery && !s.CloudCount && !s.BatteryPerSecond && !s.PullRange && !s.HurricaneEvery && !s.BigBangEvery && !s.SnowmanEvery) return;
    const inRange = this.near(tw, range);
    if (tw.type === 'WaterCannon') {
      if (s.RoadFloodEvery && inRange.length && this.every(tw, 'flood', s.RoadFloodEvery / rate)) { for (const e of this.wholeRoad(tw, 40)) if (!e.fly) { e.pushRest = 0; this.push(e, s.RoadFloodPush, tw); e.wetUntil = t + s.WetSeconds; this.hit(e, s.RoadFloodDamage, tw); } }
      if (!inRange.length) { tw.lock = null; return; }
      if (s.BeamRampPerSecond) {
        if (!tw.lock || tw.lock.dead || tw.lock.hidden || dist(tw.lock, tw) > range) { tw.lock = inRange.reduce((a, b) => b.hp > a.hp ? b : a); tw.ramp = 1; }
        tw.ramp = Math.min(s.BeamMostRamp, tw.ramp + s.BeamRampPerSecond*DT); const d = s.Damage / s.Interval * rate * tw.ramp * DT; tw.lock.wetUntil = t + s.WetSeconds;
        for (const e of this.line(tw, tw.lock, s.LineLength, s.LineWidth)) if (e !== tw.lock) { this.hit(e, d*0.5, tw); e.wetUntil = t + s.WetSeconds; }
        this.hit(tw.lock, d * (s.StrongestDamage ?? 1), tw); return;
      }
      if (tw.cd > 0) return; tw.cd = Math.max(tw.cd, -DT) + s.Interval; const used = [];
      for (let i = 0; i < s.Shots; i++) {
        const pool = used.length ? inRange.filter(e => !e.dead && used.every(u => D2(u, e) > 64)) : inRange.filter(e => !e.dead); if (!pool.length) break;
        const main = s.TargetStrongest ? pool.reduce((a, b) => b.hp > a.hp ? b : a) : this.first(pool, tw); used.push(main);
        const hits = s.WaveLength && !main.fly ? this.roam ? roam.onStretch(this, roam.behind(this, main, s.WaveLength), 6.5) : this.enemies.filter(e => !e.dead && !e.hidden && !e.fly && e.road === main.road && e.s <= main.s + 3 && e.s >= main.s - s.WaveLength) : s.LineLength ? this.line(tw, main, s.LineLength, s.LineWidth) : this.near(main, s.SplashRadius);
        for (const e of hits) { e.wetUntil = t + s.WetSeconds; if (s.SlideSeconds) this.stop(e, s.SlideSeconds, tw); this.push(e, s.Push, tw); const d = s.Damage * (e === main ? s.StrongestDamage ?? 1 : 1); if (s.BurnShare) { e.burn = d*s.BurnShare; e.burnUntil = t + s.BurnSeconds; e.burnBy = tw; } this.hit(e, d, tw); }
      }
    } else if (tw.type === 'Freezer') {
      if (s.IceAgeEvery && this.enemies.length > 8 && this.every(tw, 'age', s.IceAgeEvery / rate)) for (const e of this.enemies) { if (s.IceAgeSlow) this.chill(e, s.IceAgeSlow, s.IceAgeSeconds, tw, s.ColdDamageDealt); else this.stop(e, s.IceAgeSeconds, tw, true, !e.boss); }
      if (s.IceRoadSlow || s.StormDps) for (const e of inRange) { if (s.IceRoadSlow && !this.inAir(e)) { this.chill(e, s.IceRoadSlow, s.ColdSeconds ?? 0.5, tw, s.ColdDamageDealt); if (s.SlipChance && !e.boss && this.rand() < s.SlipChance*DT) this.stop(e, s.SlipSeconds, tw); } if (s.StormDps) this.hit(e, s.StormDps*DT*rate, tw); }
      if (s.SnowmanCount) for (const [r, n] of tw.site.near.entries()) if (n.d < range) for (const e of this.enemies) if (e.free ? r === 0 && !e.dead : e.road === r && !e.fly && !e.dead && !e.hidden) { if (e.free) { if (this.snowmen(tw, range).some(p => D2(p, e) < 36)) this.chill(e, s.Slow, s.SlowSeconds, tw, s.ColdDamageDealt); continue; } const past = e.s - n.s; if (past >= s.SnowmanSpacing && past <= s.SnowmanCount*s.SnowmanSpacing + 6 && past % s.SnowmanSpacing < 6) this.chill(e, s.Slow, s.SlowSeconds, tw, s.ColdDamageDealt); } // they stand along the road behind the tower
      if (s.SnowmanEvery && inRange.length > 3 && this.every(tw, 'man', s.SnowmanEvery / rate)) { let n = s.SnowmanHolds; for (const e of inRange) if (n > 0 && !e.fly && !e.dead) { n--; this.stop(e, s.SnowmanSeconds, tw, false, !e.boss); } }
      if (s.BossFreezeSeconds) for (const e of inRange) if (e.boss && !e.dead && this.every(tw, 'boss', s.BossFreezeEvery)) { this.stop(e, s.BossFreezeSeconds, tw, true, true); e.smash = s.BossSmashDamage; e.smashBy = tw; }
      if (!inRange.length) { tw.lock = null; return; }
      if (s.BeamDps) {
        if (!tw.lock || tw.lock.dead || tw.lock.hidden || dist(tw.lock, tw) > range) tw.lock = inRange.reduce((a, b) => !b.dead && b.hp > a.hp ? b : a);
        this.stop(tw.lock, tw.lock.boss ? 0.4 : 0.4, tw, true, !tw.lock.boss); this.hit(tw.lock, s.BeamDps*DT*rate, tw);
      }
      if (tw.cd > 0) return; tw.cd = Math.max(tw.cd, -DT) + s.Interval; const live = inRange.filter(e => !e.dead); if (!live.length) return; const main = this.first(live.filter(e => t >= e.stopRest).length ? live.filter(e => t >= e.stopRest) : live, tw);
      this.stop(main, s.FreezeSeconds, tw, true); for (const e of this.near(main, s.SplashRadius)) { this.chill(e, s.Slow, s.SlowSeconds, tw, s.ColdDamageDealt); if (s.Push) this.push(e, s.Push, tw); this.hit(e, s.Damage, tw); }
    } else if (tw.type === 'GiantFan') {
      if (s.PullRange) for (const e of this.near(tw, s.PullRange * tw.reach)) if (e.fly) { this.ground(e, 1, s.GroundedDamageTaken); this.control(e, tw); }
      if (s.HurricaneEvery && this.enemies.length > 10 && this.every(tw, 'cat6', s.HurricaneEvery / rate)) { for (const e of this.wholeRoad(tw, 60)) { this.control(e, tw); if (!e.boss && !e.fly) { roam.toStart(this, e); this.place(e); } this.hit(e, s.HurricaneDamage, tw); } }
      if (s.TornadoEvery && inRange.length && this.every(tw, 'nado', s.TornadoEvery / rate)) for (let i = 0; i < s.TornadoCount; i++) { const e = i ? inRange[Math.floor(this.rand()*inRange.length)] : this.first(inRange, tw); this.tornadoes.push({x: e.x, y: e.y, road: e.road, s: e.s, free: e.free && {...e}, until: t + s.TornadoSeconds, tw, chase: s.TornadoChases}); }
      if (tw.cd > 0 || !inRange.length) return; tw.cd = Math.max(tw.cd, -DT) + s.Interval; const main = this.first(inRange.filter(e => e.fly).length ? inRange.filter(e => e.fly) : inRange, tw), a = Math.atan2(main.y-tw.y, main.x-tw.x), half = s.ConeDegrees/360*Math.PI;
      for (const e of inRange) { if (e.dead) continue; let q = Math.abs(Math.atan2(e.y-tw.y, e.x-tw.x) - a); if (q > Math.PI) q = 2*Math.PI - q; if (q > half) continue; this.push(e, s.Push, tw); this.ground(e, s.GroundSeconds, s.GroundedDamageTaken); let d = s.Damage; if (s.LiftSeconds && e.b.PushTaken >= 0.8 && !e.boss) { this.stop(e, s.LiftSeconds, tw); d += s.FallDamage; } this.hit(e, d, tw); }
    } else {
      if (s.BigBangEvery && this.enemies.length > 8 && this.every(tw, 'bang', s.BigBangEvery / rate)) for (const e of [...this.enemies]) if (!e.dead) this.hit(e, s.BigBangDamage * (t < e.wetUntil ? s.WetDamage : 1), tw);
      if (s.CloudCount && this.every(tw, 'cloud', s.CloudEvery / rate)) { const near = this.near(tw, s.CloudReach * tw.reach); if (this.roam) { const used = []; for (let i = 0; i < s.CloudCount; i++) { const l = near.filter(e => !e.dead && used.every(u => D2(u, e) > 144)); if (!l.length) break; const e = l[Math.floor(this.rand()*l.length)]; used.push({x: e.x, y: e.y}); this.blast(e, s.CloudRadius, s.CloudDamage, tw, false); } } const roads = this.roam ? [] : [...new Set(near.map(e => e.road))].slice(0, s.CloudCount); for (const r of roads) { const l = near.filter(e => e.road === r && !e.dead); if (l.length) this.blast(l[Math.floor(this.rand()*l.length)], s.CloudRadius, s.CloudDamage, tw, false); } }
      if (s.BatteryPerSecond && !tw.released) { tw.charge += s.BatteryPerSecond*DT; if (!this.queue.length || this.enemies.length > 200) { const l = this.near(tw, s.BatteryRadius).sort((a, b) => b.hp - a.hp); if (l.length > 5 || l.some(e => e.boss)) { tw.released = true; let left = tw.charge; for (const e of l) { if (left <= 0) break; left -= this.hit(e, Math.min(left, e.hp + 1), tw); } } } }
      if (tw.cd > 0 || !inRange.length) return; tw.cd = Math.max(tw.cd, -DT) + s.Interval; const live = inRange.filter(e => !e.dead); if (!live.length) return; let e = this.first(live, tw), d = s.Damage; const done = new Set();
      for (let j = 0; j <= s.Jumps && e; j++) {
        done.add(e); const wet = t < e.wetUntil, x = d * (wet ? s.WetDamage : 1), at = {x: e.x, y: e.y}; if (s.StunSeconds) this.stop(e, s.StunSeconds, tw); this.hit(e, x, tw);
        if (wet && s.ShockRadius) for (const k of this.near(at, s.ShockRadius)) if (k !== e) this.hit(k, x*s.ShockShare, tw);
        let best = null, q = s.JumpRange**2; for (const k of this.enemies) if (!k.dead && !k.hidden && !done.has(k)) { const z = D2(k, at); if (z < q) { q = z; best = k; } } e = best; d *= 0.9;
      }
    }
  }
  line(tw, to, len, width) { const l = dist(tw, to) || 1, ux = (to.x-tw.x)/l, uy = (to.y-tw.y)/l, max = Math.max(l + 3, len), out = []; for (const e of this.enemies) { if (e.dead || e.hidden) continue; const x = e.x-tw.x, y = e.y-tw.y, a = x*ux + y*uy; if (a > 0 && a < max && Math.abs(x*uy - y*ux) < width/2 + 0.6) out.push(e); } return out; }
  wholeRoad(tw, reach) { if (this.roam && !this.roam.oldRoad) return roam.bigCrowd(this, tw, reach); const road = this.busiest(tw, reach); return this.enemies.filter(e => !e.dead && e.road === road && !e.hidden); }
  closest(list, from = this.car) { return list.sort((a, b) => D2(a, from) - D2(b, from)); }
  // Degrees between two surfers, seen from the car.
  aside(a, b) { const c = this.car, d = Math.abs(Math.atan2(a.y-c.y, a.x-c.x) - Math.atan2(b.y-c.y, b.x-c.x)) * 180/Math.PI; return d > 180 ? 360 - d : d; }
  busiest(tw, reach) { const n = this.map.roads.map(() => 0); for (const e of this.enemies) if (!e.dead && tw.site.near[e.road].d < reach) n[e.road] += e.hp; return n.indexOf(Math.max(...n)); }
  runTornadoes() {
    for (const n of this.tornadoes) {
      if (n.chase) { let best = null, q = 900; for (const e of this.enemies) if (!e.dead) { const z = D2(e, n); if (z > 9 && z < q) { q = z; best = e; } } if (best) { const l = Math.sqrt(q); n.x += (best.x-n.x)/l*6*DT; n.y += (best.y-n.y)/l*6*DT; } }
      else if (n.free) { roam.shove(this, n.free, 4*DT); n.x = n.free.x; n.y = n.free.y; }
      else { n.s = Math.max(0, n.s - 4*DT); const r = this.map.roads[n.road], i = Math.min(r.len, Math.round(n.s)); n.x = r.px[i]; n.y = r.py[i]; }
      for (const e of this.near(n, n.tw.s.TornadoRadius ?? 5)) { this.stop(e, 0.5, n.tw); this.hit(e, (n.tw.s.TornadoDps ?? 0)*DT, n.tw); }
    }
    this.tornadoes = this.tornadoes.filter(n => n.until > this.t);
  }
  // ---------- car ----------
  airborne() { return this.t < this.car.airUntil || this.t < this.car.flyUntil; }
  carHit(e, dmg, name, info, noBounce) {
    const c = this.car, s = c.s; if (e.dead) return;
    let d = dmg * (1 + s.DamageAtTopSpeed * Math.min(1, c.v / c.top) + (this.airborne() || this.t < c.landed + 1.5 ? s.AirDamage : 0) + s.LowHealthDamage * Math.max(0, Math.min(1, (0.6 - c.hp/c.max) / 0.45)) + (this.t < c.flyUntil ? c.flyDamage : 0) + (this.t < (c.showUntil ?? 0) ? s.TrickDamage : 0) + Math.min(s.GrudgeMost, (e.grudge ?? 0)*s.GrudgePerHit));
    if (s.GrudgePerHit && this.t >= (e.grudgeAt ?? 0)) { e.grudge = (e.grudge ?? 0) + 1; e.grudgeAt = this.t + 0.5; }
    if (s.HitSlow) this.chill(e, s.HitSlow, 3);
    if (this.inAir(e)) { d *= this.airborne() ? Math.max(0.6, info.FlyerDamage) : info.FlyerDamage; if (d <= 0) return; }
    if (this.rand() < s.CritChance) d *= s.CritDamage;
    const at = {x: e.x, y: e.y}; this.hit(e, d, name, true);
    if (s.ExtraHits && !noBounce) { let n = s.ExtraHits; for (const k of this.near(at, 7)) { if (n <= 0) break; if (k !== e) { n--; this.carHit(k, dmg*s.ExtraHitShare, name, info, true); } } }
  }
  cluster(p, r, blast, tries = 8) { const l = this.near(p, r); let best = null, n = 0; for (let i = 0; i < tries && l.length; i++) { const e = l[Math.floor(this.rand()*l.length)]; let k = 0; for (const o of l) if (D2(o, e) < blast*blast) k++; if (k > n) { n = k; best = e; } } return best; }
  // Pairs of different finished towers on neighbouring squares, which could merge
  pairs() { let n = 0; const used = new Set(), top = this.towers.filter(t => t.site.group && Math.max(t.a, t.b) >= 6); for (const a of top) for (const b of top) if (a !== b && !used.has(a) && !used.has(b) && a.type !== b.type && a.site.group === b.site.group) { used.add(a).add(b); n++; } return n; }
  // One hit of a weapon level on one enemy, with whatever else that weapon does.
  strike(e, d, w, info, L, noBounce) { if (L.Push) this.push(e, L.Push); if (L.StopSeconds) this.stop(e, L.StopSeconds); if (L.Slow) this.chill(e, L.Slow, 2); this.carHit(e, d, w, info, noBounce); }
  addZone(z) { this.zones.push({next: this.t, ...z}); return true; }
  // Burning ground, tornadoes and other things that stay behind. Damage in the table is per second here.
  runZones() {
    for (const z of this.zones) {
      if (z.chase) { let best = null, q = 900; for (const e of this.enemies) if (!e.dead) { const k = D2(e, z); if (k > 4 && k < q) { q = k; best = e; } } if (best) { const l = Math.sqrt(q); z.x += (best.x-z.x)/l*z.chase*DT; z.y += (best.y-z.y)/l*z.chase*DT; } }
      if (this.t < z.next) continue; z.next = this.t + 0.5; for (const e of this.near(z, z.r)) if (z.info.FlyerDamage > 0 || !this.inAir(e)) this.strike(e, z.d*0.5, z.w, z.info, z.L);
    }
    this.zones = this.zones.filter(z => z.until > this.t);
  }
  // The Pattern column in weapons.csv picks one of these. Together they cover every weapon.
  runWeapons() {
    const c = this.car, s = c.s, t = this.t, rate = 1 + s.FireRate + (t < c.chargeUntil ? c.chargeRate : 0) + (t < (c.wheelieUntil ?? 0) ? c.extra.TrickValue : 0), area = 1 + s.Area + (t < (c.litUntil ?? 0) ? c.litArea : 0), landing = c.landed <= t && c.landed > t - DT;
    if (c.weapons.GhostCars || c.weapons.GhostArmy) { c.trail.push({x: c.x, y: c.y}); if (c.trail.length > 60) c.trail.shift(); }
    for (const [w, lv] of Object.entries(c.weapons)) {
      if (t < (c.timers[w] ?? 0)) continue; const L = this.d.weaponLevel[w][lv], info = this.d.weapon[w], count = L.Count + s.ExtraCount, longer = k => info.LongerLastingStat === k ? 1 + s.Duration*info.LongerLastingShare : 1;
      const giant = w === 'GiantOctopus' || w === 'HarpoonChain' ? s.CarSize : 1; // a bigger car swings longer arms and a longer chain
      const reach = L.Reach*area*longer('Reach')*giant, R = L.Radius*area*giant, damage = L.Damage*longer('Damage')*(1 + info.MoreAtOnceDamage*s.ExtraCount), seconds = L.Seconds*longer('Seconds'), hit = (e, d = damage, no) => { this.stats.struck[w] = (this.stats.struck[w] ?? 0) + 1; this.strike(e, d, w, info, L, no); }, some = l => l[Math.floor(this.rand()*l.length)];
      const extra = k => info.Kind === 'Super' ? this.d.merge_effect_stats?.find(x => x.Weapon === w && x.Stat === k)?.Value : 0; // the numbers of a merge that weapon_levels has no column for
      const near = () => this.near(c, reach).filter(e => info.FlyerDamage > 0 || !this.inAir(e)); let fired = true;
      if (info.Trigger === 'Landing' && !landing || info.Trigger === 'Boost' && !c.boosting || info.Trigger === 'Drift' && c.drift < GUESS.tornadoDrift) continue;
      if (info.Pattern === 'Ring') { const l = near(), share = Math.min(1, L.ArcDegrees/360*GUESS.weaponAim*(1 + 0.2*s.ExtraCount)); if (!l.length) fired = false; for (const e of l) if (share === 1 || this.rand() < share) hit(e); }
      else if (info.Pattern === 'Pick') { const l = near(); if (!l.length) fired = false; const used = new Set(w === 'HarpoonChain' ? l.filter(e => e.boss || t < e.dragUntil) : []); for (let i = 0; i < count && l.length; i++) { const e = pick(this, w, l, used); if (!R) hit(e); else for (const k of this.near(e, R)) if (info.FlyerDamage > 0 || !this.inAir(k)) hit(k); if (w === 'HarpoonChain') for (const k of [e, ...this.near(e, R)]) this.hook(k, L.StopSeconds, damage); } }
      else if (info.Pattern === 'Ball') { const l = near(); if (!l.length) fired = false; for (let i = 0; i < count && l.length; i++) { let e = thickest(this, l, R), r = R*grownBall(this, w); const n = Math.round(L.Bounces*longer('Bounces')) + s.ExtraHits; /* Bounce makes the ball jump more often */ for (let b = 0; b < n && e && (!b || this.rand() < GUESS.nextBounce); b++) { const at = {x: e.x, y: e.y}, d = damage*(1 + L.GrowPerHit*b); for (const k of this.near(at, r)) hit(k, d, true); r = Math.min(r*(1 + L.GrowPerHit/2), this.R.BallMostRadius*area); const nx = this.near(at, 12); e = nx.length ? thickest(this, nx, r) : null; } } }
      else if (info.Pattern === 'Bomb') { let any = false; const shells = count + (w === 'CoconutMortar' && (this.airborne() || t < c.landed + 1.5) ? s.AirDamage : 0); /* Air time throws more coconuts */ for (let i = 0; i < shells; i++) { const e = w === 'WhaleDrop' ? heaviest(this, near(), R) : this.cluster(c, reach, R, i ? 4 : 10); if (!e) break; any = true; if (seconds) this.addZone({x: e.x, y: e.y, r: R, d: damage, until: t + seconds, w, info, L}); else if (w === 'WhaleDrop') { /* full damage under her belly, a splash around it, and every whale after the first is a calf */ const size = i ? this.R.WhaleCalfSize ?? 1 : 1, r = R*size, D = damage*(i ? this.R.WhaleCalfDamage ?? 1 : 1); for (const k of this.near(e, r)) hit(k, Math.hypot(k.x - e.x, k.y - e.y) < r*(this.R.WhaleBelly ?? 1) ? D : D*(this.R.WhaleEdgeDamage ?? 1)); } else for (const k of this.near(e, R)) hit(k); } fired = any; }
      else if (info.Pattern === 'Line') { const l = near(); if (!l.length) fired = false; for (let i = 0; i < count && l.length; i++) for (const k of this.line(c, fullest(this, l, reach, R*2), reach, R*2)) for (let b = 0; b <= L.Bounces; b++) if (this.rand() < GUESS.lineHits) hit(k, damage, b > 0); }
      // These three always start with whoever is closest, so they never wait for a crowd.
      else if (info.Pattern === 'Spray') { const l = near(), e = this.closest(l)[0]; if (!e) fired = false; else { const inCone = l.filter(k => this.aside(e, k) < L.ArcDegrees/2); for (let i = 0; i < count; i++) for (const k of this.near(i ? some(inCone) : e, R)) if (info.FlyerDamage > 0 || !this.inAir(k)) hit(k); } }
      else if (info.Pattern === 'Jet') { const l = this.closest(near()), wet = new Set(); if (!l.length) fired = false; for (let i = 0; i < count; i++) { const e = l.find(k => !k.dead && !wet.has(k)); if (!e) break; for (const k of this.line(c, e, reach, R*2)) if (!wet.has(k)) { wet.add(k); hit(k); } wet.add(e);  if (extra('SteamRadius')) for (const k of this.near(e, extra('SteamRadius')*area)) hit(k, damage*extra('SteamShare')*L.Interval/extra('SteamEvery'), true); } }
      else if (info.Pattern === 'Chain') { const l = this.closest(near()), done = new Set(); if (!l.length) fired = false; for (let i = 0; i < count; i++) { let e = l.find(k => !k.dead && !done.has(k)) ?? l.find(k => !k.dead); for (let b = 0; b <= Math.round(L.Bounces*longer('Bounces')) + s.ExtraHits && e; b++) { const at = {x: e.x, y: e.y}; done.add(e); hit(e, damage*(1 + L.GrowPerHit*b), true); if (extra('PopRadius')) for (const k of this.near(at, extra('PopRadius')*area)) if (k !== e) hit(k, damage*extra('PopShare'), true); e = this.closest(this.near(at, R).filter(k => !done.has(k)), at)[0]; } } }
      else if (info.Pattern === 'Trail') { fired = this.near(c, 25).length > 0; const l = c.laid[w], gap = l && t - l.t < 1.3*L.Interval + DT ? dist(l, c) : 0, n = Math.max(1, Math.floor(gap/(1.8*R))); // one unbroken trail, not dots
        if (fired) for (let i = 1; i <= n; i++) this.addZone({x: l && gap ? l.x + (c.x-l.x)*i/n : c.x, y: l && gap ? l.y + (c.y-l.y)*i/n : c.y, r: R, d: damage, until: t + seconds, w, info, L}); c.laid[w] = {x: c.x, y: c.y, t}; }
      else if (info.Pattern === 'Storm') { fired = this.near(c, 25).length > 0; for (let i = 0; i < count && fired; i++) { const e = some(this.near(c, 25)); this.addZone({x: e.x, y: e.y, r: R, d: damage, until: t + seconds, chase: 6, w, info, L}); } }
      else if (info.Pattern === 'Blast') { const high = c.airUntil === c.landed ? c.airSeconds/GUESS.airSeconds : 1; for (let i = 0; i < count; i++) { const at = i ? this.cluster(c, 25, R, 4) : c; if (at) for (const k of this.near(at, R)) hit(k, damage*high); } }
      else if (info.Pattern === 'Link') { const l = this.towers.filter(tw => !tw.ko && dist(tw, c) < reach).sort((a, b) => D2(a, c) - D2(b, c)).slice(0, count), done = new Set(), links = l.map(tw => [c, tw]); if (L.Bounces) for (const tw of l) { const o = this.towers.filter(q => q !== tw && !q.ko && dist(q, tw) < 60).sort((a, b) => D2(a, tw) - D2(b, tw))[0]; if (o) links.push([tw, o]); } for (const [from, to] of links) for (const k of this.line(from, to, 0, R*2)) if (!done.has(k)) { done.add(k); hit(k); } fired = l.length > 0; }
      else if (info.Pattern === 'Ghost') { const step = Math.round(L.Seconds/DT); for (let i = 1; i <= count; i++) { const p = c.trail.at(-1 - step*i) ?? c.trail[0]; for (const k of this.near(p, R)) hit(k); } }
      else throw new Error('no such pattern: ' + info.Pattern);
      if (fired) this.stats.fired[w] = (this.stats.fired[w] ?? 0) + 1;
      c.timers[w] = fired ? Math.max(c.timers[w] ?? t, t - DT + 0.001) + L.Interval/rate : t + 0.4; // what a step of 0.25 s adds too much comes off the next pause
    }
  }
  moveCar(goal) {
    const c = this.car, t = this.t; if (t < c.busyUntil) { c.v = 0; return; }
    this.boostAndDrift(goal ? dist(c, goal) : 0);
    const land = this.landAt(c.x, c.y), kind = land === 'Grass' ? this.o.grass ?? land : land, target = this.carSpeed(kind), slip = t >= c.landed && t < c.looseUntil, q = goal ? dist(c, goal) : 0;
    this.stats.on[kind] = (this.stats.on[kind] ?? 0) + DT; this.stats.speed += c.v*DT; this.stats.drove += DT; if (this.airborne()) this.stats.inAir += DT;
    const pull = c.base.Acceleration*this.surfaces[kind].Accel*GUESS.pull*DT; c.v = c.v > target ? Math.max(target, c.v - 7*DT) : slip ? c.v : Math.min(target, c.v + pull); const x0 = c.x, y0 = c.y;
    if (slip) { c.x += c.dx*c.v*DT; c.y += c.dy*c.v*DT; } // still bouncing: no grip to turn or speed up
    else if (!goal || q < 1.5) { c.v = Math.min(c.v, 6); } else { const st = Math.min(q, c.v*DT); if (this.o.drive === 'old') { c.dx = (goal.x-c.x)/q; c.dy = (goal.y-c.y)/q; c.x += c.dx*st; c.y += c.dy*st; }
      else { // turns only as fast as its tires allow, and hardly at all in the air
        const now = Math.atan2(c.dy, c.dx), to = Math.atan2(goal.y-c.y, goal.x-c.x), off = Math.atan2(Math.sin(to-now), Math.cos(to-now)), most = this.airborne() ? TUNING.AirSteer*GUESS.airSteer : Math.min(GUESS.grip*TUNING.SideGrip*c.base.CornerGrip*Math.min(1, this.surfaces[kind].Grip)/Math.max(4, c.v), GUESS.steer);
        const a = now + Math.max(-most*DT, Math.min(most*DT, off)); if (Math.abs(off) > 1 && c.v > 9 && !this.airborne()) c.v = Math.max(9, c.v - GUESS.corner*DT); c.dx = Math.cos(a); c.dy = Math.sin(a); c.x += c.dx*c.v*DT; c.y += c.dy*c.v*DT; } }
    let jump = 1;
    for (const tw of this.towers) if (tw.type === 'GiantFan' && !tw.ko && D2(tw, c) < tw.s.HelpRadius**2) {
      const s = tw.s; jump = Math.max(jump, 1 + s.JumpBonus);
      if (s.BoostFill && this.every(tw, 'boost', s.BoostEvery)) this.addBoost(s.BoostFill);
      if (s.FlySeconds && t >= c.flyReady && this.near(c, 45).length > 8) { c.flyReady = t + s.FlyEvery; c.flyUntil = t + s.FlySeconds; c.flyDamage = s.FlyDamage; }
      if (s.LaunchSpeed && goal && q > 60 && this.every(tw, 'launch', s.LaunchEvery)) { c.busyUntil = c.launchUntil = t + q/s.LaunchSpeed; c.x = goal.x; c.y = goal.y; c.v = target; c.landed = c.launchUntil; this.blast(goal, s.LaunchBlastRadius, s.LaunchBlastDamage, tw, false); }
    }
    for (const tw of this.towers) if (tw.s.CarChargeSeconds && !tw.ko && D2(tw, c) < 625 && this.every(tw, 'charge', tw.s.CarChargeEvery)) { c.chargeUntil = t + tw.s.CarChargeSeconds; c.chargeRate = tw.s.CarChargeFireRate; }
    carAndTowers(this, goal); if (c.extra) runExtras(this);
    if (c.v > 8 && t >= c.nextAir) { const pace = Math.min(1.5, c.v/GUESS.jumpSpeed) * c.base.JumpPower, long = GUESS.smallHop - (GUESS.airSeconds - GUESS.smallHop)*Math.log(1 - this.rand()), len = Math.min(4, long*this.habit.big) * Math.sqrt(jump) * pace; this.land(len); c.airSeconds = len; c.airUntil = t + len; c.landed = c.airUntil; c.looseUntil = c.landed + c.loose; c.nextAir = t + GUESS.airSeconds*Math.sqrt(jump)/GUESS.airShare/jump/pace*c.base.JumpPower/this.habit.air/(HILLS[this.map.info.Name] ?? 1) * (0.6 + 0.8*this.rand()); for (const e of this.near(c, 2.3)) if (e.fly) this.ground(e, 4); } // only a kite the car touches
    if (!this.airborne()) {
      const s = c.s, size = s.CarSize*(WIDTH[c.base.Name] ?? 1);
      for (const e of this.swept(x0, y0, GUESS.ramRadius*size)) {
        if (t < (e.rammed ?? 0) || this.inAir(e)) continue; e.rammed = t + 0.8; if (c.extra && surfOver(this, e)) continue;
        if (e.smash && t < e.frozenUntil) { this.hit(e, e.smash, e.smashBy); e.smash = 0; }
        if (s.CrushDamage && e.b.GiantModeCrushes) { this.hit(e, s.CrushDamage * (1 + s.Area), 'GiantMode', true); continue; }
        if (this.rand() < GUESS.dodge + this.habit.dodge + 0.4*(this.skill() - 0.5)) continue;
        if (e.type === 'TireRoller') { rollsBack(this, e); c.v = Math.max(c.base.RamMinSpeed, c.v * (1 - e.b.RamSpeedLoss*c.base.RamSlowdown)); continue; }
        this.hit(e, Math.max(c.base.RamDamage * c.v / c.top, c.v >= roam.ROAM.flatten && e.type === 'SmallSurfer' ? e.hp : 0), 'Ram', true); c.v = Math.max(c.base.RamMinSpeed, c.v * (1 - e.b.RamSpeedLoss*c.base.RamSlowdown)); this.hurtCar(e.b.RamHurtsCar*c.base.RamDamageTaken, e.type + ' rammed'); e.aggroUntil = t + this.R.AggroSeconds; if (!e.boss && !e.dead) this.down(e, 1.8);
      }
    }
    for (const e of this.enemies) if (e.smash && t < e.frozenUntil && !e.dead && D2(e, c) < 1600 && this.rand() < 0.06) { this.hit(e, e.smash, e.smashBy); e.smash = 0; }
  }
  swept(x0, y0, r) { const c = this.car, dx = c.x-x0, dy = c.y-y0, l = dx*dx + dy*dy || 1e-9, out = []; for (const e of this.enemies) { if (e.dead || e.hidden) continue; const f = Math.max(0, Math.min(1, ((e.x-x0)*dx + (e.y-y0)*dy)/l)), x = x0 + dx*f - e.x, y = y0 + dy*f - e.y; if (x*x + y*y < r*r) out.push(e); } return out; }
  pickUp() {
    dustin.step(this);
    const c = this.car, r = c.s.PickupRadius**2, t = this.t; let n = 0;
    for (const p of this.drops) { if (D2(p, c) < r) { if (p.snack) { c.hp = Math.min(c.max, c.hp + c.max*c.s.SnackHeal); this.stats.snacks = (this.stats.snacks ?? 0) + 1; continue; } this.xp += p.xp; this.stats.xpDrop += p.xp; this.stats.dropsTaken++; } else if (p.until > t) this.drops[n++] = p; else { this.stats.xpLost += p.xp; dustin.faded(this, p.xp); } } this.drops.length = n;
    n = 0; for (const p of this.chests) { if (D2(p, c) < 25 && t >= c.busyUntil) { if (p.jump && this.rand() > (this.o.jumps ?? 0.45 + 0.5*this.skill())) { c.busyUntil = t + 4; this.chests[n++] = p; continue; } this.stats.chests++; this.brain.pickLoot(this); } else if (p.until > t) this.chests[n++] = p; } this.chests.length = n;
  }
  garage() { const c = this.car; if (this.t >= c.repairReady && dist(c, this.map.tank) < 6) { c.busyUntil = this.t + this.R.RepairSeconds * c.base.RepairTime; c.repairReady = c.busyUntil + this.R.RepairCooldown; c.hp = c.max; c.goal = null; this.stats.repairs++; } }
  // ---------- one step ----------
  step() {
    this.t += DT; this.hitters = 0;
    while (this.queue.length && this.queue[0].t <= this.t && this.enemies.length < this.R.MostEnemiesAlive) { const g = this.queue.shift(); const link = this.d.enemy[g.type].Kind === 'Chain' ? {next: 0, all: []} : null; let pack; for (let i = 0; i < g.k; i++) { if (this.roam && i % (link ? 99 : this.roam.pack) === 0) pack = {}; const e = this.spawn(g.type, g.road, this.rand()*6, (this.rand()-0.5)*2*GUESS.laneHalfWidth, this.wave, null, pack); if (g.carrier && i === 0) e.carrier = true; if (link) { e.ring = link; link.all.push(e); } } if (link) this.rings.push(link); }
    while (this.chestPlan?.length && this.chestPlan[0].t <= this.t) { const p = this.chestPlan.shift(); this.chests.push({...p.spot, until: this.t + this.R.ChestSeconds, jump: true}); this.stats.chestsSeen++; }
    const n = this.enemies.length; for (let i = 0; i < n; i++) if (!this.enemies[i].dead) this.moveEnemy(this.enemies[i]);
    if (this.rings.length) this.runRings(); if (this.melons) flyMelons(this);
    for (const tw of this.towers) this.runTower(tw); if (this.tornadoes.length) this.runTornadoes(); if (this.pools.length) runPools(this); if (this.guards.length) runGuards(this); if (this.merged.length) runMerged(this);
    if (this.brain) { this.moveCar(this.brain.drive(this)); this.music(); this.snowball(); this.runWeapons(); if (this.zones.length) this.runZones(); this.pickUp(); this.brain.think(this); }
    let k = 0; for (const e of this.enemies) if (!e.dead) this.enemies[k++] = e; this.enemies.length = k; this.stats.peak = Math.max(this.stats.peak, k); if (this.t % 1 === 0) this.look();
  }
  // What is on screen right now: everywhere, and in front of the car within 120 m, the way the camera looks.
  look() {
    const c = this.car, m = this.stats.most ??= {}, up = (k, v) => { m[k] = Math.max(m[k] ?? 0, v); }, seen = p => { const x = p.x-c.x, y = p.y-c.y, l = Math.hypot(x, y); return l < 120 && (l < 12 || (x*c.dx + y*c.dy)/l > 0.62); }; let n = 0, close = 0;
    for (const e of this.enemies) if (seen(e)) { n++; if (D2(e, c) < 1600) close++; }
    up('view', n); up('close', close); up('xp', this.drops.length); up('xpView', this.drops.filter(seen).length); up('towers', this.towers.length); up('towersView', this.towers.filter(seen).length); up('towerTornadoes', this.tornadoes.length); up('chests', this.chests.length); const z = {}; for (const o of this.zones) z[o.w] = (z[o.w] ?? 0) + 1; for (const [w, v] of Object.entries(z)) up('piece ' + w, v);
  }
  // Surfers who link arms. Close to the car they run around it and close the ring. In the air you're out, and a good driver finds the weakest spot.
  runRings() {
    const c = this.car, R = this.R, t = this.t; this.rings = this.rings.filter(r => (r.all = r.all.filter(e => !e.dead)).length >= R.ChainLeast);
    for (const r of this.rings) {
      if (r.closes) { if (t < r.closes) continue; r.closes = 0; r.next = t + R.ChainRestSeconds; this.stats.rings++;
        if (this.airborne()) { this.stats.ringsJumped++; continue; }
        if (this.rand() < 0.45 + 0.5*this.skill()) { this.stats.ringsBroken++; const e = r.all.reduce((a, b) => b.hp < a.hp ? b : a); c.v *= 0.6; this.hit(e, c.base.RamDamage, 'Ram', true); for (const k of r.all) this.stop(k, 1, null, false, true); continue; }
        c.busyUntil = t + R.ChainHoldSeconds; this.hurtCar(r.all.reduce((q, e) => q + e.b.CarDamage*e.dmg, 0)*R.ChainHoldHits, 'ChainSurfer'); continue; }
      if (t < r.next || t < c.busyUntil) continue; const l = r.all.filter(e => t >= e.stopUntil && t >= e.dragUntil && D2(e, c) < R.ChainRange**2); if (l.length >= R.ChainLeast) r.closes = t + R.ChainCloseSeconds;
    }
  }
  clear() { return !this.queue.length && !this.enemies.length; }
  // On maps with EndBossEndsRound the last wave is over when the final boss falls, even with surfers left. Not in endless mode.
  crowned() { return this.map.info.EndBossEndsRound && !this.queue.some(q => this.d.enemy[q.type].Kind === 'Boss') && !this.enemies.some(e => e.boss); }
  play(extraWaves = 0) {
    const last = this.d.wave_scaling.filter(w => w.Mode === this.mode).length;
    // Waves come by themselves, as in the game. The option nonstop has other numbers ({rest, left}), and false waits for everybody and then 25 seconds, for players who start each wave and repair the car and the towers first.
    const stop = this.o.nonstop === false ? {rest: this.o.rest ?? 25, left: 0} : {rest: this.R.NonstopNextSeconds, left: this.R.NonstopShareLeft, ...this.o.nonstop};
    this.brain.between?.(this);
    for (let n = 1; n <= last + extraWaves; n++) {
      const t0 = this.t, tank0 = this.tank, xp0 = this.stats.xpKill + this.stats.xpDrop, car0 = this.stats.car, ram0 = this.stats.by.Ram ?? 0, tw0 = this.stats.tower, k0 = this.stats.kills, hits0 = this.stats.carHits, tb0 = {...this.stats.tankBy}, hb0 = {...this.stats.hurtBy}; this.stats.peak = 0; this.stats.most = {}; const earn0 = this.towers.map(t => [t, t.earned, t.a + t.b]);
      if (this.o.give?.wave === n) { for (const w of this.o.give.drop ?? []) delete this.car.weapons[w]; Object.assign(this.car.weapons, this.o.give.weapons); this.refreshCar(); }
      this.startWave(n); const few = stop.left && n !== last ? Math.floor(stop.left*this.queue.reduce((q, g) => q + g.k, 0)) : 0;
      while (!this.over && !this.clear() && !(few && !this.queue.length && this.enemies.length <= few && !this.enemies.some(e => e.boss)) && !(n === last && this.crowned())) { this.step(); if (this.t - t0 > 400) { this.over = 'stuck'; } }
      this.stats.waves.push({n, sec: this.t - t0, tankLost: tank0 - Math.max(0, this.tank), xp: this.stats.xpKill + this.stats.xpDrop - xp0, car: this.stats.car - car0, ram: (this.stats.by.Ram ?? 0) - ram0, purse: this.xp, tankBy: grew(this.stats.tankBy, tb0), hurtBy: grew(this.stats.hurtBy, hb0), tower: this.stats.tower - tw0, kills: this.stats.kills - k0, peak: this.stats.peak, carHits: this.stats.carHits - hits0, towers: this.towers.length, top: Math.max(0, ...this.towers.map(t => Math.max(t.a, t.b))), tank: this.tank, hp: this.car.hp, earned: earn0.map(([t, e, u]) => [u, t.earned - e]), most: this.stats.most, pairs: this.pairs(), own: {...this.car.weapons}, supers: this.d.super_weapons.filter(s => this.car.weapons[s.Name]).length});
      if (this.over) break; if (n === last) { this.won = true; this.queue = []; this.enemies = []; }
      for (let i = 0; i < stop.rest/DT; i++) this.step(); // collects leftovers, then starts the next wave
      if (this.o.nonstop === false && this.o.rest !== 0) { this.car.hp = this.car.max; for (const tw of this.towers) if (tw.ko) { tw.ko = false; tw.hp = this.d.tower[tw.type].Health; } }
      this.brain.between?.(this); if (this.over) break;
    }
    return {won: !!this.won, over: this.over, wave: this.wave, minutes: this.t/60, stats: this.stats, towers: this.towers.map(t => ({type: t.type, a: t.a, b: t.b, earned: t.earned})), weapons: this.car.weapons, effects: this.car.effects, tank: Math.max(0, this.tank), picks: this.brain.picks, xp: this.xp};
  }
}
