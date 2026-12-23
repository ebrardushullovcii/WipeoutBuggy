"""Builds every part of the tower: python build.py   lists the triangles"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import bpy                                                  # noqa: E402
bpy.ops.wm.read_factory_settings(use_empty=True)
from kit import *                                           # noqa: E402,F401,F403

bpy.context.scene.unit_settings.system = 'METRIC'
materials()
start()
for f_ in os.getenv('ONLY', 'auntie playtime lessons solid').split():
    if os.path.exists('%s/%s.py' % (HERE, f_)): exec(compile(open('%s/%s.py' % (HERE, f_), encoding='utf8').read(), f_ + '.py', 'exec'))
bpy.context.view_layer.update()
from kit import _load                                       # noqa: E402
tiers = _load('tiers', HERE + '/tiers.py')
if os.path.exists(HERE + '/moves.py'):
    moves = _load('moves', HERE + '/moves.py')
    moves.setup(globals())
MESHES = [n for n, o in P.items() if o.type == 'MESH' and '_Col_' not in n]
if __name__ == '__main__' and os.path.basename(sys.argv[0]) == 'build.py':
    for n in MESHES: print('%-20s %6d' % (n, tris(P[n])))
    known = {n for n, _ in tiers.PARTS}
    print('OUT not in the table', set(MESHES) - known, 'not built', known - set(MESHES))
    sums = {(a, b): sum(tris(P[n]) for n in tiers.visible(a, b) if n in P) for a, b in tiers.MIXES}
    print('OUT', {k: sums[k] for k in ((0, 0), (3, 0), (0, 3), (6, 0), (0, 6), (6, 2), (2, 6))}, 'heaviest', max(sums.items(), key=lambda q: q[1]))
