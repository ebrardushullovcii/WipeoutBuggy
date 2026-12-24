// Ranks every weapon and effect at once. Each simulated player gets three random weapons and two random effects, and a small calculation works out how many points of winning each one adds.
// Use: node sim/mixes.mjs [rounds, 4000 if you leave it out]. The guide is docs/random-mixes.md.
// MAP, CAR and WORKERS work as in the other checks. READY=now or READY=15 only ranks those weapons, otherwise all of them. DIFFICULTY=Medium, STYLES=car,mixed. SEED=2 plays other rounds.
// HEALTH=1.6 sets how tough enemies are, otherwise it finds a value where about half the rounds are won. RETEST=0 skips the second look on new seeds. ROAM=1 lets surfers leave the roads, once sim/roam-run.mjs is there.
import fs from 'node:fs'; import path from 'node:path'; import { load } from './load.mjs'; import { runAll, SETS } from './pool.mjs'; import { rng } from './game.mjs';
const env = process.env, N = process.argv[2] === undefined ? 4000 : +process.argv[2], d = load(), OUT = path.join(import.meta.dirname, 'out'), t0 = Date.now(), first = d.car[env.CARNAME ?? 'Buggy']?.StartingWeapon ?? 'PersonalWave';
if (!(N >= 200)) { console.error('Give at least 200 rounds, like: node sim/mixes.mjs 4000'); process.exit(1); }
const chosen = env.READY && env.READY !== 'now' ? new Set(SETS[env.READY] ?? env.READY.split(',')) : null, plays = w => !env.READY || (chosen ? chosen.has(w.Name) : w.Ready);
const W = d.weapons.filter(w => w.Kind === 'Weapon' && w.Name !== first && plays(w)).map(w => w.Name), E = d.effects.map(e => e.Name), STY = (env.STYLES ?? 'car,mixed,tower').split(','), title = Object.fromEntries([...d.weapons, ...d.effects].map(x => [x.Name, x.DisplayName]));
if (W.length < 4 || E.length < 3) { console.error('There are too few weapons to mix. Leave READY out, or name more of them.'); process.exit(1); }
const difficulty = env.DIFFICULTY ?? 'Hard', seed0 = (+env.SEED || 1)*10000000; let roam = {};
if (env.ROAM) try { roam = (await import('./roam-run.mjs')).wide(); } catch { console.error('ROAM=1 needs sim/roam-run.mjs, which is not here yet.'); process.exit(1); }

// ---------- playing ----------
const draw = (from, have, many, rand) => { const left = from.filter(x => !have.includes(x)), out = [...have]; while (out.length < many) out.push(left.splice(Math.floor(rand()*left.length), 1)[0]); return out; };
// The weapons arrive at level 3 in wave 6 and chests make them better. No other weapons are offered, so every mix stays what it is.
async function play(count, from, health, fixed = {}) {
  const mixes = Array.from({length: count}, (_, i) => { const rand = rng(seed0 + from + i*13); return {w: draw(W, fixed.w ?? [], 3, rand), e: draw(E, fixed.e ?? [], 2, rand), style: STY[i % STY.length]}; });
  const res = await runAll(mixes.map((m, i) => ({...roam, difficulty, style: m.style, skill: 0.5, seed: seed0 + 5000000 + from + i*7, allWeapons: true, brain: {weapons: [first, ...m.w]}, startEffects: Object.fromEntries(m.e.map(x => [x, 2])), give: {wave: 6, weapons: Object.fromEntries(m.w.map(x => [x, 3]))}, tweak: [...(roam.tweak ?? []), ['enemies', '*', 'Health', '*' + health]]})));
  return res.map((r, i) => ({...mixes[i], won: +!!r.won, wave: r.wave, over: r.over, odd: ![r.tank, r.minutes, r.xp, r.stats.car, r.stats.tower].every(Number.isFinite), did: r.stats.by, has: r.weapons}));
}

// ---------- the calculation: least squares, wins explained by the way of playing and the five items ----------
const mean = (l, f = x => x) => l.reduce((q, x) => q + f(x), 0)/(l.length || 1), items = [...W, ...E], at = Object.fromEntries(items.map((n, i) => [n, STY.length + i])), size = STY.length + items.length;
function invert(A) {
  const n = A.length, M = A.map((r, i) => [...r, ...r.map((_, j) => +(i === j))]);
  for (let c = 0; c < n; c++) { let p = c; for (let r = c + 1; r < n; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r; [M[c], M[p]] = [M[p], M[c]]; const v = M[c][c]; for (let k = 0; k < 2*n; k++) M[c][k] /= v; for (let r = 0; r < n; r++) if (r !== c && M[r][c]) { const f = M[r][c]; for (let k = c; k < 2*n; k++) M[r][k] -= f*M[c][k]; } }
  return M.map(r => r.slice(n));
}
function fit(rounds) {
  const A = Array.from({length: size}, () => Array(size).fill(0)), b = Array(size).fill(0), cols = r => [STY.indexOf(r.style), ...r.w.map(x => at[x]), ...r.e.map(x => at[x])];
  for (const r of rounds) { const c = cols(r); for (const i of c) { b[i] += r.won; for (const j of c) A[i][j]++; } }
  for (let i = STY.length; i < size; i++) A[i][i] += 1e-3; // everybody has three weapons and two effects, so only differences between items can be known
  const V = invert(A), x = V.map(row => row.reduce((q, v, j) => q + v*b[j], 0)), guess = r => cols(r).reduce((q, i) => q + x[i], 0), left = rounds.map(r => r.won - guess(r)), noise = left.reduce((q, v) => q + v*v, 0)/Math.max(1, rounds.length - size + 2), add = {}, err = {};
  for (const group of [W, E]) { const g = group.map(n => at[n]), m = mean(g, i => x[i]), all = mean(g, i => mean(g, j => V[i][j])); for (const n of group) { const i = at[n]; add[n] = x[i] - m; err[n] = Math.sqrt(noise*Math.max(0, V[i][i] - 2*mean(g, j => V[i][j]) + all)); } }
  return {add, err, guess, left, noise: Math.sqrt(noise)};
}

// ---------- printing ----------
const pts = x => (x >= 0 ? '+' : '−') + Math.abs(x*100).toFixed(0), pct = x => (x*100).toFixed(0) + '%', names = l => l.map(n => title[n]).join(', '), say = (s = '') => console.log(s), secs = () => ((Date.now() - t0)/1000).toFixed(0) + ' s';
const won = l => { const p = mean(l, r => r.won); return `${pct(p)} ±${(Math.sqrt(p*(1 - p)/l.length)*100).toFixed(0)}`; };

let health = +env.HEALTH || 0;
if (!health) { // walk towards a value where 45 to 65% are won
  let low = 0, high = 0; health = 1.6;
  for (let i = 0; i < 6; i++) { const p = mean(await play(90, 4000000 + i*2000, health), r => r.won); say(`Trying enemy health ×${health.toFixed(2)}: ${pct(p)} won`); if (p >= 0.45 && p <= 0.65) break; if (p > 0.65) low = health; else high = health; if (i < 5) health = +(low && high ? Math.sqrt(low*high) : p > 0.65 ? health*1.4 : health/1.4).toFixed(2); }
}
const settings = {map: env.MAP ?? 'Coast', difficulty, car: env.CAR ?? 'new', styles: STY.join(), roam: !!env.ROAM, ready: env.READY ?? 'all'};
say(`\n${N} rounds, ${difficulty}, ${settings.map}, car ${settings.car}, enemy health ×${health}${env.ROAM ? ', surfers leave the roads' : ''}`);
const rounds = await play(N, 0, health), f = fit(rounds), half = [0, 1].map(k => fit(rounds.filter((_, i) => Math.floor(i/STY.length) % 2 === k)));
const agree = l => { const a = l.map(n => half[0].add[n]), b = l.map(n => half[1].add[n]), top = a.reduce((q, v, i) => q + v*b[i], 0); return top/(Math.sqrt(mean(a, v => v*v)*mean(b, v => v*v))*l.length || 1); };
say(`${won(rounds)} won. ${secs()}`); if (mean(rounds, r => r.won) < 0.3 || mean(rounds, r => r.won) > 0.8) say('Too many or too few wins to see small differences. Set HEALTH higher or lower.');
const ways = STY.length > 1 ? STY.map(s => fit(rounds.filter(r => r.style === s))) : [];
for (const [what, group] of [['Weapons', W], ['Effects', E]]) {
  say(`\n${what}: points of winning against the average one. * = clearly more than luck. Both halves of the rounds agree by ${agree(group).toFixed(2)} (1 is perfect, below 0.5 play more rounds)`);
  for (const n of [...group].sort((a, b) => f.add[b] - f.add[a])) { const z = f.add[n]/f.err[n], off = ways.map((w, i) => [STY[i], w.add[n], (w.add[n] - f.add[n])/Math.hypot(w.err[n], f.err[n])]).filter(x => Math.abs(x[2]) > 3); say(`  ${title[n].padEnd(22)} ${pts(f.add[n]).padStart(4)} ±${(f.err[n]*100).toFixed(0)} ${Math.abs(z) > 3 ? '*' : ' '}${off.length ? '  depends on the player: ' + off.map(x => `${x[0]} ${pts(x[1])}`).join(', ') : ''}`); }
}

// ---------- pairs ----------
const pair = new Map(); rounds.forEach((r, i) => { const l = [...r.w, ...r.e]; for (let a = 0; a < 5; a++) for (let b = a + 1; b < 5; b++) { const k = [l[a], l[b]].sort().join('+'), p = pair.get(k) ?? pair.set(k, {sum: 0, n: 0}).get(k); p.sum += f.left[i]; p.n++; } });
const extra = k => { const p = pair.get(k); return p && {add: p.sum/p.n, err: f.noise/Math.sqrt(p.n), n: p.n}; }, recipes = d.super_weapons.filter(s => W.includes(s.Weapon1) && W.includes(s.Weapon2)).map(s => ({s, k: [s.Weapon1, s.Weapon2].sort().join('+')})).map(x => ({...x, x: extra(x.k)})).filter(x => x.x);
if (recipes.length) { say('\nWeapons that merge: points more than the two alone would explain. A merge should clearly pay off.'); for (const r of recipes.sort((a, b) => b.x.add - a.x.add)) say(`  ${r.s.DisplayName.padEnd(22)} ${pts(r.x.add).padStart(4)} ±${(r.x.err*100).toFixed(0)}`); const n = recipes.reduce((q, r) => q + r.x.n, 0); say(`  ${'All together'.padEnd(22)} ${pts(recipes.reduce((q, r) => q + r.x.add*r.x.n, 0)/n).padStart(4)} ±${(f.noise/Math.sqrt(n)*100).toFixed(0)}`); }
const known = new Set(recipes.map(r => r.k)), odd = [...pair.keys()].filter(k => !known.has(k)).map(k => ({k, ...extra(k)})).filter(x => Math.abs(x.add/x.err) > 3.3).sort((a, b) => Math.abs(b.add/b.err) - Math.abs(a.add/a.err)).slice(0, 3);

// ---------- a second look on new seeds, because whatever comes out on top was also lucky ----------
if (env.RETEST !== '0') {
  const by = g => [...g].sort((a, b) => f.add[b] - f.add[a]), sw = by(W), se = by(E), mid = (l, k) => l.slice(Math.floor((l.length - k)/2)).slice(0, k), again = Math.max(90, Math.min(600, Math.round(N/20)));
  say(`\nPlayed again on new seeds, ${again} rounds each`);
  for (const [i, [what, w, e]] of [['The best mix', sw.slice(0, 3), se.slice(0, 2)], ['A middle mix', mid(sw, 3), mid(se, 2)], ['The worst mix', sw.slice(-3), se.slice(-2)]].entries()) { const r = await play(again, 5000000 + i*20000, health, {w, e}); say(`  ${what.padEnd(14)} ${won(r)} won, ${pct(Math.max(0, Math.min(1, mean(r, f.guess))))} expected: ${names(w)} with ${names(e)}`); }
  for (const [i, x] of odd.entries()) { const l = x.k.split('+'), r = await play(again, 5200000 + i*20000, health, {w: l.filter(n => W.includes(n)), e: l.filter(n => E.includes(n))}), more = mean(r, q => q.won - f.guess(q)), err = f.noise/Math.sqrt(again); say(`  ${names(l)}: looked like ${pts(x.add)}, now ${pts(more)} ±${(err*100).toFixed(0)} more than expected. ${Math.abs(more) > 3*err && more*x.add > 0 ? 'Real: they change each other.' : 'Probably luck.'}`); }
}

// ---------- things that are broken rather than weak ----------
const trouble = []; const stuck = rounds.filter(r => r.over === 'stuck').length, wrong = rounds.filter(r => r.odd).length; if (stuck) trouble.push(`${stuck} rounds had a wave that never ended. They count as lost.`); if (wrong) trouble.push(`${wrong} rounds ended with a number that isn't one.`);
for (const n of W) { const l = rounds.filter(r => r.wave >= 8 && r.w.includes(n) && r.has[n]), none = l.filter(r => !(r.did[n] > 0)).length; if (l.length && none/l.length > 0.2) trouble.push(`${title[n]} did no damage in ${pct(none/l.length)} of its rounds.`); }
say('\n' + (trouble.length ? 'Look at these first:\n  ' + trouble.join('\n  ') : 'Nothing got stuck, no impossible numbers, and every weapon did damage.'));

// ---------- what changed since last time ----------
const last = path.join(OUT, 'mixes-last.json'), now = {settings, health, rounds: N, add: f.add, err: f.err}; fs.mkdirSync(OUT, {recursive: true});
if (fs.existsSync(last)) { const old = JSON.parse(fs.readFileSync(last, 'utf8')); if (JSON.stringify(old.settings) === JSON.stringify(settings)) { const moved = items.filter(n => n in old.add).map(n => ({n, by: f.add[n] - old.add[n], z: (f.add[n] - old.add[n])/Math.hypot(f.err[n], old.err[n])})).filter(x => Math.abs(x.z) > 3).sort((a, b) => b.by - a.by); say('\nSince the last run: ' + (moved.length ? moved.map(x => `${title[x.n]} ${pts(old.add[x.n])} to ${pts(f.add[x.n])}`).join(', ') : 'nothing moved by more than luck')); } fs.copyFileSync(last, path.join(OUT, 'mixes-before.json')); }
fs.writeFileSync(last, JSON.stringify(now, null, 1)); say(`\n${secs()}. Saved in sim/out/mixes-last.json`);
