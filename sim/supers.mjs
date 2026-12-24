// Is a super weapon better than the two weapons it replaces? Damage per second from wave 11 on, in whole rounds on Hard.
// Use: node sim/supers.mjs [rounds each]
import { load } from './load.mjs'; import { runAll } from './pool.mjs';
const d = load(), N = +process.argv[2] || 24, jobs = [];
const parts = s => [s.Weapon1, s.Weapon2], add = give => { for (let i = 0; i < N; i++) jobs.push({difficulty: 'Hard', style: 'tower', skill: 0.6, seed: 700 + i*7, brain: {weapons: ['PersonalWave']}, give: {wave: 11, ...give}}); };
for (const s of d.super_weapons) { add({weapons: Object.fromEntries(parts(s).map(w => [w, 5]))}); add({drop: parts(s), weapons: {[s.Name]: 1}}); }
const res = await runAll(jobs), sum = (l, f) => l.reduce((a, x) => a + f(x), 0);
d.super_weapons.forEach((s, k) => {
  const dps = (at, names) => { const R = res.slice(at, at + N).filter(r => r.wave >= 11); return sum(R, r => sum(names, n => r.stats.by[n] ?? 0)) / sum(R, r => sum(r.stats.waves.filter(w => w.n >= 11), w => w.sec)); };
  const two = dps(k*2*N, parts(s)), one = dps((k*2+1)*N, [s.Name]);
  console.log(`${s.DisplayName.padEnd(18)} two maxed weapons ${two.toFixed(0).padStart(5)}  super weapon ${one.toFixed(0).padStart(5)}  ×${(one/two).toFixed(1)}${s.Ready ? '  can be reached now' : ''}`);
});
