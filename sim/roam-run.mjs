// Compares ways of walking and new numbers over whole rounds. Use: import {compare} and give it variants.
import fs from 'node:fs'; import path from 'node:path'; import { runAll } from './pool.mjs';
// Free walking with the wider tower ranges that go with it. Only for tests, the ranges aren't in data/ yet.
export const wide = (share = 0.75) => ({roam: {share}, tweak: fs.readFileSync(path.join(import.meta.dirname, '../docs/enemies-off-road/new-tower-numbers.csv'), 'utf8').trim().split('\n').slice(1).map(l => l.split(',')).map(c => ['tower_stats', c[0], 'Value', +c[7]])});
export async function compare(variants, {maps = ['Coast'], diffs = ['Medium', 'Hard'], styles = ['car', 'mixed', 'tower'], N = 40, garage = 'today', ready = '15', by = false, quiet = false} = {}) {
  const jobs = [], key = [];
  for (const [name, o] of Object.entries(variants)) for (const map of maps) for (const difficulty of diffs) for (const style of styles) for (let s = 0; s < N; s++) { jobs.push({map, difficulty, style, garage, ready, seed: 500 + s*13, ...o}); key.push([name, map, difficulty, style]); }
  const res = await runAll(jobs, +(process.env.WORKERS ?? 4)), out = {}; const group = f => Object.groupBy(res.map((r, i) => ({r, k: key[i]})), x => f(x.k));
  const show = (g) => { for (const [k, l] of Object.entries(g)) { const R = l.map(x => x.r), a = f => R.reduce((q, r) => q + f(r), 0)/R.length, c = R.filter(r => r.over === 'car').length, t = R.filter(r => r.over === 'tank').length;
    out[k] = {win: a(r => r.won)*100, tank: a(r => r.tank), share: a(r => r.stats.car/(r.stats.car + r.stats.tower))*100, carHits: a(r => r.stats.carHits/r.minutes)};
    if (!quiet) console.log(`${k.padEnd(44)} win ${out[k].win.toFixed(0).padStart(3)}%  lost car ${(c/R.length*100).toFixed(0).padStart(2)} tank ${(t/R.length*100).toFixed(0).padStart(2)}  waves ${a(r => r.wave - (r.over ? 1 : 0)).toFixed(1)}  tank left ${out[k].tank.toFixed(0).padStart(4)}  buggy ${out[k].share.toFixed(0)}%  car hits/min ${out[k].carHits.toFixed(0)}  ko ${a(r => r.stats.knocked).toFixed(1)}  ${a(r => r.minutes).toFixed(0)} min  peak ${Math.max(...R.flatMap(r => r.stats.waves.map(w => w.peak)))}`); } };
  show(group(k => k[0] + ' | ' + k.slice(1, 3).join(' '))); if (by) show(group(k => k.join(' | '))); return out;
}
export const results = (R) => R;
