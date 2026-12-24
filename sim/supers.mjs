// How much better is a merged weapon than the two finished weapons it replaces? Both sides carry the effect it needs, and nothing merges by itself.
// Three tests: a crowd that never runs out, one boss, and whole rounds on Hard from wave 11 on. The rounds run out of surfers, so numbers are lower there.
// ROAM=1 lets surfers leave the roads in the whole rounds, with the tower ranges from docs/enemies-off-road.
// Use: node sim/supers.mjs [runs] [rounds, 0 leaves them out] [Tsunami,Kraken]
import { load } from './load.mjs'; import { runAll } from './pool.mjs'; import { wide } from './roam-run.mjs';
const d = load(), N = +process.argv[2] || 12, M = +(process.argv[3] ?? 12), only = process.argv[4]?.split(','), list = d.super_weapons.filter(s => !only || only.includes(s.Name)), parts = s => [s.Weapon1, s.Weapon2], S = ['car', 'mixed'];
const jobs = list.flatMap(s => { const effects = {[s.EffectNeeded]: s.EffectLevelNeeded}, two = Object.fromEntries(parts(s).map(w => [w, 5])), one = {[s.Name]: 1}, towers = s.Weapon1 === 'LightningLink';
  return [...['crowd', 'boss'].flatMap(scene => [two, one].flatMap(weapons => Array.from({length: N}, (_, i) => ({duel: true, scene, weapons, effects, towers, seed: 40 + i*13})))),
    ...[two, one].flatMap(weapons => S.flatMap(style => Array.from({length: M}, (_, i) => ({...(process.env.ROAM ? wide() : {}), difficulty: 'Hard', style, skill: 0.6, garage: 'today', seed: 700 + i*7, noMerge: true, brain: {weapons: ['PersonalWave'].filter(w => !parts(s).includes(w)), ban: []}, startEffects: effects, give: {wave: 11, drop: one === weapons ? parts(s) : [], weapons}}))))]; });
const res = await runAll(jobs), avg = l => l.reduce((a, b) => a + b, 0)/(l.length || 1), size = 4*N + 4*M, x = (a, b) => ('×' + (b/(a || 1)).toFixed(1)).padStart(6);
const dps = (l, names) => l.reduce((q, r) => q + names.reduce((p, n) => p + (r.stats.by[n] ?? 0), 0), 0) / l.reduce((q, r) => q + r.stats.waves.filter(w => w.n >= 11).reduce((p, w) => p + w.sec, 0), 0);
console.log('Damage per second: two finished weapons, merged, and how many times as much' + (M ? '. Then whole rounds, and wins with each' : ''));
list.forEach((s, k) => { const at = k*size, part = (i, n = N) => res.slice(at + i*n, at + (i+1)*n), c2 = avg(part(0)), c1 = avg(part(1)), b2 = avg(part(2)), b1 = avg(part(3)); let more = '';
  if (M) { const r2 = res.slice(at + 4*N, at + 4*N + 2*M).filter(r => r.wave >= 11), r1 = res.slice(at + 4*N + 2*M, at + size).filter(r => r.wave >= 11), a = dps(r2, parts(s)), b = dps(r1, [s.Name]), w = l => (l.filter(r => r.won).length/(l.length || 1)*100).toFixed(0) + '%'; more = `   rounds ${a.toFixed(0).padStart(5)} ${b.toFixed(0).padStart(5)} ${x(a, b)}   ${w(r2)} ${w(r1)}`; }
  console.log(`${s.DisplayName.padEnd(18)} crowd ${c2.toFixed(0).padStart(6)} ${c1.toFixed(0).padStart(6)} ${x(c2, c1)}   boss ${b2.toFixed(0).padStart(5)} ${b1.toFixed(0).padStart(6)} ${x(b2, b1)}${more}`); });
