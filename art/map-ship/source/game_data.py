"""Makes the ship's rows for the game's tables and its walking grid, without touching the real ones: everything happens in a copy of the repo's
data, sim and grid tools, and only the ship's own part comes back into art/map-ship/data. hook_in.py puts that part into the game.
python source/game_data.py [rounds]   after build.py and verify.py export. Needs bpy and node. With "rounds" it keeps the copy in work/repo for the simulation."""
import csv, gzip, json, re, shutil, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = (HERE / '..').resolve(); REPO = (ROOT / '..' / '..').resolve(); COPY = ROOT / 'work' / 'repo'; OUT = ROOT / 'data'
ROW = 'Ship,Unsinkable 7,BoardGiant,KiteCaptain,0,0,Ship,False'          # its own waves, from waves.py
def run(*a, **k): r = subprocess.run([str(q) for q in a], capture_output=True, text=True, cwd=COPY, **k); print((r.stdout + r.stderr[-2500:]).strip()); return r.returncode
if COPY.exists(): shutil.rmtree(COPY)
for q in ('data', 'sim', 'art/map-coast/source', 'Game/Source', 'Game/Config'): shutil.copytree(REPO / q, COPY / q, ignore=shutil.ignore_patterns('__pycache__'))
(COPY / 'art' / 'map-coast' / 'source' / 'coverage.py').unlink(missing_ok=True)          # numba would take the copy of it for its own
(COPY / 'art' / 'map-ship').mkdir(); shutil.copy(ROOT / 'map-ship.blend', COPY / 'art' / 'map-ship')
for q in REPO.glob('art/*'):                                             # what check-data.mjs looks at in the art folder: only names
    if q.name not in ('map-coast', 'map-ship'): (COPY / 'art' / q.name).symlink_to(q)
for q in (REPO / 'art' / 'map-coast').glob('*'):
    if q.name != 'source': (COPY / 'art' / 'map-coast' / q.name).symlink_to(q)
maps = COPY / 'data' / 'maps.csv'; t = maps.read_text(encoding='utf8').rstrip('\n'); maps.write_text(t + '\n' + ROW + '\n', encoding='utf8', newline='\n')
import waves; waves.main()
for q in ('waves', 'wave_scaling'):
    f = COPY / 'data' / (q + '.csv'); t = f.read_text(encoding='utf8').rstrip('\n'); mine = (OUT / (q + '.csv')).read_text(encoding='utf8').split('\n', 1); assert t.startswith(mine[0] + '\n'); f.write_text(t + '\n' + mine[1], encoding='utf8', newline='\n')
g = COPY / 'art' / 'map-coast' / 'source' / 'grid.py'; import hook_in; g.write_text(hook_in.grid_lines(g.read_text(encoding='utf8')), encoding='utf8', newline='\n')
mark = COPY / 'markers.json'; code = 'import bpy, sys, runpy; sys.argv = ["blender", "--", %r, %r]; runpy.run_path(%r)' % (str(ROOT / 'map-ship.blend'), str(mark), str(COPY / 'sim' / 'read-map.py')); assert run(sys.executable, '-c', code) == 0
assert run('node', 'sim/import-map.mjs', mark, 'Ship') == 0
assert run(sys.executable, g, 'Ship', ROOT / 'work' / 'collision-game.npz', ROOT / 'work' / 'map.json', ROOT / 'work' / 'grid.png') == 0
OUT.mkdir(exist_ok=True)
for f in ('map_roads', 'map_road_points', 'map_sites', 'map_loot_spots', 'maps'):
    head, *rows = (COPY / 'data' / (f + '.csv')).read_text(encoding='utf8').rstrip('\n').split('\n'); (OUT / (f + '.csv')).write_text('\n'.join([head] + [r for r in rows if r.split(',')[1 if f != 'maps' else 0] == 'Ship']) + '\n', encoding='utf8', newline='\n')
shutil.copy(COPY / 'data' / 'ground-ship.bin.gz', OUT); (OUT / 'ground-checked.json').write_text(json.dumps(dict(Ship=json.loads((COPY / 'data' / 'ground-checked.json').read_text())['Ship']), indent=1) + '\n', newline='\n')
bad = run('node', 'sim/check-data.mjs')
if 'rounds' not in sys.argv: shutil.rmtree(COPY)
sys.exit(bad)
