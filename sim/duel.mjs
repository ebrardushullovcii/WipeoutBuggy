// Weapons on their own, without towers and loot: against a crowd that never runs out, or against one boss. Returns damage per second. supers.mjs uses it.
import { Round } from './game.mjs'; import { Brain } from './players.mjs';
export function duel(d, o) {
  const boss = o.scene === 'boss', g = new Round(d, {seed: o.seed, chests: false, difficulty: 'Medium', startXp: 0, healthMult: 1}); g.tank = 1e9; g.wave = 13;
  const roads = g.scale(13).roads, R = g.map.roads[0], c = g.car, at = Math.round(R.len*0.72), mid = {x: R.px[at], y: R.py[at]};
  if (o.towers) for (const s of g.map.sites.filter(s => s.near[0].d < 25).sort((a, b) => Math.hypot(a.x-mid.x, a.y-mid.y) - Math.hypot(b.x-mid.x, b.y-mid.y)).slice(0, 4)) g.build('WaterCannon', s).cd = Infinity; // towers that never shoot, for weapons that need towers
  g.refreshTowers(); for (const t of g.towers) t.hp = 1e9;
  c.weapons = {...o.weapons}; c.effects = {...o.effects}; g.refreshCar(); c.max = c.hp = 1e9; c.x = mid.x; c.y = mid.y; g.brain = new Brain(g, 'car', {noTowers: true, guard: mid}); g.queue = [{t: 1e6, type: 'Surfer', k: 0, road: 0}];
  let b = null; if (boss) { b = g.spawn('BoardGiant', 0, at, 0, 13); b.type = 'Dummy'; d.bossMove.Dummy ??= {}; b.b = {...b.b, Speed: 0, CarDamage: 0, TowerDamage: 0, TankDamage: 0, TowerAttackChance: 0, FirstTarget: 'Tank'}; b.hp = b.max = 1e9; }
  const MIX = [['SurferKitchen', 6], ['SurferNoodles', 4], ['SurferKitchen', 6], ['KiteSurfer', 2], ['TowerBreaker', 1]], warm = 20, seconds = 80; const dens = {n: 0, k: 0}; let next = 0, k = 0, d0 = 0;
  while (g.t < seconds) {
    if (!boss && g.t >= next) { next += 1.2; const [n, q] = MIX[k++ % MIX.length]; for (let r = 0; r < roads; r++) for (let i = 0; i < q; i++) if (g.enemies.length < 260) { const e = g.spawn(n, r, r ? g.rand()*6 : R.len*0.45 + g.rand()*8, (g.rand()-0.5)*10, 13); e.b = {...e.b, TurnsOnCarChance: 0}; e.hp = e.max = 1e9; /* nobody falls and nobody gathers around the car, so it stays as crowded as a late wave: about 6 within 4.5 m */ } }
    g.step(); if (b) { b.s = at; g.place(b); }
    for (const e of g.enemies) if (!e.boss && (!e.fly && e.s > g.map.roads[e.road].len - 4 || e.fly && Math.hypot(e.x-g.map.tank.x, e.y-g.map.tank.y) < 16)) e.dead = true;
    if (!boss && g.t > warm) for (const e of g.enemies) if (Math.hypot(e.x-c.x, e.y-c.y) < 20 && g.rand() < 0.02) { dens.n++; dens.k += g.near(e, 4.5).length; } const now = o.count ? o.count.reduce((q, w) => q + (g.stats.by[w] ?? 0), 0) : g.stats.car; if (g.t < warm) d0 = now; if (g.t >= seconds) return o.density ? dens.k/dens.n : (now - d0)/(seconds - warm);
  }
}
