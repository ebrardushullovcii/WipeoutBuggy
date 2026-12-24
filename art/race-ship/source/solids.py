"""Runs the game's own race export on race-ship.blend and reads its files back, so the test car drives on what the game will make solid.
python source/solids.py   writes work/race_AbandonShip and work/collision.npz"""
import bpy, json, re, runpy, shutil, sys, os
import numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent; WORK = ROOT / 'work'; OUT = WORK / 'race_AbandonShip'
if '--read' not in sys.argv:
    shutil.rmtree(OUT, ignore_errors=True); bpy.ops.wm.open_mainfile(filepath=str(ROOT / 'race-ship.blend')); keep = sys.argv; sys.argv = ['export', '--', 'race_AbandonShip', str(WORK)]
    runpy.run_path(str(ROOT / '../../Game/Tools/export_race.py'), run_name='__main__'); sys.argv = keep
lay = json.loads((OUT / 'layout.json').read_text()); bpy.ops.wm.read_factory_settings(use_empty=True); geo = {}
for i in lay['meshes'].values():
    if i['role'] not in ('solid', 'track_solid') and 'roof' not in i['file'] and 'Hanging' not in i['file'] and 'doorway' not in i['file'] and 'House' not in i['file']: continue
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(OUT / (i['file'] + '.glb'))); me = next(o for o in bpy.data.objects if o not in before and o.type == 'MESH').data
    co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('vertices', t); geo[i['file']] = co.reshape(-1, 3)[t.reshape(-1, 3)]
def gather(want):
    T, I, N = [], [], []
    for p in lay['places']:
        if p['mesh'] in geo and want(p['role']): M = np.array(p['matrix']); t = geo[p['mesh']] @ M[:3, :3].T + M[:3, 3]; T.append(t.astype('f4')); I.append(np.full(len(t), len(N), 'i4')); N.append(p['mesh'])
    return np.vstack(T), np.concatenate(I), np.array(N)
q = np.load(WORK / 'land.npz')
for name, want in (('collision', lambda r: r in ('solid', 'track_solid')), ('seen', lambda r: r == 'prop')):
    T, I, N = gather(want); np.savez(WORK / (name + '.npz'), tri=T, id=I, names=N, gx=q['x'], gy=q['y'], H=q['z'], water=0.); print(name, len(N), 'pieces', len(T), 'triangles', sorted({re.sub(r'_?\d+$', '', n) for n in N}))
print('roles', {r: sum(p['role'] == r for p in lay['places']) for r in sorted({p['role'] for p in lay['places']})}, '| MB', round(sum(f.stat().st_size for f in OUT.iterdir()) / 1e6))
