// A car's favorite ground, tower bonus and unique trick. Only with extras: true, because they aren't in the game yet.
// The tow truck and the ice cream truck have no driving numbers yet, so only the first three cars can be tested.
import { DT } from './game.mjs';
const near = (a, b, r) => (a.x-b.x)**2 + (a.y-b.y)**2 < r*r;
export const extras = (g, d, car) => g.o.extras ? d.car_extras.find(x => x.Car === car) ?? null : null;
export function favorite(g) { const c = g.car, x = c.extra; return x && g.ground(c.x, c.y) === x.FavoriteGround ? x.FavoriteBoost : 1; }
export function barSpeed(g, tw) { const x = g.car.extra; return x?.TowerBonus === 'BarSpeed' && near(tw, g.car, x.TowerBonusRadius) ? 1 + x.TowerBonusValue : 1; }
export function guards(g, tw) { const x = g.car.extra; return x?.TowerBonus === 'Bodyguard' && near(tw, g.car, x.TowerBonusRadius) ? 1 - x.TowerBonusValue : 1; }
const flatten = (g, e, x) => g.hit(e, e.max*(e.boss ? x.TrickBossShare : x.TrickHealthShare), 'Trick', true);
export function runExtras(g) {
  const c = g.car, x = c.extra, t = g.t, ready = t >= (c.trickReady ?? 0), count = () => { c.trickReady = t + x.TrickEvery; g.stats.tricks = (g.stats.tricks ?? 0) + 1; };
  if (x.TowerBonus === 'Delivery' && c.v > c.top*0.6) for (const tw of g.towers) if (near(tw, c, x.TowerBonusRadius)) tw.quickUntil = t + x.TowerBonusSeconds;
  if (x.TowerBonus === 'Delivery') for (const tw of g.towers) if (t < (tw.quickUntil ?? 0)) tw.cd -= DT*x.TowerBonusValue;
  if (!ready) return;
  if (x.Trick === 'CrowdSurf' && !g.airborne() && g.near(c, 12).length > 6) { c.surfUntil = t + x.TrickSeconds; count(); }
  else if (x.Trick === 'Wheelie' && !g.airborne() && c.v > 6 && g.near(c, 18).length > 6) { c.wheelieUntil = t + x.TrickSeconds; count(); }
  else if (x.Trick === 'BellyFlop' && c.landed <= t && c.landed > t - DT && g.near(c, x.TrickRadius).length > 3) { for (const e of g.near(c, x.TrickRadius)) if (!g.inAir(e)) flatten(g, e, x); count(); }
}
export function surfOver(g, e) { if (g.t >= (g.car.surfUntil ?? 0)) return false; flatten(g, e, g.car.extra); return true; }
