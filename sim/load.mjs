// Loads every CSV in data/ and checks that the tables agree with each other.
import fs from 'node:fs'; import path from 'node:path'; import { carWith, tuning, TODAY } from './car.mjs';
const DIR = path.join(import.meta.dirname, '..', 'data');
function parse(text) {
  const rows = []; let row = [], cell = '', quoted = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) { if (c === '"') { if (text[i+1] === '"') { cell += '"'; i++; } else quoted = false; } else cell += c; }
    else if (c === '"') quoted = true;
    else if (c === ',') { row.push(cell); cell = ''; }
    else if (c === '\n') { row.push(cell); rows.push(row); row = []; cell = ''; }
    else if (c !== '\r') cell += c;
  }
  if (cell || row.length) { row.push(cell); rows.push(row); }
  return rows;
}
const value = v => v === 'True' ? true : v === 'False' ? false : v !== '' && !isNaN(v) ? Number(v) : v;
// The tables as they are in the files. check-data.mjs also uses this, so it can go on when load() finds a problem.
export function read() {
  const d = {}, problems = [];
  for (const f of fs.readdirSync(DIR).filter(f => f.endsWith('.csv'))) {
    const [head, ...rows] = parse(fs.readFileSync(path.join(DIR, f), 'utf8')), seen = new Set();
    d[f.slice(0, -4)] = rows.map((r, i) => {
      if (r.length !== head.length) problems.push(`${f} line ${i+2}: ${r.length} cells, expected ${head.length}`);
      if (head[0] === 'Name' && f !== 'trip_toys.csv' && seen.has(r[0])) problems.push(`${f}: the name ${r[0]} is used twice`); /* a toy has a row for each of its moves */ seen.add(r[0]);
      return Object.fromEntries(head.map((h, k) => [h, value(r[k])]));
    });
  }
  return {d, problems};
}
export function load() {
  const {d, problems} = read();
  const names = t => new Set(d[t].map(r => r.Name));
  const enemy = names('enemies'), tower = names('towers'), weapon = names('weapons'), effect = names('effects');
  const need = (ok, msg) => { if (!ok) problems.push(msg); };
  for (const w of d.waves) need(enemy.has(w.Enemy) || ['MidBoss', 'EndBoss'].includes(w.Enemy), `waves ${w.Name}: no enemy ${w.Enemy}`);
  for (const e of d.enemies) need(e.BurstInto === 'None' || enemy.has(e.BurstInto), `enemies ${e.Name}: no enemy ${e.BurstInto}`);
  for (const u of d.unlocks) { need(['Map', 'Tower', 'TowerSpot', 'Driver'].includes(u.Kind), `unlocks ${u.Name}: unknown kind`); if (u.Kind === 'Driver') need(d.drivers.some(x => x.Name === u.Unlocks), `unlocks ${u.Name}: no driver ${u.Unlocks}`); }
  for (const m of d.maps) { const n = d.wave_scaling.filter(w => w.Mode === m.WaveMode); need(n.length > 0 && n.every(w => d.waves.some(r => r.Mode === m.WaveMode && r.Wave === w.Wave)), `maps ${m.Name}: waves of ${m.WaveMode} are missing`); for (const t of ['map_roads', 'map_road_points', 'map_sites', 'map_loot_spots']) need(d[t].some(r => r.Map === m.Name), `maps ${m.Name}: nothing in ${t}`); }
  need(d.endless_waves.every((e, i) => e.Step === i + 1), 'endless_waves: the steps must count up from 1');
  for (const w of d.waves) if (w.Mode !== 'Off') need(d.wave_scaling.some(r => r.Mode === w.Mode && r.Wave === w.Wave), `waves ${w.Name}: no ${w.Mode} wave ${w.Wave} in wave_scaling`);
  for (const m of d.maps) need(enemy.has(m.MidBoss) && enemy.has(m.EndBoss), `maps ${m.Name}: unknown boss`);
  for (const b of d.boss_moves) need(enemy.has(b.Boss), `boss_moves ${b.Name}: no boss ${b.Boss}`);
  for (const u of d.tower_upgrades) need(tower.has(u.Tower), `tower_upgrades ${u.Name}: no tower ${u.Tower}`);
  for (const t of d.towers) for (const p of [t.PathA, t.PathB]) for (let k = 1; k <= 6; k++) {
    need(d.tower_upgrades.some(u => u.Tower === t.Name && u.Path === p && u.Tier === k), `missing ${t.Name} ${p} ${k}`);
    need(d.tower_stats.some(u => u.Tower === t.Name && u.Path === p && u.Tier === k), `no numbers for ${t.Name} ${p} ${k}`);
  }
  for (const s of d.tower_stats) need(tower.has(s.Tower) && ['Set', 'Add', 'Multiply'].includes(s.Op) && typeof s.Value === 'number', `tower_stats ${s.Name}: no such tower, no such Op, or no number`);
  for (const s of d.tower_stats) if (s.Op !== 'Set') need(d.tower_stats.some(x => x.Tower === s.Tower && x.Stat === s.Stat && x.Op === 'Set' && (x.Tier === 0 || x.Path === s.Path && x.Tier < s.Tier)), `tower_stats ${s.Name}: changes ${s.Stat}, but nothing sets it first`);
  // Every pair of the first five towers merges into something, and nothing is Ready before both its towers are.
  const five = d.towers.slice(0, 5).map(t => t.Name), pairOf = m => [m.Tower1, m.Tower2].sort().join(' and ');
  for (const [i, a] of five.entries()) for (const b of five.slice(i + 1)) need(d.merged_towers.filter(m => pairOf(m) === [a, b].sort().join(' and ')).length === 1, `merged_towers: ${a} and ${b} need exactly one row`);
  for (const m of d.merged_towers) need(!m.Ready || [m.Tower1, m.Tower2].every(n => d.towers.find(t => t.Name === n)?.Ready), `merged_towers ${m.Name}: Ready, but one of its towers isn't`);
  for (const c of d.car_extras) need(!c.Ready || d.cars.some(x => x.Name === c.Car), `car_extras ${c.Name}: Ready, but there's no such car in cars`);
  for (const l of d.weapon_levels) need(weapon.has(l.Weapon), `weapon_levels ${l.Name}: no weapon ${l.Weapon}`);
  for (const w of d.weapons) { const l = d.weapon_levels.filter(l => l.Weapon === w.Name).sort((a, b) => a.Level - b.Level); for (let i = 1; i < l.length; i++) for (const c of ['Damage', 'Count', 'Radius', 'Reach']) need(l[i][c] >= l[i-1][c], `weapon_levels ${l[i].Name}: ${c} drops when leveling up`); }
  for (const u of d.tower_upgrades) if (u.Tier > 1) need(!(u.XpCost < d.tower_upgrades.find(x => x.Tower === u.Tower && x.Path === u.Path && x.Tier === u.Tier - 1)?.XpCost), `tower_upgrades ${u.Name}: cheaper than the tier before`);
  for (const s of d.super_weapons) need(weapon.has(s.Name) && weapon.has(s.Weapon1) && weapon.has(s.Weapon2) && effect.has(s.EffectNeeded) && (s.Effect2 === 'None' || effect.has(s.Effect2)), `super_weapons ${s.Name}: missing part`);
  for (const w of d.weapons) { need(['Ring', 'Pick', 'Ball', 'Bomb', 'Line', 'Trail', 'Storm', 'Blast', 'Link', 'Ghost', 'Spray', 'Jet', 'Chain'].includes(w.Pattern), `weapons ${w.Name}: no pattern ${w.Pattern}`); need(d.weapon_levels.filter(l => l.Weapon === w.Name).length === (w.Kind === 'Super' ? 1 : 5), `weapons ${w.Name}: wrong number of levels`); need((w.Kind === 'Super') === d.super_weapons.some(s => s.Name === w.Name), `weapons ${w.Name}: no recipe, or not a super weapon`); }
  for (const s of d.super_weapons) { const ready = n => d.weapons.find(w => w.Name === n)?.Ready; need(s.Ready === ready(s.Name), `super_weapons ${s.Name}: Ready differs from weapons`); need(!s.Ready || ready(s.Weapon1) && ready(s.Weapon2), `super_weapons ${s.Name}: Ready, but one of its weapons isn't`); }
  for (const c of d.cars) need(weapon.has(c.StartingWeapon), `cars ${c.Name}: no weapon ${c.StartingWeapon}`);
  const better = {RepairTime: -1, SoftGroundSlowdown: -1, RamSlowdown: -1, RamDamageTaken: -1}; // lower is better for these
  for (const c of d.cars) for (const part of ['Engine', 'Suspension', 'Tires', 'Armor']) { const now = {...c}; for (let l = 1; l <= 10; l++) {
    const up = d.garage_upgrades.filter(u => u.Car === c.Name && u.Part === part && u.Level === l), rows = d.garage_stats.filter(u => u.Car === c.Name && u.Part === part && u.Level === l), at = `${c.Name} ${part} ${l}`;
    need(up.length === 1, `garage_upgrades: ${at} is there ${up.length} times`); need(rows.length > 0, `garage_stats: ${at} changes nothing`);
    for (const r of rows) { need(typeof now[r.Stat] === 'number', `garage_stats ${r.Name}: cars has no number ${r.Stat}`); need((r.Value - now[r.Stat]) * (better[r.Stat] ?? 1) > 0, `garage_stats ${r.Name}: no better than the level before`); now[r.Stat] = r.Value; } } }
  // At 65% of its upgrades the buggy has to be the car in BuggyTuning.h. Boost from tricks and drifts, air steering and soft ground are still a step or two short of it there.
  const T = tuning(), at = carWith({...d, car: Object.fromEntries(d.cars.map(c => [c.Name, c]))}, 'Buggy', TODAY), drives = {TopSpeed: T.TopSpeed, Acceleration: T.EngineAccel, BoostSpeed: T.BoostTopSpeed, BoostAcceleration: T.BoostAccel, BoostSeconds: T.BoostSeconds, Damping: 1, TrickBoost: 0.85, DriftBoost: 0.8, JumpPower: 1, BrakePower: 1, CornerGrip: 1, Steering: 1, AirControl: 0.75, SoftGroundSlowdown: 1.17, SoftGroundGrip: 0.98};
  for (const [k, v] of Object.entries(drives)) need(at[k] === v, `the buggy at 65%: ${k} is ${at[k]}, but the driving in BuggyTuning.h has ${v}`);
  if (problems.length) throw new Error('Problems in data/:\n' + problems.join('\n'));
  const by = t => Object.fromEntries(d[t].map(r => [r.Name, r]));
  d.rule = Object.fromEntries(d.rules.map(r => [r.Name, r.Value]));
  d.enemy = by('enemies'); d.tower = by('towers'); d.effect = by('effects'); d.weapon = by('weapons'); d.map = by('maps'); d.difficulty = by('difficulties'); d.car = by('cars'); d.driver = by('drivers');
  d.bossMove = {}; for (const b of d.boss_moves) (d.bossMove[b.Boss] ??= {})[b.Stat] = b.Value;
  d.weaponLevel = {}; for (const l of d.weapon_levels) (d.weaponLevel[l.Weapon] ??= [])[l.Level] = l;
  return d;
}
if (process.argv[1] === import.meta.filename) { load(); console.log('All tables load and agree with each other.'); }
