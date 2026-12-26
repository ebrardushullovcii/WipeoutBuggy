"""Moving pieces for the corn field, made of stiff painted parts. Every part hangs on a bone of its own, so one mesh, one paint and one small skeleton make a piece.

One unit is one metre, Z is up, the front is -Y. Run everything from art/map-corn, like the look."""
import os, sys
sys.path[:0] = ['look']
from kit import *
from mathutils import Euler
from mathutils.bvhtree import BVHTree

FPS = 30
HIDE = Matrix.Scale(.001, 4)


def ease(t): t = min(1., max(0., t)); return t * t * (3 - 2 * t)
def turn(x=0., y=0., z=0.): return Euler((radians(x), radians(y), radians(z)), 'XYZ').to_matrix().to_4x4()
def shift(x=0., y=0., z=0.): return Matrix.Translation((x, y, z))


class Model:
    """parts: name -> (Piece, parent, pivot). clips: name -> (seconds, function(part, t from 0 to 1) -> how it moves about its pivot, or None)."""
    def __init__(s, name): s.name = name; s.parts = {}; s.clips = {}

    def part(s, name, pivot=(0, 0, 0), parent=None):
        """Geometry is written in the space of the whole piece, not of the part."""
        p = Piece(len(s.parts) * 7 + 3); s.parts[name] = (p, parent, V(pivot)); return p

    def clip(s, name, seconds, how): s.clips[name] = (seconds, how)

    def count(s): return sum(p.count() for p, _, _ in s.parts.values())

    def mesh(s, mat, dark=.62, reach=None, rays=20, tint='3a2a55'):
        """One mesh out of all parts, with soft shadows painted into its creases."""
        v, f, c, sm, own = [], [], [], [], []
        for k, (p, _, _) in enumerate(s.parts.values()):
            f += [tuple(q + len(v) for q in g) for g in p.f]; v += p.v; c += p.c; sm += p.sm; own += [k] * len(p.v)
        me = bpy.data.meshes.new(s.name); me.from_pydata([tuple(p) for p in v], [], f); me.materials.append(mat); me.polygons.foreach_set('use_smooth', sm)
        size = max(max(p[k] for p in v) - min(p[k] for p in v) for k in range(3)); reach = reach or size * .16
        tree = BVHTree.FromPolygons([tuple(p) for p in v], f); i = np.arange(rays) + .5; a = tau * i * .618034; r = np.sqrt(i / rays); D = np.c_[r * np.cos(a), r * np.sin(a), np.sqrt(1 - r * r)]; seen = {}; hue, light = [], []
        cool = rgb(tint)
        for g, col in zip(me.polygons, c):
            n = g.normal; M = np.array(n.to_track_quat('Z', 'Y').to_matrix()) if n.length > .5 else np.eye(3); w = D @ M.T
            for q, k in zip(g.vertices, col):
                key = (q, round(n.x, 1), round(n.y, 1), round(n.z, 1))
                if key not in seen:
                    o = V(v[q]).lerp(g.center, .06) + n * reach * .02; free = 0.
                    for d in w: h = tree.ray_cast(o, V(d), reach)[3]; free += 1 if h is None else (h / reach) ** 1.3
                    seen[key] = free / rays
                light.append(min(1, dark + (1 - dark) * min(1, seen[key] * 1.25))); hue.append(k)
        WAITING.append((me, np.array(hue, 'f'), np.array(light, 'f'), cool)); me.update()
        return me, own

    def build(s, mat, place=(0, 0, 0)):
        me, own = s.mesh(mat); o = bpy.data.objects.new(s.name, me); scene = bpy.context.scene; scene.collection.objects.link(o)
        if not s.clips: o.location = place; return o, None
        arm = bpy.data.armatures.new(s.name + ' rig'); rig = bpy.data.objects.new(s.name + '_Rig', arm); scene.collection.objects.link(rig); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
        for n, (_, parent, pivot) in s.parts.items():
            b = arm.edit_bones.new(n); b.head = pivot; b.tail = pivot + V((0, .3, 0))
            if parent: b.parent = arm.edit_bones[parent]
        bpy.ops.object.mode_set(mode='OBJECT'); names = list(s.parts)
        for k, n in enumerate(names):
            g = o.vertex_groups.new(name=n); w = [i for i, q in enumerate(own) if q == k]
            if w: g.add(w, 1., 'REPLACE')
        o.parent = rig; m = o.modifiers.new('rig', 'ARMATURE'); m.object = rig; ad = rig.animation_data_create()
        for clip, (seconds, how) in s.clips.items():
            act = bpy.data.actions.new(clip); ad.action = act; last = round(seconds * FPS)
            for b in rig.pose.bones: b.rotation_mode = 'QUATERNION'
            was = {}
            for k in range(last + 1):
                for n in names:
                    b = rig.pose.bones[n]; M = how(n, k / last) or Matrix(); b.matrix_basis = M       # bones lie along +Y, so their own axes are the world's
                    q = b.rotation_quaternion.copy()
                    if n in was and q.dot(was[n]) < 0: q.negate(); b.rotation_quaternion = q
                    was[n] = q
                    for path in ('location', 'rotation_quaternion', 'scale'): b.keyframe_insert(path, frame=k + 1)
            t = ad.nla_tracks.new(); t.name = clip; st = t.strips.new(clip, 1, act); st.name = clip; ad.action = None; t.mute = True
        for b in rig.pose.bones: b.matrix_basis = Matrix()
        rig.location = place; return o, rig


def pose(rig, clip, frame):
    """Stands a piece in one frame of a clip."""
    for t in rig.animation_data.nla_tracks: t.mute = t.name != clip
    bpy.context.scene.frame_set(frame)


WAITING = []       # meshes whose points still need their place in the one small picture


def county_paint():
    """One paint for every piece: a picture with a stripe for each colour, light at the top and shaded at the bottom."""
    m = bpy.data.materials.get('County_show')
    if m: return m
    m = bpy.data.materials.new('County_show'); m.use_nodes = True; n = m.node_tree.nodes; b = n['Principled BSDF']; b.inputs['Roughness'].default_value = .5; t = n.new('ShaderNodeTexImage'); t.name = 'picture'; m.node_tree.links.new(t.outputs['Color'], b.inputs['Base Color']); return m


def paint_all(most=256, wide=4, tall=64, dark=.5):
    """Gives every mesh made so far its place in the picture. Call it once, after the last build()."""
    each = []
    for me, hue, light, cool in WAITING:
        one = hue.copy()                                                             # a stripe can't blend into another one, so each face has a single colour
        for g in me.polygons: q = slice(g.loop_start, g.loop_start + g.loop_total); one[q] = hue[q].mean(0)
        each.append(one)
    every = np.round(np.concatenate(each) * 48).astype(int); found, many = np.unique(every, axis=0, return_counts=True); keep = found[np.argsort(-many)[:most]] / 48.
    import colorsys
    keep = np.array(sorted(keep.tolist(), key=lambda c: (round(colorsys.rgb_to_hsv(*np.clip(c, 0, 1))[0] * 12), colorsys.rgb_to_hsv(*np.clip(c, 0, 1))[2]))); n = len(keep); w = most * wide
    pic = np.ones((tall, w, 4), 'f'); t = np.linspace(dark, 1, tall)[:, None, None]; cool = WAITING[0][3]; c = np.repeat(keep[np.minimum(np.arange(most), n - 1)], wide, 0)[None]; pic[..., :3] = np.clip(c * t + (1 - t) * c * cool * .8, 0, 1)
    im = bpy.data.images.new('corn-pieces', w, tall); im.colorspace_settings.name = 'sRGB'; im.pixels.foreach_set(pic.ravel()); im.file_format = 'PNG'; im.pack(); county_paint().node_tree.nodes['picture'].image = im
    for (me, _, light, _), one in zip(WAITING, each):
        i = np.concatenate([np.argmin(((q[:, None] - keep[None]) ** 2).sum(2), 1) for q in np.array_split(one, len(one) // 4000 + 1)]); u = np.empty((len(one), 2), 'f'); u[:, 0] = (i + .5) / most; u[:, 1] = (.5 + (np.clip(light, dark, 1) - dark) / (1 - dark) * (tall - 1)) / tall
        uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', u.ravel())
    print('PAINT', len(found), 'colours', n, 'stripes', flush=True); WAITING.clear(); return im
