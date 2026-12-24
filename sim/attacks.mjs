// Everybody hits the car when it's in reach, with their own attack. Nobody chases it for that, except car hunters and angry surfers.
// Like in the game: the reach counts from the edge of the car, and a hit only lands if the car is still there when the swing is over.
import { DT } from './game.mjs';
const HALF = 1.6, LANDS = 0.45, SLACK = 0.6; // metres from the middle of the buggy to its edge, seconds until a swing lands, metres the car may have moved away by then
export const gap = (g, e) => Math.max(0, Math.hypot(e.x - g.car.x, e.y - g.car.y) - HALF*g.car.s.CarSize);
export function swingAtCar(g, e) {
  const b = e.b, t = g.t; if (!b.CarDamage || g.inAir(e)) return;
  if (e.swing) { if (t < e.swing) { g.hitters++; return; } e.swing = 0; if (!g.airborne() && gap(g, e) <= b.AttackRange + SLACK) g.hurtCar(b.CarDamage*g.force(e), e.type, e); return; }
  if (e.atk <= 0 && !g.airborne() && g.hitters < g.R.CarHitLimit && gap(g, e) < b.AttackRange - 0.2) { g.hitters++; e.atk = b.AttackSeconds; e.swing = t + Math.max(DT, Math.min(LANDS, b.AttackSeconds*0.6)); }
}
