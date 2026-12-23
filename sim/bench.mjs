// A fixed test: endless crowd on every open road, a small team of towers and a buggy that guards one spot.
// Returns the damage the whole team did, so support (slow, push, range, boost) counts as much as raw damage.
import { Round, DT } from './game.mjs'; import { Brain } from './players.mjs';
export function bench(d, o) {
  const late = o.wave >= 9, g = new Round(d, {merge: o.merge, seed: o.seed, chests: false, difficulty: 'Medium', startXp: 0, healthMult: o.tough ?? (late ? (o.team === false ? 14 : 5) : 6)});
  g.tank = 1e9; g.wave = o.wave; const roads = g.scale(o.wave).roads, R = g.map.roads[0], c = g.car;
  // Sites sorted by distance to the middle stretch of road 1
  const mid = {x: R.px[Math.round(R.len*0.72)], y: R.py[Math.round(R.len*0.72)]}, sites = g.map.sites.filter(s => s.near[0].d < 20).sort((a, b) => Math.hypot(a.x-mid.x, a.y-mid.y) - Math.hypot(b.x-mid.x, b.y-mid.y));
  if (o.tower) { const t = g.build(o.tower, sites[0]); t.a = o.a ?? 0; t.b = o.b ?? 0; }
  if (o.pair) { const l = sites.filter(s => s.group), a = l.find(s => l.some(q => q !== s && q.group === s.group)); [a, l.find(q => q !== a && q.group === a.group)].forEach((s, i) => { const t = g.build(o.pair[i], s); t[o.pairPaths[i]] = 6; }); } // two tier 6 towers side by side
  const team = late ? [['WaterCannon', 3, 0], ['LightningTower', 3, 0]] : [['WaterCannon', 1, 0], ['LightningTower', 1, 0]];
  if (o.team !== false) team.forEach(([n, a, b], i) => { const t = g.build(n, o.pair ? sites.filter(s => !g.towers.some(t => t.site === s))[0] : sites[i+1]); t.a = a; t.b = b; });
  if (o.extra) g.build(o.extra, sites[3]);
  if (o.props) for (const s of sites.slice(1, 4)) g.build('WaterCannon', s).cd = Infinity; // towers that never shoot, for weapons that need towers
  g.refreshTowers(); for (const t of g.towers) t.hp = 1e9;
  c.weapons = o.weapons ?? (late ? {PersonalWave: 4, SharkPack: 3, CoconutMortar: 3} : {PersonalWave: 2, SharkPack: 1}); c.effects = o.effects ?? {}; g.refreshCar(); c.max = c.hp = o.hurt ? 100 : 1e9; if (o.hurt) { c.max = 1e9; c.hp = 3.5e8; }
  g.brain = new Brain(g, 'mixed', {noTowers: true, guard: mid, parked: o.parked}); c.x = mid.x; c.y = mid.y; if (o.parked) { c.x = -999; c.y = -999; }
  const mix = late ? [['Surfer', 9], ['Surfer', 9], ['CrowdCarrier', 1], ['KiteSurfer', 3], ['TowerBreaker', 1]] : [['Surfer', 6], ['Surfer', 6], ['KiteSurfer', 2]];
  g.queue = [{t: o.batteryAt ?? 100, type: 'Surfer', k: 0, road: 0}]; // a wave that is still landing, so the Mega Battery keeps charging
  let next = 0, k = 0; const seconds = o.seconds ?? 110, warm = 45; let d0 = 0;
  if (o.boss) { const at = sites[0].near[0].s, b = g.spawn(o.boss, 0, at - 15, 0, o.wave); b.hp = b.max = 1e7; b.b = {...b.b, TowerXp: 0, TowerAttackChance: 0}; b.home = at; }
  while (g.t < seconds) {
    if (g.t >= next) { next += late ? 1.3 : 2.2; const [n, q] = mix[k++ % mix.length]; for (let r = 0; r < roads; r++) for (let i = 0; i < q; i++) if (g.enemies.length < 420) g.spawn(n, r, r ? g.rand()*6 : R.len*0.5 + g.rand()*6, (g.rand()-0.5)*10, o.wave); }
    g.step(); for (const e of g.enemies) { if (e.boss) { if (e.s > e.home + 15) e.s = e.home - 15; } else if (!e.fly && e.s > g.map.roads[e.road].len - 4 || e.fly && Math.hypot(e.x-g.map.tank.x, e.y-g.map.tank.y) < 16) e.dead = true; }
    if (g.t < warm) d0 = g.stats.car + g.stats.tower;
  }
  return (g.stats.car + g.stats.tower - d0) / (seconds - warm);
}
