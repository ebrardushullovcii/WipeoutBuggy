// Is each weapon worth picking, and who gets which super weapon? Players pick freely in whole rounds, and rounds with a weapon are compared with rounds without it.
// Use: READY=11 node sim/picks.mjs [rounds per way of playing] [Hard] [follows the hints: Any or None]. READY=15 uses all fifteen, see pool.mjs.
import { load } from './load.mjs'; import { runAll, SETS } from './pool.mjs';
const [N0, difficulty = 'Hard', aim = 'None'] = process.argv.slice(2), N = +N0 || 60, d = load(), STY = ['car', 'mixed', 'tower'], ready = process.env.READY ?? '11', names = new Set(SETS[ready] ?? ready.split(',')), seed0 = +(process.env.SEED ?? 1);
const t0 = Date.now(), jobs = STY.flatMap(style => Array.from({length: N}, (_, i) => ({difficulty, style, ready, garage: process.env.CAR ?? 'today', car: process.env.RIDE, seed: seed0*10000 + i*7, brain: {aim: aim === 'None' ? undefined : aim}})));
const res = await runAll(jobs), pct = x => String(Math.round(x*100)).padStart(3) + '%', win = l => l.filter(r => r.won).length/(l.length || 1), waves = l => l.reduce((q, r) => q + r.wave - (r.over ? 1 : 0), 0)/(l.length || 1);
console.log(`READY=${ready} ${difficulty}, ${aim === 'None' ? 'picks freely' : 'follows the hints'}: win ${pct(win(res))} (buggy ${pct(win(res.slice(0, N)))} mixed ${pct(win(res.slice(N, 2*N)))} tower ${pct(win(res.slice(2*N)))}), ${res.length} rounds in ${((Date.now()-t0)/1000).toFixed(0)} s`);
// Rounds that got past wave 7, so that early losses don't count against every weapon.
const late = res.filter(r => r.stats.waves.length >= 8), at8 = r => r.stats.waves[7].own, parts = new Map(d.super_weapons.flatMap(s => [[s.Weapon1, s.Name], [s.Weapon2, s.Name]]));
const rows = d.weapons.filter(w => w.Kind === 'Weapon' && names.has(w.Name)).map(w => {
  const yes = late.filter(r => at8(r)[w.Name] || at8(r)[parts.get(w.Name)]), no = late.filter(r => !yes.includes(r)), p = win(yes), q = win(no), se = Math.sqrt(p*(1-p)/(yes.length || 1) + q*(1-q)/(no.length || 1));
  // Damage per level and second, only while it is still this weapon
  let dmg = 0, own = 0, all = 0; for (const r of late) { dmg += r.stats.by[w.Name] ?? 0; for (const v of r.stats.waves) { const l = v.own[w.Name]; if (l) own += v.sec; } all += r.stats.car; }
  return {n: w.DisplayName, have: yes.length/late.length, d: p - q, se, w: waves(yes) - waves(no), dps: dmg/(own || 1), share: dmg/all, only: !no.length};
}).sort((a, b) => b.d - a.d);
for (const r of rows) console.log(`  ${r.n.padEnd(20)} owned by wave 8 in ${pct(r.have)}  ${r.only ? 'always owned'.padEnd(24) : `win ${(r.d*100 >= 0 ? '+' : '') + (r.d*100).toFixed(0)} ±${(r.se*100).toFixed(0)} points`.padEnd(24)}  ${r.dps.toFixed(0).padStart(4)} damage a second while owned  ${pct(r.share)} of the car's damage`);
for (const [k, style] of STY.entries()) { const l = res.slice(k*N, (k+1)*N), got = s => l.filter(r => r.weapons[s.Name] || r.stats.waves.some(w => w.own[s.Name])), first = l.map(r => r.stats.waves.find(w => w.supers)?.n).filter(Boolean).sort((a, b) => a - b);
  console.log(`  ${style.padEnd(6)} any super weapon ${pct(first.length/N)}, one besides Tsunami ${pct(l.filter(r => d.super_weapons.some(s => s.Name !== 'Tsunami' && (r.weapons[s.Name] || r.stats.waves.some(w => w.own[s.Name])))).length/N)}, two or more ${pct(l.filter(r => (r.stats.waves.at(-1)?.supers ?? 0) > 1).length/N)}, usually by wave ${first[first.length >> 1] ?? '-'}:  ${d.super_weapons.filter(s => names.has(s.Name)).map(s => `${s.DisplayName} ${pct(got(s).length/N)}`).join('  ')}`); }
