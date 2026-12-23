"""The one table of all picture strips, data/strips.csv. The game reads it, and so do the scripts in wet/source and dry/source."""
import csv, os

HERE = os.path.dirname(os.path.abspath(__file__)); FILE = os.path.join(HERE, '..', '..', 'data', 'strips.csv')
HEAD = 'Name,Columns,Rows,FramesPerLook,Looks,Fps,Loop,CellWidthM,CellHeightM,PivotU,OthersPivotU,PivotV,Blend,Facing,Paint'.split(',')


def rows(folder):
    """The strips of one folder, 'wet' or 'dry', by name and in the table's order."""
    with open(FILE, encoding='utf8', newline='') as f: return {r['Name']: r for r in csv.DictReader(f) if os.path.exists(os.path.join(HERE, folder, 'strips', r['Name'] + '.png'))}


def pivot(row, look):
    """How far from the left its pivot is, for that look."""
    return float(row['OthersPivotU' if look else 'PivotU'])


def save(new):
    """Writes these strips back, each a list in the order of HEAD without the paint and without OthersPivotU. Its pivot is one number, or one for each look with | between them;
    the looks after the first share theirs. Everything else stays, and so does a paint somebody picked."""
    with open(FILE, encoding='utf8', newline='') as f: all = {r['Name']: r for r in csv.DictReader(f)}
    for r in new:
        r = [f'{v:g}' if isinstance(v, float) else v for v in r]; u = [f'{float(v):g}' for v in str(r[9]).split('|')]; assert len(set(u[1:])) < 2, r[0]; r[9:10] = u[0], u[-1]
        all[r[0]] = dict(zip(HEAD, r), Paint=all.get(r[0], {}).get('Paint') or 'Foam')
    with open(FILE, 'w', encoding='utf8', newline='') as f: c = csv.DictWriter(f, HEAD, lineterminator='\n'); c.writeheader(); c.writerows(all.values())
