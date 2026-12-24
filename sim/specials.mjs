// The enemies with a job of their own that decide how a round ends, after SpecialJobs.cpp and SpecialStunts.cpp. The others walk like normal surfers here.
import * as roam from './roam.mjs';
const moves = new WeakMap(), D = (a, b) => Math.hypot(a.x-b.x, a.y-b.y);
const move = (g, name) => { let m = moves.get(g.d); if (!m) moves.set(g.d, m = Object.fromEntries(g.d.enemy_moves.map(r => [r.Stat, r.Value]))); return m[name]; };
// Melon dad stops far from the tank and throws. A melon at the tank never misses, one at the car lands where it was.
export function throwsMelons(g, e) {
  const tank = g.map.tank, far = move(g, 'ThrowFrom'), c = g.car; if (D(e, tank) > far*(e.throwing ? 1.1 : 1)) { e.throwing = false; return false; }
  if (!e.throwing) { e.throwing = true; e.nextMelon = Math.max(e.nextMelon ?? 0, g.t + 2); }
  if (g.t >= e.nextMelon) { e.nextMelon = g.t + e.b.AttackSeconds; const atCar = D(e, c) < move(g, 'MelonCarRange') && g.rand() < move(g, 'MelonCarChance');
    (g.melons ??= []).push({at: g.t + 0.9 + move(g, 'MelonFlight'), car: atCar && {x: c.x, y: c.y}, d: (atCar ? e.b.CarDamage : e.b.TankDamage)*g.force(e)}); }
  return true;
}
export function flyMelons(g) {
  g.melons = g.melons.filter(m => { if (g.t < m.at) return true; if (!m.car) g.hurtTank(m.d, 'MelonDad'); else if (D(m.car, g.car) < move(g, 'MelonRadius') && !g.airborne()) g.hurtCar(m.d, 'MelonDad'); return false; });
}
// A rammed tire roller rolls back, knocks others over and lies there dizzy.
export function rollsBack(g, e) {
  g.hit(e, e.max*move(g, 'RamHealth'), 'Ram', true); if (e.dead) return; let n = move(g, 'BowlMost');
  for (const k of g.near(e, 6)) if (k !== e && !k.boss && !g.inAir(k) && n-- > 0) { g.hit(k, k.max*move(g, 'BowlHealth'), 'Ram', true); if (!k.dead) g.down(k, 1.5); }
  roam.shove(g, e, move(g, 'RollBack')); if (!e.free) g.place(e); const sec = move(g, 'DizzySeconds') + move(g, 'RollBack')/move(g, 'RollSpeed'); g.down(e, sec); e.worn = move(g, 'DizzyTaken'); e.wornUntil = g.t + sec;
}
