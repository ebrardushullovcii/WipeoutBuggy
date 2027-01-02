// Checks that all tables in data/ fit together: names, levels without gaps, texts, pictures and sounds.
// Use: node sim/check-data.mjs         mistakes only, each with its table, line, row and fix. Ends with an error code if there are any
//      It also points out upgrades that set the same number of a tower in a way the game can't judge. Those are warnings and never an error
//      node sim/check-data.mjs todo    also lists what isn't finished yet, for example before you set a row to Ready
// load.mjs has the rules the simulation can't run without. They come first here and aren't repeated below.
// Rows with Ready False, and everything the game doesn't offer yet, never count as a mistake just because something is missing.
import fs from 'node:fs'; import path from 'node:path'; import crypto from 'node:crypto'; import { load, read } from './load.mjs';

const ROOT = path.join(import.meta.dirname, '..'), DATA = path.join(ROOT, 'data'), CODE = path.join(ROOT, 'Game/Source/WipeoutBuggy'), ART = path.join(ROOT, 'art');
const mistakes = [], todo = [], warnings = [], skipped = [];
const text = f => fs.existsSync(f) ? fs.readFileSync(f, 'utf8').replaceAll('\r\n', '\n') : '';
const files = (dir, end) => fs.existsSync(dir) ? fs.readdirSync(dir).filter(f => f.endsWith(end)) : [];

// ---------------------------------------------------------------- how a problem is reported

const where = new Map(); // row -> 'data/x.csv line 5, Name'
const at = (table, row) => where.get(row) ?? `data/${table}.csv${row ? `, ${row}` : ''}`;
const say = (list, place, what, fix) => { if (!list.some(p => p.place === place && p.what === what)) list.push({place, what, fix}); };
// Searching for a spelling suggestion is expensive. Ask for it only on failure.
const need = (ok, place, what, fix) => { if (!ok) say(mistakes, place, what, typeof fix === 'function' ? fix() : fix); };
const quote = l => l.map(x => `"${x}"`).join(', ');
const some = (l, n = 6) => l.slice(0, n).join(', ') + (l.length > n ? ` and ${l.length - n} more` : '');

// How many letters apart two names are. Two swapped letters count as one, upper and lower case don't count.
function apart(a, b) {
  a = String(a).toLowerCase(); b = String(b).toLowerCase(); const g = [];
  for (let i = 0; i <= a.length; i++) { g[i] = [i]; for (let j = 1; j <= b.length; j++) {
    g[i][j] = i === 0 ? j : Math.min(g[i-1][j] + 1, g[i][j-1] + 1, g[i-1][j-1] + (a[i-1] === b[j-1] ? 0 : 1));
    if (i > 1 && j > 1 && a[i-1] === b[j-2] && a[i-2] === b[j-1]) g[i][j] = Math.min(g[i][j], g[i-2][j-2] + 1);
  } }
  return g[a.length][b.length];
}
const nearest = (name, all) => [...all].map(n => [apart(name, n), n]).sort((x, y) => x[0] - y[0])[0] ?? [Infinity];
// So close to a real name that it must be a typo, even in a row that isn't finished.
const typo = (name, all) => { const [far, n] = nearest(name, all); return far <= (String(name).length >= 9 ? 2 : 1) ? n : undefined; };
// The same for made-up words like SwingDamage. RingDamage is one letter away and just as right, so it's only a typo if a part of it, like "Damge", is no word that's used anywhere.
const partsOf = w => String(w).match(/[A-Z]?[a-z]+|[A-Z]+(?![a-z])/g) ?? [];
const misspelled = (name, all) => { if (partsOf(name).every(p => vocabulary.has(p.toLowerCase()))) return undefined; const [far, n] = nearest(name, all); return far <= 1 && String(name).length > 3 ? n : undefined; };
const didYouMean = (name, all) => { const [far, n] = nearest(name, all); return far <= Math.max(2, String(name).length / 3) ? `Did you mean "${n}"?` : `It can be ${quote([...all].slice(0, 12))}${[...all].length > 12 ? ' and so on' : ''}.`; };

function finish() {
  // A comma too many moves every cell after it, so only that is worth saying about the row.
  const moved = new Set(mistakes.filter(p => /^\d+ cells, expected/.test(p.what)).map(p => p.place)); for (let i = mistakes.length - 1; i >= 0; i--) if (moved.has(mistakes[i].place) && !/^\d+ cells/.test(mistakes[i].what)) mistakes.splice(i, 1);
  const show = (title, list) => { if (list.length) console.log(`\n${title}\n`); for (const p of list) console.log(`  ${p.place}\n    ${p.what}${p.fix ? `\n    Fix: ${p.fix}` : ''}`); };
  show(mistakes.length === 1 ? '1 MISTAKE' : `${mistakes.length} MISTAKES`, mistakes);
  show(`${warnings.length} TO LOOK AT. The game takes ${warnings.length === 1 ? 'it as it is' : 'them as they are'}, so nothing fails`, warnings);
  if (process.argv[2] === 'todo') show(`${todo.length} NOT FINISHED YET, which is fine until they're Ready or in the game`, todo);
  if (skipped.length) console.log(`\nCouldn't check: ${skipped.join('; ')}.`);
  console.log(`\n${mistakes.length ? `${mistakes.length} to fix.` : 'All tables fit together.'}${todo.length && process.argv[2] !== 'todo' ? ` ${todo.length} things aren't finished yet, which is fine. See them with: node sim/check-data.mjs todo` : ''}`);
  process.exit(mistakes.length ? 1 : 0);
}

// ---------------------------------------------------------------- the files themselves

for (const f of files(DATA, '.csv')) {
  const raw = text(path.join(DATA, f)), head = raw.split('\n')[0], place = `data/${f}`;
  need(raw[0] !== '\uFEFF', place, 'The file starts with an invisible mark, so the first column has the wrong name.', 'Save it as plain "UTF-8", not as "UTF-8 with BOM" or "CSV UTF-8".');
  need(head.includes(',') || !head.includes(';'), place, 'The columns are separated by semicolons.', 'Save it with commas. Excel uses semicolons in some countries.');
  need(!raw.includes('\uFFFD'), place, 'Some letters are broken.', 'Save the file as UTF-8 and type those letters again.');
  need(raw.replace('\uFEFF', '').startsWith(({ 'race_places.csv': 'Track,', 'trip_exits.csv': 'Land,', 'trip_boss_photos.csv': 'Boss,', 'trip_masts.csv': 'Car,', 'trip_yards.csv': 'Sight,' })[f] ?? 'Name,') || head.includes(';'), place, 'The first column isn\'t Name.', 'Put the Name column back in front.');
  need(raw.trim().split('\n').length > 1, place, 'The table is empty, and the game won\'t start a round without it.', 'Add its rows back.');
}
const readme = text(path.join(DATA, 'README.md')), listedFiles = [...(/## Files\n([\s\S]*?)\n## /.exec(readme)?.[1] ?? '').matchAll(/^\| (`[^|]*) \|/gm)].flatMap(m => [...m[1].matchAll(/`(\w+)`/g)].map(x => x[1])); // only plain names are tables, `ground-*.bin.gz` isn't one
for (const t of listedFiles) need(fs.existsSync(path.join(DATA, `${t}.csv`)), `data/${t}.csv`, 'The table is gone, but data/README.md still lists it.', 'Put it back. If it was renamed or removed on purpose, correct the README.');
if (mistakes.length) { skipped.push('everything else, until the files above can be read'); finish(); }

const {d} = read(), table = t => d[t] ?? [], row = (t, name) => table(t).find(r => r.Name === name);
for (const [t, rows] of Object.entries(d)) rows.forEach((r, i) => where.set(r, `data/${t}.csv line ${i + 2}, ${r.Name || 'a row without a name'}`));
for (const [t, rows] of Object.entries(d)) d[t] = rows.filter(r => { const blank = r.Name === '' && Object.values(r).every(v => !v); need(!blank, at(t, r), 'The line is empty.', 'Remove it. The simulation takes it for a row.'); return !blank; });
const tableNames = new Map(Object.entries(d).map(([t, rows]) => [t, rows.map(r => r.Name)]));
const names = t => tableNames.get(t) ?? [];
const line = r => Number(/line (\d+)/.exec(where.get(r))[1]);

// Every word that the game, the simulation or data/README.md uses. Whatever a table names has to be one of them.
const code = Object.fromEntries([...files(CODE, '.cpp'), ...files(CODE, '.h'), ...files(CODE, '.inl')].map(f => [f, text(path.join(CODE, f))])), allCode = Object.values(code).join('\n');
const sims = files(import.meta.dirname, '.mjs').filter(f => f !== 'check-data.mjs').map(f => text(path.join(import.meta.dirname, f))).join('\n');
const explained = (readme.match(/`[A-Za-z]\w*`/g) ?? []).map(w => w.slice(1, -1)), columns = new Set(Object.values(d).flatMap(rows => Object.keys(rows[0])));
const words = new Set([readme, sims, allCode].flatMap(s => s.match(/[A-Za-z_]\w*/g) ?? []));
const vocabulary = new Set([...words].flatMap(partsOf).map(p => p.toLowerCase()));
// A misspelled column can cause a problem in every row, so that comes first.
for (const [t, rows] of Object.entries(d)) for (const c of Object.keys(rows[0])) { const close = words.has(c) ? undefined : misspelled(c, [...columns, ...explained].filter(x => words.has(x))); need(close === undefined, `data/${t}.csv`, `Nothing knows the column "${c}".`, `Did you mean "${close}"?`); }

// ---------------------------------------------------------------- what load.mjs finds, with the line and a fix

const partOf = {Weapon1: 'weapons', Weapon2: 'weapons', EffectNeeded: 'effects', Effect2: 'effects'};
const FIXES = [ // the words of load.mjs -> how to fix it
  [/no enemy (\S+)$/, m => didYouMean(m[1], names('enemies'))], [/no driver (\S+)$/, m => didYouMean(m[1], names('drivers'))], [/no tower (\S+)$/, m => didYouMean(m[1], names('towers'))],
  [/no boss (\S+)$/, m => didYouMean(m[1], table('enemies').filter(e => e.Kind === 'Boss').map(e => e.Name))], [/no weapon (\S+)$/, m => didYouMean(m[1], names('weapons'))],
  [/unknown boss$/, (m, r) => ['MidBoss', 'EndBoss'].filter(c => r && !names('enemies').includes(r[c])).map(c => `${c} "${r[c]}" isn't in enemies. ${didYouMean(r[c], table('enemies').filter(e => e.Kind === 'Boss').map(e => e.Name))}`).join(' ')], [/unknown kind$/, () => 'Kind is Map, Tower or Driver.'],
  [/no pattern (\S+)$/, m => didYouMean(m[1], ['Ring', 'Pick', 'Ball', 'Bomb', 'Line', 'Trail', 'Storm', 'Blast', 'Link', 'Ghost', 'Spray', 'Jet', 'Chain'])],
  [/cells, expected/, () => 'Every row needs as many commas as the first line. Put a text with a comma in it between "quotes".'], [/is used twice$/, () => 'Give one of them another name.'],
  [/^missing (\S+) (\S+) (\d)/, m => `Add the row ${m[1]}_${m[2]}_${m[3]} to tower_upgrades. Every path in towers needs tiers 1 to 6.`],
  [/^no numbers for (\S+) (\S+) (\d)/, m => `Add at least one row for ${m[1]}, ${m[2]}, ${m[3]} to tower_stats, or the upgrade does nothing.`],
  [/no such tower, no such Op, or no number$/, (m, r) => !r ? '' : !names('towers').includes(r.Tower) ? `Tower: ${didYouMean(r.Tower, names('towers'))}` : typeof r.Value !== 'number' ? `Value must be a number, not "${r.Value}".` : 'Op is Set, Add or Multiply.'],
  [/changes (\S+), but nothing sets it first$/, m => `Use Set in this row, or add a base row (Tier 0) that sets ${m[1]}.`],
  [/missing part$/, (m, r) => r ? [...Object.entries(partOf).filter(([c, t]) => !names(t).includes(r[c]) && !(c === 'Effect2' && r[c] === 'None')).map(([c, t]) => `${c} "${r[c]}" isn't in ${t}. ${didYouMean(r[c], names(t))}`), ...(names('weapons').includes(r.Name) ? [] : [`${r.Name} also needs a row in weapons, with Kind Super.`])].join(' ') : ''],
  [/wrong number of levels$/, (m, r) => `weapon_levels has ${table('weapon_levels').filter(l => l.Weapon === r?.Name).length} rows for it. A weapon needs levels 1 to 5, a super weapon only level 1.`],
  [/no recipe, or not a super weapon$/, () => 'Kind is Super exactly when super_weapons has a row with the same name.'],
  [/drops when leveling up$/, () => 'Make the number at least as high as one level below.'], [/cheaper than the tier before$/, () => 'Raise XpCost, or lower it in the tier before.'],
  [/Ready differs from weapons$/, () => 'Set Ready to the same in weapons and super_weapons.'], [/Ready, but one of its (weapons|towers) isn't$/, m => `Set it to False until both ${m[1]} are Ready.`],
  [/there's no such car in cars$/, () => 'Set Ready to False until the car has a row in cars.'], [/need exactly one row$/, () => 'Add the missing pair, or remove the second one. The order of the two towers doesn\'t matter.'],
  [/no (\S+) wave (\d+) in wave_scaling$/, m => `Add wave ${m[2]} of ${m[1]} to wave_scaling, or correct Mode or Wave here.`], [/^maps \S+: waves of (\S+) are missing$/, m => `Every wave of ${m[1]} in wave_scaling needs a row in waves, and there must be at least one. ${didYouMean(m[1], new Set(table('wave_scaling').map(w => w.Mode)))}`],
  [/nothing in (\S+)$/, m => `Add the map's rows to ${m[1]}, or correct their Map column.`], [/steps must count up from 1$/, () => 'Number Step 1, 2, 3 and so on, from top to bottom.'],
  [/^garage_upgrades: (\S+) (\S+) (\d+) is there 0 times$/, m => `Add the row ${m[1]}_${m[2]}_${m[3]}. Every car needs levels 1 to 10 of all four parts.`], [/^garage_upgrades: .* is there \d+ times$/, () => 'Keep one of them.'],
  [/^garage_stats: (.*) changes nothing$/, m => `Add at least one row for ${m[1]} to garage_stats.`], [/cars has no number (\S+)$/, m => didYouMean(m[1], Object.keys(table('cars')[0] ?? {}).filter(k => typeof table('cars')[0][k] === 'number'))],
  [/no better than the level before$/, () => 'Every level has to improve the number. RepairTime and SoftGroundSlowdown get better by going down.'],
  [/^the buggy at 65%/, () => 'Change the buggy in cars and garage_stats, or the driving in BuggyTuning.h, so both are the same again.'],
];
try { load(); } catch (e) {
  const [title, ...list] = e.message.split('\n');
  if (title !== 'Problems in data/:') { need(false, 'sim/load.mjs', `It stopped with "${title}", so its own checks didn't finish.`, 'Correct what\'s listed below first. If nothing is, a whole table or column is probably missing or has a new name.'); }
  for (const l of title === 'Problems in data/:' ? list : read().problems) {
    const m = /^(\w+)(?:\.csv)?(?: line (\d+)| ([^\s:]+))?: (.*)$/.exec(l), t = m && d[m[1]] ? m[1] : /^missing/.test(l) ? 'tower_upgrades' : /^no numbers/.test(l) ? 'tower_stats' : /^the buggy/.test(l) ? 'garage_stats' : undefined;
    const twice = /the name (.*) is used twice$/.exec(l), r = t && (m?.[2] ? d[t].find(x => line(x) === Number(m[2])) : twice ? d[t].findLast(x => String(x.Name) === twice[1]) : m?.[3] && row(t, m[3]));
    if (m?.[2] && !r) continue; // an empty line, reported above
    const [words, fix] = FIXES.find(([w]) => w.test(l)) ?? [];
    const what = m && t ? m[4] : l; say(mistakes, r ? at(t, r) : t ? `data/${t}.csv` : 'data', what[0].toUpperCase() + what.slice(1) + (/[.!?]$/.test(what) ? '' : '.'), fix?.(words.exec(l), r));
  }
}

// ---------------------------------------------------------------- what is in the game already

// Maps have no Ready column. In a packaged game, Exists checks for a cooked level.
function liveMaps() {
  const body = /bool UProfile::InGame[\s\S]*?\n}/.exec(code['Profile.cpp'] ?? '')?.[0] ?? '';
  const expr = /Kind\s*==\s*KMap\s*\)\s*return\s+([^;]+);/.exec(body)?.[1].trim();
  if (expr === 'true') return new Set(names('maps'));
  if (expr === 'false') return new Set();
  if (/^ADriveMap::Exists\s*\(\s*Name\s*\)$/.test(expr)) {
    const ini = text(path.join(ROOT, 'Game/Config/DefaultGame.ini'));
    const cooked = new Set([...ini.matchAll(/^\s*\+MapsToCook\s*=\s*\(FilePath="\/Game\/Maps\/(\w+)"\)/gm)].map(m => m[1]));
    const maps = new Set(names('maps').filter(name => cooked.has(name)));
    if (!maps.size) skipped.push('which maps are in the game already, because no MapsToCook in Game/Config/DefaultGame.ini match maps.csv');
    return maps;
  }
  // Older profiles explicitly listed each map.
  if (expr && expr.split('||').every(part => /^\s*Name\s*==\s*"\w+"\s*$/.test(part)))
    return new Set([...expr.matchAll(/"(\w+)"/g)].map(m => m[1]));
  skipped.push('which maps are in the game already, because UProfile::InGame in Profile.cpp looks different now');
  return new Set();
}
// Cars follow the Ready column of car_extras, and a driver is in as soon as Challenges.cpp knows the model.
const drivers = [...(/const FFile Files\[\][\s\S]*?};/.exec(code['Challenges.cpp'] ?? '')?.[0] ?? '').matchAll(/\{ "(\w+)", TEXT/g)].map(m => m[1]);
if (!drivers.length) skipped.push('which drivers are in the game already, because the list in Challenges.cpp looks different now');
const live = {maps: liveMaps(), cars: new Set(['Buggy', ...table('car_extras').filter(r => r.Ready === true).map(r => r.Car)]), drivers: new Set(drivers)};
const modes = new Set(['Playtest', 'First', ...table('maps').filter(m => live.maps.has(m.Name)).map(m => m.WaveMode)]);
live.enemies = new Set(table('waves').filter(w => modes.has(w.Mode)).map(w => w.Enemy).concat(table('maps').filter(m => live.maps.has(m.Name)).flatMap(m => [m.MidBoss, m.EndBoss])));
for (const e of table('enemies')) if (live.enemies.has(e.Name)) live.enemies.add(e.BurstInto);
for (const t of ['weapons', 'super_weapons', 'towers', 'merged_towers', 'car_extras']) live[t] = new Set(table(t).filter(r => r.Ready === true).map(r => r.Name));
// Something is missing: a mistake if players can meet it already, otherwise it's still to do.
const missing = (t, r, what, fix) => say(live[t].has(r.Name) ? mistakes : todo, at(t, r), live[t].has(r.Name) ? `${what} It's in the game already.` : what, fix);

// ---------------------------------------------------------------- cells

for (const [t, rows] of Object.entries(d)) {
  const seen = new Map();
  for (const r of rows) {
    need(/^[A-Za-z]\w*$/.test(r.Name) && r.Name !== 'None', at(t, r), `"${r.Name}" can't be a row name.`, 'Use letters, digits and _ only, and start with a letter.');
    const low = String(r.Name).toLowerCase(), other = seen.get(low); seen.set(low, r.Name);
    need(!other || other === r.Name, at(t, r), `The game can't tell ${r.Name} from ${other}, because upper and lower case are the same to it.`, 'Give one of them another name.');
  }
  for (const c of Object.keys(rows[0])) {
    const cells = rows.filter(r => r[c] !== undefined), of = kind => cells.filter(r => typeof r[c] === kind).length, numbers = of('number') > cells.length / 2, flags = of('boolean') > cells.length / 2;
    for (const r of cells) {
      const v = r[c];
      if (numbers && !(t === 'trip_zones' && c === 'Water') && !(t === 'balance_before' && (c === 'Before' || c === 'Now')) && !(t === 'trip_awards' && c === 'Opens') && !(t === 'trophies' && c === 'Amount' && v === 'All')) need(typeof v === 'number' && Number.isFinite(v), at(t, r), v === '' ? `${c} is empty. The game would read 0.` : `${c} is "${v}", but this column has numbers.`, 'Write a number, with a point for decimals.');
      else if (flags) need(typeof v === 'boolean', at(t, r), `${c} is "${v}".`, 'Write True or False, exactly like that.');
      if (typeof v !== 'string') continue;
      need(v === v.trim(), at(t, r), `${c} has a space at the start or end.`, 'Remove it.');
      need(!v.includes('\n'), at(t, r), `${c} has a line break in it. The game reads line by line.`, 'Put the text on one line.');
      if (!numbers && !flags && v === '' && !['What', 'Call', 'trip_trims.Move', 'trip_arm_signs.How', 'trip_horizon.Models'].some(x => x === c || x === `${t}.${c}`) && of('string') === cells.length) need(cells.every(x => x[c] === '') || cells.filter(x => x[c] === '').length > cells.length / 2, at(t, r), `${c} is empty.`, 'Fill it in. If it should be empty, write None.');
    }
  }
}
// The same name on screen twice would confuse players.
for (const t of ['weapons', 'effects', 'towers', 'merged_towers', 'cars', 'drivers', 'enemies', 'maps', 'difficulties']) table(t).forEach((r, i, all) => { const o = all.slice(0, i).find(x => x.DisplayName === r.DisplayName); need(!o, at(t, r), `It has the same DisplayName as ${o?.Name}: "${r.DisplayName}".`, 'Give it its own, probably the row was copied.'); });
// Row names repeat their columns, so a copied row that was only half changed shows up.
const two = n => String(n).padStart(2, '0'), ROWNAMES = {
  weapon_levels: r => `${r.Weapon}_${r.Level}`, tower_upgrades: r => `${r.Tower}_${r.Path}_${r.Tier}`, tower_stats: r => `${r.Tower}_${r.Path}_${r.Tier}_${r.Stat}`, garage_upgrades: r => `${r.Car}_${r.Part}_${r.Level}`, garage_stats: r => `${r.Car}_${r.Part}_${r.Level}_${r.Stat}`,
  unlocks: r => `${r.Kind}_${r.Unlocks}`, map_roads: r => `${r.Map}_${r.Road}`, map_road_points: r => `${r.Map}_${r.Road}_${two(r.Point)}`, map_sites: r => `${r.Map}_Site_${two(r.Site)}`, car_extras: r => r.Car };
for (const [t, name] of Object.entries(ROWNAMES)) for (const r of table(t)) need(r.Name === name(r), at(t, r), `By its columns this row should be called ${name(r)}.`, 'Correct the name or the columns, probably the row was copied.');

// ---------------------------------------------------------------- names that point to another table

// unfinished: this row may point to something that doesn't exist yet, unless it's clearly a typo.
const points = (t, r, c, all, to, unfinished) => { if (!r[c] && r[c] !== 0 || all.includes(r[c])) return; const close = typo(r[c], all);
  if (unfinished && close === undefined) say(todo, at(t, r), `${c} "${r[c]}" doesn't exist in ${to} yet.`, `Add it to ${to} before this row is Ready.`);
  else need(false, at(t, r), `${c} "${r[c]}" isn't in ${to}.`, close !== undefined ? `Did you mean "${close}"?` : didYouMean(r[c], all)); };
const parts = ['Engine', 'Suspension', 'Tires', 'Armor'], allModes = ['Playtest', 'First', ...new Set(table('maps').map(m => m.WaveMode))], bosses = table('enemies').filter(e => e.Kind === 'Boss').map(e => e.Name);
for (const m of table('merged_towers')) for (const c of ['Tower1', 'Tower2']) points('merged_towers', m, c, names('towers'), 'towers', !m.Ready);
for (const c of table('car_extras')) if (!c.Ready) points('car_extras', c, 'Car', names('cars'), 'cars', true);
for (const t of ['garage_upgrades', 'garage_stats']) for (const r of table(t)) { points(t, r, 'Car', names('cars'), 'cars'); points(t, r, 'Part', parts, 'the four parts'); need(r.Level >= 1 && r.Level <= 10, at(t, r), `Level ${r.Level} doesn't exist.`, 'Parts have levels 1 to 10.'); }
for (const t of ['tower_upgrades', 'tower_stats']) for (const r of table(t)) { const o = row('towers', r.Tower); if (!o) continue;
  points(t, r, 'Path', [o.PathA, o.PathB, ...(t === 'tower_stats' ? ['Base'] : [])], `the paths of ${o.Name} in towers`); need(r.Path === 'Base' ? r.Tier === 0 : r.Tier >= 1 && r.Tier <= 6, at(t, r), `Path ${r.Path} has no tier ${r.Tier}.`, 'Base has only tier 0, and every path has tiers 1 to 6.'); }
for (const t of ['map_roads', 'map_road_points', 'map_sites', 'map_loot_spots']) for (const r of table(t)) points(t, r, 'Map', names('maps'), 'maps');
for (const r of table('map_road_points')) need(table('map_roads').some(x => x.Map === r.Map && x.Road === r.Road), at('map_road_points', r), `${r.Map} has no road ${r.Road} in map_roads.`, 'Correct Road, or add the road.');
for (const r of [...table('wave_scaling')]) points('wave_scaling', r, 'Mode', allModes, 'the WaveMode column of maps');
for (const m of table('maps')) for (const c of ['MidBoss', 'EndBoss']) if (row('enemies', m[c])) points('maps', m, c, bosses, 'the bosses of enemies');
for (const b of table('boss_moves')) if (row('enemies', b.Boss)) points('boss_moves', b, 'Boss', bosses, 'the bosses of enemies');
for (const w of table('weapons')) {
  if (w.LongerLastingStat !== 'None') points('weapons', w, 'LongerLastingStat', ['Reach', 'Damage', 'Seconds', 'Bounces'], 'the stats Arsenal::MakeShot scales with LongerLastingStat');
  need((w.LongerLastingStat === 'None') === (w.LongerLastingShare === 0), at('weapons', w), `LongerLastingStat is "${w.LongerLastingStat}" while LongerLastingShare is ${w.LongerLastingShare}.`, 'Set LongerLastingShare to 0 when LongerLastingStat is None, and above 0 otherwise.');
}
for (const u of table('unlocks')) { const to = {Race: 'maps', Tower: 'towers'}[u.Kind]; if (to) points('unlocks', u, 'Unlocks', names(to), to); points('unlocks', u, 'OpensWith', names('maps'), 'maps'); }
// Cross-table references in the remaining tables.
const mapNames = names('maps'), trackNames = names('race_tracks'), carAndSecretNames = [...names('cars'), ...names('secret_cars')];
for (const s of table('merge_effect_stats')) {
  points('merge_effect_stats', s, 'Weapon', names('super_weapons'), 'super_weapons');
  need(s.Name === `${s.Weapon}_${s.Stat}`, at('merge_effect_stats', s), `By its columns this row should be called ${s.Weapon}_${s.Stat}.`, 'Correct Name, Weapon or Stat.');
}
for (const l of table('merged_looks')) points('merged_looks', l, 'Name', names('merged_towers'), 'merged_towers');
for (const m of table('merged_towers')) need(!table('merged_looks').length || row('merged_looks', m.Name), at('merged_towers', m), 'It has no row in merged_looks.', `Add ${m.Name} to data/merged_looks.csv.`);
for (const e of table('enemy_moves')) if (e.Enemy !== 'All') points('enemy_moves', e, 'Enemy', names('enemies'), 'enemies');
for (const b of table('boss_tips')) points('boss_tips', b, 'Name', bosses, 'the bosses of enemies');
for (const e of table('enemy_tips')) {
  points('enemy_tips', e, 'Name', names('enemies'), 'enemies');
  need(e.Tip && e.Tip.length <= 80, at('enemy_tips', e), 'Its Tip is empty or longer than 80 letters.', 'It has to fit in two lines on the sign.');
}
for (const e of table('enemies')) if (e.Kind !== 'Boss') need(!table('enemy_tips').length || row('enemy_tips', e.Name), at('enemies', e), 'It has no line in enemy_tips.', `Add ${e.Name} to data/enemy_tips.csv.`);
for (const t of ['map_events', 'map_tricks', 'map_zones', 'wildlife', 'floating_things']) for (const r of table(t)) points(t, r, 'Map', mapNames, 'maps');
const guardMaps = [...mapNames, ...trackNames];
for (const g of table('map_guards')) points('map_guards', g, 'Map', guardMaps, 'maps or race_tracks');
// Races only know the shopping cart's wheel (RaceCartWheel.cpp). All other finds are in rounds.
for (const f of table('find_spots')) points('find_spots', f, 'Map', f.Kind === 'CartWheel' ? guardMaps : mapNames, f.Kind === 'CartWheel' ? 'maps or race_tracks' : 'maps');
// On a longer version of a race's track, everything that a table puts somewhere needs its new place. The nearest bit of road is not enough: shortcuts and the land grew differently.
for (const track of trackNames.filter(t => fs.existsSync(path.join(ROOT, 'Game/Tools/races/longer', `${t}.json`)))) {
  const moved = table('race_moved').filter(r => r.Track === track), known = (x, y) => moved.some(r => Math.abs(r.X - x) < 0.05 && Math.abs(r.Y - y) < 0.05);
  const fix = 'Run Game/Tools/stretch_race.py with --placed for this track.';
  for (const g of table('map_guards').filter(g => g.Map === track)) need(known(g.X, g.Y) && known(g.ToX, g.ToY), at('map_guards', g), 'It has no place in race_moved.csv for the longer track.', fix);
  for (const f of table('find_spots').filter(f => f.Map === track)) need(known(f.X, f.Y), at('find_spots', f), 'It has no place in race_moved.csv for the longer track.', fix);
}
for (const b of table('finale_bosses')) points('finale_bosses', b, 'Enemy', names('enemies'), 'enemies');
for (const t of ['finale_cars', 'duck_places']) for (const r of table(t)) points(t, r, 'Name', carAndSecretNames, 'cars or secret_cars');
for (const t of ['race_belts', 'race_places']) for (const r of table(t)) points(t, r, 'Track', trackNames, 'race_tracks');
for (const r of table('race_rivals')) points('race_rivals', r, 'Type', names('race_types'), 'race_types');
for (const r of table('race_tracks')) points('race_tracks', r, 'OpensMap', mapNames, 'maps');
for (const c of table('secret_cars')) points('secret_cars', c, 'Like', names('cars'), 'cars');
for (const s of table('strips')) points('strips', s, 'Paint', names('strip_paints'), 'strip_paints');
for (const h of table('tank_hats')) {
  if (h.Map !== 'Any') points('tank_hats', h, 'Map', mapNames, 'maps');
  if (h.Foe) points('tank_hats', h, 'Foe', names('enemies'), 'enemies');
}

// Achievements. Game Center takes 100 of them with 1,000 points, and Steam shows 100 until Valve has looked at the game. docs/store-features.md has the sources.
const trophies = table('trophies'), trophyPictures = new Set(['', 'icons', 'towers'].flatMap(f => files(path.join(ART, 'screens/unreal', f), '.png').map(x => x.slice(0, -4))));
need(trophies.length <= 100, 'data/trophies.csv', `It has ${trophies.length} achievements.`, 'Game Center takes 100 at most. Take some out.');
need(trophies.reduce((sum, t) => sum + t.Points, 0) <= 1000, 'data/trophies.csv', `Its points add up to ${trophies.reduce((sum, t) => sum + t.Points, 0)}.`, 'Game Center takes 1,000 at most. Lower some.');
trophies.forEach((t, i) => {
  const same = trophies.slice(0, i).find(o => String(o.Name).toLowerCase() === String(t.Name).toLowerCase() || o.DisplayName === t.DisplayName || (o.Stat === t.Stat && o.Amount === t.Amount));
  need(!same, at('trophies', t), `It's the same as ${same?.Name}: one name, or one number to reach.`, 'Change one of them.');
  need(t.Points >= 1 && t.Points <= 100, at('trophies', t), `${t.Points} points.`, 'Game Center takes 1 to 100.');
  need(t.DisplayName && t.What && String(t.DisplayName).length <= 50 && String(t.What).length <= 120, at('trophies', t), 'Its name or text is missing or too long for the signs.', 'At most 50 letters for the name and 120 for the text.');
  need(!/wipeout/i.test(`${t.Name} ${t.DisplayName} ${t.What}`), at('trophies', t), "It has the game's name in it.", 'The name may still change, and what the stores have can never be renamed. Use other words.');
  need(!trophyPictures.size || trophyPictures.has(t.Icon), at('trophies', t), `There is no picture ${t.Icon}.`, 'Take one from art/screens/unreal.');
  if (/^Won_/.test(t.Stat)) need(mapNames.includes(t.Stat.slice(4)), at('trophies', t), `There is no map ${t.Stat.slice(4)}.`, 'Use a name from data/maps.csv.');
});
for (const b of table('boards')) {
  need(['Time', 'ExtraWaves'].includes(b.Kind), at('boards', b), `There is no kind ${b.Kind}.`, 'Write Time or ExtraWaves.');
  need((b.Kind === 'Time' ? trackNames : [...mapNames]).includes(b.Of), at('boards', b), `There is no ${b.Kind === 'Time' ? 'race' : 'map'} ${b.Of}.`, 'Use a name from data/race_tracks.csv or data/maps.csv.');
  need(b.Name === `${b.Kind === 'Time' ? 'Race' : 'Endless'}_${b.Of}`, at('boards', b), 'The game looks for it under another name.', 'Call it Race_ or Endless_ and then what it is of.');
}

// ---------------------------------------------------------------- levels, tiers, waves and roads without gaps

// Within every group the numbers have to run from first without a gap and without a double.
function counts(t, group, c, first, last, only) {
  const groups = new Map(); for (const r of table(t)) { const k = group(r); groups.set(k, [...groups.get(k) ?? [], r]); }
  for (const [k, rows] of groups) {
    if (only && !only.includes(k)) continue; // a misspelled group, reported above
    const have = new Map(); for (const r of rows) { need(!have.has(r[c]), at(t, r), `${[k, c, r[c]].filter(x => x !== '').join(' ')} is there twice, the other one is in line ${have.get(r[c])}.`, 'Correct the number, or remove one of the rows.'); have.set(r[c], line(r)); }
    const top = last ?? Math.max(first, ...rows.map(r => r[c]).filter(Number.isInteger)), gaps = []; for (let n = first; n <= top && gaps.length < 50; n++) if (!have.has(n)) gaps.push(n);
    need(!gaps.length, `data/${t}.csv${k === '' ? '' : `, ${k}`}`, `${c} ${gaps.join(', ')} ${gaps.length > 1 ? 'are' : 'is'} missing.`, `${c} has to run from ${first} to ${top} without gaps.`);
    for (const r of rows) need(typeof r[c] !== 'number' || Number.isInteger(r[c]) && r[c] >= first && r[c] <= top, at(t, r), `${c} ${r[c]} is outside ${first} to ${top}.`, 'Correct the number.');
  }
}
const rule = n => row('rules', n)?.Value;
counts('weapon_levels', r => r.Weapon, 'Level', 1); counts('wave_scaling', r => r.Mode, 'Wave', 1, undefined, allModes); counts('map_roads', r => r.Map, 'Road', 1); counts('map_sites', r => r.Map, 'Site', 1); counts('map_road_points', r => `${r.Map} road ${r.Road}`, 'Point', 0);
counts('water_tank', () => '', 'LookState', 0);
for (const u of table('tower_upgrades')) { const o = table('tower_upgrades').find(x => x.Tower === u.Tower && x.Path === u.Path && x.Tier === u.Tier); need(o === u, at('tower_upgrades', u), `${u.Tower} ${u.Path} ${u.Tier} is there twice, the other one is in line ${line(o)}.`, 'Correct Tier, or remove one of the rows.'); }
for (const e of table('effects')) for (const p of ['Level', ...(e.Stat2 === 'None' ? [] : ['Stat2Level'])]) for (const n of [2, 3]) need(!(Math.abs(e[p + n]) <= Math.abs(e[p + (n - 1)])), at('effects', e), `${p}${n} is no stronger than ${p}${n - 1}.`, 'Make every level stronger.');

// ---------------------------------------------------------------- rows that have to make sense together

for (const w of table('wave_scaling')) {
  const rows = table('waves').filter(x => x.Mode === w.Mode && x.Wave === w.Wave), before = table('wave_scaling').find(x => x.Mode === w.Mode && x.Wave === w.Wave - 1);
  need(rows.length, at('wave_scaling', w), `Wave ${w.Wave} of ${w.Mode} has no enemies.`, 'Add its rows to waves.'); need(!before || w.RoadsOpen >= before.RoadsOpen, at('wave_scaling', w), 'It has fewer open roads than the wave before.', 'Roads never close again, so raise RoadsOpen.');
  for (const m of table('maps').filter(m => m.WaveMode === w.Mode)) { const n = table('map_roads').filter(r => r.Map === m.Name).length; need(!n || w.RoadsOpen <= n, at('wave_scaling', w), `RoadsOpen is ${w.RoadsOpen}, but ${m.Name} has ${n} roads.`, 'Lower it, or add the road to map_roads.'); }
  for (const r of rows) need(r.Road <= w.RoadsOpen, at('waves', r), `Road ${r.Road} isn't open yet in this wave. Only ${w.RoadsOpen} ${w.RoadsOpen === 1 ? 'is' : 'are'}.`, 'Use a road that\'s open, or 0 for all open roads.');
}
for (const r of table('waves')) need(r.Count > 0 && r.GroupSize > 0, at('waves', r), 'Count and GroupSize must be above 0.', 'Correct them, or remove the row.');
for (const s of table('map_sites')) need(!s.Group || table('map_sites').some(x => x !== s && x.Map === s.Map && x.Group === s.Group), at('map_sites', s), `Group ${s.Group} has only this one square, so its towers can never merge.`, 'Give a neighbor the same Group, or write 0 for a single square.');
// The few special squares: six to eight on every map, one of each kind at least.
for (const s of table('map_sites')) if (s.Kind) points('map_sites', s, 'Kind', names('square_kinds'), 'square_kinds');
for (const m of table('maps')) { const all = table('map_sites').filter(s => s.Map === m.Name), own = all.filter(s => s.Kind);
  if (all.length < 8) continue; // a map without squares to choose from, like the small ones in the tests
  need(own.length >= 6 && own.length <= 8, at('maps', m), `${m.Name} has ${own.length} special squares.`, 'Give 6 to 8 of its rows in map_sites a Kind.');
  for (const k of names('square_kinds')) need(own.some(s => s.Kind === k), at('maps', m), `${m.Name} has no special square of the kind ${k}.`, 'Give one of its rows in map_sites this Kind.');
  // One merged pair may have two: both squares of one group, with different kinds. At most once on a map.
  const close = own.flatMap((s, i) => own.slice(i + 1).filter(o => Math.hypot(s.X - o.X, s.Y - o.Y) < 24).map(o => [s, o]));
  need(close.length <= 1, at('maps', m), `${m.Name} has ${close.length} pairs of special squares side by side.`, 'Leave one, or merged pairs with two of them stop being special.');
  for (const [s, o] of close) need(s.Group && s.Group === o.Group && s.Kind !== o.Kind, at('map_sites', s), `It is close to the special square ${o.Site}, but they can't merge or give the same.`, 'Give both the same Group and different kinds, or choose another one.'); }
for (const e of table('endless_waves')) for (const m of table('maps')) need(table('wave_scaling').some(w => w.Mode === m.WaveMode && w.Wave === e.CopyOfWave), at('endless_waves', e), `${m.Name} has no wave ${e.CopyOfWave} to copy.`, 'Correct CopyOfWave.');
need(rule('EndlessBossEvery') === undefined || rule('EndlessBossEvery') === table('endless_waves').length, at('rules', row('rules', 'EndlessBossEvery')), `It's ${rule('EndlessBossEvery')}, but endless_waves has ${table('endless_waves').length} steps.`, 'Make them the same.');
const sum = c => Math.round(table('loot').reduce((q, r) => q + r[c], 0)*1e6)/1e6; need(sum('BaseChance') === 1, 'data/loot.csv', `The BaseChance numbers add up to ${sum('BaseChance')}.`, 'They must add up to 1.'); need(sum('ChancePerLuck') === 0, 'data/loot.csv', `The ChancePerLuck numbers add up to ${sum('ChancePerLuck')}.`, 'They must add up to 0, or luck makes loot appear or disappear.');
const looks = [...table('water_tank')].sort((a, b) => a.LookState - b.LookState); looks.forEach((l, i) => need(i === 0 ? l.FromHealthShare === 1 : l.FromHealthShare < looks[i-1].FromHealthShare, at('water_tank', l), 'FromHealthShare has to start at 1 and drop with every LookState.', 'Correct FromHealthShare.'));

const pairs = (t, a, b) => table(t).forEach((r, i, all) => { const same = x => [x[a], x[b]].sort().join(), o = all.slice(0, i).find(x => same(x) === same(r)); need(!o, at(t, r), `${o?.Name} is already made from the same two: ${r[a]} and ${r[b]}.`, 'Change one of the two rows.'); need(r[a] !== r[b], at(t, r), `${a} and ${b} are the same: ${r[a]}.`, 'It takes two different ones.'); });
pairs('merged_towers', 'Tower1', 'Tower2'); pairs('super_weapons', 'Weapon1', 'Weapon2');
for (const m of table('merged_towers')) need(m.WholeRoad || m.OnlyWet || m.Radius > 0, at('merged_towers', m), 'It hits nobody: WholeRoad and OnlyWet are False and Radius is 0.', 'Set one of the three.');
for (const s of table('super_weapons')) {
  const w = row('weapons', s.Name); need(!w || w.DisplayName === s.DisplayName, at('super_weapons', s), `It's called "${s.DisplayName}" here and "${w?.DisplayName}" in weapons.`, 'Use the same DisplayName.');
  for (const c of ['Weapon1', 'Weapon2']) need(row('weapons', s[c])?.Kind !== 'Super', at('super_weapons', s), `${c} ${s[c]} is a super weapon itself.`, 'Only normal weapons can merge.');
  need(s.EffectLevelNeeded >= 1 && s.EffectLevelNeeded <= (rule('EffectMaxLevel') ?? 3), at('super_weapons', s), `Effects have no level ${s.EffectLevelNeeded}.`, `Use 1 to ${rule('EffectMaxLevel') ?? 3}.`);
}
// Which effect evolves a weapon isn't in the table, because it's always one that opens a merge of that weapon.
for (const e of table('weapon_evolutions')) {
  need(row('weapons', e.Name) && row('weapons', e.Name).Kind !== 'Super', at('weapon_evolutions', e), `There's no normal weapon called ${e.Name}.`, 'Use a Name from weapons that isn\'t a super weapon.');
  need(table('super_weapons').some(s => s.Weapon1 === e.Name || s.Weapon2 === e.Name), at('weapon_evolutions', e), `${e.Name} is in no merge, so no effect can evolve it.`, 'Add a merge with it to super_weapons.');
  need(e.DamageShare > 0, at('weapon_evolutions', e), 'DamageShare must be above 0.', 'Write 1.25 for 25% more damage.');
  need(!e.Ready || row('weapons', e.Name)?.Ready, at('weapon_evolutions', e), 'Ready, but the weapon itself isn\'t.', 'Set it to False until the weapon is in the game.');
}
for (const s of table('weapon_evolution_stats')) need(row('weapon_evolutions', s.Weapon) && s.Name === `${s.Weapon}_${s.Stat}`, at('weapon_evolution_stats', s), `Its Name should be ${s.Weapon}_${s.Stat}, and ${s.Weapon} should have a row in weapon_evolutions.`, 'Correct Name, Weapon or Stat.');
// Everything that isn't there from the start needs a way to open it, one that players can reach.
const order = names('maps'), opens = kind => table('unlocks').filter(u => u.Kind === kind).map(u => u.Unlocks);
for (const [t, kind] of [['maps', 'Map'], ['drivers', 'Driver']]) table(t).filter(r => !opens(kind).includes(r.Name)).slice(1).forEach(r => need(!table('unlocks').length, at(t, r), 'Nothing unlocks it, so nobody can ever pick it.', `Add a row with Kind ${kind} to unlocks.`));
for (const r of table('towers')) if (!r.Ready && !opens('Tower').includes(r.Name)) say(todo, at('towers', r), 'It has no row in unlocks, so it would be there from the start.', 'Add a row with Kind Tower to unlocks if players should earn it.');
table('unlocks').forEach((u, i, all) => { need(!all.slice(0, i).some(x => x.Kind === u.Kind && x.Unlocks === u.Unlocks), at('unlocks', u), `Another row already unlocks ${u.Unlocks}.`, 'Remove one of them.');
  if (u.Kind === 'Map') { need(u.Needs === 'StarsForMap' && !u.Amount, at('unlocks', u), 'All maps share one rule, StarsForMap in rules.', 'Write StarsForMap under Needs and leave Amount at 0.'); return; }
  if (u.Needs !== 'Stars') return; need(u.Amount <= 4*order.length, at('unlocks', u), `It needs ${u.Amount} stars, but there are only ${4*order.length}.`, 'Every map has 4 stars. Lower Amount.'); });
for (const r of table('rules').filter(r => r.Name === 'StarsForMap')) need(r.Value >= 1 && r.Value <= 4, at('rules', r), `A map has 4 stars, so nobody can get ${r.Value}.`, 'Use 1 to 4.');

// ---------------------------------------------------------------- words that the game or the simulation has to know

for (const [t, cols] of Object.entries({tower_stats: ['Stat'], effects: ['Stat', 'Stat2'], drivers: ['Stat'], unlocks: ['Needs'], car_extras: ['FavoriteGround', 'TowerBonus', 'Trick'], rules: ['Name'], garage_points: ['Name']})) for (const c of cols) {
  let known;
  for (const r of table(t)) {
    if (words.has(r[c]) || r[c] === 'None' || !r[c]) continue;
    known ??= [...new Set([...table(t).map(x => x[c]).filter(x => words.has(x)), ...explained])];
    const close = misspelled(r[c], known);
    if (close !== undefined) need(false, at(t, r), `Nothing knows the ${c === 'Name' ? 'name' : c} "${r[c]}".`, `Did you mean "${close}"?`); else say(todo, at(t, r), `Nothing uses ${r[c]} yet, neither the game nor the simulation.`, 'Build it in and explain it in data/README.md. If it only looks new, check the spelling.');
  }
}
// A number of a Ready tower that the game never asks for is an upgrade that does nothing.
const upgradeOf = s => `${s.Tower}_${s.Path}_${s.Tier}`;
// Keep the closing quote available as the next opening quote, just like separate substring searches.
const inQuotes = new Set();
for (const [, word] of allCode.matchAll(/"(?=(\w+)")/g)) inQuotes.add(word);
for (const t of table('towers')) {
  const unused = t.Ready === true && allCode ? table('tower_stats').filter(s => s.Tower === t.Name && words.has(s.Stat) && !inQuotes.has(s.Stat)) : [], ups = [...new Set(unused.map(upgradeOf))], stats = l => some([...new Set(l.map(s => s.Stat))]), fix = 'Build it into the game, or set the tower\'s Ready to False.';
  if (ups.length > 3) need(false, at('towers', t), `It's Ready, but the game never uses ${stats(unused)}. ${ups.length} of its upgrades don't fully work.`, fix);
  else for (const u of ups) { const l = unused.filter(s => upgradeOf(s) === u), up = row('tower_upgrades', u); need(false, up ? at('tower_upgrades', up) : at('tower_stats', l[0]), `${t.Name} is Ready, but the game never uses ${stats(l)}${up ? `, so this part of "${up.DisplayName}" does nothing` : ''}.`, fix); }
}
for (const t of Object.keys(d)) need(!listedFiles.length || listedFiles.includes(t), `data/${t}.csv`, 'The list of files in data/README.md doesn\'t have this table.', 'Add a line to the list.');

// ---------------------------------------------------------------- upgrades of a tower that set the same number

// FGameData::TowerStats takes the plain tower, then the first path's upgrades, then the second path's. An upgrade that sets a number
// gives way to an earlier one that took it further the same way from the plain tower. Four things that rule can't know are pointed out here.
// Whatever somebody has looked at and wants as it is goes into this list, as Tower.Number.
const meantSets = new Set(['LightningTower.Jumps', 'MaxVolume.TapeDamage', 'Whirlpool.PoolCount', 'ShirtCannon.TeamMost', 'ShirtCannon.Interval', 'ShirtCannon.TeamSeconds', 'ShirtCannon.TeamHit']);
for (const t of table('towers')) {
  const own = table('tower_stats').filter(s => s.Tower === t.Name), plain = new Map(own.filter(s => s.Path === 'Base').map(s => [s.Stat, s.Value]));
  for (const stat of new Set(own.filter(s => s.Path !== 'Base').map(s => s.Stat))) {
    if (meantSets.has(`${t.Name}.${stat}`)) continue;
    const of = p => own.filter(s => s.Stat === stat && s.Path === p).sort((x, y) => x.Tier - y.Tier), a = of(t.PathA), b = of(t.PathB), sets = l => l.filter(s => s.Op === 'Set'), usual = plain.get(stat);
    const side = s => Math.sign(s.Value - usual), allow = `If it's meant, add "${t.Name}.${stat}" to meantSets in sim/check-data.mjs.`;
    if (sets(a).length && sets(b).length && typeof usual !== 'number')
      say(warnings, at('tower_stats', sets(b)[0]), `Both paths of ${t.Name} set ${stat}, and the plain tower has no ${stat}. So the game can't tell which is better, and ${t.PathB} always replaces what ${t.PathA} set.`, `Give the plain tower a row for ${stat}. ${allow}`);
    if (sets(b).length && a.some(s => s.Op !== 'Set'))
      say(warnings, at('tower_stats', sets(b)[0]), `${t.PathB} sets ${stat} of ${t.Name}, which throws away what ${a.find(s => s.Op !== 'Set').Name} of ${t.PathA} ${a.find(s => s.Op !== 'Set').Op === 'Add' ? 'added' : 'multiplied'}.`, `Add or multiply in ${t.PathB} as well, if both should count. ${allow}`);
    if (typeof usual !== 'number') continue;
    const same = sets(a).find(x => side(x) && sets(b).some(y => side(y) === side(x)));
    if (same)
      say(warnings, at('tower_stats', sets(b).find(y => side(y) === side(same))), `Both paths of ${t.Name} set ${stat} ${side(same) > 0 ? 'above' : 'below'} the plain tower's ${usual}. The game keeps whichever is further from ${usual}. If further is worse for this number, the worse one wins.`, `Check that further from ${usual} is better. ${allow}`);
    for (const l of [a, b]) for (const s of sets(l)) { const o = sets(l).find(x => x.Tier < s.Tier && side(x) === side(s) && side(s) && Math.abs(x.Value - usual) > Math.abs(s.Value - usual));
      if (o) say(warnings, at('tower_stats', s), `This row never counts: ${o.Name} of the same path already set ${stat} to ${o.Value}, further from the plain tower's ${usual} than ${s.Value}.`, `Remove the row, or use a value beyond ${o.Value}. ${allow}`); }
  }
}

// ---------------------------------------------------------------- code -> table lookups that point to nothing

const stripCpp = s => s.replace(/\/\/[^\n]*|\/\*[\s\S]*?\*\/|'(?:\\.|[^'\\\n]){1,4}'|"(?:\\.|[^"\\\n])*"/g, m => m.startsWith('//') ? '' : m.startsWith('/*') ? m.replace(/[^\n]/g, '') : m);
const cppStringsOf = s => { const out = new Set(); for (const m of s.matchAll(/'(?:\\.|[^'\\\n]){1,4}'|"([^"\\\n]*(?:\\.[^"\\\n]*)*)"/g)) if (m[1] !== undefined) out.add(m[1]); return out; };
const cleanCode = Object.fromEntries(Object.entries(code).map(([f, s]) => [f, stripCpp(s)]));
const fileStrings = Object.fromEntries(Object.entries(cleanCode).map(([f, s]) => [f, cppStringsOf(s)]));
const cppStrings = new Set(Object.values(fileStrings).flatMap(st => [...st]));
if (allCode) {
  const rowSet = t => new Set(names(t)), ruleSet = rowSet('rules'), raceRuleSet = rowSet('race_rules'), finaleSet = rowSet('finale');
  const mergePairSet = new Set(table('merge_effect_stats').map(r => `${r.Weapon}|${r.Stat}`)), mergeRowSet = rowSet('merge_effect_stats');
  const mapTrickSet = new Set(table('map_tricks').map(r => `${r.Map}|${r.Number}`)), mapZoneSet = new Set(table('map_zones').map(r => `${r.Map}|${r.Kind}`));
  const bossMoveSet = rowSet('boss_moves'), freshBoss = {Lobster: 'LordThermidor', Hen: 'BigBrenda', Baggage: 'ExcessBaggage', Clock: 'CuckooKlaus', Mouse: 'PlanetGouda'};
  for (const [f, s] of Object.entries(cleanCode)) {
    const placeOf = idx => `Game/Source/WipeoutBuggy/${f} line ${idx + 1}`;
    s.split('\n').forEach((l, i) => {
      if (!l.includes('"')) return; // every lookup below names its table or row in quotes
      const loc = placeOf(i);
      for (const [, t] of l.matchAll(/\bTable\(\s*(?:TEXT\()?"([A-Za-z0-9_]+)"\)?\s*\)/g))
        need(Boolean(d[t]), loc, `It reads Table("${t}"), but data/${t}.csv doesn't exist.`, () => didYouMean(t, Object.keys(d)));
      for (const [, t, rn] of l.matchAll(/\bTable\(\s*(?:TEXT\()?"([A-Za-z0-9_]+)"\)?\s*\)\.(?:Find|Get)\(\s*(?:TEXT\()?"([A-Za-z0-9_]+)"\)?\s*\)/g))
        if (d[t]) need(Boolean(row(t, rn)), loc, `It asks data/${t}.csv for row "${rn}", which isn't there.`, () => didYouMean(rn, names(t)));
      for (const [, pre, rn] of l.matchAll(/(FGameData::Get\(\)\.|Round->|(?<!Race)Data\.)Rule\(\s*(?:TEXT\()?"([A-Za-z0-9_]+)"\)?\s*\)/g))
        if (!(f.includes('Race') && pre === 'Data.')) need(ruleSet.has(rn), loc, `It reads Rule("${rn}"), which isn't in data/rules.csv.`, () => didYouMean(rn, ruleSet));
      for (const [, rn] of l.matchAll(/\bFRaceData::Get\(\)\.(?:Rule|PlainRule|TryRule)\(\s*(?:TEXT\()?"([A-Za-z0-9_]+)"\)?/g))
        need(raceRuleSet.has(rn), loc, `It reads race rule "${rn}", which isn't in data/race_rules.csv.`, () => didYouMean(rn, raceRuleSet));
      for (const [, rn] of l.matchAll(/\bFFinalePlan::Get\(\)\.Rule\(\s*(?:TEXT\()?"([A-Za-z0-9_]+)"\)?\s*\)/g))
        need(finaleSet.has(rn), loc, `It reads finale rule "${rn}", which isn't in data/finale.csv.`, () => didYouMean(rn, finaleSet));
      for (const [, w, st] of l.matchAll(/\bFMergeNumbers::Get\(\s*(?:TEXT\()?"([A-Za-z0-9_]+)"\)?\s*,\s*(?:TEXT\()?"([A-Za-z0-9_]+)"\)?\s*\)/g))
        need(mergePairSet.has(`${w}|${st}`), loc, `It reads merge stat ${w}_${st}, which isn't in data/merge_effect_stats.csv.`, `Add ${w}_${st} to data/merge_effect_stats.csv, or correct the name.`);
      for (const [, rn] of l.matchAll(/\bFMergeNumbers::Value\(\s*(?:TEXT\()?"([A-Za-z0-9_]+)"\)?\s*\)/g))
        need(mergeRowSet.has(rn), loc, `It reads merge row "${rn}", which isn't in data/merge_effect_stats.csv.`, () => didYouMean(rn, mergeRowSet));
      for (const [, mp, nm] of l.matchAll(/\b(?:FMapValue\s+\w+\s*\(|FMapTables::Number\()\s*(?:TEXT\()?"([A-Za-z0-9_]+)"\)?\s*,\s*(?:TEXT\()?"([A-Za-z0-9_]+)"\)?\s*\)/g))
        need(mapTrickSet.has(`${mp}|${nm}`), loc, `It reads map trick ${mp}/${nm}, which isn't in data/map_tricks.csv.`, `Add ${mp}/${nm} to data/map_tricks.csv, or correct the name.`);
      for (const [, mp, list] of l.matchAll(/\bFMapTables::Lines\([^,]+,\s*(?:TEXT\()?"([A-Za-z0-9_]+)"\)?\s*,\s*\{([^}]+)\}/g))
        for (const [, nm] of list.matchAll(/TEXT\("([A-Za-z0-9_]+)"\)/g))
          need(mapTrickSet.has(`${mp}|${nm}`), loc, `It puts map trick ${mp}/${nm} on F1, which isn't in data/map_tricks.csv.`, `Add ${mp}/${nm} to data/map_tricks.csv, or correct the name.`);
      for (const [, mp, kind] of l.matchAll(/\bFMapTables::Zones?\(\s*(?:TEXT\()?"([A-Za-z0-9_]+)"\)?\s*,\s*(?:TEXT\()?"([A-Za-z0-9_]+)"\)?\s*\)/g))
        need(mapZoneSet.has(`${mp}|${kind}`), loc, `It asks data/map_zones.csv for ${mp}/${kind}, which isn't there.`, `Add a ${kind} row for ${mp} to data/map_zones.csv.`);
      for (const [, rn] of l.matchAll(/\bFBossMoves::(?:Num|Usual)\(\s*(?:TEXT\()?"([A-Za-z0-9_]+)"\)?/g))
        need(bossMoveSet.has(rn), loc, `It reads boss move "${rn}", which isn't in data/boss_moves.csv.`, () => didYouMean(rn, bossMoveSet));
      for (const [, who, st] of l.matchAll(/\bFFreshBosses::Num\(\s*EFreshBoss::(\w+)\s*,\s*(?:TEXT\()?"([A-Za-z0-9_]+)"\)?/g))
        if (freshBoss[who]) need(bossMoveSet.has(`${freshBoss[who]}_${st}`), loc, `It reads boss move "${freshBoss[who]}_${st}", which isn't in data/boss_moves.csv.`, () => didYouMean(`${freshBoss[who]}_${st}`, bossMoveSet));
    });
  }

  // ---------------------------------------------------------------- columns and rows nobody reads in C++
  // Pre-existing gaps documented in docs/findings/tables-against-code.md stay in todo so CI stays green while any new drift fails immediately.
  const docOrSimColumns = new Set(['balance_before.Table', 'balance_before.Row', 'balance_before.Column', 'balance_before.Before', 'balance_before.Now', 'balance_before.Why', 'find_spots.Where', 'garage_points.PerWhat', 'map_roads.BuggyDriveM', 'strips.Columns', 'strips.Rows', 'towers.Squares']);
  const knownUnreadColumns = new Set(['car_extras.TowerBonus', 'items.PerWave', 'items.Uses', 'items.WakeCount', 'items.Seconds', 'items.Speed', 'items.Ready']);
  for (const [t, rows] of Object.entries(d)) for (const c of Object.keys(rows[0] ?? {})) {
    if (t === 'items' || c === 'Name' || docOrSimColumns.has(`${t}.${c}`) || cppStrings.has(c)) continue;
    const key = `${t}.${c}`;
    say(knownUnreadColumns.has(key) ? todo : mistakes, `data/${t}.csv`, `No C++ code in Game/Source/WipeoutBuggy reads the column "${c}".`, 'Read it in C++, or document/remove it if it is only for sim or tools.');
  }
  const itemStrings = new Set(['Items.cpp', 'ItemActs.cpp', 'Items.h'].flatMap(f => [...(fileStrings[f] ?? [])]));
  for (const c of Object.keys(table('items')[0] ?? {})) {
    if (['Name', 'DisplayName', 'What'].includes(c) || itemStrings.has(c)) continue;
    const key = `items.${c}`;
    say(knownUnreadColumns.has(key) ? todo : mistakes, 'data/items.csv', `Items C++ never reads column "${c}" from data/items.csv (it is hardcoded in Items.h / Items.cpp).`, 'Read it via InData() instead of hardcoding it.');
  }

  const knownUnreadRows = new Set([
    'rules.DragDamageShare', 'rules.EndlessBossEvery',
    'strips.Water_Mist', 'strips.Puddle', 'strips.Slush_Bits', 'strips.Foam_Pop', 'strips.Foam_Front',
    'strips.Spark_Spray', 'strips.Twinkle', 'strips.Fog_Creep', 'strips.Cold_Breath', 'strips.Smoke_Column',
    'strip_paints.River', 'strip_paints.DamLake', 'strip_paints.Bubblegum', 'strip_paints.Steam',
  ]);
  for (const t of ['rules', 'race_rules', 'finale', 'endless', 'finds', 'surprises']) for (const r of table(t)) {
    if (cppStrings.has(r.Name)) continue;
    say(knownUnreadRows.has(`${t}.${r.Name}`) ? todo : mistakes, at(t, r), `No C++ code reads "${r.Name}" from data/${t}.csv.`, 'Read it in C++, or remove the dead row.');
  }
  for (const s of table('weapon_evolution_stats')) need(cppStrings.has(s.Stat), at('weapon_evolution_stats', s), `No C++ code reads evolution stat "${s.Stat}".`, 'Add an FTrickNumber or Trick() lookup for it, or remove the row.');
  for (const e of table('enemy_moves')) need(cppStrings.has(e.Name) || cppStrings.has(e.Stat), at('enemy_moves', e), `No C++ code reads enemy move "${e.Name}" (Stat "${e.Stat}").`, 'Read it in SpecialEnemies.cpp / NewerEnemies.cpp, or remove the row.');
  const bossStrings = new Set(Object.entries(fileStrings).filter(([f]) => /Boss|Fresh|RoundSave|Crowd/.test(f)).flatMap(([, st]) => [...st]));
  for (const b of table('boss_moves')) {
    const suffix = b.Name.startsWith(`${b.Boss}_`) ? b.Name.slice(b.Boss.length + 1) : b.Name;
    need(bossStrings.has(b.Name) || bossStrings.has(suffix), at('boss_moves', b), `No boss C++ code reads "${b.Name}" (suffix "${suffix}").`, 'Read it via FBossMoves::Of / FFreshBosses::Num, or remove the row.');
  }
  const knownUnreadMerges = new Set(['Tsunami', 'Pinball']);
  const mergeByWeapon = new Map();
  for (const s of table('merge_effect_stats')) mergeByWeapon.set(s.Weapon, [...(mergeByWeapon.get(s.Weapon) ?? []), s]);
  for (const [w, rows] of mergeByWeapon) {
    const mFiles = Object.keys(cleanCode).filter(f => f !== 'WeaponMerge.cpp' && fileStrings[f].has(w) && /FMerge(?:Act|Effect|Numbers)/.test(cleanCode[f]));
    if (!mFiles.length) {
      say(knownUnreadMerges.has(w) ? todo : mistakes, at('merge_effect_stats', rows[0]), `${w} has ${rows.length} rows in data/merge_effect_stats.csv, but no FMergeEffect / FMergeAct reads them in C++.`, 'Implement its merge effect in C++, or remove the unused rows.');
      continue;
    }
    const mStrings = new Set(mFiles.flatMap(f => [...fileStrings[f], ...(fileStrings[f.replace(/\.cpp$/, '.h')] ?? [])]));
    for (const r of rows) if (r.Stat !== 'On') need(mStrings.has(r.Stat) || mStrings.has(r.Name), at('merge_effect_stats', r), `${w}'s C++ (${mFiles.join(', ')}) never reads merge stat "${r.Stat}".`, 'Read it via Effect(TEXT("' + r.Stat + '")), or remove the dead row.');
  }
  const actTowerFiles = {Decoy: 'PhonyAct.cpp', Whirlpool: 'GurgleAct.cpp', RampTower: 'KickerAct.cpp', Lighthouse: 'GlareAct.cpp', LifeguardPost: 'WhistlerAct.cpp', MaxVolume: 'MaxAct.cpp', UrchinNursery: 'OuchAct.cpp', HermitCrab: 'SubletAct.cpp', ShirtCannon: 'ToppsAct.cpp', Signpost: 'NorbertAct.cpp', Bank: 'ClamAct.cpp'};
  const knownUnusedInterval = new Set(['Lighthouse', 'LifeguardPost']);
  for (const [tw, f] of Object.entries(actTowerFiles)) {
    const tRow = row('towers', tw); if (!tRow?.Ready || !cleanCode[f]) continue;
    const intRows = table('tower_stats').filter(s => s.Tower === tw && s.Stat === 'Interval');
    if (intRows.length && !fileStrings[f].has('Interval') && !/\bRest\s*\(/.test(cleanCode[f]))
      say(knownUnusedInterval.has(tw) ? todo : mistakes, at('tower_stats', intRows[0]), `${tw} sets Interval in data/tower_stats.csv, but ${f} never reads Interval or calls Rest().`, 'Use Interval in the tower code, or remove the unused row.');
  }
  for (const s of table('strips')) if (!cppStrings.has(s.Name)) say(knownUnreadRows.has(`strips.${s.Name}`) ? todo : mistakes, at('strips', s), `No C++ code spawns strip "${s.Name}".`, 'Spawn it in FxStrips / FxField, or remove the unused strip.');
  const usedPaints = new Set(table('strips').map(s => s.Paint));
  for (const p of table('strip_paints')) if (!usedPaints.has(p.Name) && !cppStrings.has(p.Name)) say(knownUnreadRows.has(`strip_paints.${p.Name}`) ? todo : mistakes, at('strip_paints', p), `Neither data/strips.csv nor C++ uses strip paint "${p.Name}".`, 'Use it in data/strips.csv or C++, or remove the unused row.');

  // ---------------------------------------------------------------- values the code silently replaces and rows that can never come up
  const mostSlow = rule('MostSlow');
  if (typeof mostSlow === 'number') {
    const knownSlowOver = new Set(['BlackHoleDrain_3', 'BlackHoleDrain_4', 'BlackHoleDrain_5', 'AlienAbduction_1', 'SlipAndSlide_1', 'Whirlpool_Base_0_BigSlow']);
    for (const l of table('weapon_levels')) if (l.Slow > mostSlow) say(knownSlowOver.has(l.Name) ? todo : mistakes, at('weapon_levels', l), `Slow is ${l.Slow}, but ACrowd::Chill clamps it to rules.MostSlow (${mostSlow}) on normal surfers.`, `Keep Slow at or below ${mostSlow}, or raise MostSlow in data/rules.csv.`);
    for (const s of table('tower_stats')) if (['Slow', 'IceRoadSlow', 'BigSlow', 'LimpSlow'].includes(s.Stat) && s.Op === 'Set' && s.Value > mostSlow) say(knownSlowOver.has(s.Name) ? todo : mistakes, at('tower_stats', s), `${s.Stat} is ${s.Value}, but ACrowd::Chill clamps it to rules.MostSlow (${mostSlow}) on normal surfers.`, `Keep ${s.Stat} at or below ${mostSlow}, or raise MostSlow in data/rules.csv.`);
  }
  const mudTop = Number(/^Mud=\([^)]*TopSpeed=([0-9.]+)/m.exec(text(path.join(ROOT, 'Game/Config/DefaultBuggy.ini')))?.[1]);
  if (Number.isFinite(mudTop) && mudTop < 1) {
    const mudClamp = 0.5 / (1 - mudTop), knownSoftClamp = new Set(['Motorcycle', 'Dragster', 'RunawayPiano', 'LostLuggage', 'FlyingSaucer']);
    for (const g of table('garage_stats')) if (g.Stat === 'SoftGroundSlowdown' && g.Value > mudClamp) say(knownSoftClamp.has(g.Car) ? todo : mistakes, at('garage_stats', g), `SoftGroundSlowdown is ${g.Value} (> ${mudClamp.toFixed(2)}), so FCarInfo::Drive still clamps Mud TopSpeed to 0.5 after this upgrade.`, `Lower SoftGroundSlowdown below ${mudClamp.toFixed(2)}, or adjust the 0.5 floor in GameData.cpp.`);
  }
  for (const r of table('race_tracks')) need(r.RivalWait > 0, at('race_tracks', r), `RivalWait is ${r.RivalWait}, which RaceData.cpp silently replaces with 1.`, 'Use a number above 0, or change the fallback in RaceData.cpp.');
  for (const l of table('weapon_levels')) need(l.Size > 0, at('weapon_levels', l), `Size is ${l.Size}, which GameData.cpp silently replaces with 1.`, 'Use a number above 0.');
  for (const w of table('wave_scaling')) need(w.XpMultiplier > 0, at('wave_scaling', w), `XpMultiplier is ${w.XpMultiplier}, which GameData.cpp silently replaces with 1.`, 'Use a number above 0.');
  for (const m of table('map_tricks')) need(m.Value >= m.Least && m.Value <= m.Most, at('map_tricks', m), `Value ${m.Value} is outside [${m.Least}, ${m.Most}].`, 'Put Value inside Least..Most, or widen the range.');
  const validWaveModes = new Set([...allModes, 'Off']), offWaves = table('waves').filter(w => w.Mode === 'Off');
  for (const w of table('waves')) need(validWaveModes.has(w.Mode), at('waves', w), `Mode "${w.Mode}" isn't used by any map (or Playtest/Off), so this row can never spawn.`, () => didYouMean(w.Mode, validWaveModes));
  if (offWaves.length) say(todo, 'data/waves.csv', `${offWaves.length} rows have Mode "Off" and can never spawn in play.`, 'Remove shelved rows once they are no longer needed.');
}

// ---------------------------------------------------------------- pictures

// Loot pictures are named after the row: SharkPack -> shark-pack. The same rule as FLootScreen::Icon.
const dashed = n => n.replace(/(?<=[^A-Z])(?=[A-Z])/g, '-').toLowerCase(), slug = s => String(s).toLowerCase().replace(/[^a-z0-9]+/g, '-');
const iconDir = path.join(ART, 'screens/img/icons'), pictures = new Set(files(iconDir, '.png').map(f => f.slice(0, -4))), towerPictures = new Set(files(path.join(ART, 'screens/unreal/towers'), '.png').map(f => f.slice(0, -4)));
const drawn = new Map(); for (const a of fs.existsSync(ART) ? fs.readdirSync(ART) : []) for (const f of files(path.join(ART, a, 'icons'), '.png')) drawn.set(f.slice(0, -4), `art/${a}/icons/${f}`);
const carArt = new Map([...(code['MenuPrep.cpp'] || '').matchAll(/\{\s*"(\w+)",\s*TEXT\("[^"]*"\),\s*TEXT\("car-([a-z0-9-]+)"\)/g)].map(m => [m[1], m[2]])), artOf = c => carArt.get(c.Name) || slug(c.DisplayName);
const icon = (t, r, file, from = file) => { if (!pictures.has(file)) missing(t, r, `Its picture art/screens/img/icons/${file}.png is missing.`, drawn.has(from) ? `It's drawn already: ${drawn.get(from)}. Copy it with art/icons/source/to_screens.py.` : t === 'cars' ? 'Make it, or check the name the garage asks for in MenuPrep.cpp. Without that line the file is named after the DisplayName.' : `Make it, or check the ${t === 'drivers' ? 'DisplayName' : 'row\'s name'}, because the file is named after it.`); };
if (!pictures.size) skipped.push('pictures, because art/screens/img/icons isn\'t there');
else {
  for (const w of table('weapons')) icon('weapons', w, dashed(w.Name));
  live.effects = new Set(names('effects')); for (const e of table('effects')) icon('effects', e, dashed(e.Name));
  for (const r of table('drivers')) icon('drivers', r, `driver-${slug(r.DisplayName)}`, slug(r.DisplayName));
  // A car's art has a name of its own, the one the garage asks for in MenuPrep.cpp. For most cars it is the DisplayName, but the swan pedal boat's art is called "swan boat".
  for (const c of table('cars')) if (c.Name !== 'Buggy') icon('cars', c, `car-${artOf(c)}`, artOf(c)); // the buggy has its own big picture
  const list = /EnemyIcon\(FName Enemy\)[\s\S]*?Icons = \{([\s\S]*?)\};/.exec(code['RoundScreens.cpp'] ?? '')?.[1], shown = new Map([...(list ?? '').matchAll(/"(\w+)", TEXT\("([\w-]+)"\)/g)].map(m => [m[1], m[2]]));
  if (!list) skipped.push('pictures of enemies, because EnemyIcon in RoundScreens.cpp looks different now');
  else for (const e of table('enemies')) if (!shown.has(e.Name) && e.Name !== 'Surfer') missing('enemies', e, 'It has no picture of its own, so the game shows the basic surfer.', 'Make the picture and add it to EnemyIcon in RoundScreens.cpp.'); else icon('enemies', e, shown.get(e.Name) ?? 'enemy-surfer', dashed(e.Name));
  const boards = new Map([...(code['TowerLooks.inl'] ?? '').matchAll(/\{ TEXT\("(\w+)"\), TEXT\("(\w+)"\)/g)].map(m => [m[1], m[2]]));
  if (!boards.size) skipped.push('pictures of towers, because TowerLooks.inl looks different now');
  else for (const t of table('towers')) { const p = boards.get(t.Name), gone = p ? ['0', ...'ab'.split('').flatMap(x => [1, 2, 3, 4, 5, 6].map(n => x + n))].map(x => `${p}-${x}`).filter(f => !towerPictures.has(f)) : [];
    if (!p) missing('towers', t, 'It has no line in TowerLooks.inl, so the building screens would show the first tower instead.', 'Add its line and its 13 pictures in art/screens/unreal/towers.'); else if (gone.length) missing('towers', t, `Pictures missing in art/screens/unreal/towers: ${some(gone)}.`, 'Render them with art/icons/source/towers.py.'); }
}

// ---------------------------------------------------------------- sounds

const soundFile = path.join(ART, 'sound/sounds.csv'), soundRows = text(soundFile).trim().split('\n').slice(1).map((l, i) => { const c = [...l.replace('\r', '').matchAll(/("(?:[^"]|"")*"|[^,]*)(?:,|$)/g)].map(m => m[1].replace(/^"|"$/g, '').replaceAll('""', '"')); return {Name: c[0], Folder: c[1], Versions: Number(c[2]), Group: c[10], Use: c[11] ?? '', VersionPer: c[13] ?? '', place: `art/sound/sounds.csv line ${i + 2}, ${c[0]}`}; }), sound = new Map(soundRows.map(s => [s.Name, s]));
// GitHub's check has the table without the 3,900 WAV files.
const hasSounds = fs.existsSync(path.join(ART, 'sound/effects'));
if (soundRows.length && !hasSounds) skipped.push('the sound files, because art/sound/effects isn\'t there');
if (!soundRows.length) skipped.push('sounds, because art/sound/sounds.csv isn\'t there');
else {
  const listed = new Set();
  // Sounds that .gitignore names are too big for Git and come from elsewhere. Without them the game uses what it had before.
  const elsewhere = text(path.join(ROOT, '.gitignore')).split(/\r?\n/).filter(l => /^art\/sound\/.*\.wav$/.test(l)).map(l => new RegExp(`^${l.replace(/[.+?^${}()|[\]\\]/g, '\\$&').replaceAll('*', '[^/]*')}$`));
  for (const s of soundRows) if (hasSounds) { const all = Array.from({length: Math.max(1, s.Versions || 1)}, (_, i) => `${s.Name}${s.Versions > 1 ? `_${two(i + 1)}` : ''}.wav`), gone = all.filter(f => !fs.existsSync(path.join(ART, 'sound', s.Folder, f))); all.forEach(f => listed.add(`${s.Folder}/${f}`));
    const away = gone.filter(f => elsewhere.some(e => e.test(`art/sound/${s.Folder}/${f}`))), lost = gone.filter(f => !away.includes(f));
    need(!lost.length, s.place, `Files missing in art/sound/${s.Folder}: ${some(lost)}.`, 'Make them, or correct Versions.');
    if (away.length) say(todo, s.place, `Not in Git, and not here: ${some(away)}.`, 'art/sound/README.md says where they come from.'); }
  if (hasSounds) for (const folder of new Set(soundRows.map(s => s.Folder))) for (const f of files(path.join(ART, 'sound', folder), '.wav')) need(listed.has(`${folder}/${f}`), `art/sound/${folder}/${f}`, 'sounds.csv doesn\'t list this file, so the game never plays it.', 'Add it to sounds.csv, or raise Versions.');
  // Sounds with one version per driver, car and so on need exactly as many versions as there are rows.
  for (const s of soundRows) for (const [per, n, t] of [['by driver', table('drivers').length, 'drivers'], ['by car', table('cars').length, 'cars'], ['by difficulty', table('difficulties').length, 'difficulties'], ['by part', 4, 'parts']]) if (s.VersionPer === per && s.Versions !== n) say(s.Versions > n ? mistakes : todo, s.place, `It has ${s.Versions} versions, but there are ${n} ${t}.`, 'It needs one for each.');
  // "Shark pack: one shark jumps" belongs to the weapon Shark pack. A short form like "Duck army" counts for Rubber duck army.
  const label = s => s.Use.split(':')[0].toLowerCase(), called = (r, s) => s.Name.startsWith(r.Name.replace(/(?<=[^A-Z])(?=[A-Z])/g, '_').toLowerCase()) || s.Use.includes(':') && (label(s) === r.DisplayName.toLowerCase() || r.DisplayName.toLowerCase().endsWith(` ${label(s)}`));
  for (const w of table('weapons')) if (!soundRows.some(s => called(w, s))) missing('weapons', w, 'It has no sound in art/sound/sounds.csv.', `Add its sounds, with a Use that starts with "${w.DisplayName}:".`);
  for (const s of soundRows) if (['Weapons', 'Super weapons'].includes(s.Group)) need(table('weapons').some(w => called(w, s)), s.place, `Its Use starts with "${s.Use.split(':')[0]}", but no weapon is called that.`, () => didYouMean(s.Use.split(':')[0], table('weapons').map(w => w.DisplayName)));
  const groups = new Set(soundRows.map(s => s.Group.toLowerCase())), group = (t, r, g) => { if (!groups.has(g.toLowerCase())) missing(t, r, `It has no sounds: art/sound/sounds.csv has no Group "${g}".`, 'Add them, or use this name as their Group.'); };
  for (const t of table('towers')) group('towers', t, t.DisplayName); for (const c of table('cars')) group('cars', c, c.Name === 'Buggy' ? 'Buggy' : `Car: ${artOf(c).replace(/-/g, ' ')}`); for (const e of table('enemies')) if (e.Kind === 'Boss') group('enemies', e, `Boss: ${e.DisplayName.toLowerCase()}`);
  // What the game's code plays: an event from the list in SoundBoard.cpp, which may only name sounds that exist, or a sound by its own name.
  const cues = /Cues\(\)\s*\{([\s\S]*?)\n\t\}/.exec(code['SoundBoard.cpp'] ?? '')?.[1]?.replace(/#include "(\w+\.inl)"/g, (_, f) => code[f] ?? '');
  if (!cues) skipped.push('which sounds the game plays, because Cues() in SoundBoard.cpp looks different now');
  else {
    const soundFix = (name, choices, fallback) => {
      const close = typo(name, choices);
      return close ? `Did you mean "${close}"?` : fallback;
    };
    for (const [, n] of cues.matchAll(/TEXT\("(\w+)"\)/g)) {
      need(sound.has(n), 'Game/Source/WipeoutBuggy/SoundBoard.cpp', `It plays "${n}", which isn't in art/sound/sounds.csv.`,
        () => soundFix(n, sound.keys(), 'Add the sound, or play another one.'));
    }
    const events = new Set([...cues.matchAll(/\{ "(\w+)", \{ \{/g)].map(m => m[1]));
    for (const [f, c] of Object.entries(code)) c.split('\n').forEach((l, i) => {
      for (const [, call] of l.matchAll(/\bNoise(?:2D)?\(([^;]*);/g)) {
        const first = call.split(/,(?![^(]*\))/)[0].replace(/\w+\("\w+"\)\s*[<>=]/g, '');
        for (const [, e] of first.matchAll(/"(\w+)"/g)) {
          need(events.has(e) || sound.has(e), `Game/Source/WipeoutBuggy/${f} line ${i + 1}`,
            `It plays "${e}", but SoundBoard.cpp has no sound for that and sounds.csv no such name, so nothing is heard.`,
            () => soundFix(e, events, 'Add it to Cues() in SoundBoard.cpp, or remove the call.'));
        }
      }
    });
  }
}
// ---------------------------------------------------------------- the rivals in races

// What the owner decided on 28 December about how fast rivals may be, see docs/decisions.md. The rest is counted, see docs/balance.md.
if (table('race_rules').length) {
  const rule = n => table('race_rules').find(r => r.Name === n), hold = (n, ok, what, fix) => { const r = rule(n); if (r) need(ok(r.Value), at('race_rules', r), what, fix); };
  hold('SpeedAhead', v => v >= .98 && v <= 1.02, 'Rivals ahead race properly, about as fast as the player.', 'Keep it near 1.');
  hold('SpeedFarAhead', v => v >= .88, 'Rivals far ahead would wait for the player again.', 'Keep at least 0.88. Use RivalPace in race_tracks to make a race easier.');
  hold('SpeedBehind', v => v >= 1.2 && v <= 1.5, 'Rivals behind have to come back, but never faster than 150% of the player.', 'Keep it from 1.2 to 1.5.');
  hold('MistakeBack', v => v > 0 && v <= 1, 'After a mistake the player has to be able to catch up again, and it must never pay to make one.', 'Keep it above 0 and at most 1.');
  hold('MistakeMost', v => v >= 1 && v <= 8, 'Whoever stands still for long must not get all of it back.', 'Keep it from 1 to 8 seconds.');
  for (const [name, min, max] of [['LandingSeconds', .1, 5], ['LandingMinAir', 0, 2], ['SteeringResponse', 0, 1], ['SteeringFast', 0, 1], ['BumperUpgradeHelp', 0, 1], ['DragsterUpgradeHelp', 0, 1]]) {
    const r = rule(name);
    need(r && r.Value >= min && r.Value <= max, r ? at('race_rules', r) : 'data/race_rules.csv', `${name} is ${r?.Value}.`, `Use the F1 range of ${min} to ${max}.`);
  }
}

// Every car makes something else of its top speed on a track. This is how fast the rivals go against it, next to the buggy.
for (const c of table('cars')) {
  need(c.RacePace >= .5 && c.RacePace <= 1.5 && (c.Name !== 'Buggy' || c.RacePace === 1), at('cars', c), `RacePace is ${c.RacePace}.`, 'Use 1 for the buggy, and 0.5 to 1.5 for the others. Below 1 the rivals drive slower against it.');
  for (const [name, min, max] of [['RaceGrip', .5, 2], ['RaceLandingGrip', 0, 3], ['RaceSteering', .5, 3]]) {
    need(c[name] >= min && c[name] <= max, at('cars', c), `${name} is ${c[name]}.`, `Use the F1 range of ${min} to ${max}.`);
  }
}

// ---------------------------------------------------------------- the maps' ground

// Everything a car can reach has to be drivable. grid.py measures that before it writes a walking grid, and notes which files passed.
const passed = JSON.parse(text(path.join(DATA, 'ground-checked.json')) || '{}'), print = f => crypto.createHash('sha256').update(fs.readFileSync(f)).digest('hex');
for (const m of table('maps')) {
  const name = `ground-${m.Name.toLowerCase()}.bin.gz`, grid = path.join(DATA, name), ok = passed[m.Name], again = `Run art/map-coast/source/grid.py ${m.Name} again, with the map's newest solid shapes. It says which places are too steep.`;
  if (!fs.existsSync(grid)) { missing('maps', m, `It has no walking grid, data/${name}.`, again); continue; }
  if (!ok) { need(false, `data/${name}`, "Nobody has checked that a car can drive on all of this map's ground.", again); continue; }
  need(print(grid) === ok.grid, `data/${name}`, "It isn't the grid that passed the check for steep ground.", again);
  const file = path.join(ROOT, ok.map); if (!fs.existsSync(file)) skipped.push(`whether ${ok.map} is the map that was checked for steep ground, because it isn't there`);
  else need(print(file) === ok.mapFile, ok.map, 'It has changed since its ground was checked for steep places.', again);
}

// ---------------------------------------------------------------- the chests on the maps

// Every spot has to be driven at with a new buggy before it counts, see harness/ChestTests.cpp. This only needs the tables, so it looks at all maps everywhere.
const driven = JSON.parse(text(path.join(DATA, 'loot-checked.json')) || '{}');
for (const m of table('maps')) {
  const spots = table('map_loot_spots').filter(r => r.Map === m.Name), was = driven[m.Name], again = `Run python3 harness/harness.py chests ${m.Name} --write with the map's solid shapes. --find looks for a better place nearby.`;
  if (!spots.length) continue;
  if (!was) { need(false, at('map_loot_spots', spots[0]), `Nobody has driven at the chests of ${m.Name}.`, again); continue; }
  const grid = path.join(DATA, `ground-${m.Name.toLowerCase()}.bin.gz`);
  if (fs.existsSync(grid)) need(print(grid) === was.grid, 'data/loot-checked.json', `The ground of ${m.Name} has changed since somebody drove at its chests.`, again);
  spots.forEach((r, i) => {
    const w = was.spots[i];
    const same = !!w && Math.hypot(w.x - r.X, w.y - r.Y) < .3 && Math.abs(w.z - r.Z) < .6;
    need(same, at('map_loot_spots', r), "Nobody has driven at this chest where it stands now.", again); if (!same) return;
    need(w.border >= 60, at('map_loot_spots', r), `It's only ${w.border} m from the border, so whoever fetches it fast is off the map.`, 'Keep 60 m.');
    need(w.reached >= 6 && w.reached * 4 >= w.starts && w.stayed * 10 >= w.reached * 9, at('map_loot_spots', r), 'A new buggy hardly gets there, or gets into trouble after it.', again);
    for (const o of spots.slice(0, i)) need(Math.hypot(o.X - r.X, o.Y - r.Y) >= 25, at('map_loot_spots', r), `It stands right beside ${o.DisplayName}.`, 'Keep 25 m between two chests.');
  });
}

finish();
