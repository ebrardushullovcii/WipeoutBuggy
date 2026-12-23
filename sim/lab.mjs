// Test bench report: what each tower upgrade, weapon level and effect adds. Use: node sim/lab.mjs [towers|weapons|effects] [runs]
import { load } from './load.mjs'; import { runAll } from './pool.mjs';
const d = load(), what = process.argv[2] ?? 'all', N = +process.argv[3] || 6, jobs = [], at = {}, towers = d.towers.filter(t => process.env.TOWERS ? process.env.TOWERS === 'all' || process.env.TOWERS.split(',').includes(t.Name) : t.Ready); // TOWERS=all or a list also tests towers that aren't Ready. TOUGH=12 gives surfers more health, so that good early tiers don't run out of surfers
const ask = (key, o) => { at[key] = jobs.length; for (let i = 0; i < N; i++) jobs.push({bench: true, seed: 11 + i*17, ...o}); };
const waveFor = tier => tier <= 3 ? 6 : 13;
// Most tower tests leave the car out, because it pulls surfers away. Upgrades that work through the car keep it.
const withCar = (t, p) => t === 'GiantFan' && p === 'b' || ['Decoy', 'RampTower', 'Lighthouse', 'LifeguardPost', 'Whirlpool'].includes(t), boss = (t, p) => t === 'WaterCannon' && p === 'b' || t === 'Freezer' && p === 'b';
const scene = (t, p, w) => ({wave: w, tough: +process.env.TOUGH || undefined, parked: !withCar(t, p), boss: w === 13 && boss(t, p) ? 'BoardGiant' : undefined, tower: t}), id = (t, p, k, w) => [t, p, k, w].join();
if (what !== 'weapons' && what !== 'effects') for (const t of towers) for (const p of ['a', 'b']) for (const w of [6, 13]) {
  ask(id(t.Name, p, 'none', w), {...scene(t.Name, p, w), tower: undefined}); ask(id(t.Name, p, 0, w), scene(t.Name, p, w));
  if (w === 13 && (t.Name === 'LightningTower' || t.Name === 'Freezer') && p === 'b') for (let k = 4; k <= 6; k++) ask(id(t.Name, p, k, 'car'), {...scene(t.Name, p, w), parked: false, [p]: k});
  for (let k = w === 6 ? 1 : 3; k <= (w === 6 ? 3 : 6); k++) ask(id(t.Name, p, k, w), {...scene(t.Name, p, w), [p]: k});
}
if (what === 'weapons' || what === 'all') for (const w of d.weapons) for (const l of d.weapon_levels.filter(l => l.Weapon === w.Name)) for (const wv of [6, 13]) ask(w.Name+l.Level+wv, {wave: wv, team: false, props: w.Pattern === 'Link', weapons: {[w.Name]: l.Level}});
if (what === 'effects' || what === 'all') { const W = {PersonalWave: 4, SharkPack: 3, CoconutMortar: 3, BeachBall: 3}; ask('fx0', {wave: 13, team: false, weapons: W}); for (const e of d.effects) for (let l = 1; l <= 3; l++) ask('fx'+e.Name+l, {wave: 13, team: false, weapons: W, effects: {[e.Name]: l}}); ask('fxhurt', {wave: 13, team: false, weapons: W, hurt: true}); for (let l = 1; l <= 3; l++) ask('fxLastStandHurt'+l, {wave: 13, team: false, weapons: W, hurt: true, effects: {LastStand: l}}); }
const t0 = Date.now(), res = await runAll(jobs), v = k => { const s = res.slice(at[k], at[k]+N); return s.reduce((a, b) => a+b, 0)/N; };
const f = (x, n = 7) => String(Math.round(x)).padStart(n);
if (what !== 'weapons' && what !== 'effects') {
  console.log('Damage per second the whole team gains, and in brackets the gain for each 100 XP. Tiers 1 to 3 at wave 6, tiers 4 to 6 at wave 13.');
  for (const t of towers) { console.log('\n' + t.DisplayName);
    for (const [p, P] of [['a', t.PathA], ['b', t.PathB]]) { const V = (k, w) => v(id(t.Name, p, k, w)), car = () => at[id(t.Name, p, 5, 'car')] === undefined ? '' : `  with the car: T5 ${f(V(5, 'car') - V(4, 'car'))} T6 ${f(V(6, 'car') - V(5, 'car'))}`, gain = (x, c) => `${f(x, 5)} (${(x/c*100).toFixed(0).padStart(3)})`, cost = k => d.tower_upgrades.find(u => u.Tower === t.Name && u.Path === P && u.Tier === k).XpCost;
      console.log(`  ${P.padEnd(10)} build ${gain(V(0, 6) - V('none', 6), t.BuildXp)}` + [1, 2, 3].map(k => ` T${k} ${gain(V(k, 6) - V(k-1, 6), cost(k))}`).join('') + [4, 5, 6].map(k => ` T${k} ${gain(V(k, 13) - V(k-1, 13), cost(k))}`).join('') + `  whole tower at wave 13 ${f(V(6, 13) - V('none', 13))}${car()}`); } }
}
if (at.PersonalWave16 !== undefined) { console.log('\nWeapon alone, damage per second at wave 6 | 13, level 1 to 5'); for (const w of d.weapons) { const L = d.weapon_levels.filter(l => l.Weapon === w.Name); console.log('  ' + w.DisplayName.padEnd(22) + L.map(l => f(v(w.Name+l.Level+6), 5)).join('') + '  |' + L.map(l => f(v(w.Name+l.Level+13), 6)).join('')); } }
if (at.fx0 !== undefined) { const b = v('fx0'); console.log(`\nEffects with four weapons, change against ${f(b, 0)} damage per second, level 1 to 3`); for (const e of d.effects) console.log('  ' + e.DisplayName.padEnd(18) + [1, 2, 3].map(l => ((v('fx'+e.Name+l)/b-1)*100).toFixed(0).padStart(5) + '%').join('')); console.log('  Last stand at 35% health' + [1, 2, 3].map(l => ((v('fxLastStandHurt'+l)/v('fxhurt')-1)*100).toFixed(0).padStart(5) + '%').join('')); }
console.log(`\n${jobs.length} tests in ${((Date.now()-t0)/1000).toFixed(0)}s`);
