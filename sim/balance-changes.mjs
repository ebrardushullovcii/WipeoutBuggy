// Other numbers for a test, without touching data/. A file has the columns Table, Row, Column and New, or Before when it is data/balance_before.csv. A row name can end in * for all that start like that.
import fs from 'node:fs';
export function changes(file, column = 'New') {
  if (!file) return undefined; const [head, ...rows] = fs.readFileSync(file, 'utf8').trim().split(/\r?\n/).filter(l => l && l[0] !== '#').map(l => l.split(',')), at = n => head.indexOf(n), value = at(column) >= 0 ? at(column) : at('Before');
  return rows.map(r => [r[at('Table')], r[at('Row')], r[at('Column')], r[value] !== '' && !isNaN(r[value]) ? +r[value] : r[value]]);
}
