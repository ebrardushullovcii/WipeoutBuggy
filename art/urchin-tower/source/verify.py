"""Loads the finished files and their GLBs again and compares them. Also measures how far she reaches in every mix and move.

python verify.py        about a minute. Ends with OUT PROBLEMS []"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from finished import *                                                    # noqa: E402,F401,F403

bad = []
LOOPS = ('Urchin_Waddle', 'Urchin_Sleep', 'Urchin_Ride', 'Sister_Idle', 'Surfer_Hop')
FITS = {'Urchin_LieDown': (None, 'Urchin_Sleep'), 'Urchin_Stepped': ('Urchin_Sleep', None), 'Sister_Stepped': ('Sister_Idle', 'Sister_Idle')}      # starts and ends like


def need(ok, text):
    if not ok: bad.append(text)


def triangles(o):
    o.data.calc_loop_triangles()
    return len(o.data.loop_triangles)


def paint(o): return sorted(m.name.split('.')[0] for m in o.data.materials)


def size(p): return [f(q[i] for q in p) for i in range(3) for f in (min, max)]


def gap(a, b): return max(abs(x - y) for x, y in zip(a, b))


def files(name):
    bpy.ops.wm.open_mainfile(filepath='%s/%s.blend' % (HOME, name), load_ui=False)
    for c in bpy.data.collections: c.hide_viewport = False
    for i in bpy.data.images: need(i.packed_file or i.source != 'FILE', 'not packed ' + i.name)
    need(not bpy.data.fonts or all(f.filepath == '<builtin>' for f in bpy.data.fonts), 'a font in ' + name)
    for o in bpy.data.objects:
        o.hide_viewport = False
        if o.type == 'MESH' and '_Col_' not in o.name: need(len(o.data.uv_layers) == 1, 'uv layers ' + o.name)
    return bpy.context.scene


# ---- the tower
files('urchin-tower')
O = bpy.data.objects
info = {n: (triangles(O[n]), paint(O[n])) for n in O.keys() if O[n].type == 'MESH'}
for key, tri in INFO['triangles'].items():
    for k, tag in enumerate(('', '_LOD1', '_LOD2')): need(sum(info[n + tag][0] for n in INFO['visible'][key]) == tri[k], 'triangles %s %s' % (key, tag))
need(max(t[0] for t in INFO['triangles'].values()) <= 70000, 'too many triangles')
local = {n: np.array([(*v.co, 1) for v in O[n].data.vertices]) for n in INFO['parts'] if O[n].type == 'MESH'}
far, high, tall, wide, ground, still = (0,), (0,), 0, 0, (9,), {}
for key in INFO['visible']:
    mix = tuple(int(q) for q in key.split(','))
    for move in [None] + list(MOVES):
        if move == 'bell' and mix[0] < 4 or move == 'wave' and mix[0] < 6: continue
        T = MOVES[move]['seconds'] if move else 0
        for t in ([0] if not move else [T * k / 8 for k in range(9)]):
            show = pose(O, mix, move, t)
            bpy.context.view_layer.update()
            for n in show:
                p = local[n] @ np.array(O[n].matrix_world).T
                far = max(far, (float(np.hypot(p[:, 0], p[:, 1]).max()), key, move or '', n))
                top, low = float(p[:, 2].max()), float(p[:, 2].min())
                high = max(high, (top, key, move or '', n))
                if not move: tall, wide = max(tall, top), max(wide, float(np.hypot(p[:, 0], p[:, 1]).max()))
                if low < ground[0]: ground = (low, key, move or '', n)
                q = np.abs(p[p[:, 2] < 3][:, :2])
                if len(q) and q.max() > still.get(n, (0,))[0]: still[n] = (float(q.max()), key, move or '')
print('OUT furthest from the middle %.2f m, in a move %.2f m %s' % (wide, far[0], far[1:]))
print('OUT highest %.2f m, in a move %.2f m %s' % (tall, high[0], high[1:]))
print('OUT lowest %.2f m %s' % (ground[0], ground[1:]))
print('OUT below 3 m and outside the 8 x 8 square', {n: '%.2f %s %s' % q for n, q in still.items() if q[0] > 4.05})
need(wide <= 9 and far[0] < 9.3 and tall <= 25 and high[0] < 26 and ground[0] > -.05, 'too large')
for name, m in MOVES.items():                                              # loops close, moves start and end at rest, or where the one before ended
    for n, p in m['parts'].items():
        rest = INFO['parts'][n.split(' ')[0]]
        for c, stay in (('position', rest['position']), ('rotation_wxyz', [1, 0, 0, 0]), ('scale', [rest['scale_at_rest']] * 3)):
            if c not in p: continue
            a, b = p[c][0][1:], p[c][-1][1:]
            if c[0] == 'r': a, b = ([abs(sum(x * y for x, y in zip(q, o))) for o in ([1, 0, 0, 0],)] for q in (a, b)); stay = [1]
            if m['loop']: need(gap(p[c][0][1:], p[c][-1][1:]) < .02, 'seam %s %s %s' % (name, n, c))
            elif n != 'AO_Child':
                if name != 'revive': need(gap(a, stay) < .02, 'start %s %s %s' % (name, n, c))
                if name != 'knocked_out': need(gap(b, stay) < .02, 'end %s %s %s' % (name, n, c))
pose(O)
bpy.context.view_layer.update()
where = {n: [*O[n].matrix_world.translation, *O[n].dimensions] for n in info}
for tag in ('', '-lod1', '-lod2', '-collision'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath='%s/urchin-tower%s.glb' % (HOME, tag))
    got = {o.name: o for o in bpy.data.objects if o.type == 'MESH'}
    want = {n for n in info if ('_Col_' in n) == (tag == '-collision') and (tag == '-collision' or n.endswith(tag.replace('-', '_').upper()) and (tag or '_LOD' not in n))}
    need(set(got) == want, 'parts %s %s' % (tag, sorted(set(got) ^ want)[:5]))
    for n, o in got.items():
        if tag == '-collision':
            need(all((v.co - f.center).dot(f.normal) < .002 for f in o.data.polygons for v in o.data.vertices), 'not convex ' + n)
            continue
        need(triangles(o) == info[n][0] and paint(o) == info[n][1], 'different %s %s %s' % (n, info[n], (triangles(o), paint(o))))
        base = n.split('_LOD')[0]
        s = INFO['parts'][base]['scale_at_rest']
        need(gap([*o.dimensions], where[n][3:]) < .02 and (s < 1 or gap(o.matrix_world.translation, V(where[base][:3]) + V((0, 0, 0))) < .02 or tag), 'place ' + n)
    print('OUT urchin-tower%s.glb loaded again, %d meshes, %d triangles' % (tag, len(got), sum(triangles(o) for o in got.values())))


# ---- everything with a skeleton
def skeleton(name, glbs):
    s = files(name)
    rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    info = {o.name: (triangles(o), paint(o)) for o in bpy.data.objects if o.type == 'MESH'}
    poses, clips = {}, {}
    for rig in rigs:
        rig.location = (0, 0, 0)
        skinned = [o for o in bpy.data.objects if o.type == 'MESH' and o.find_armature() == rig and '_LOD' not in o.name]
        bones = set(rig.data.bones.keys())
        for o in skinned:
            names = [g.name for g in o.vertex_groups]
            need(all(abs(sum(g.weight for g in v.groups) - 1) < .01 and all(names[g.group] in bones for g in v.groups if g.weight) for v in o.data.vertices), 'weights ' + o.name)
        for t in list(rig.animation_data.nla_tracks):
            last = clips[t.name] = int(t.strips[0].frame_end)
            play(rig, t.name)
            for f in sorted({1, last // 3, 2 * last // 3, last}):
                s.frame_set(f)
                for o in skinned: poses[t.name, f, o.name] = size(corners([o]))
            for o in skinned: need(t.name not in LOOPS or gap(poses[t.name, 1, o.name], poses[t.name, last, o.name]) < .003, 'seam ' + t.name)
        for t, ends in FITS.items():
            for other, f in zip(ends, (1, clips.get(t))):
                for o in skinned if other in clips and t in clips and (t, 1, skinned[0].name) in poses else ():
                    need(gap(poses[t, f, o.name], poses[other, 1, o.name]) < .003, '%s does not fit %s: %.3f' % (t, other, gap(poses[t, f, o.name], poses[other, 1, o.name])))
    for file in glbs:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = bpy.context.scene
        s.render.fps = 30
        bpy.ops.import_scene.gltf(filepath='%s/%s.glb' % (HOME, file))
        got = [o for o in bpy.data.objects if o.type == 'MESH' and o.name in info]
        need(got, 'nothing in ' + file)
        for o in got: need((triangles(o), paint(o)) == info[o.name], 'different %s %s %s' % (o.name, info[o.name], (triangles(o), paint(o))))
        worst = 0
        for rig in [o for o in bpy.data.objects if o.type == 'ARMATURE']:
            for t in list(rig.animation_data.nla_tracks) if rig.animation_data else ():
                play(rig, t.name)
                shift = t.strips[0].frame_start - 1
                for (c, f, n), before in poses.items():
                    if c != t.name or n not in bpy.data.objects: continue
                    s.frame_set(int(round(f + shift)))
                    worst = max(worst, gap(before, size(corners([bpy.data.objects[n]]))))
        need(worst < .01, 'pose %s %.3f' % (file, worst))
        print('OUT %s.glb loaded again %s, moves differ by %.4f m' % (file, [(o.name, triangles(o)) for o in got], worst))
    return clips


print('OUT', skeleton('urchins', ['urchin-%s%s' % (n, l) for n in ('small', 'sister', 'beanbag') for l in ('', '-lod1', '-lod2')] + ['urchin-seatbelt']))
print('OUT', skeleton('surfer-hop', ['surfer-hop']))
print('OUT PROBLEMS', bad)
