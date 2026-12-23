"""Puts the ship into the game's tables, once whoever looks after them wants it there. Plain Python, nothing to install.
python art/map-ship/source/hook_in.py          only says what it would change
python art/map-ship/source/hook_in.py write    changes data/maps.csv, the four map tables, data/ground-checked.json and two lines of art/map-coast/source/grid.py, and adds data/ground-ship.bin.gz
Afterwards: node sim/check-data.mjs. Running it twice changes nothing more. What the game itself needs besides that stands in art/map-ship/README.md."""
import json, re, shutil, sys
from pathlib import Path
MAP = Path(__file__).resolve().parent.parent; REPO = MAP.parent.parent; NAME = 'Ship'
def grid_lines(s):
    """The two lists of maps in grid.py, with the ship: one stage, and the sea just above zero."""
    if NAME + '=' in s: return s
    for line, more in (('STAGES=dict(', '[(1,.02)]'), ('MAPS=dict(', "'map-ship/map-ship.blend'")):
        i = s.index(line) + len(line); s = s[:i] + '%s=%s,' % (NAME, more) + s[i:]
    return s
def main(write):
    todo = {}; data = REPO / 'data'
    for f in sorted((MAP / 'data').glob('*.csv')):
        old = (data / f.name).read_text(encoding='utf8'); head, *rows = old.rstrip('\n').split('\n'); mine, *add = f.read_text(encoding='utf8').rstrip('\n').split('\n')
        assert head == mine, f.name + ' has other columns now. Run source/game_data.py again.'
        k = 0 if f.name == 'maps.csv' else 1; new = '\n'.join([head] + [r for r in rows if r.split(',')[k] != NAME] + add) + '\n'; todo[data / f.name] = (old, new)
    g = REPO / 'art' / 'map-coast' / 'source' / 'grid.py'; s = g.read_text(encoding='utf8'); todo[g] = (s, grid_lines(s))
    c = data / 'ground-checked.json'; s = c.read_text(encoding='utf8'); o = json.loads(s); o.update(json.loads((MAP / 'data' / 'ground-checked.json').read_text(encoding='utf8'))); todo[c] = (s, json.dumps(dict(sorted(o.items())), indent=1) + '\n')
    for f, (old, new) in todo.items():
        n = len(set(new.split('\n')) - set(old.split('\n'))); print('%-45s %s' % (f.relative_to(REPO).as_posix(), '%d lines new or different' % n if new != old else 'already right'))
        if write and new != old: f.write_text(new, encoding='utf8', newline='\n')
    print('data/ground-ship.bin.gz'); write and shutil.copy(MAP / 'data' / 'ground-ship.bin.gz', data)
    print('Written.' if write else 'Nothing written. Add "write" to do it.')
if __name__ == '__main__': main('write' in sys.argv)
