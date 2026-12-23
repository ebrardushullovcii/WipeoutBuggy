// The 5-wave version: is it easy to win, and does the tank get hit? Use: node sim/playtest.mjs [rounds each]
import { runAll } from './pool.mjs';
const N = +process.argv[2] || 40, jobs = [], rows = [];
for (const [difficulty, skill, who] of [['Easy', 0.2, 'new player'], ['Medium', 0.2, 'new player'], ['Medium', 0.5, 'average'], ['Medium', 0.85, 'good player'], ['Hard', 0.5, 'average']]) for (const style of ['car', 'mixed', 'tower']) {
  rows.push(`${difficulty}, ${who}, ${style}`); for (let i = 0; i < N; i++) jobs.push({difficulty, style, skill, seed: 300 + i*11, mode: 'Playtest', chests: false, brain: {types: {WaterCannon: 1, Freezer: 1}}});
}
const res = await runAll(jobs);
rows.forEach((name, k) => {
  const R = res.slice(k*N, (k+1)*N), share = f => (R.filter(f).length/N*100).toFixed(0).padStart(3) + '%', lost = (r, a, b) => r.stats.waves.filter(w => w.n >= a && w.n <= b).reduce((s, w) => s + w.tankLost, 0), tank = R.map(r => r.tank).sort((a, b) => a - b);
  const secs = [1, 2, 3, 4, 5].map(n => { const W = R.flatMap(r => r.stats.waves.filter(w => w.n === n)); return (W.reduce((a, w) => a + w.sec, 0)/W.length).toFixed(0); });
  console.log(`${name.padEnd(28)} win ${share(r => r.won)}  tank hit in waves 1 to 4 ${share(r => lost(r, 1, 4) > 0)}, in wave 5 ${share(r => lost(r, 5, 5) > 0)}  tank at the end: typical ${tank[N >> 1].toFixed(0)}, bad round ${tank[N >> 2].toFixed(0)}  seconds per wave ${secs.join(', ')}`);
});
