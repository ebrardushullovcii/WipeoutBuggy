// Saves the key moments of simulated rounds: for the real game as in docs/moments.md, and as a drawing from above.
// Use: node sim/moments.mjs <folder> [rounds] [kind of player, see sim/kinds.mjs]    MAP, DIFF, CAR and SEED as usual. TRY=data/balance_before.csv plays with the numbers from before the balancing.
// Every round gives up to five: the biggest crowd early on, the first time a normal crowd reaches the tank, the halfway boss, the biggest crowd of all, and the end if it was lost.
import fs from 'node:fs'; import path from 'node:path'; import { load } from './load.mjs'; import { Round } from './game.mjs'; import { Brain } from './players.mjs'; import { KINDS } from './kinds.mjs'; import { changes } from './balance-changes.mjs'; import { garage } from './car.mjs';
const r1 = v => Math.round(v*10)/10, cm = v => Math.round(v*100);
/** This very moment of a round in the format of the game's saved rounds. The game turns the map's y around and counts in centimeters. */
export function moment(g, what, after = 1.5) {
  const c = g.car, o = g.o, alive = g.enemies.filter(e => !e.dead);
  return {version: 1, rounds: 0, round: {
    map: o.map ?? 'Coast', difficulty: o.difficulty ?? 'Medium', driver: c.driver?.Name ?? 'NanaNitro', acting: c.driver?.Name ?? 'NanaNitro', car: o.car ?? 'Buggy', picked: [...new Set(g.towers.map(t => t.type))].slice(0, 4), kinds: [...new Set(g.towers.map(t => t.type))], levels: garage(o.garage ?? 'new'), mode: g.mode,
    wave: g.wave - 1, seed: o.seed ?? 1, xp: Math.round(g.xp), tank: Math.max(1, r1(g.tank)), tankMax: g.tankMax, carHealth: Math.max(1, r1(c.hp)),
    towers: g.towers.map(t => ({kind: t.type, x: cm(t.x), y: cm(-t.y), z: 0, ...(t.site.id === undefined ? {anywhere: true, yaw: 0, base: 0} : {square: t.site.id}), a: t.a, b: t.b, bar: r1(t.bar), earned: Math.round(t.earned), health: Math.max(1, r1(t.hp)), out: !!t.ko})),
    weapons: Object.entries(c.weapons).map(([name, level]) => ({name, level, ...(c.evolved?.[name] ? {evolvedFor: r1(g.t - c.evolved[name])} : {})})), effects: Object.entries(c.effects).map(([name, level]) => ({name, level})), merged: [...(c.merged ?? [])],
    moment: {what, after, fights: true, seconds: r1(g.t - g.waveStart), car: {x: cm(c.x), y: cm(-c.y), yaw: Math.round(-Math.atan2(c.dy ?? 0, c.dx ?? 1)*180/Math.PI), speed: r1(c.v), boost: r1(c.bar)},
      surfers: alive.slice(0, 700).map(e => ({kind: e.type, road: e.road, along: r1(e.s), off: cm(e.off ?? 0), ...(e.free || e.fly ? {x: cm(e.x), y: cm(-e.y)} : {}), health: r1(e.hp), most: r1(e.max)})),
      queue: g.queue.map(q => ({in: r1(Math.max(0, q.t - g.t)), kind: q.type, count: q.k, road: q.road}))}}};
}
const GROUND = {G: '#8fc46a', D: '#c9a36b', S: '#f0dca6', M: '#8a6a4a', W: '#7cc7dd', '.': '#7cc7dd'}, COLOR = {Surfer: '#ff7a3d', SurferNoodles: '#ff3d8b', SurferKitchen: '#5b5b73', SmallSurfer: '#ffb03d'}, NAME = {Surfer: 'surfers', SurferNoodles: 'with pool noodles', SurferKitchen: 'in kitchen armor'};
/** The same moment drawn from above: ground, roads, towers with their reach, car, tank and everybody on the island. */
export function drawing(g, what) {
  const W = 1600, H = 900, side = 380, d = g.d, M = g.map, c = g.car, near = [M.tank, c, ...g.towers, ...g.enemies.filter(e => !e.dead)], xs = near.map(p => p.x), ys = near.map(p => -p.y);
  const x0 = Math.min(...xs) - 25, x1 = Math.max(...xs) + 25, y0 = Math.min(...ys) - 25, y1 = Math.max(...ys) + 25, k = Math.min((W - side)/(x1 - x0), H/(y1 - y0), 7), ox = (W - side)/2 - (x0 + x1)/2*k, oy = H/2 - (y0 + y1)/2*k, X = v => r1(ox + v*k), Y = v => r1(oy - v*k), s = [], esc = t => String(t).replace(/[&<>]/g, q => ({'&': '&amp;', '<': '&lt;', '>': '&gt;'})[q]);
  const file = path.join(import.meta.dirname, `ground-${(g.o.map ?? 'Coast').toLowerCase()}.json`);
  if (fs.existsSync(file)) { const m = JSON.parse(fs.readFileSync(file)), n = m.cell*k; m.rows.forEach((row, j) => { for (const q of row.matchAll(/(.)\1*/g)) { const x = ox + (m.x0 + q.index*m.cell)*k, y = oy - (m.y0 + (j + 1)*m.cell)*k; if (q[1] !== 'W' && q[1] !== '.' && y < H && y + n > 0) s.push(`<rect x="${r1(x)}" y="${r1(y)}" width="${r1(q[0].length*n + 0.6)}" height="${r1(n + 0.6)}" fill="${GROUND[q[1]]}"/>`); } }); }
  M.roads.forEach((r, i) => { const pts = []; for (let q = 0; q <= r.len; q += 3) pts.push(`${X(r.px[q])},${Y(r.py[q])}`); s.push(`<polyline points="${pts.join(' ')}" fill="none" stroke="#b58a52" stroke-width="${r1(9*k)}" stroke-linejoin="round" opacity="${i < g.scale(g.wave).roads ? 0.9 : 0.35}"/>`); });
  const range = t => (d.tower_stats.filter(q => q.Tower === t.type && q.Stat === 'Range' && (q.Tier === 0 || q.Path === d.tower[t.type].PathA && q.Tier <= t.a || q.Path === d.tower[t.type].PathB && q.Tier <= t.b)).reduce((v, q) => q.Op === 'Set' ? q.Value : q.Op === 'Multiply' ? v*q.Value : v + q.Value, 0));
  for (const t of g.towers) s.push(`<circle cx="${X(t.x)}" cy="${Y(t.y)}" r="${r1(range(t)*k)}" fill="#fff" fill-opacity=".1" stroke="#fff" stroke-opacity=".55" stroke-dasharray="6 6"/>`);
  for (const q of g.drops) s.push(`<circle cx="${X(q.x)}" cy="${Y(q.y)}" r="2" fill="#ffe94a"/>`);
  s.push(`<circle cx="${X(M.tank.x)}" cy="${Y(M.tank.y)}" r="${Math.max(14, r1(5*k))}" fill="#e9f6ff" stroke="#1b6fa8" stroke-width="4"/><circle cx="${X(M.tank.x)}" cy="${Y(M.tank.y)}" r="${r1(Math.max(14, 5*k)*Math.sqrt(Math.max(0, g.tank/g.tankMax))*0.86)}" fill="#2f9fe0"/>`);
  const count = {}; for (const e of g.enemies) if (!e.dead) { count[e.type] = (count[e.type] ?? 0) + 1; const big = e.boss ? 4 : COLOR[e.type] ? 0.9 : 1.5; s.push(`<circle cx="${X(e.x)}" cy="${Y(e.y)}" r="${r1(Math.max(e.boss ? 14 : 3.2, big*k))}" fill="${e.boss ? '#c21d1d' : COLOR[e.type] ?? '#8a2be2'}" stroke="#2a1a10" stroke-width="${e.boss ? 3 : 0.8}"/>`); }
  for (const t of g.towers) { const x = X(t.x), y = Y(t.y), z = Math.max(9, 2.6*k); s.push(`<rect x="${r1(x - Math.max(14, z))}" y="${r1(y - z)}" width="${r1(2*Math.max(14, z))}" height="${r1(2*z)}" rx="4" fill="${t.ko ? '#777' : '#1f4e79'}" stroke="#fff" stroke-width="2"/><text x="${x}" y="${r1(y + 5)}" font-size="13" font-weight="700" fill="#fff" text-anchor="middle">${t.a}·${t.b}</text>`); s.push(`<text x="${x}" y="${r1(y - z - 5)}" font-size="13" font-weight="600" fill="#10243a" stroke="#fff" stroke-width="3" paint-order="stroke" text-anchor="middle">${esc(d.tower[t.type].DisplayName)}</text>`); }
  const a = -Math.atan2(c.dy ?? 0, c.dx ?? 1)*180/Math.PI, z = Math.max(1, 2.4*k/9); s.push(`<g transform="translate(${X(c.x)} ${Y(c.y)}) rotate(${r1(a)}) scale(${r1(z)})"><path d="M13 0L-9 9L-5 0L-9 -9Z" fill="#ffd400" stroke="#111" stroke-width="2.5"/></g>`);
  const names = [...d.weapons, ...d.super_weapons, ...d.effects], call = n => names.find(q => q.Name === n)?.DisplayName ?? n, who = n => NAME[n] ?? d.enemy[n].DisplayName, line = [];
  const say = (t, size = 17, weight = 400, gap = 8) => { line.push({t, size, weight, gap}); };
  say(what, 25, 700, 10); say(`${M.info.DisplayName}, ${(g.o.difficulty ?? 'Medium').toLowerCase()}, wave ${g.wave}, after ${Math.round(g.t - g.waveStart)} s`, 16, 400, 18); say(`Tank ${Math.max(0, Math.round(g.tank/g.tankMax*100))}% full`, 20, 700); say(`Car ${Math.max(0, Math.round(c.hp))} of ${Math.round(c.max)} health`, 20, 700, 18);
  say(`${g.enemies.filter(e => !e.dead).length} on the island, ${g.queue.reduce((q, x) => q + x.k, 0)} still to come`, 18, 700); for (const [n, v] of Object.entries(count).sort((p, q) => q[1] - p[1]).slice(0, 7)) say(`${v} × ${who(n)}`, 16, 400, 5);
  say('', 6); say('Weapons', 18, 700); for (const [n, l] of Object.entries(c.weapons)) say(`${call(n)} ${l}`, 16, 400, 5); say('', 6); say('Effects', 18, 700); say(Object.entries(c.effects).map(([n, l]) => `${call(n)} ${l}`).join(', ') || 'none yet', 15);
  const out = []; let y = 40; for (const {t, size, weight, gap} of line) { const words = String(t).split(' '), max = (side - 40)/(size*0.5); let row = ''; for (const w of [...words, null]) { if (w === null || (row + ' ' + w).length > max && row) { out.push(`<text x="${W - side + 22}" y="${r1(y)}" font-size="${size}" font-weight="${weight}" fill="#fff">${esc(row.trim())}</text>`); y += size*1.25; row = w ?? ''; } else row += ' ' + w; } y += gap; }
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" font-family="Segoe UI, Helvetica, Arial, sans-serif"><rect width="${W}" height="${H}" fill="${GROUND.W}"/>${s.join('')}<rect x="${W - side}" width="${side}" height="${H}" fill="#12283d"/>${out.join('')}<rect x="14" y="${H - 48}" width="356" height="34" rx="8" fill="#12283d" opacity=".88"/><text x="28" y="${H - 25}" font-size="17" font-weight="600" fill="#fff">Cloud picture, not from the real game</text></svg>`;
}
/** Plays one round and gives back its key moments, each with the data for the game and the drawing. */
export function watch(d, o) {
  const g = new Round(d, o), got = {}, keep = (key, what) => { got[key] = {what, wave: g.wave, crowd: g.enemies.length, data: moment(g, what), svg: drawing(g, what)}; }, start = g.startWave, step = g.step; let early = 60, most = 150, boss = false;
  g.brain = new Brain(g, o.style ?? 'mixed', o.brain); g.startWave = function (n) { this.waveStart = this.t; boss = false; return start.call(this, n); };
  g.step = function () {
    const was = {...this.stats.tankBy}; step.call(this); if (this.won || this.waveStart === undefined || !this.enemies.length) return;
    const n = this.enemies.length; if (this.wave <= 3 && n > early*1.1) { early = n; keep('early', `The biggest crowd of the first waves`); } if (n > most*1.08) { most = n; keep('crowd', 'The biggest crowd of the round'); }
    if (!got.tank && ['Surfer', 'SurferNoodles', 'SurferKitchen'].some(k => (this.stats.tankBy[k] ?? 0) > (was[k] ?? 0))) keep('tank', 'A normal crowd reaches the tank');
    const b = this.enemies.find(e => e.boss); if (!boss && b && b.s > 60) { boss = true; keep(this.wave === this.scaling.length ? 'endboss' : 'boss', `${b.b.DisplayName} is coming`); }
    if (this.over && !got.end) keep('end', this.over === 'tank' ? 'The tank is empty' : 'The car is wrecked');
  };
  const r = g.play(0); return {r, got};
}
if (process.argv[1] === import.meta.filename) {
  const [dir, n = 3, kind = 'average'] = process.argv.slice(2); if (!dir) { console.log('Which folder? node sim/moments.mjs <folder> [rounds] [kind of player]'); process.exit(1); }
  const d = load(), {name, ...o} = KINDS[kind], tweak = changes(process.env.TRY, 'Before'), list = []; if (tweak) for (const [t, row, c, v] of tweak) for (const r of d[t]) if (r.Name === row) r[c] = v; fs.mkdirSync(dir, {recursive: true});
  for (let i = 0; i < +n; i++) { const seed = +(process.env.SEED ?? 100) + i*17, map = process.env.MAP ?? 'Coast', {r, got} = watch(d, {map, difficulty: process.env.DIFF ?? 'Medium', garage: process.env.CAR ?? 'new', seed, ...o});
    for (const [key, m] of Object.entries(got)) { const f = `${map}-${seed}-wave${String(m.wave).padStart(2, '0')}-${key}`; fs.writeFileSync(path.join(dir, f + '.json'), JSON.stringify(m.data)); fs.writeFileSync(path.join(dir, f + '.svg'), m.svg); list.push(`${f}  ${m.what}, ${m.crowd} on the island`); }
    list.push(`${map} ${seed}: ${r.won ? 'won' : `lost in wave ${r.wave}, ${r.over}`}`); }
  console.log(list.join('\n'));
}
