// Can you feel each garage level? Works out what a level changes on the road with the game's own formulas. Use: node sim/feel.mjs [Buggy]
import { load } from './load.mjs'; import { carWith, garage, bounce, straight, surface, tuning, PARTS } from './car.mjs';
const d = load(), T = tuning(), name = process.argv[2] ?? 'Buggy', hunter = d.enemy.CarHunter, wave = d.wave_scaling.find(w => w.Mode === 'Normal' && w.Wave === 8).DamageMultiplier;
const gain = c => straight(T, c, {v: c.TopSpeed*0.95, boost: c.BoostSeconds, done: s => s.t >= c.BoostSeconds}).x - c.TopSpeed*0.95*c.BoostSeconds;
const LOOK = {
  TopSpeed: ['km/h', c => c.TopSpeed*3.6],
  Acceleration: ['seconds to 40 km/h', c => straight(T, c, {done: s => s.v >= 40/3.6}).t],
  BoostSpeed: ["longest jump with boost, against today's buggy without", c => (c.BoostSpeed/21)**2*c.JumpPower],
  JumpPower: ['metres of a jump at top speed off a 20 degree lip', c => c.TopSpeed**2*Math.sin(40*Math.PI/180)/T.Gravity*c.JumpPower],
  BrakePower: ['metres to stop from 75 km/h', c => (75/3.6)**2/2/(T.BrakeAccel*c.BrakePower)],
  CornerGrip: ['metres, tightest bend at 75 km/h', c => (75/3.6)**2/(T.SideGrip*c.CornerGrip)],
  Steering: ['how quickly it answers the steering, against today', c => c.Steering],
  AirControl: ['how quickly it turns in the air, against today', c => c.AirControl],
  BoostSeconds: ['metres won by one full boost', gain],
  Damping: ['seconds without grip after a landing (small, normal and big jump)', c => bounce(T, c)],
  TrickBoost: ['flips to fill the boost', c => 1/(T.FlipReward*c.TrickBoost)],
  DriftBoost: ['seconds of drifting to fill the boost', c => 1/(T.DriftBoostPerSecond*c.DriftBoost)],
  SoftGroundSlowdown: ['km/h on the beach', c => c.TopSpeed*surface(T, c, 'Sand').TopSpeed*3.6],
  Health: ['hits from a car hunter you survive in wave 8', c => c.Health/(hunter.CarDamage*wave)],
  RamDamage: ['damage of a ram at top speed', c => c.RamDamage],
  RamSlowdown: ['share of the usual speed lost per ram', c => c.RamSlowdown],
  RamDamageTaken: ['share of the usual damage from ramming', c => c.RamDamageTaken],
  DragMost: ['surfers on the chain at once', c => c.DragMost],
  LureRadius: ['metres the music reaches', c => c.LureRadius],
  RepairTime: ['seconds in the drive-thru', c => d.rule.RepairSeconds*c.RepairTime],
};
const n2 = x => x.toFixed(2).padStart(6);
for (const part of PARTS) { console.log(`\n${name} ${part}`); let was = carWith(d, name, {});
  for (let l = 1; l <= 10; l++) { const now = carWith(d, name, {[part]: l}), stat = Object.keys(LOOK).find(k => now[k] !== was[k]), [what, f] = LOOK[stat], a = f(was), b = f(now), up = d.garage_upgrades.find(u => u.Car === name && u.Part === part && u.Level === l);
    console.log(`  ${String(l).padStart(2)}  ${n2(a)} to ${n2(b)}  ${((b/a - 1)*100).toFixed(0).padStart(4)}%  ${what}  (${up.What})`); was = now; } }
console.log(`\n${name}: new, today, full`);
const boosted = c => straight(T, c, {v: c.TopSpeed*0.94, kind: 'Grass', boost: c.BoostSeconds, done: s => s.t >= c.BoostSeconds}).top;
for (const [what, f] of [...Object.values(LOOK), ['seconds for the first 60 m', c => straight(T, c, {done: s => s.x >= 60}).t], ['seconds for 40 m of beach from standing', c => straight(T, c, {kind: 'Sand', done: s => s.x >= 40}).t], ['boost km/h', c => c.BoostSpeed*3.6], ['m/s reached with boost on grass (the map jumps need 14 to 20)', boosted]]) console.log(`  ${['new', 'today', 'full'].map(g => n2(f(carWith(d, name, garage(g))))).join(' ')}  ${what}`);
