"""The coast crowd's check for the moon crowd: loads the GLB fresh, compares it with the .blend, and the original surfer's body with ../../animated/surfer.blend.
Also: same skeleton, clips and similar triangle counts as the coast crowd. blender -b -P check.py"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import borrow, layout
BODY = '''
KEEP = []      # his vertices without the surfboard, in the order build.py takes them
for i in range(4):
    o = bpy.data.objects['surfer_LOD%d' % i]; names = [g.name for g in o.vertex_groups]; w = [{names[g.group]: g.weight for g in v.groups}.get('board', 0) > .5 for v in o.data.vertices]; KEEP.append(list(dict.fromkeys(v for q in o.data.polygons if not all(w[v] for v in q.vertices) for v in q.vertices)))
'''
COAST = '''
with bpy.data.libraries.load(os.path.join(layout.ART, 'surfers/crowd/surfer-crowd.blend')) as (x, y): y.objects = [n for n in x.objects if n.startswith('surfer-') and '_LOD' in n]
C = {o.name.split('.')[0]: tris(o) for o in y.objects}; ratio = {n: T[n] / C[n] for n in T}; print('TRIANGLES compared with the coast, from %.2f to %.2f' % (min(ratio.values()), max(ratio.values())), 'whole crowd %.2f' % (sum(T.values()) / sum(C.values()))); assert set(C) == set(T)
'''
borrow.run('check.py', [
    ("os.path.dirname(ROOT), 'animated', 'surfer.blend'", "layout.ART, 'surfers/animated/surfer.blend'"),
    ('from stage import *', 'from moon_stage import *'), ('surfer-crowd', 'surfer-moon'),
    ("bones = sorted(b.name for b in arm.data.bones)\n", "bones = sorted(b.name for b in arm.data.bones)\n" + BODY),
    ('assert tris(o) == base[i][0] and np.array_equal(np.array([v.co[:] for v in o.data.vertices]), base[i][1])', 'assert np.array_equal(np.array([v.co[:] for v in o.data.vertices])[:len(KEEP[i])], base[i][1][KEEP[i]])'),
    ("np.abs(pts(O['surfer-kip_LOD0']) - ref[q])", "np.abs(pts(O['surfer-kip_LOD0'])[:len(KEEP[0])] - ref[q][KEEP[0]])"),
    ("for k in LOOKS: print('LOOK'", COAST.strip('\n') + "\nfor k in LOOKS: print('LOOK'")], globals())
