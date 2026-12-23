// Win rates of a car as it gets better. Use: node sim/cars.mjs [rounds each] [Buggy] [new,today,full] [Easy,Medium,Hard] [Normal|Playtest] [skill 0 to 1]
// Levels can also be written as engine-suspension-tires-armor, like 10-0-0-0.
import { runAll } from './pool.mjs';
const [N0, car = 'Buggy', cars = 'new,today,full', diffs = 'Easy,Medium,Hard', mode = 'Normal', skill = '0.5'] = process.argv.slice(2), N = +N0 || 40, t0 = Date.now(), jobs = [], rows = [], STY = ['car', 'mixed', 'tower'];
const playtest = mode === 'Playtest' ? {chests: false, brain: {types: {WaterCannon: 1, Freezer: 1}}} : {};
for (const difficulty of diffs.split(',')) for (const garage of cars.split(',')) { rows.push({difficulty, garage}); for (const style of STY) for (let s = 0; s < N; s++) jobs.push({difficulty, style, car, garage, mode, skill: +skill, seed: 5000 + s*13, ...playtest}); }
const res = await runAll(jobs), pct = x => String(Math.round(x*100)).padStart(3) + '%';
rows.forEach((r, k) => {
  const all = res.slice(k*3*N, (k+1)*3*N), a = (l, f) => l.reduce((q, x) => q + f(x), 0)/l.length, win = l => a(l, x => x.won), S = f => a(all, x => f(x.stats)), drove = S(s => s.drove), last = mode === 'Playtest' ? 5 : 15;
  console.log(`${car} ${r.garage.padEnd(11)} ${r.difficulty.padEnd(7)} win ${pct(win(all))}  buggy ${pct(win(all.slice(0, N)))} mixed ${pct(win(all.slice(N, 2*N)))} tower ${pct(win(all.slice(2*N)))}  wrecked ${pct(a(all, x => x.over === 'car'))} tank lost ${pct(a(all, x => x.over === 'tank'))}  waves ${a(all, x => x.wave - (x.over ? 1 : 0)).toFixed(1)}  tank ${a(all, x => x.tank).toFixed(0)}  tank hit in last wave ${pct(a(all, x => (x.stats.waves[last-1]?.tankLost ?? 1) > 0))}  car does ${pct(S(s => s.car/(s.car + s.tower)))}  repairs ${S(s => s.repairs).toFixed(1)}  ${(S(s => s.speed)/drove).toFixed(1)} m/s  sand ${pct(S(s => (s.on.Sand ?? 0) + (s.on.Mud ?? 0) + (s.on.Water ?? 0))/drove)} grass ${pct(S(s => s.on.Grass ?? 0)/drove)}`);
});
console.log(`${jobs.length} rounds in ${((Date.now()-t0)/1000).toFixed(0)} s`);
