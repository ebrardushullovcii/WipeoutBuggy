"""A walking boss from the same kit as the lands: one Model for every bone, one small picture of colors, clips from a few numbers per frame.

The picture has a strip for every color, from deep shade at the bottom to full light at the top. So nothing has to be unwrapped or baked, and a boss can be built anew in seconds."""
from kit import *
import math
def ease(t): t = min(1., max(0., t)); return t * t * (3 - 2 * t)
def hop(t): return sin(pi * min(1., max(0., t)))
def keys(f, *q):
    """Between (frame, value) pairs, softly."""
    if f <= q[0][0]: return q[0][1]
    for (a, x), (b, y) in zip(q, q[1:]):
        if f <= b: return x + (y - x) * ease((f - a) / (b - a))
    return q[-1][1]


class Boss:
    def __init__(s, name, code, bones):
        """bones: name -> (place, parent). All of them lie along the world's axes, so a turn in a clip is a turn about X, Y or Z there."""
        s.name, s.code, s.bones, s.steps = name, code, bones, {}

    def step(s, n, parts): s.steps[n] = parts          # {bone: Model}

    def picture(s):
        from PIL import Image
        s.look = sorted({(tuple(round(x, 4) for x in c), k) for P in s.steps.values() for m in P.values() for c, k in zip(m.c, m.m)}); W, H = 1024, 64; s.each = W // max(len(s.look), 1); assert s.each >= 6, len(s.look)
        col = np.zeros((H, W, 3), np.float32); orm = np.zeros((H, W, 3), np.float32); orm[..., 0] = 1; v = (np.arange(H)[::-1, None] + .5) / H
        for i, (c, k) in enumerate(s.look):
            a = .34 + .66 * v if SURFACES[k] not in ('glow', 'neon') else np.ones_like(v); x = slice(i * s.each, (i + 1) * s.each); col[:, x] = (np.array(c) * np.concatenate([a, a ** 1.12, a ** .96], 1))[:, None, :]; orm[:, x, 1] = dict(matt=.66, shine=.25, metal=.3, glow=.5, neon=.5)[SURFACES[k]]; orm[:, x, 2] = .0
        srgb = np.where(col <= .0031308, col * 12.92, 1.055 * np.maximum(col, 1e-9) ** (1 / 2.4) - .055); d = Path('/tmp') / s.name; d.mkdir(exist_ok=True); Image.fromarray(np.uint8(srgb.clip(0, 1) * 255 + .5)).save(d / 'color.png'); Image.fromarray(np.uint8(orm * 255 + .5)).save(d / 'orm.png')
        m = bpy.data.materials.new(s.name + ' | atlas'); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(str(d / 'color.png')); nt.links.new(t.outputs[0], p.inputs['Base Color']); t.image.name = s.name + '_color'
        o = nt.nodes.new('ShaderNodeTexImage'); o.image = bpy.data.images.load(str(d / 'orm.png')); o.image.name = s.name + '_orm'; o.image.colorspace_settings.name = 'Non-Color'; q = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(o.outputs[0], q.inputs[0]); nt.links.new(q.outputs[1], p.inputs['Roughness']); nt.links.new(q.outputs[2], p.inputs['Metallic']); s.mat = m

    def body(s, n, parts):
        V, F, C, M, B = [], [], [], [], []
        for b, m in parts.items(): k = len(V); V += m.v; F += [tuple(k + i for i in f) for f in m.f]; C += m.c; M += m.m; B += [b] * len(m.v)
        # Tubes and tips leave faces without an area. Unreal can't light those.
        at = np.array(V); good = [i for i, f in enumerate(F) if len(set(f)) == len(f) and np.linalg.norm(sum(np.cross(at[f[k]] - at[f[0]], at[f[k + 1]] - at[f[0]]) for k in range(1, len(f) - 1))) > 1e-5]
        F, C, M = ([x[i] for i in good] for x in (F, C, M))
        me = bpy.data.meshes.new('x'); me.from_pydata(V, [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.set_sharp_from_angle(angle=radians(38)); me.update(); ao = occlude(V, [tuple(p.vertices) for p in me.polygons], [v.normal for v in me.vertices], 2.2)
        at = {k: i for i, k in enumerate(s.look)}; uv = me.uv_layers.new(name='UVMap').data
        for p, c, k in zip(me.polygons, C, M):
            u = (at[(tuple(round(x, 4) for x in c), k)] + .5) * s.each / 1024
            for l in p.loop_indices: uv[l].uv = (u, .02 + .96 * float(ao[me.loops[l].vertex_index]))
        me.materials.append(s.mat); o = bpy.data.objects.new(f'{s.code}_S{n}_Body_LOD0', me); bpy.context.scene.collection.objects.link(o); G = {b: o.vertex_groups.new(name=b) for b in parts}
        for b in parts: G[b].add([i for i, x in enumerate(B) if x == b], 1., 'REPLACE')
        return o

    def rig(s, clips):
        """clips: name -> (frames, loops, pose). pose(f) gives {bone: (turn in degrees, move, size)}, f from 1."""
        bpy.context.scene.render.fps = 30; d = bpy.data.armatures.new(s.code + '_Rig'); A = s.A = bpy.data.objects.new(s.code + '_Rig', d); bpy.context.scene.collection.objects.link(A); bpy.context.view_layer.objects.active = A; A.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
        for n, (p, _) in s.bones.items(): b = d.edit_bones.new(n); b.head = p; b.tail = (p[0], p[1] + 1, p[2]); b.roll = 0
        for n, (_, up) in s.bones.items():
            if up: d.edit_bones[n].parent = d.edit_bones[up]
        bpy.ops.object.mode_set(mode='OBJECT'); A.select_set(False); s.parts = []
        for n, P in s.steps.items():
            o = s.body(n, P); s.parts.append(o)
            for i, r in ((1, .42), (2, .14)):
                c = o.copy(); c.data = o.data.copy(); c.name = o.name.replace('LOD0', f'LOD{i}'); bpy.context.scene.collection.objects.link(c); m = c.modifiers.new('less', 'DECIMATE'); m.ratio = r; bpy.context.view_layer.objects.active = c
                with bpy.context.temp_override(object=c, active_object=c, selected_objects=[c]): bpy.ops.object.modifier_apply(modifier='less'); c.data.validate()
                s.parts.append(c)
        for o in s.parts: m = o.modifiers.new('Rig', 'ARMATURE'); m.object = A; o.parent = A
        A.animation_data_create()
        for b in A.pose.bones: b.rotation_mode = 'QUATERNION'
        for name, (n, loop, pose) in clips.items():
            a = bpy.data.actions.new(name); A.animation_data.action = a; last = n + 1 if loop else n
            for f in range(1, last + 1):
                P = pose(1 + (f - 1) % n if loop else f)
                for b in A.pose.bones:
                    r, t, z = (tuple(P.get(b.name, ())) + ((0, 0, 0), (0, 0, 0), 1.)[len(P.get(b.name, ())):]); b.rotation_quaternion = spin(*r).to_quaternion(); b.location = t; b.scale = z if isinstance(z, tuple) else (z,) * 3
                    b.keyframe_insert('rotation_quaternion', frame=f); b.keyframe_insert('location', frame=f); b.keyframe_insert('scale', frame=f)
            A.animation_data.action = None; t = A.animation_data.nla_tracks.new(); t.name = name; t.strips.new(name, 1, a); t.mute = True
        return s

    def use(s, clip, f, step=0):
        for t in s.A.animation_data.nla_tracks: t.mute = t.name != clip
        for o in s.parts: o.hide_render = o.name != f'{s.code}_S{step}_Body_LOD0'
        bpy.context.scene.frame_set(f)

    def save(s, to):
        for t in s.A.animation_data.nla_tracks: t.mute = False
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in s.parts + [s.A]]; Path(to).parent.mkdir(parents=True, exist_ok=True)
        bpy.ops.export_scene.gltf(filepath=str(to), export_format='GLB', use_selection=True, export_animations=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_skins=True, export_yup=True, export_image_format='AUTO')
        return {o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in s.parts}


def show(build, name, args):
    """What every boss's file does by itself: builds ../bosses/<name>.glb, or takes pictures with look out.jpg Clip:frame[:step] ..."""
    b = build()
    if args[1:2] != ['look']: print(b.save(HERE.parent / 'bosses' / f'{name}.glb')); return
    from PIL import Image
    keep = list(b.parts) + [b.A]; shots = []; own = Path(f'/tmp/look-{__import__("os").getpid()}'); own.mkdir(exist_ok=True)
    for o in keep: bpy.context.scene.collection.objects.unlink(o)  # studio() clears the scene, so the boss waits outside of it
    studio(True, keep)
    for o in keep: bpy.context.scene.collection.objects.link(o)
    for i, want in enumerate(args[3:]):
        clip, f, *st = want.split(':'); b.use(clip, int(f), int(st[0]) if st else 0); shoot(str(own / f'{i}.jpg'), (-12 if i % 2 == 0 else 15, -24, 8), (0, 0, 6.2), 46, (480, 480)); shots.append(Image.open(own / f'{i}.jpg'))
    n = min(4, len(shots)); out = Image.new('RGB', (480 * n, 480 * ((len(shots) + n - 1) // n))); [out.paste(s, (480 * (i % n), 480 * (i // n))) for i, s in enumerate(shots)]; out.save(args[2], quality=88)
