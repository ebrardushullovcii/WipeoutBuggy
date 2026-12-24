// The decoy and the four towers you unlock later, and the merged towers. game.mjs calls these. All numbers come from data/.
import { DT } from './game.mjs';
const D2 = (a, b) => (a.x-b.x)**2 + (a.y-b.y)**2, dist = (a, b) => Math.sqrt(D2(a, b));
const light = e => e.b.PushTaken >= 0.8 && !e.boss; // surfers, hunters and kites. Not breakers and carriers
const live = l => l.filter(e => !e.dead && !e.hidden), strongest = l => l.reduce((a, b) => !a || b.hp > a.hp ? b : a, null);
const at = (g, road, s) => { const r = g.map.roads[road], i = Math.max(0, Math.min(r.len, Math.round(s))); return {x: r.px[i], y: r.py[i]}; };
// Burns don't add up. The hotter one stays.
export function ignite(g, e, dps, sec, tw) { if (g.t < e.burnUntil && e.burn > dps) return; e.burn = dps; e.burnUntil = g.t + sec; e.burnBy = tw; g.control(e, tw); }
// The biggest crowd anywhere on the map
const crowd = (g, r, tries = 14) => g.cluster(g.map.tank, 999, r, tries);
const heal = (g, tw, x) => { const max = g.d.tower[tw.type].Health; if (tw.hp < max) tw.hp = Math.min(max, tw.hp + x); };
const ranged = (g, tw, l) => { // an ordinary shot with a small splash
  const s = tw.s; if (!s.Damage || tw.cd > 0) return; const e = g.first(live(l), tw); if (!e) return; tw.cd = s.Interval;
  for (const k of s.SplashRadius ? g.near(e, s.SplashRadius) : [e]) g.hit(k, s.Damage, tw);
};

export const RUN = {
  // Surfers think it's the water tank. They leave the road, crowd around it and poke it until they notice it's plywood.
  Decoy(g, tw, l) {
    const s = tw.s, t = g.t; heal(g, tw, s.SelfRepair*DT);
    ranged(g, tw, l); let fans = 0; for (const e of g.enemies) if (!e.dead && e.lure === tw) fans++;
    const fool = (e, sec) => { g.stats.fooled = (g.stats.fooled ?? 0) + 1; e.lure = tw; e.lureStay = sec; e.decoyUntil = t + 15; // the walk over there doesn't count, unless it takes forever
      e.decoyRest = e.decoyUntil + g.R.DecoyRestSeconds; g.control(e, tw); if (s.LureXp && g.rand() < s.LureXpChance) g.drops.push({x: tw.x + (g.rand()-0.5)*16, y: tw.y + (g.rand()-0.5)*16, xp: s.LureXp, until: t + g.R.XpDropSeconds}); };
    const falls = e => !e.boss && !e.lure && t >= e.decoyRest && (s.LuresAll || e.b.FirstTarget !== 'Car');
    if (s.PremiereEvery && l.length > 5 && g.every(tw, 'premiere', s.PremiereEvery/tw.rate)) { const road = g.busiest(tw, 60); for (const e of live(g.enemies)) if (e.road === road) { if (!e.boss && !e.lure) fool(e, s.PremiereSeconds); g.hit(e, s.PremiereDamage, tw); } }
    if (fans < s.LureHolds) for (const e of g.near(tw, s.LureRange*tw.reach)) if (fans < s.LureHolds && falls(e)) { fool(e, s.LureSeconds); fans++; }
    if (s.FlashEvery && fans && g.every(tw, 'flash', s.FlashEvery/tw.rate)) for (const e of g.near(tw, s.FlashRadius)) { g.stop(e, s.FlashSeconds, tw); g.hit(e, s.FlashDamage, tw); }
    if (s.SwingEvery) { tw.spot = swingSpot(g, tw); if (tw.spot?.n > 3 && g.every(tw, 'swing', s.SwingEvery/tw.rate)) swing(g, tw, 1); }
    if (s.RocketEvery && g.enemies.length > 8 && g.every(tw, 'rocket', s.RocketEvery/tw.rate)) rocket(g, tw);
  },
  // Opens whirlpools in the road that pull a crowd together and hold it.
  Whirlpool(g, tw, l) {
    const s = tw.s, t = g.t, ground = live(l);
    if (tw.cd <= 0 && ground.length) { tw.cd = s.Interval; const used = [];
      for (let i = 0; i < s.PoolCount; i++) { const pool = ground.filter(e => used.every(u => D2(u, e) > 4*s.PoolRadius**2)); if (!pool.length) break; let best = null, n = 0; for (let k = 0; k < 6; k++) { const e = pool[Math.floor(g.rand()*pool.length)]; let c = 0; for (const o of ground) if (D2(o, e) < s.PoolRadius**2) c++; if (c > n) { n = c; best = e; } } used.push(best); g.pools.push({x: best.x, y: best.y, road: best.road, s: best.s, r: s.PoolRadius, dps: s.PoolDps, sec: s.PoolSeconds, until: t + s.PoolSeconds, tw}); } }
    if (s.MaelstromEvery && ground.length > 6 && g.every(tw, 'big', s.MaelstromEvery/tw.rate)) { const e = g.cluster(tw, s.Range*tw.reach, s.MaelstromRadius); if (e) g.pools.push({x: e.x, y: e.y, road: e.road, s: e.s, r: s.MaelstromRadius, dps: s.MaelstromDps, sec: s.MaelstromSeconds, until: t + s.MaelstromSeconds, tw}); }
    if (s.GulpEvery && ground.length && g.every(tw, 'gulp', s.GulpEvery/tw.rate)) { const e = strongest(ground.filter(e => !e.boss)); if (e) g.hit(e, s.GulpDamage, tw); }
    if (s.RoyalEvery && ground.length) { const e = ground.find(e => e.boss) ?? strongest(ground); if (e && g.every(tw, 'royal', s.RoyalEvery/tw.rate)) { g.hit(e, s.RoyalDamage, tw); if (!e.dead && !e.fly) { e.s = Math.max(0, e.s - s.RoyalBack); e.target = null; g.place(e); } } }
  },
  // A kangaroo with a ramp between its feet. Its kid shoots, and your stunts make it shoot faster.
  RampTower(g, tw, l) {
    const s = tw.s; ranged(g, tw, l);
    if (s.KickEvery && l.length && g.every(tw, 'kick', s.KickEvery/tw.rate)) for (let i = 0; i < s.KickCount; i++) { const e = i ? strongest(live(l).filter(e => !e.fly && !e.boss)) : g.first(live(l).filter(e => !e.fly && !e.boss), tw); if (e) kick(g, tw, e, s.KickLength, s.KickWidth, s.KickDamage); }
    if (s.GoldenEvery && l.length > 3 && g.every(tw, 'golden', s.GoldenEvery/tw.rate)) { const e = strongest(live(l).filter(e => !e.fly)); if (e) kick(g, tw, e, 999, s.GoldenWidth, s.GoldenDamage); }
  },
  // One huge eye that is also the lamp. The beam sweeps round and sets fire to whoever it touches.
  Lighthouse(g, tw, l) {
    const s = tw.s, t = g.t, c = g.car, range = s.Range*tw.reach; tw.angle = (tw.angle ?? 0) + 2*Math.PI*DT/s.SweepSeconds*tw.rate;
    const burn = e => { const hot = s.BurnDps*tw.rate; ignite(g, e, hot, s.BurnSeconds, tw); if (s.LitDamageTaken) { e.litUntil = t + s.LitSeconds; e.litTaken = s.LitDamageTaken; } if (s.SpreadRadius) for (const k of g.near(e, s.SpreadRadius).slice(0, 6)) if (t >= k.burnUntil) ignite(g, k, hot*s.SpreadShare, s.BurnSeconds, tw); };
    const follows = s.FollowRadius && D2(c, tw) < range*range && t < 1e9, beams = s.BeamCount ?? 1;
    if (follows) for (const e of g.near(c, s.FollowRadius)) burn(e);
    if (!follows || beams > 1) { const step = 2*Math.PI*DT/s.SweepSeconds*tw.rate; for (const e of l) { const d = dist(e, tw) || 1; let q = (Math.atan2(e.y-tw.y, e.x-tw.x) - tw.angle) % (2*Math.PI); if (q < 0) q += 2*Math.PI; if (q > 2*Math.PI - step - s.BeamWidth/2/d || q < s.BeamWidth/2/d) burn(e); } }
    if (s.FocusDps && l.length) { const e = follows ? c : g.first(live(l), tw); if (e) for (const k of g.near(e, s.FocusRadius)) g.hit(k, s.FocusDps*DT*tw.rate, tw); if (follows && beams > 1) { const e2 = g.first(live(l), tw); if (e2) for (const k of g.near(e2, s.FocusRadius)) g.hit(k, s.FocusDps*DT*tw.rate, tw); } }
    if (s.NoonEvery && g.enemies.length > 8 && g.every(tw, 'noon', s.NoonEvery/tw.rate)) for (const e of g.near(tw, s.NoonRadius)) ignite(g, e, s.NoonDps, s.NoonSeconds, tw);
    if (s.HornEvery && l.length && g.every(tw, 'horn', s.HornEvery)) for (const o of g.towers) if (o !== tw && !o.ko && D2(o, tw) < s.AllyRadius**2) { o.cd = 0; for (const k of Object.keys(o.timers)) o.timers[k] -= s.HornSkip; }
  },
  // Sends lifeguards to stand on the road. Each one keeps a few surfers busy until it needs a break.
  LifeguardPost(g, tw, l) {
    const s = tw.s, t = g.t; tw.guards ??= [];
    const open = l.length ? [...new Set(live(l).filter(e => !e.fly).map(e => e.road))].filter(r => tw.site.near[r].d < s.Range*tw.reach).slice(0, s.GuardRoads) : [];
    for (const road of open) { const here = tw.guards.filter(x => x.road === road && !x.rider).length; if (here < s.GuardCount && g.every(tw, 'guard' + road, s.GuardEvery/tw.rate)) { const lead = Math.max(...live(l).filter(e => e.road === road && !e.fly).map(e => e.s)); for (let i = here; i < s.GuardCount; i++) post(g, tw, road, Math.min(tw.site.near[road].s + (i - s.GuardCount/2)*2, lead + 4 + i*2)); } }
    if (s.HunkEvery && open.length && !tw.guards.some(x => x.hunk) && g.every(tw, 'hunk', s.HunkEvery)) { const road = g.busiest(tw, s.Range), lead = Math.max(0, ...live(l).filter(e => e.road === road && !e.fly).map(e => e.s)); g.guards.push({tw, road, s: Math.max(4, Math.min(tw.site.near[road].s, lead) - 4), hp: s.HunkHealth, holds: s.HunkHolds, dmg: s.HunkDamage, load: 0, hunk: true}); tw.guards.push(g.guards.at(-1)); }
    if (s.RingDamage && l.length && g.every(tw, 'ring', s.RingEvery/tw.rate)) for (let i = 0; i < s.RingCount; i++) { const e = s.RingAnywhere ? crowd(g, s.RingRadius, 6) : g.cluster(tw, s.Range*tw.reach, s.RingRadius, 6); if (e) for (const k of g.near(e, s.RingRadius)) { if (k.fly) g.ground(k, 3); g.stop(k, s.RingSeconds, tw); g.hit(k, s.RingDamage, tw); } }
    for (const o of g.towers) if (o !== tw && (s.RingAnywhere || D2(o, tw) < s.RepairRadius**2)) { if (o.ko) { if (g.every(tw, 'repair', s.RepairEvery)) { o.ko = false; o.hp = g.d.tower[o.type].Health; g.stats.guardRepairs = (g.stats.guardRepairs ?? 0) + 1; } } else if (s.HealPerSecond) heal(g, o, s.HealPerSecond*DT); }
  },
};
// Where he falls: 9 m from his middle, toward the most surfers
function swingSpot(g, tw) {
  const l = g.near(tw, 9 + tw.s.SwingRadius).filter(e => !g.inAir(e)); let best = null, most = 0;
  for (let i = 0; i < 5 && l.length; i++) { const e = l[Math.floor(g.rand()*l.length)], q = dist(e, tw) || 1, p = {x: tw.x + (e.x-tw.x)/q*9, y: tw.y + (e.y-tw.y)/q*9}; let n = 0; for (const o of l) if (D2(o, p) < tw.s.SwingRadius**2) n++; if (n > most) { most = n; best = p; } }
  return best && {...best, n: most};
}
function swing(g, tw, power) { const s = tw.s; for (let i = 0; i < s.Swings; i++) for (const e of g.near(tw.spot, s.SwingRadius)) if (!g.inAir(e)) { g.stop(e, s.SwingSeconds, tw); g.hit(e, s.SwingDamage*power, tw); if (s.SwingBurnShare) ignite(g, e, s.SwingDamage*power*s.SwingBurnShare, 3, tw); } }
function rocket(g, tw) { const s = tw.s, e = crowd(g, s.RocketRadius); if (e) g.blast(e, s.RocketRadius, s.RocketDamage, tw, false); }
// The kicked surfer flies back down the road and bowls over everyone behind.
function kick(g, tw, e, length, width, dmg) {
  const s = tw.s, from = e.s, off = e.off, heavy = 1 + (s.KickHeavy ?? 0)*(light(e) ? 0 : 1);
  for (const k of g.enemies) if (k !== e && !k.dead && !k.fly && !k.hidden && k.road === e.road && k.s <= from + 1 && k.s >= from - length && Math.abs(k.off - off) < width/2 + 0.6) { g.stop(k, 0.6, tw); g.hit(k, dmg*heavy, tw); }
  g.hit(e, dmg*heavy, tw); if (!e.dead && !e.boss && (light(e) || s.KickHeavy) && !e.lure) { e.s = Math.max(0, from - Math.min(length, 60)); e.target = null; if (!e.offRoad) g.place(e); g.control(e, tw); }
}
function post(g, tw, road, s, rider) { const q = tw.s, x = {tw, road, s, hp: q.GuardHealth, holds: q.GuardHolds, dmg: q.GuardDamage, load: 0, rider}; g.guards.push(x); tw.guards.push(x); if (q.FlopDamage) g.blast(at(g, road, s), q.FlopRadius, q.FlopDamage, tw, false, false); }

// ---------- what surfers do about them ----------
// True while a surfer is busy with a decoy or a lifeguard.
export function busy(g, e, v) {
  const t = g.t, b = e.b, tw = e.lure;
  if (tw) {
    if (tw.ko || t >= e.decoyUntil) e.lure = null;
    else {
      const q = dist(e, tw); if (!e.fly) e.offRoad = true; g.control(e, tw); e.guard = null;
      if (q > 6 + b.AttackRange) { const run = Math.min(v*tw.s.LureSpeed, q); e.x += (tw.x-e.x)/q*run; e.y += (tw.y-e.y)/q*run; }
      else if (e.lureStay) { e.decoyUntil = t + e.lureStay; e.decoyRest = e.decoyUntil + g.R.DecoyRestSeconds; e.lureStay = 0; }
      else if (e.atk <= 0) { e.atk = b.AttackSeconds; g.hurtTower(tw, Math.max(1, b.TowerDamage)*e.dmg); if (tw.s.HitBack) for (const k of g.near(e, 2.5)) g.hit(k, tw.s.HitBack, tw); }
      return true;
    }
  }
  return false;
}
export function guarded(g, e, v) {
  const x = e.guard, b = e.b; if (x) { if (x.hp <= 0 || Math.abs(e.s - x.s) > 6) e.guard = null; else { g.control(e, x.tw); if (e.atk <= 0) { e.atk = b.AttackSeconds; x.hp -= Math.max(b.TowerDamage, 1)*e.dmg; } return true; } }
  if (e.boss && !g.guards.some(x => x.hunk)) return false; const w = e.boss ? 12 : light(e) || b.Kind === 'Small' ? 1 : 3;
  for (const x of g.guards) if (x.road === e.road && x.hp > 0 && e.s <= x.s + 1 && e.s + v >= x.s - 2 && x.load + w <= x.holds && (!e.boss || x.hunk)) { e.guard = x; x.load += w; return true; }
  return false;
}
export function runPools(g) {
  const c = g.car;
  for (const p of g.pools) {
    const s = p.tw.s, stir = s.StirDamage && c.drift > 0 && D2(c, p) < 400, r = p.r*(stir ? s.StirRadius : 1), dps = p.dps*(stir ? 1 + s.StirDamage : 1), left = p.until - g.t; if (stir) g.stats.stirred = (g.stats.stirred ?? 0) + DT;
    for (const e of g.near(p, r*1.25)) {
      if (e.lure) continue; if (e.fly) g.ground(e, 1.5); const holds = light(e) || e.b.Kind === 'Small' || s.HoldsBig && !e.boss;
      if (holds && left > 0.3) { if (g.t >= e.stopRest) { g.stop(e, left, p.tw); if (s.DizzySeconds) { e.dizzyUntil = p.until + s.DizzySeconds; } } if (!e.fly && e.road === p.road && !e.offRoad && g.t < e.stopUntil) { e.s += (p.s - e.s)*0.25; e.off *= 0.85; g.place(e); } } else if (!holds) g.chill(e, 0.4, 0.5, p.tw);
      if (s.WetSeconds) e.wetUntil = g.t + s.WetSeconds; g.control(e, p.tw);
      if (s.FlushBelow && !e.boss && e.hp < e.max*s.FlushBelow) { const spot = {x: e.x, y: e.y}; g.hit(e, e.hp + 1, p.tw); g.stats.flushed = (g.stats.flushed ?? 0) + 1; if (s.GeyserDamage) g.blast(spot, s.GeyserRadius, s.GeyserDamage, p.tw, false); } else g.hit(e, dps*DT, p.tw);
    }
  }
  g.pools = g.pools.filter(p => p.until > g.t);
}
export function runGuards(g) {
  for (const x of g.guards) { x.load = 0; x.busy = []; }
  for (const e of g.enemies) if (e.guard && (e.offRoad || e.guard.hp <= 0)) e.guard = null; else if (e.guard && !e.dead) { e.guard.load += e.boss ? 12 : light(e) || e.b.Kind === 'Small' ? 1 : 3; e.guard.busy.push(e); }
  for (const x of g.guards) { for (const e of x.busy) g.hit(e, x.dmg*DT, x.tw); if (x.rider && (x.left -= DT) <= 0) x.hp = 0; }
  if (g.guards.some(x => x.hp <= 0 || x.tw.ko)) { for (const x of g.guards) if (x.tw.ko) x.hp = 0; g.guards = g.guards.filter(x => x.hp > 0); for (const tw of g.towers) if (tw.guards) tw.guards = tw.guards.filter(x => x.hp > 0); }
}
// ---------- what your car does with them ----------
export function carAndTowers(g, goal) {
  const c = g.car, t = g.t, st = g.stats, count = k => { st[k] = (st[k] ?? 0) + 1; };
  if (g.landings.length) { for (const l of g.landings) if (t >= l.t) { const s = l.tw.s, times = s.TenPerFlip ? 1 + l.flips*s.TenPerFlip : 1; if (s.LandDamage) { for (const e of g.near(c, s.LandRadius)) if (!g.inAir(e)) { g.hit(e, s.LandDamage*times, l.tw); if (s.LandBurnShare) ignite(g, e, s.LandDamage*s.LandBurnShare, 3, l.tw); } for (let i = 0; i < (s.StuntCars ?? 0); i++) { const e = g.cluster(c, 70, s.LandRadius, 5); if (e) g.blast(e, s.LandRadius, s.LandDamage*times*0.7, l.tw, false, false); } } l.done = true; } g.landings = g.landings.filter(l => !l.done); }
  for (const tw of g.towers) {
    if (tw.ko || !NEAR[tw.type]) continue; const s = tw.s, q = D2(tw, c);
    if (tw.type === 'Decoy') { // ram it and it topples over
      if (s.SwingEvery && q < 196 && c.v > 7 && !g.airborne() && tw.spot?.n > 1 && g.every(tw, 'ram', s.RamEvery)) { swing(g, tw, s.RamSwing); if (s.RocketEvery) tw.timers.rocket = (tw.timers.rocket ?? t) - s.RocketRamSkip; count('decoyRams'); }
    } else if (tw.type === 'RampTower') {
      if (q < s.RampReach**2 && c.v > 9 && !g.airborne() && (g.near(c, 45).length > 5 || goal && D2(goal, c) > 1600) && g.every(tw, 'ramp', s.RampEvery)) {
        const f0 = st.flips, len = s.RampAir; g.land(len); const flips = st.flips - f0; c.airSeconds = len; c.airUntil = t + len; c.landed = c.airUntil; c.looseUntil = c.landed + c.loose; c.nextAir = Math.max(c.nextAir, c.landed + 2); count('ramps');
        if (s.TrickFireRate && flips) { tw.hot = Math.min(s.TrickMost, flips)*s.TrickFireRate; tw.hotUntil = c.landed + s.TrickSeconds; }
        g.landings.push({t: c.landed, tw, flips}); if (s.GawkSeconds) for (const e of g.near(c, s.GawkRadius)) g.stop(e, s.GawkSeconds, tw);
        for (const e of g.near(c, 7)) if (e.fly) g.ground(e, 4);
      }
    } else if (tw.type === 'Lighthouse') { if (s.CarArea && q < s.AllyRadius**2) { c.litUntil = t + 1; c.litArea = Math.max(t < c.litUntil ? c.litArea ?? 0 : 0, s.CarArea); } }
    else if (tw.type === 'LifeguardPost') {
      if (q < 400) { if (s.CarHealShare && c.hp < c.max*0.9 && g.every(tw, 'heal', s.CarHealEvery)) { c.hp = Math.min(c.max, c.hp + c.max*s.CarHealShare); count('carHeals'); } if (s.RideGuards && !c.riders && g.every(tw, 'ride', s.RideEvery)) c.riders = {tw, n: s.RideGuards}; }
    }
  }
  if (c.riders && c.riders.tw.ko) c.riders = null;
  if (c.riders && !g.airborne()) { const l = g.near(c, 12).filter(e => !e.fly && !e.offRoad); if (l.length > 4) { const e = g.first(l); for (let i = 0; i < c.riders.n; i++) { post(g, c.riders.tw, e.road, e.s + 3 + i*2, true); g.guards.at(-1).left = 14; } g.blast(c, 6, c.riders.tw.s.RideDamage, c.riders.tw, false, false); c.riders = null; count('rides'); } }
}
const NEAR = {Decoy: 1, RampTower: 1, Lighthouse: 1, LifeguardPost: 1};
// A lifeguard helicopter fetches the wrecked car, once every few waves.
export function rescue(g) {
  for (const tw of g.towers) if (!tw.ko && tw.s.RescueWaves && g.wave >= (tw.rescueWave ?? 0)) { tw.rescueWave = g.wave + tw.s.RescueWaves; const c = g.car; c.hp = c.max; c.x = tw.x; c.y = tw.y; c.goal = null; c.busyUntil = g.t + 2; c.riders = null; g.stats.rescues = (g.stats.rescues ?? 0) + 1; for (const o of g.towers) if (o.ko) { o.ko = false; o.hp = g.d.tower[o.type].Health; } g.blast(tw, 20, tw.s.RescueDamage, tw, false); return true; }
  return false;
}
// ---------- merged towers ----------
// Both towers stay as they are and share one extra power.
export function runMerged(g) {
  for (const m of g.merged) {
    const [a, b] = m.towers, i = m.info; if (i.BoostFill && !a.ko && D2(a, g.car) < 625 && g.every(a, 'wash', i.Every)) g.addBoost(i.BoostFill); if (a.ko && b.ko || g.t < m.next) continue;
    const road = i.WholeRoad ? g.busiest(a, 60) : -1, hits = live(i.WholeRoad ? g.enemies.filter(e => e.road === road) : i.OnlyWet ? g.enemies.filter(e => g.t < e.wetUntil) : g.near(a, i.Radius)); if (hits.length < 5) continue; m.next = g.t + i.Every;
    for (const e of hits) { if (i.Wet) e.wetUntil = g.t + 8; if (i.Lures && !e.boss) { const d = dist(e, a) || 1; if (!e.fly && d > 8) { const k = Math.min(d - 8, 12)/d; e.x += (a.x-e.x)*k; e.y += (a.y-e.y)*k; e.offRoad = true; } } if (i.PushBack && !e.boss && !e.fly && !e.offRoad) { e.s = Math.max(0, e.s - i.PushBack*e.b.PushTaken); g.place(e); } if (e.fly) g.ground(e, 4); if (i.HoldSeconds) g.stop(e, i.HoldSeconds, a, false, !e.boss); g.hit(e, i.Damage, g.rand() < 0.5 ? a : b); }
    g.stats.mergedShots = (g.stats.mergedShots ?? 0) + 1;
  }
}
export function merge(g) {
  // o.merge: any time and for free, for tests. Otherwise only in endless mode, for MergeXp.
  const paid = !g.o.merge; if (paid && !(g.wave > g.scaling?.length && g.xp >= g.R.MergeXp)) return; const free = g.towers.filter(t => !t.merged && Math.max(t.a, t.b) >= 6);
  for (const a of free) for (const b of free) { if (a === b || a.merged || b.merged || !a.site.group || a.site.group !== b.site.group || D2(a.site, b.site) > 500) continue; const info = g.d.merged_towers?.find(m => m.Tower1 === a.type && m.Tower2 === b.type || m.Tower1 === b.type && m.Tower2 === a.type); if (!info) continue; if (paid) { if (g.xp < g.R.MergeXp) return; g.xp -= g.R.MergeXp; } (g.stats.mergedNames ??= []).push(info.Name); a.merged = b.merged = true; g.merged.push({towers: [a, b], info, next: g.t + 3}); g.stats.merged = (g.stats.merged ?? 0) + 1; }
}
