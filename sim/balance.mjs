// Plays the round with every kind of player and says which goals from docs/balance-goals.md it meets.
// Use: node sim/balance.mjs [rounds each] [Easy,Medium,Hard] [kinds, with commas] [new,today,full]
// MAP=Redwater plays another map. WAVES=1 also prints every wave. TRY=file.csv plays with other numbers (Table,Row,Column,New), for a before and after. HEALTH=1.2 gives everybody more health.
import { runAll } from './pool.mjs'; import { KINDS } from './kinds.mjs'; import fs from 'node:fs';
const number = v => v === '' || isNaN(v) ? v : +v, TRY = process.env.TRY && fs.readFileSync(process.env.TRY, 'utf8').trim().split(/\r?\n/).filter(l => l && l[0] !== '#'), head = TRY?.shift().split(','), at = n => head.indexOf(n);
const tweak = TRY?.map(l => l.split(',')).map(c => [c[at('Table')], c[at('Row')], c[at('Column')], number(c[at('New')])]);
const [N0, diffs, kinds, garages] = process.argv.slice(2), N = +N0 || 24, D = (diffs || 'Easy,Medium,Hard').split(','), K = kinds ? kinds.split(',') : Object.keys(KINDS), G = (garages || 'new,today').split(',');
// How many rounds each kind should win, in percent. [from, to]
export const WINS = {
  'new Easy': {beginner: [80, 97], average: [90, 100], drives: [10, 50], rams: [0, 5], builds: [0, 20]},
  'new Medium': {beginner: [15, 40], average: [50, 70], good: [75, 92], drives: [0, 15], rams: [0, 0], builds: [0, 5]},
  'new Hard': {beginner: [0, 10], average: [10, 30], good: [35, 60], drives: [0, 5], rams: [0, 0], builds: [0, 0]},
  'today Medium': {beginner: [35, 60], average: [70, 85], good: [88, 98], drives: [5, 25], rams: [0, 0], builds: [0, 5]},
  'today Hard': {beginner: [5, 20], average: [35, 55], good: [60, 80], drives: [0, 10], rams: [0, 0], builds: [0, 0]},
};
const jobs = [], key = [], seed0 = +(process.env.SEED ?? 4000);
for (const garage of G) for (const difficulty of D) for (const k of K) for (let s = 0; s < N; s++) { const {name, ...o} = KINDS[k]; jobs.push({garage, difficulty, ...(tweak ? {tweak} : {}), seed: seed0 + s*17, ...(process.env.HEALTH ? {healthMult: +process.env.HEALTH} : {}), ...o}); key.push([garage, difficulty, k]); }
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
