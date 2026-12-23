// Plays the round with every kind of player and says which goals from docs/balance-goals.md it meets.
// Use: node sim/balance.mjs [rounds each] [Easy,Medium,Hard] [kinds, with commas] [new,today,full]
// MAP=Redwater plays another map. WAVES=1 also prints every wave. TRY=file.csv plays with other numbers (Table,Row,Column,New), and TRY=data/balance_before.csv the ones from before the balancing. HEALTH=1.2 gives everybody more health. Waves come by themselves as rules.csv says. NONSTOP=6/15 tries 6 seconds between two and 15% that may be left, and NONSTOP=off is a break with free repairs. DUSTIN=off leaves the XP vacuum out, and DUSTIN=1 gives him all of the faded XP.
import { runAll } from './pool.mjs'; import { KINDS } from './kinds.mjs'; import { changes } from './balance-changes.mjs';
const tweak = changes(process.env.TRY);
const [N0, diffs, kinds, garages] = process.argv.slice(2), N = +N0 || 24, D = (diffs || 'Easy,Medium,Hard').split(','), K = kinds ? kinds.split(',') : Object.keys(KINDS), G = (garages || 'new,today').split(',');
// How many rounds each kind should win, in percent. [from, to]
export const WINS = {
  'new Easy': {beginner: [55, 90], average: [85, 100], carfan: [80, 100], builder: [80, 100]},
  'new Medium': {beginner: [10, 35], average: [55, 75], carfan: [45, 75], builder: [45, 75], good: [70, 90], drives: [0, 15], rams: [0, 0], builds: [0, 5]},
  'new Hard': {beginner: [0, 10], average: [20, 40], good: [30, 55], drives: [0, 5], rams: [0, 0], builds: [0, 0]},
  'today Medium': {beginner: [15, 45], average: [55, 80], good: [75, 95], rams: [0, 0], builds: [0, 5]},
  'today Hard': {average: [25, 50], good: [40, 65], rams: [0, 0]},
  'full Medium': {average: [65, 90], good: [80, 98], rams: [0, 0]},
  'full Hard': {average: [35, 60], good: [50, 75], rams: [0, 0]},
};
const nonstop = process.env.NONSTOP === 'off' ? false : process.env.NONSTOP && (([rest, left]) => ({rest, left: (left ?? 0)/100}))(process.env.NONSTOP.split('/').map(Number)), dustin = process.env.DUSTIN === 'off' ? false : process.env.DUSTIN && {share: +process.env.DUSTIN};
const jobs = [], key = [], seed0 = +(process.env.SEED ?? 4000);
for (const garage of G) for (const difficulty of D) for (const k of K) for (let s = 0; s < N; s++) { const {name, ...o} = KINDS[k]; jobs.push({garage, difficulty, ...(tweak ? {tweak} : {}), ...(nonstop !== undefined && nonstop !== '' ? {nonstop} : {}), ...(dustin !== undefined && dustin !== '' ? {dustin} : {}), seed: seed0 + s*17, ...(process.env.HEALTH ? {healthMult: +process.env.HEALTH} : {}), ...o}); key.push([garage, difficulty, k]); }
const t0 = Date.now(), res = await runAll(jobs, +(process.env.WORKERS ?? 4)), rows = Object.groupBy(res.map((r, i) => ({r, k: key[i].join(' ')})), x => x.k), mean = (l, f) => l.reduce((q, x) => q + f(x), 0)/(l.length || 1);
// Averages per round, the biggest first
const who = (W, f) => { const q = {}; for (const w of W) for (const [k, v] of Object.entries(f(w))) q[k] = (q[k] ?? 0) + v/W.length; return Object.entries(q).sort((a, b) => b[1] - a[1]).slice(0, 5).map(([k, v]) => `${k} ${v.toFixed(0)}`).join(', ') || 'nobody'; };
console.log(`${'car, difficulty, player'.padEnd(26)}  won  goal     lost in wave (tank/car)                 tank left  ram  car does`);
for (const [k, l0] of Object.entries(rows)) {
  const R = l0.map(x => x.r), [g, d, p] = k.split(' '), win = mean(R, r => r.won)*100, goal = WINS[`${g} ${d}`]?.[p], lost = {}; for (const r of R) if (!r.won) { const w = lost[r.wave] ??= {tank: 0, car: 0, stuck: 0}; w[r.over]++; }
  const off = goal && (win < goal[0] - 100/Math.sqrt(N)*0.5 ? ' too hard' : win > goal[1] + 100/Math.sqrt(N)*0.5 ? ' too easy' : ''), left = R.filter(r => r.won).map(r => r.tank/10).sort((a, b) => a - b), all = r => r.stats.car + r.stats.tower || 1;
  console.log(`${k.padEnd(26)} ${win.toFixed(0).padStart(3)}%  ${(goal ? goal.join('-') : '').padEnd(7)}  ${Object.entries(lost).map(([w, c]) => `${w}:${c.tank}/${c.car}${c.stuck ? '/stuck ' + c.stuck : ''}`).join(' ').padEnd(38)}  ${left.length ? left[left.length >> 1].toFixed(0).padStart(3) + '%' : '   -'}  ${(mean(R, r => (r.stats.by.Ram ?? 0)/all(r))*100).toFixed(1).padStart(5)}%  ${(mean(R, r => r.stats.car/all(r))*100).toFixed(0).padStart(3)}%${off ? '  ' + off : ''}`);
  if (process.env.WAVES) for (let n = 1; n <= 15; n++) { const W = R.flatMap(r => r.stats.waves.filter(w => w.n === n)); if (!W.length) break; const m = f => mean(W, f);
    console.log(`     wave ${String(n).padStart(2)}  ${String(W.length).padStart(3)} played  ${m(w => w.sec).toFixed(0).padStart(3)} s  tank ${(m(w => w.tank)/10).toFixed(0).padStart(3)}%, touched in ${(mean(W, w => w.tankLost > 1)*100).toFixed(0).padStart(3)}%  car -${m(w => w.carHits).toFixed(0).padStart(3)}, worst ${Math.max(...W.map(w => w.carHits)).toFixed(0).padStart(3)}  rams ${(m(w => (w.ram ?? 0)/(w.car + w.tower || 1))*100).toFixed(0).padStart(2)}%  car does ${(m(w => w.car/(w.car + w.tower || 1))*100).toFixed(0).padStart(3)}%  most at once ${m(w => w.peak).toFixed(0).padStart(3)}  XP ${m(w => w.xp).toFixed(0).padStart(4)}, unspent ${m(w => w.purse ?? 0).toFixed(0).padStart(4)}  towers ${m(w => w.towers).toFixed(1)}, best tier ${m(w => w.top).toFixed(1)}\n              tank lost to ${who(W, w => w.tankBy)}  |  car to ${who(W, w => w.hurtBy)}`); }
}
console.log(`${jobs.length} rounds in ${((Date.now() - t0)/1000).toFixed(0)} s`);
