// A car with its garage levels, and the parts of the driving physics that upgrades change.
// The formulas are copied from Game/Source/WipeoutBuggy/BuggySim.cpp, so a level here does what it does in the game.
import fs from 'node:fs'; import path from 'node:path';
const ROOT = path.join(import.meta.dirname, '..');
export const PARTS = ['Engine', 'Suspension', 'Tires', 'Armor'], LEVELS = 10;
export const same = n => Object.fromEntries(PARTS.map(p => [p, n]));
// The buggy Ebrar drove, at 65% of the upgrades: 26 of 40 levels.
export const TODAY = {Engine: 7, Suspension: 6, Tires: 6, Armor: 7};
// new, today, full, or levels in the order engine-suspension-tires-armor, like 10-0-0-5
export const garage = s => s === 'new' ? same(0) : s === 'today' ? TODAY : s === 'full' ? same(LEVELS) : Object.fromEntries(String(s).split('-').map((n, i) => [PARTS[i], +n]));
export function carWith(d, name, levels = {}) {
  const c = {...d.car[name]};
  for (const r of d.garage_stats) if (r.Car === name && r.Level <= (levels[r.Part] ?? 0)) c[r.Stat] = r.Value; // rows are in level order
  return c;
}
// Every driving number, from the header's defaults and the config file on top.
export function tuning() {
  const h = fs.readFileSync(path.join(ROOT, 'Game/Source/WipeoutBuggy/BuggyTuning.h'), 'utf8').split('class UBuggyTuning')[1], ini = fs.readFileSync(path.join(ROOT, 'Game/Config/DefaultBuggy.ini'), 'utf8'), T = {};
  for (const [, k, v] of h.matchAll(/float (\w+) = ([\d.]+)f?;/g)) T[k] ??= +v;
  for (const [, k, v] of ini.matchAll(/^(\w+)=(.+)$/gm)) T[k] = v[0] === '(' ? Object.fromEntries(v.trim().slice(1, -1).split(',').map(x => x.split('=')).map(([a, b]) => [a, +b])) : +v;
  return T;
}
const LETTER = {D: 'Dirt', G: 'Grass', S: 'Sand', M: 'Mud', W: 'Water', '.': 'Water'};
const SOFT = {Sand: 1, Mud: 1, Water: 1}; // tires only change these
// How one kind of ground drives with this car's tires. Never less than half, so mud doesn't stop a new car.
// The swan is a boat: on water it's 15% faster than on land, and tires don't matter there. See CarsNew.cpp.
export function surface(T, c, kind) { if (c.Name === 'SwanBoat' && kind === 'Water') return {TopSpeed: 1.15, Accel: 1, Grip: T.Water.Grip}; const s = T[kind], k = SOFT[kind] ? c.SoftGroundSlowdown : 1; return {TopSpeed: Math.max(0.5, 1 - (1 - s.TopSpeed)*k), Accel: Math.max(0.5, 1 - (1 - s.Accel)*k), Grip: s.Grip * (SOFT[kind] ? c.SoftGroundGrip : 1)}; }
export function groundMap(name) {
  const file = path.join(import.meta.dirname, `ground-${name.toLowerCase()}.json`); if (!fs.existsSync(file)) return () => 'Dirt'; // a map that is still being built
  const m = JSON.parse(fs.readFileSync(file));
  return (x, y) => LETTER[m.rows[Math.floor((y - m.y0)/m.cell)]?.[Math.floor((x - m.x0)/m.cell)] ?? 'W'];
}
// Drives straight on flat ground. Returns seconds and metres until `done` says stop.
export function straight(T, c, {kind = 'Dirt', v = 0, boost = 0, done}) {
  const s = surface(T, c, kind), dt = 1/120; let t = 0, x = 0, top = v;
  while (t < 60 && !done({t, x, v})) {
    const on = t < boost, cap = on ? c.BoostSpeed*(s.TopSpeed + 1)/2 : c.TopSpeed*s.TopSpeed;
    let a = on ? c.BoostAcceleration*Math.max(0, Math.min(1, (cap - v)/6)) : c.Acceleration*s.Accel*Math.max(0, Math.min(1, (1 - v/cap)*2.4));
    if (v > cap && !on) a -= Math.min((v - cap)*0.9, 7);
    v += a*dt; x += v*dt; t += dt; top = Math.max(top, v);
  }
  return {t, x, v, top};
}
// Drops the car onto flat ground at `down` m/s. `loose` is how long the wheels carry less than half the car's weight, so it can't grip or pull.
export function landing(T, c, down = 5.5) {
  const g = T.Gravity/(c.JumpPower ?? 1)*100, dt = 1/120, w = 2*Math.PI*T.SpringHz, sag = g/w/w, droop = T.TravelDown*100, travel = droop + T.TravelUp*100, k = c.Damping; let lift = 0, v = down*100, loose = 0, off = 0;
  for (let t = 0; t < 4; t += dt) {
    let F = 0;
    if (lift > 0) {
      const L = Math.min(lift, travel + 12), deep = Math.max(0, Math.min(1.3, (L - travel*0.62)/(travel*0.38)));
      F = w*w*(L - droop + sag) + 2*(v > 0 ? T.DampingIn : T.DampingOut)*k*w*v + (deep > 0 ? w*w*1.6*deep*deep*travel*0.38 + (v > 0 ? deep*T.LandingAbsorb*k*v/dt : 0) : 0);
    } else off += dt;
    F = Math.max(0, F); if (F < g/2) loose += dt; v += (g - F)*dt; lift += v*dt;
  }
  return {loose, off};
}
// Average over a small, a normal and a big jump.
export const bounce = (T, c) => [4, 5.5, 7].reduce((q, v) => q + landing(T, c, v).loose, 0)/3;
