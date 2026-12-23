// Win rates and a wave-by-wave table.
// Use: node sim/rounds.mjs [rounds each] [Easy,Medium,Hard] [Normal|Playtest] [table] [skill 0 to 1]
import {runAll} from './pool.mjs';
const [N0, diffs = 'Easy,Medium,Hard', mode = 'Normal', table, skill = '0.5'] = process.argv.slice(2), N = +N0 || 12, t0 = Date.now(), jobs = [], key = [];
// The first playtest has no loot and only two towers. TIERS=0 also takes away tower upgrades.
const playtest = mode === 'Playtest' ? {chests: false, brain: {types: {WaterCannon: 1, Freezer: 1}, maxTierAll: process.env.TIERS ? +process.env.TIERS : undefined}} : {};
for (const difficulty of diffs.split(',')) for (const style of ['car', 'mixed', 'tower']) for (let s = 0; s < N; s++) { jobs.push({difficulty, style, seed: s*7+1, mode, skill: +skill, ...playtest}); key.push(difficulty.padEnd(7) + style); }
const res = await runAll(jobs), groups = Object.groupBy(res.map((r, i) => ({r, k: key[i]})), x => x.k);
for (const [k, l] of Object.entries(groups)) {
  const R = l.map(x => x.r), a = f => R.reduce((q, r) => q + f(r), 0)/R.length, lost = {}; for (const r of R) if (!r.won) { const w = `wave ${r.wave} ${r.over}`; lost[w] = (lost[w] || 0) + 1; }
  const S = f => a(r => f(r.stats));
  console.log(`${k.padEnd(13)} win ${(a(r => r.won)*100).toFixed(0).padStart(3)}%  ${a(r => r.minutes).toFixed(1)} min  buggy does ${(S(s => s.car/(s.car+s.tower))*100).toFixed(0)}% of damage  tank ${a(r => r.tank).toFixed(0)}  chests ${S(s => s.chests).toFixed(0)}/${S(s => s.chestsSeen).toFixed(0)}  upgrades paid ${S(s => s.paid).toFixed(1)} free ${S(s => s.free).toFixed(1)}  repairs ${S(s => s.repairs).toFixed(1)}  knocked out ${S(s => s.knocked).toFixed(1)}  XP kills ${S(s => s.xpKill).toFixed(0)} drops ${S(s => s.xpDrop).toFixed(0)} missed ${S(s => s.xpLost).toFixed(0)} unspent ${a(r => r.xp).toFixed(0)}`, Object.keys(lost).length ? 'lost: ' + Object.entries(lost).map(([w, n]) => `${w} x${n}`).join(', ') : '');
  if (table) for (let n = 1; n <= 15; n++) { const W = R.flatMap(r => r.stats.waves.filter(w => w.n === n)); if (!W.length) break; const b = (f, n = 0) => (W.reduce((q, w) => q + f(w), 0)/W.length).toFixed(n); console.log(`   wave ${String(n).padStart(2)}  rounds ${W.length}  ${b(w => w.sec)} s  tank -${b(w => w.tankLost)}  buggy hits ${b(w => w.carHits)}  XP ${b(w => w.xp)}  damage buggy ${b(w => w.car)} towers ${b(w => w.tower)}  most on screen ${b(w => w.peak)}  towers ${b(w => w.towers, 1)}  best tier ${b(w => w.top, 1)}`); }
}
console.log(`${jobs.length} rounds in ${((Date.now()-t0)/1000).toFixed(0)} s`);
