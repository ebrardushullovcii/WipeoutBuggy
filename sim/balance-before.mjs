// Writes data/balance_before.csv: every number that the balancing changed, with the value from before. F1 can switch back to those while you play.
// How cars drive and how big weapons look (rules View...) aren't in it, because F1 has pages of their own for those.
// Use: node sim/balance-before.mjs [commit from before the balancing]    Run it after you change a number. The reasons that are already there stay.
// A row that is new since then gets "Off" as its old Mode, so nobody from it shows up with the old numbers. Maps with waves of their own that are newer than the balancing keep them. A new rule needs its line written here by hand once.
import fs from 'node:fs'; import path from 'node:path'; import { execFileSync } from 'node:child_process';
const root = path.join(import.meta.dirname, '..'), file = path.join(root, 'data/balance_before.csv'), BEFORE = '3f25bbf54ced'; // next, right before the balancing
const rows = t => t.trim().split(/\r?\n/).map(l => [...l.matchAll(/(?:^|,)(?:"((?:[^"]|"")*)"|([^,]*))/g)].map(m => m[1]?.replaceAll('""', '"') ?? m[2])), cell = v => /[",]/.test(v) ? `"${v.replaceAll('"', '""')}"` : v;
const rowsKept = fs.existsSync(file) ? rows(fs.readFileSync(file, 'utf8')).slice(1) : [], why = new Map(rowsKept.map(r => [r[0], r[6]])), kept = new Map(rowsKept.map(r => [r[0], r[4]])), from = process.argv[2] ?? BEFORE, out = [];
export const TABLES = ['difficulties', 'enemies', 'maps', 'wave_scaling', 'waves', 'weapon_levels', 'towers', 'merged_towers', 'tower_stats', 'tower_upgrades', 'rules', 'loot', 'effects', 'enemy_moves', 'super_weapons', 'cars', 'garage_points', 'tower_bars', 'endless', 'garage_upgrades', 'unlocks'];
for (const t of TABLES) {
  const [head, ...now] = rows(fs.readFileSync(path.join(root, 'data', t + '.csv'), 'utf8')), [oldHead, ...old] = rows(execFileSync('git', ['show', `${from}:data/${t}.csv`], {cwd: root, encoding: 'utf8', maxBuffer: 1e8})), was = new Map(old.map(r => [r[0], r])), modes = new Set(old.map(r => r[oldHead.indexOf('Mode')]));
  const add = (r, c, v) => { const name = `${t}_${r[0]}_${head[c]}`; out.push([name, t, r[0], head[c], v, r[c], why.get(name) ?? '']); };
  for (const r of now) { if (t === 'rules' && r[0].startsWith('View')) continue; const o = was.get(r[0]); if (!o) { const m = head.indexOf('Mode'); if (m >= 0 && modes.has(r[m])) add(r, m, 'Off'); else if (m < 0 && kept.has(`${t}_${r[0]}_Value`)) add(r, head.indexOf('Value'), kept.get(`${t}_${r[0]}_Value`)); continue; } head.forEach((h, c) => { const k = oldHead.indexOf(h); if (k >= 0 && o[k] !== r[c] && !['DisplayName', 'What', 'Theme', 'NewAtThisLevel', 'Ready'].includes(h) && (t !== 'cars' || h === 'UnlockCost')) add(r, c, o[k]); }); }
  for (const r of old) if (!now.some(n => n[0] === r[0])) console.log(`${t}: ${r[0]} is gone, so the old numbers can't bring it back`);
}
fs.writeFileSync(file, [['Name', 'Table', 'Row', 'Column', 'Before', 'Now', 'Why'], ...out].map(r => r.map(cell).join(',')).join('\n') + '\n');
console.log(`${out.length} numbers changed${out.some(r => !r[6]) ? `, ${out.filter(r => !r[6]).length} of them without a reason yet` : ''}`);
