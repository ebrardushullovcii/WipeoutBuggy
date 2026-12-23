// node sim/merges-run.mjs [rounds per style]
// How often do players get a merge with 15 effects, with 20, and with 20 and second keys?
import { load } from './load.mjs'; import { runAll } from './pool.mjs';
const N = +process.argv[2] || 50, NEW = ['WetSocks', 'Grudge', 'ShowOff', 'Snacks', 'CactusHug'];
const keys = Object.entries({FireTornado: 'BigTank', Pinball: 'Lucky', DanceFloor: 'LastStand', NuclearDucks: 'Armor', Tsunami: 'WetSocks', Kraken: 'Grudge', MeteorShower: 'ShowOff', FlamingoBlender: 'Snacks', CrabBombers: 'CactusHug'}).map(([a, b]) => ['super_weapons', a, 'Effect2', b]);
const cases = {'15 effects': {ban: NEW}, '20 effects': {tweak: keys.map(([t, n, c]) => [t, n, c, 'None'])}, '20 and second keys': {tweak: keys}}, jobs = [], at = [];
for (const [k, c] of Object.entries(cases)) for (const aim of [undefined, 'Any']) { at.push([k, aim ?? 'free', jobs.length]); for (const style of ['car', 'mixed', 'tower']) for (let i = 0; i < N; i++) jobs.push({difficulty: 'Medium', style, allWeapons: true, garage: 'today', seed: (+process.env.SEED || 150000) + i*11, tweak: c.tweak, brain: {aim, ban: c.ban}}); }
const res = await runAll(jobs), S = load().super_weapons.map(s => s.Name);
for (const [k, aim, a] of at) { const l = res.slice(a, a + 3*N).filter(r => r.won), had = r => S.filter(s => r.weapons[s]).length; console.log(k.padEnd(20), aim.padEnd(5), 'won rounds', l.length, ' at least one merge', (100*l.filter(r => had(r)).length/l.length).toFixed(0) + '%', ' merges per round', (l.reduce((q, r) => q + had(r), 0)/l.length).toFixed(2), ' different', new Set(l.flatMap(r => S.filter(s => r.weapons[s]))).size); }
