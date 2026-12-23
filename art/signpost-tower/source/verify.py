"""Opens the finished files again and compares them with parts.json and moves.json: python verify.py blend | tower | lod1 | lod2 | collision | pieces | moves"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Quaternion, Vector as V

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WHAT = sys.argv[-1]
J = json.load(open(HOME + '/parts.json'))
bad = 0


def check(ok, text):
    global bad
    bad += not ok
    print('OUT', 'ok  ' if ok else 'FAIL', WHAT, text)


if WHAT == 'moves':
    M = json.load(open(HOME + '/moves.json'))['moves']
    for name, m in M.items():
        worst, jump = 0, (0, '')
        for n, p in m['parts'].items():
            if n not in J['parts']: check(False, name + ' moves an unknown part ' + n)
            for q in p.get('rotation_wxyz', []): worst = max(worst, abs(math.hypot(*q[1:]) - 1))
            k = p.get('rotation_wxyz', [])
            for a, b in zip(k, k[1:]):
                if b[0] - a[0] > .02: jump = max(jump, (math.degrees(2 * math.acos(min(1, abs(sum(x * y for x, y in zip(a[1:], b[1:])))))) / (b[0] - a[0]), n))
        if m['loop']: check(all(max(abs(a - b) for a, b in zip(k[0][1:], k[-1][1:])) < 1e-3 for p in m['parts'].values() for k in p.values()), name + ' ends where it starts')
        check(worst < 1e-3, '%s: %.2f s, %d parts, fastest turn %d degrees a second (%s)' % (name, m['seconds'], len(m['parts']), *jump))
    sys.exit(bad > 0)
if WHAT == 'blend': bpy.ops.wm.open_mainfile(filepath=HOME + '/signpost-tower.blend', load_ui=False)
else: bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath='%s/signpost-%s.glb' % (HOME, WHAT))
O = {o.name: o for o in bpy.data.objects}
def T(o): return sum(len(p.vertices) - 2 for p in o.data.polygons) if o.type == 'MESH' else 0


def world(o):
    r = o.rotation_quaternion if o.rotation_mode == 'QUATERNION' else o.rotation_euler.to_quaternion()
    m = Matrix.LocRotScale(o.location, r, o.scale)
    return world(o.parent) @ o.matrix_parent_inverse @ m if o.parent else m


if WHAT == 'collision':
    import bmesh
    check(set(J['collision']) <= set(O), 'all %d shapes are there' % len(J['collision']))
    for n in J['collision']:
        b = bmesh.new(); b.from_mesh(O[n].data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4)
        check(all(len(e.link_faces) == 2 for e in b.edges), n + ': closed, %d triangles' % T(O[n])); b.free()
else:
    for ext in ('', '_LOD1', '_LOD2') if WHAT in ('blend', 'pieces') else ({'tower': '', 'lod1': '_LOD1', 'lod2': '_LOD2'}[WHAT],):
        for P in ([J['pieces']] if WHAT == 'pieces' else [J['parts']] + ([J['pieces']] if WHAT == 'blend' else [])):
            miss = [n for n in P if n + ext not in O]; check(not miss, '%s all %d parts are there %s' % (ext, len(P), miss[:4]))
            M = {n: world(O[n + ext]) for n in P if n not in miss}
            off = [n for n in M if (M[n].translation - V(P[n]['pivot_on_the_tower'])).length > .003]; check(not off, ext + ' pivots match ' + str(off[:5]))
            check(all((O[n + ext].parent.name if O[n + ext].parent else None) == (P[n]['parent'] + ext if P[n]['parent'] else None) for n in M), ext + ' parents match')
            size = [n for n in M if O[n + ext].type == 'MESH' and max(abs(c - 1) for c in O[n + ext].scale) > 1e-3]; check(not size, ext + ' every scale is 1 ' + str(size[:4]))
        k = {'': 0, '_LOD1': 1, '_LOD2': 2}[ext]
        lists, limits = (J['visible'], J['triangles']) if WHAT != 'pieces' else (J['piece_parts'], J['piece_triangles'])
        n_ = {m: sum(T(O[n + ext]) for n in v) for m, v in lists.items()}
        off = [m for m in n_ if abs(n_[m] - limits[m][k]) > max(6, .02 * n_[m])]
        check(not off, '%s triangles match, heaviest %d %s' % (ext, max(n_.values()), off[:4]))
    images = [i for i in bpy.data.images if i.size[0]]
    check(len(images) == 3 and all(i.packed_file for i in images), 'pictures packed: ' + ', '.join('%s %d' % (i.name, i.size[0]) for i in images))
    check(len(bpy.data.materials) == 4 if WHAT == 'blend' else True, 'materials ' + ', '.join(sorted(m.name for m in bpy.data.materials)))
print('OUT', WHAT, 'ALL GOOD' if not bad else '%d PROBLEMS' % bad)
sys.exit(bad > 0)
