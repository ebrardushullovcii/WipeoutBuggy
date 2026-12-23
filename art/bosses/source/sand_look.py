"""Check pictures of the finished sand pieces, together with the shark where they belong to one moment. blender -b -P sand_look.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools import *
import anim
bpy.ops.wm.open_mainfile(filepath=WORK + '/sand-test.blend'); A = {o.name: o for o in D.objects if o.type == 'ARMATURE'}
for o in D.objects: o.hide_set(False)
for a in A.values(): a.location.x = 0
def only(n):
    for o in D.objects:
        if o.type == 'MESH' and not o.name.startswith('QL'): o.hide_render = not (o.name == n + '_LOD0')
J = [('SharkFin', 'Fin_Run', (1, 7, 13), (11, -17, 7), (0, .5, 1.8), 34), ('SharkFin', 'Fin_Run', (4,), (2, -26, 3), (0, 0, 2), 40), ('SharkFin', 'Fin_Run', (4,), (1, -4, 40), (0, 0, 0), 40), ('SharkFin', 'Fin_Rise', (8,), (11, -17, 7), (0, .5, 1.8), 34), ('SandBulge', 'Bulge_Burst', (10, 24, 34, 40, 52, 66), (12, -18, 9), (0, 0, 1.6), 32), ('SandWake', 'Wake', (1, 20), (10, -16, 8), (0, -1.5, .6), 36)]
i = 0
for n, c, fr, P, T_, L in J:
    only(n)
    for f in fr: i += 1; anim.use(A[n], c, f); quick(WORK + '/ds_%02d.png' % i, P, T_, L, (480, 330), 6, -.1)
print('SAND LOOK', i)
