// A car's favorite ground, tower bonus and unique trick. Only with extras: true, because they aren't in the game yet.
// The tow truck's and the ice cream truck's own tricks and bonuses aren't simulated yet. The same goes for the tower bonuses of the harvester, the suitcase and the saucer.
import { DT } from './game.mjs';
const near = (a, b, r) => (a.x-b.x)**2 + (a.y-b.y)**2 < r*r;
export const extras = (g, d, car) => g.o.extras ? d.car_extras.find(x => x.Car === car) ?? null : null;
export function favorite(g) { const c = g.car, x = c.extra; return x && g.landAt(c.x, c.y) === x.FavoriteGround && (x.FavoriteFor === 'Both' || (x.FavoriteFor === 'Drifts') === c.drift > 0) ? x.FavoriteBoost : 1; }
export function barSpeed(g, tw) { const x = g.car.extra; return x?.TowerBonus === 'BarSpeed' && near(tw, g.car, x.TowerBonusRadius) ? 1 + x.TowerBonusValue : 1; }
export function guards(g, tw) { const x = g.car.extra; return x?.TowerBonus === 'Bodyguard' && near(tw, g.car, x.TowerBonusRadius) ? 1 - x.TowerBonusValue : 1; }
export function vip(g, src) { const c = g.car, x = c.extra; if (x?.TowerBonus !== 'VIP' || !src?.s) return 1; const near1 = g.towers.filter(t => !t.ko && near(t, c, x.TowerBonusRadius)).sort((a, b) => (a.x-c.x)**2 + (a.y-c.y)**2 - (b.x-c.x)**2 - (b.y-c.y)**2)[0]; return near1 === src ? 1 + x.TowerBonusValue : 1; }
const flatten = (g, e, x) => g.hit(e, e.max*(e.boss ? x.TrickBossShare : x.TrickHealthShare), 'Trick', true);
const small = e => e.type === 'SmallSurfer' || e.type === 'Surfer';
/** Where a point is, seen from the car: metres ahead and to the side. */
const from = (c, e) => { const l = Math.hypot(c.dx, c.dy) || 1, x = e.x-c.x, y = e.y-c.y; return [(x*c.dx + y*c.dy)/l, (y*c.dx - x*c.dy)/l]; };
/** Everybody around goes down once. */
const round = (g, c, x) => { for (const e of g.near(c, x.TrickRadius)) if (e.trick !== c.trickNo && !g.inAir(e)) { e.trick = c.trickNo; flatten(g, e, x); g.push(e, 5); } };
// The tricks that go on for a while, one step of them.
const GOES = {
  FreshCut(g, c, x) { for (const e of g.near(c, x.TrickRadius + 2)) { const [ahead, side] = from(c, e); if (!small(e) || g.inAir(e) || e.trick === c.trickNo || ahead < 0 || Math.abs(side) > 1.6) continue; e.trick = c.trickNo; flatten(g, e, x); // out of the side as a bale, into whoever stands there
    const l = Math.hypot(c.dx, c.dy) || 1; for (let m = 2; m < 12; m += 2) for (const o of g.near({x: c.x + c.dy/l*m, y: c.y - c.dx/l*m}, 1)) if (o !== e && o.trick !== c.trickNo) { o.trick = c.trickNo; flatten(g, o, x); }
    for (const tw of g.towers) if (!tw.ko && near(tw, c, 12) && g.rand() < 0.3) { tw.hp = Math.min(tw.s.Health ?? tw.max ?? tw.hp, tw.hp*(1 + x.TowerBonusValue)); g.stats.bales = (g.stats.bales ?? 0) + 1; } } },
  DingDing(g, c, x) { for (const e of g.near(c, 2.2)) if (!g.inAir(e) && e.trick !== c.trickNo) { e.trick = c.trickNo; c.dings++; g.hit(e, e.max*(e.boss ? x.TrickBossShare : x.TrickHealthShare)*(1 + x.TrickValue*Math.min(c.dings, 5)), 'Trick', true); g.push(e, 4); c.v *= 1 + x.TrickValue*Math.min(c.dings, 5)*0.2; } },
  Hairball(g, c, x) { const l = Math.hypot(c.dx, c.dy) || 1, far = 22; for (const e of g.near({x: c.x + c.dx/l*far, y: c.y + c.dy/l*far}, far + 2)) { const [ahead, side] = from(c, e); if (g.inAir(e) || e.trick === c.trickNo || ahead < 0 || ahead > far*2 || Math.abs(side) > 0.5 + x.TrickRadius*Math.min(ahead/far, 1)) continue; e.trick = c.trickNo; flatten(g, e, x); g.push(e, 4); } },
  HotPopcorn: round, HighNote: round, DirtyLaundry(g, c, x) { for (const e of g.near(c, x.TrickRadius)) if (!g.inAir(e)) { if (g.t < c.trickUntil - DT*1.5) { if (!e.boss) g.stop(e, 0.3); } else if (e.trick !== c.trickNo) { e.trick = c.trickNo; flatten(g, e, x); } } },
  TeaTime(g, c, x) { for (const e of g.near(c, x.TrickRadius)) if (!g.inAir(e)) { if (e.trick !== c.trickNo) { e.trick = c.trickNo; flatten(g, e, x); } g.chill(e, x.TrickValue, 0.5); } },
  UglyTakeoff(g, c, x) { for (const e of g.near(c, x.TrickRadius)) if (e.trick !== c.trickNo) { e.trick = c.trickNo; flatten(g, e, x); g.push(e, 6); } },
  RedCarpet(g, c, x) { const [ax, ay, ux, uy] = c.carpet; for (const e of g.near({x: ax + ux*12.5, y: ay + uy*12.5}, 14)) { const side = (e.y-ay)*ux - (e.x-ax)*uy; if (Math.abs(side) > 1.5 || g.inAir(e)) continue; if (g.t < c.trickUntil - DT) g.stop(e, 0.3); else flatten(g, e, x); } },
};
export function runExtras(g) {
  const c = g.car, x = c.extra, t = g.t, ready = t >= (c.trickReady ?? 0), count = () => { c.trickReady = t + x.TrickEvery; g.stats.tricks = (g.stats.tricks ?? 0) + 1; };
  if (x.TowerBonus === 'Delivery' && c.v > c.top*0.6) for (const tw of g.towers) if (near(tw, c, x.TowerBonusRadius)) tw.quickUntil = t + x.TowerBonusSeconds;
  if (x.TowerBonus === 'Delivery') for (const tw of g.towers) if (t < (tw.quickUntil ?? 0)) tw.cd -= DT*x.TowerBonusValue;
  if (x.TowerBonus === 'BouncyCastle') for (const tw of g.towers) { if (near(tw, c, x.TowerBonusRadius + 3)) tw.bouncy = t + x.TowerBonusSeconds; if (t < (tw.bouncy ?? 0)) for (const e of g.near(tw, x.TowerBonusRadius + 2)) g.push(e, 5); }
  if (x.TowerBonus === 'LongNeck') for (const tw of g.towers) { const now = near(tw, c, x.TowerBonusRadius); if (now !== !!tw.longNeck) { tw.reach *= now ? 1 + x.TowerBonusValue : 1/(1 + x.TowerBonusValue); tw.longNeck = now; } }
  if (x.TowerBonus === 'BurntRubber') { const marks = c.marks ??= []; if (!g.airborne() && c.v > 8 && t > (c.nextMark ?? 0) && g.towers.some(tw => near(tw, c, x.TowerBonusRadius))) { c.nextMark = t + 0.25; marks.push({x: c.x, y: c.y, until: t + x.TowerBonusSeconds}); } while (marks.length && marks[0].until < t) marks.shift(); for (const m of marks) for (const e of g.near(m, 2.5)) if (!g.inAir(e)) g.chill(e, x.TowerBonusValue, 1); }
  if (x.TowerBonus === 'Purr') for (const tw of g.towers) if (!tw.ko && near(tw, c, x.TowerBonusRadius)) { const most = tw.s.Health ?? tw.max ?? tw.hp; tw.hp = Math.min(most, tw.hp + most*x.TowerBonusValue*DT); }
  if (x.TowerBonus === 'Encore') for (const tw of g.towers) if (near(tw, c, x.TowerBonusRadius) && t >= (tw.encore ?? 0)) { tw.encore = t + x.TowerBonusSeconds; tw.cd = 0; }
  if (t < (c.trickUntil ?? 0)) GOES[x.Trick]?.(g, c, x);
  if (!ready) return;
  const go = () => { c.trickUntil = t + x.TrickSeconds; c.trickNo = (c.trickNo ?? 0) + 1; c.dings = 0; count(); };
  if (x.Trick === 'ParasolBrake' && !g.airborne() && c.v > 8 && g.near(c, x.TrickRadius).length > 5) { count(); for (const e of g.near(c, x.TrickRadius)) if (!g.inAir(e) && from(c, e)[0] > 0) flatten(g, e, x); c.dx = -c.dx; c.dy = -c.dy; c.v = c.base.BoostSpeed; return; } // the exhaust blows over whoever was ahead
  if (x.Trick === 'RedCarpet' && !g.airborne() && g.near({x: c.x + c.dx*12, y: c.y + c.dy*12}, 12).length > 5) { const l = Math.hypot(c.dx, c.dy) || 1; c.carpet = [c.x, c.y, c.dx/l, c.dy/l]; go(); return; }
  if (GOES[x.Trick] && x.Trick !== 'RedCarpet' && !g.airborne() && g.near(c, 12).length > 6) { go(); return; }
  if (x.Trick === 'CrowdSurf' && !g.airborne() && g.near(c, 12).length > 6) { c.surfUntil = t + x.TrickSeconds; count(); }
  else if (x.Trick === 'Wheelie' && !g.airborne() && c.v > 6 && g.near(c, 18).length > 6) { c.wheelieUntil = t + x.TrickSeconds; count(); }
  else if (x.Trick === 'BellyFlop' && c.landed <= t && c.landed > t - DT && g.near(c, x.TrickRadius).length > 3) { for (const e of g.near(c, x.TrickRadius)) if (!g.inAir(e)) { if (!e.boss && e.b.GiantModeCrushes && Math.hypot(e.x - c.x, e.y - c.y) < x.TrickRadius*x.TrickValue) g.hit(e, e.max, 'Trick', true); else flatten(g, e, x); } count(); }
}
export function surfOver(g, e) { if (g.t >= (g.car.surfUntil ?? 0)) return false; flatten(g, e, g.car.extra); return true; }
