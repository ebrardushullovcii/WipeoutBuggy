"""Opens the delivered files again and checks them. python verify.py full|lod1|lod2"""
import json
import sys
from math import *
import bpy
from mathutils import Matrix, Quaternion, Vector as V
sys.dont_write_bytecode = True
import moves
from tiers import *
from save import D, MIXES
K = sys.argv[-1]; F = D + '/bank-tower' + ('' if K == 'full' else '-' + K); bad = 0
names = {n for n, _, _ in PARTS}; J = json.load(open(D + '/parts.json')); MV = json.load(open(D + '/moves.json')); lowest = {}


def check(c, m):
    global bad; bad += not c; print('ok  ' if c else 'FAIL', K, m, flush=True)


def world(o):
    m = Matrix.LocRotScale(o.location, o.rotation_quaternion if o.rotation_mode == 'QUATERNION' else o.rotation_euler, o.scale); return world(o.parent) @ o.matrix_parent_inverse @ m if o.parent else m


def look(tag):
    A = {o.name: o for o in bpy.data.objects if o.type in ('MESH', 'EMPTY')}; O = {n: o for n, o in A.items() if o.type == 'MESH'}; check(set(A) == names, f'{tag}: {len(A)} parts match the table {set(A) ^ names or ""}')
    tr = {m: sum(sum(len(p.vertices) - 2 for p in O[n].data.polygons) for n in [q.replace('CL_Pile_3', 'CL_Pile_4') for q in visible(*m)] if n in O) for m in MIXES}; m = max(tr, key=tr.get)
    if K == 'full': check(tr[0, 0] <= 42000 and tr[m] <= 70000, f'{tag}: base {tr[0, 0]}, heaviest mix {m} {tr[m]} triangles with the biggest pile')
    else: print('    ', tag, 'base', tr[0, 0], 'heaviest', m, tr[m])
    check(all(o.data.uv_layers for o in O.values()), tag + ': every part has UVs'); mats = {s.material.name.split('.')[0] for o in O.values() for s in o.material_slots}; check(mats <= {'M_Clam_Paint', 'M_Clam_Glow', 'M_Clam_Glass', 'M_Clam_Pearl'}, f'{tag}: {len(mats)} materials')
    im = [i for i in bpy.data.images if i.size[0]]; check(len(im) == 2, f'{tag}: two pictures {sorted(tuple(i.size) for i in im)}'); return A, O, im


bpy.ops.wm.open_mainfile(filepath=F + '.blend'); ALL, O, im = look('blend')
check(all(bool(i.packed_file) == (K == 'full') for i in im), 'pictures ' + ('packed' if K == 'full' else 'shared with the full file'))
A = {n: world(o) for n, o in ALL.items()}; check({n for n, o in O.items() if not o.hide_render} == set(visible(0, 0)) & set(O), 'opens on the base tower')
low = min((A[n] @ v.co).z for n in visible(0, 0) if n in O for v in O[n].data.vertices); check(abs(low) < (.03 if K == 'full' else .08), f'stands on the ground ({low:.3f})')
if K == 'full':
    check({a.name for a in bpy.data.actions} == set(moves.CLIPS), f'{len(bpy.data.actions)} moves in the file'); check(all(t.mute for o in ALL.values() if o.animation_data for t in o.animation_data.nla_tracks), 'moves are muted, so she opens in her normal pose')
    def inside(n):                              # does this part hang on CL_Head?
        o = ALL[n].parent
        while o and o.name != 'CL_Head': o = o.parent
        return bool(o)
    under = {n: inside(n) for n in O}; H = A['CL_Head']; size = {}
    for m in MIXES:
        up, k = place(*m); N = Matrix.Translation(up) @ H @ Matrix.Scale(k, 4) @ H.inverted(); z = wide = near = 0
        for n in visible(*m):
            if n not in O: continue
            M = (N if under[n] else Matrix()) @ A[n]
            for v in O[n].data.vertices:
                p = M @ v.co; q = max(abs(p.x), abs(p.y)); z = max(z, p.z); wide = max(wide, q)
                if p.z < 4 and q > near: near = q; lowest[m] = n
        size[m] = z, wide, near; print(f'     SIZE {m} height {z:.1f}, reaches {wide:.1f} m from the center, {near:.2f} m below 4 m')
    check(max(v[0] for v in size.values()) <= 25.6, 'never higher than 25.6 m'); check(max(v[1] for v in size.values()) <= 9.05, 'never wider than 9 m from the center')
    n = max(size, key=lambda m: size[m][2]); check(size[n][2] <= 4.35, f'stays near the 8 x 8 m square below 4 m ({size[n][2]:.2f} m, {lowest[n]} at {n})')
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=F + '.glb'); A2, O2, _ = look('glb')
if K == 'full':
    got = {t.name for o in A2.values() if o.animation_data for t in o.animation_data.nla_tracks}; check(set(moves.CLIPS) <= got, f'glb: {len(got)} moves {sorted(set(moves.CLIPS) - got) or ""}')
with open(F + '.glb', 'rb') as f: f.seek(12); n = int.from_bytes(f.read(4), 'little'); f.read(4); nodes = json.loads(f.read(n))['nodes']
par = {c: i for i, n in enumerate(nodes) for c in n.get('children', [])}


def gw(i):
    n = nodes[i]; q = n.get('rotation', (0, 0, 0, 1)); m = Matrix.LocRotScale(V(n.get('translation', (0, 0, 0))), Quaternion((q[3], *q[:3])), V(n.get('scale', (1, 1, 1)))); return gw(par[i]) @ m if i in par else m


C = Matrix.Rotation(pi / 2, 4, 'X'); off = [n['name'] for i, n in enumerate(nodes) if n['name'] in A and ((C @ gw(i)).translation - A[n['name']].translation).length > .003]; check(not off, f'pivots are the same in both files {off[:6] or ""}')
print('ALL GOOD' if not bad else f'{bad} PROBLEMS', K); sys.exit(bool(bad))
