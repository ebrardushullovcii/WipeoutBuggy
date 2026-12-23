"""Builds Clamantha and all her upgrades in memory. python build.py [save]   (Blender as a Python module, or: blender -b -P build.py -- save)"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from kit import *
from tiers import PARTS, legal, place, visible

if __name__ == '__main__': bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system = 'METRIC'; bpy.context.preferences.filepaths.save_version = 0
MATS = materials(); P = {}; WM = {}                                             # parts by name, and where each one stands in the world


def link(name, mesh, parent, M):
    o = bpy.data.objects.new(name, mesh); bpy.context.scene.collection.objects.link(o); o.rotation_mode = 'QUATERNION'
    if parent: o.parent = P[parent]
    o.location, o.rotation_quaternion, o.scale = ((WM[parent].inverted() @ M) if parent else M).decompose(); P[name] = o; WM[name] = M; return o


def empty(name, parent, M): o = link(name, None, parent, M); o.empty_display_size = .6; return o
def done(name, parent=None, pivot=O): return put_world(name, parent, pivot)


def put_world(name, parent, pivot):
    'the mesh was made where it stands, pivot is its turning point'
    p = V(pivot); G.vs = [V(v) - p for v in G.vs]; return link(name, finish(name, MATS), parent, move(p))


def put(name, parent, M, pivot=None):
    'the mesh was made in its own space, or in the world if it has a pivot'
    if pivot is not None: G.vs = [V(v) - V(pivot) for v in G.vs]
    return link(name, finish(name, MATS), parent, M)


for script in ('tower.py', 'savings.py', 'loanshark.py', 'loose.py'):
    path = os.path.join(SRC, script)
    if os.path.exists(path): exec(compile(open(path, encoding='utf8').read(), script, 'exec'))


def triangles(o): return sum(len(p.vertices) - 2 for p in o.data.polygons) if o.data else 0
def total(a, b): return sum(triangles(P[n]) for n in visible(a, b))


if __name__ == '__main__':
    missing = set(P) ^ {n for n, _, _ in PARTS}
    for n in P: print(f'{n:18}{triangles(P[n]):7}')
    if missing: print('NOT IN BOTH LISTS', sorted(missing))
    for m in ((0, 0), (1, 0), (2, 0), (3, 0), (4, 0), (5, 0), (6, 0), (0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (0, 6), (6, 2), (5, 2), (2, 5), (2, 6)): print('TOTAL', m, total(*m) if not missing else '')
    if 'save' in sys.argv: import save; save.save(globals())
