"""Opens the finished files again and compares them with parts.json and moves.json: python verify.py blend|tower|lod1|lod2|collision|people"""
import json
import os
import struct
import sys
from bisect import bisect

HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy
from mathutils import Matrix, Quaternion
from mathutils import Vector as V

what = sys.argv[-1]; J = json.load(open(HOME + '/parts.json')); C = json.load(open(HOME + '/moves.json'))['clips']; P = J['parts']; bad = 0; ext = {'lod1': '_LOD1', 'lod2': '_LOD2'}.get(what, '')


def check(ok, text):
    global bad
    bad += not ok; print('OUT', 'ok  ' if ok else 'FAIL', what, text)


class Glb:
    """reads the places and clips straight from the file"""
    def __init__(self, path):
        b = open(path, 'rb').read(); n = int.from_bytes(b[12:16], 'little'); self.g = json.loads(b[20:20 + n]); self.b = b[28 + n:]

    def rest(self): return {n['name']: V((lambda t: (t[0], -t[2], t[1]))(n.get('translation', (0, 0, 0)))) for n in self.g['nodes'] if n['name'] in P}
    def clips(self): return [a['name'] for a in self.g['animations']]

    def numbers(self, i):
        a = self.g['accessors'][i]; k = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]; v = self.g['bufferViews'][a['bufferView']]
        f = struct.unpack_from('<%df' % (k * a['count']), self.b, v.get('byteOffset', 0) + a.get('byteOffset', 0)); return [f[j * k:j * k + k] for j in range(a['count'])]

    def compare(self, C):
        wrong = []
        for a in self.g['animations']:
            c = C[a['name']]
            for ch in a['channels']:
                s = a['samplers'][ch['sampler']]; name = self.g['nodes'][ch['target']['node']]['name']; what_ = ch['target']['path']; T = [t[0] for t in self.numbers(s['input'])]; W = self.numbers(s['output']); e = c['parts'][name]
                q = e.get({'translation': 'loc', 'rotation': 'rot', 'scale': 'size'}[what_], [[1, 1, 1]]); size = e.get('size', [[1, 1, 1]])
                for k in range(round(c['seconds'] * c['fps']) + 1):
                    if max(size[min(k, len(size) - 1)]) < .01: continue        # too small to see
                    t = k / c['fps']; i = max(0, bisect(T, t + 1e-3) - 1); j = min(len(T) - 1, i + 1); u = max(0, min(1, (t - T[i]) / (T[j] - T[i]))) if T[j] > T[i] else 0; v = [x * (1 - u) + y * u for x, y in zip(W[i], W[j])]; w = q[min(k, len(q) - 1)]
                    w = [w[0], w[2], w[1]] if what_ == 'scale' else [w[0], w[2], -w[1], *w[3:]]
                    d = min(max(abs(x - f * y) for x, y in zip(v, w)) for f in ((1, -1) if what_ == 'rotation' else (1,)))
                    if d > .004: wrong.append((a['name'], name, what_, k, round(d, 3))); break
        return wrong


if what == 'tower': FILE = Glb(HOME + '/frankenfridge.glb')
if what == 'blend': bpy.ops.wm.open_mainfile(filepath=HOME + '/frankenfridge.blend')
elif what != 'people': bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=HOME + '/frankenfridge' + ('' if what == 'tower' else '-' + what) + '.glb')
O = bpy.data.objects; shown = [n for n in P if n in O and not O[n].hide_render and O[n].data]; tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons) if o.data else 0


def local(o): return Matrix.LocRotScale(o.location, o.rotation_quaternion if o.rotation_mode == 'QUATERNION' else o.rotation_euler, o.scale)
def world(o): return (world(o.parent) @ o.matrix_parent_inverse if o.parent else Matrix()) @ local(o)


if what == 'people':
    CLIPS = {'snowman': {'Snowman_Jump': 46, 'Snowman_March': 31, 'Snowman_Hug': 46, 'Snowman_Melt': 46}, 'surfer-hugged': {'Surfer_Hugged': 25}}
    with bpy.data.libraries.load(HOME + '/../../surfers/crowd/surfer-crowd.blend') as (a, b): b.objects = ['surfer-crowd']
    crowd = {b.name for b in bpy.data.objects['surfer-crowd'].data.bones}
    for file, clips in CLIPS.items():
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=HOME + '/' + file + '.glb'); rig = [o for o in bpy.data.objects if o.type == 'ARMATURE']; got = {a.name.split('.')[0]: a.frame_range for a in bpy.data.actions}
        check(len(rig) == 1, '%s: one skeleton, %d bones' % (file, len(rig[0].data.bones))); check(set(got) == set(clips), '%s: clips %s' % (file, {n: round(r[1] - r[0]) for n, r in got.items()})); check(all(abs(got[n][1] - got[n][0] - (k - 1)) < 1.1 for n, k in clips.items() if n in got), file + ': lengths')
        if file == 'surfer-hugged': check({b.name for b in rig[0].data.bones} == crowd, 'the bones are the ones of the crowd')
        else:
            skins = [o for o in bpy.data.objects if o.type == 'MESH' and o.vertex_groups]; check(len(skins) == 9, '%d snowmen, 3 looks in 3 versions' % len(skins)); check(all(len([g for g in v.groups if g.weight > .01]) == 1 for o in skins for v in o.data.vertices), 'every point hangs on one bone')
elif what == 'collision':
    import bmesh
    check(all(n in O for n in J['collision']), '%d shapes' % len(J['collision']))
    for n, c in J['collision'].items():
        b = bmesh.new(); b.from_mesh(O[n].data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4); open_ = sum(len(e.link_faces) != 2 for e in b.edges); inside = b.calc_volume(signed=True)
        dent = max([(e.verts[0].co - f.verts[0].co).dot(f.normal) for f in b.faces for e in b.edges] or [0]) if c['shape'] == 'convex' else 0
        check(not open_ and inside > 0 and dent < .02, '%s: closed, %d triangles%s' % (n, len(b.faces), ', convex' if c['shape'] == 'convex' else '')); b.free()
else:
    miss = [n for n in P if n + ext not in O]; check(not miss, '%d parts %s' % (len(P), miss[:4]))
    if what == 'tower': off = [n for n, m in FILE.rest().items() if (m - V(P[n]['position'])).length > .003]      # the importer leaves parts in the middle of a clip, so look into the file itself
    else: off = [n for n, p in P.items() if (world(O[n + ext]).translation - V(p['pivot_in_the_tower'])).length > .003]
    check(not off, 'pivots match ' + str(off[:4]))
    check(all((O[n + ext].parent.name if O[n + ext].parent else None) == (p['parent'] + ext if p['parent'] else None) for n, p in P.items()), 'parents match')
    k = {'': 'full', '_LOD1': 'LOD1', '_LOD2': 'LOD2'}[ext]; t = sum(tris(O[n + ext]) for n in P); check(abs(t - J['triangles'][k]['during_the_attack']) < .02 * t, '%d triangles' % t)
    images = [i for i in bpy.data.images if i.size[0]]; check(sorted(i.size[0] for i in images) == [2048, 4096] and all(i.has_data or i.packed_file for i in images), 'pictures %s' % sorted(i.size[0] for i in images))
    check(all(o.data.uv_layers for n in P if (o := O[n + ext]).data), 'every part has UVs'); mats = {s.material.name.split('.')[0] for n in P for s in O[n + ext].material_slots}; check(mats == {'M_Frankenfridge_Paint', 'M_Frankenfridge_Glow'}, 'materials ' + ', '.join(sorted(mats)))
    if what == 'tower':
        check(set(FILE.clips()) == set(C), '%d clips' % len(C)); wrong = FILE.compare(C); check(not wrong, 'every step of every clip is the one in moves.json %s' % wrong[:4])
    if what == 'blend':
        for o in O: o.hide_viewport = False                  # Blender does not move what is hidden
        tracks = {t.name for o in O if o.animation_data for t in o.animation_data.nla_tracks} | {o.animation_data.action.name for o in O if o.animation_data and o.animation_data.action}
        check(all(any(t == c or t.startswith(c + '_') for t in tracks) for c in C), '%d clips' % len(C))
        for clip, frac in [(c, f) for c in C for f in (.3, .5, 1.)]:       # play them and compare with the table for the game
            c = C[clip]; n = round(c['seconds'] * c['fps'] * frac); s = bpy.context.scene; worst = (0, '')
            for o in O:
                if not o.animation_data: continue
                a = o.animation_data; a.action = None if a.nla_tracks else a.action
                for t in a.nla_tracks: t.mute = t.name != clip
            fps = s.render.fps / s.render.fps_base; s.frame_set(round(1 + n / c['fps'] * fps))
            for q, e in c['parts'].items():
                m = O[q].matrix_basis; l = V(e['loc'][min(n, len(e['loc']) - 1)]); r = e['rot'][min(n, len(e['rot']) - 1)]; size = e.get('size', [[1, 1, 1]]); size = size[min(n, len(size) - 1)]
                if min(size) > .01: worst = max(worst, ((m.translation - l).length + m.to_quaternion().rotation_difference(Quaternion((r[3], *r[:3]))).to_matrix().to_euler().to_quaternion().angle % 6.2831, q))
            check(worst[0] < .02 or abs(worst[0] - 6.283) < .02, '%s plays like moves.json, worst %.3f %s' % (clip, *worst))
        s.frame_set(1)
        for o in O:
            if o.animation_data:
                for t in o.animation_data.nla_tracks: t.mute = True
print('OUT', what, 'ALL GOOD' if not bad else '%d PROBLEMS' % bad); sys.exit(bad > 0)
