"""Loads a finished .blend and its .glb again and compares them, and compares both with the coast's: check.py -- rubber|leader|tough      (build.py first)
The first half is ../../new-enemies/source/check.py. The game swaps these for the coast's, so skeleton, clips and mesh names have to be the same."""
import os, sys; A = sys.argv; WHO = A[-1]; OLD = {'tough': 'tough-coast'}.get(WHO, WHO); sys.argv = [A[0], '--', WHO + '-dam']; __file__ = os.path.abspath(__file__)
exec(open(os.path.join(os.path.dirname(__file__), 'base.py'), encoding='utf8').read())
t = open(os.path.join(THEIRS, 'check.py'), encoding='utf8').read(); a = "exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read());"; assert t.count(a) == 1; exec(compile(t.replace(a, ''), 'check', 'exec'))


def read(path):
    bpy.ops.wm.open_mainfile(filepath=path, load_ui=False); a = arm_(); L = [o for o in D.objects if o.type == 'MESH' and '_LOD' in o.name or o.name.startswith('loose_')]
    P = {}
    for x in D.actions:
        if x.name.startswith(('Rubber', 'Leader')):
            for f in range(1, int(x.frame_range[1]) + 1, 3): act(a, x.name, f); P[x.name, f] = [b.matrix.copy() for b in a.pose.bones]
    return {b.name: (b.parent.name if b.parent else '', b.matrix_local.copy()) for b in a.data.bones}, {x.name: tuple(x.frame_range) for x in D.actions}, sorted(o.name for o in L), P, L


was, now = read(os.path.join(os.path.dirname(THEIRS), OLD + '.blend')), None; keep = was[:4]; now = read(ROOT + '/%s-dam.blend' % WHO); gap = lambda p, q: max(abs(x - y) for a, b in zip(p, q) for x, y in zip(a, b))
if list(keep[0]) != list(now[0]) or any(keep[0][b][0] != now[0][b][0] or gap(keep[0][b][1], now[0][b][1]) > 1e-5 for b in now[0]): bad.append('skeleton differs from the coast')
if keep[1] != now[1]: bad.append('clips differ from the coast %s %s' % (keep[1], now[1]))
if keep[2] != now[2]: bad.append('mesh names differ from the coast %s' % sorted(set(keep[2]) ^ set(now[2])))
if any(gap(a, b) > 1e-4 for k in keep[3] for a, b in zip(keep[3][k], now[3][k])): bad.append('poses differ from the coast')
skin = [[g.weight for g in v.groups if g.weight > 0] for o in now[4] if not o.name.startswith('loose_') for v in o.data.vertices]
if max(map(len, skin)) > 4 or min(map(sum, skin)) < .99: bad.append('weights')
if len({m.name for o in now[4] for m in o.data.materials}) != 1: bad.append('materials')
if any(not i.packed_file for i in D.images if i.type == 'IMAGE' and i.size[0]): bad.append('pictures not packed')
if any(not -.001 <= q <= 1.001 for o in now[4] for d in o.data.uv_layers.active.data for q in d.uv): bad.append('UVs outside the picture')
print('CHECK', WHO, len(now[4]), 'meshes,', len(now[0]), 'bones,', len(keep[3]), 'poses compared,', 'FAILED %s' % bad if bad else 'PASSED')
