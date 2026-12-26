"""Who's on the lifts and on the nursery slope of the ski valley: python build.py [pictures]

- Lift_Rider_A, B, C: Coco, Luna and June from ../../surfers/crowd-ski without their boards. They sit, dangle their legs and wave.
- Ski_Pupil_A, B, C: the penguins of ../../more-enemies-ski on skis, screaming.
- Ski_Teacher: King Kelvin from ../../bosses/surfer-king without his wave, on two planks, much smaller than the boss.

Everybody's skin comes from those finished models, which stay as they are. All pictures are packed into one, ski-people.png, so there's one paint. Needs Blender's Python (bpy) and Pillow. One unit is a metre, forward is -Y."""
import sys
from math import *
from pathlib import Path
HERE = Path(__file__).resolve().parent; ART = HERE.parents[1]; sys.path[:0] = [str(ART / 'map-redwater/look')]
import bpy, bmesh, numpy as np
from mathutils import Vector as V, Matrix
from PIL import Image
from brush import Batch, rgb, at, rot
CREW, KIDS, KING = ART / 'surfers/crowd-ski/surfer-ski.blend', ART / 'more-enemies-ski/small-surfer-ski.blend', ART / 'bosses/surfer-king/surfer-king.blend'
SIZE = 2048
# where each old picture goes in the new one: x, y from the top left, and size, as shares
TILE = dict(crew=(0, 0, .5), A=(.5, 0, .25), B=(.75, 0, .25), C=(.5, .25, .25), king=(0, .5, .5), robe=(.5, .5, .5)); FLAT = (.75, .25, .25)     # the last corner is for flat colours
flat = []; sheet = Image.new('RGB', (SIZE, SIZE), '#808080'); FPS = 30


def paste(name, image):
    a = np.empty(image.size[0] * image.size[1] * 4, 'f'); image.pixels.foreach_get(a); a = (np.clip(a.reshape(image.size[1], image.size[0], 4)[::-1, :, :3], 0, 1) * 255 + .5).astype('u1'); x, y, s = TILE[name]; sheet.paste(Image.fromarray(a).resize((int(s * SIZE),) * 2, Image.Resampling.LANCZOS), (int(x * SIZE), int(y * SIZE)))
def moved(uv, name): x, y, s = TILE[name]; u, v = min(1, max(0, uv[0])), min(1, max(0, uv[1])); return x + u * s, 1 - (y + (1 - v) * s)
def spot(c):
    c = np.asarray(c); i = next((i for i, k in enumerate(flat) if np.abs(k - c).max() < .07), None)
    if i is None: flat.append(c); i = len(flat) - 1
    x, y, s = FLAT; return x + (i % 8 + .5) / 8 * s, 1 - (y + (i // 8 + .5) / 8 * s)


class Being:
    """Points with bones, faces with places in the picture. Collected from old models and new shapes, and turned into one mesh."""
    def __init__(b): b.v, b.w, b.f, b.uv, b.sm = [], [], [], [], []
    def old(b, o, tile, keep=lambda b, c: True, M=Matrix(), names=lambda n: n, frozen=False):
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh() if frozen else o.data; g = [q.name for q in o.vertex_groups]; T = M @ o.matrix_world; W = []
        for v in o.data.vertices:
            w = {}
            for q in v.groups:
                if q.weight > .004: n = names(g[q.group]); w[n] = w.get(n, 0) + q.weight
            W.append(w)
        ids = {}; uv = me.uv_layers.active.data; flip = T.determinant() < 0
        for p in me.polygons:
            s = {}
            for i in p.vertices:
                for n, x in W[i].items(): s[n] = s.get(n, 0) + x
            if not keep(max(s, key=s.get), T @ p.center): continue
            for i in p.vertices:
                if i not in ids: ids[i] = len(b.v); b.v.append(T @ me.vertices[i].co); b.w.append(W[i])
            b.f.append([ids[i] for i in p.vertices]); b.uv.append([moved(uv[l].uv, tile) for l in p.loop_indices]); b.sm.append(p.use_smooth)
    def new(b, s, bone):
        k = len(b.v); b.v += s.v; b.w += [bone(p) if callable(bone) else {bone: 1} for p in s.v]
        for f, c, q in zip(s.f, s.c, s.sm): b.f.append([k + i for i in f]); b.uv.append([spot(np.mean(c, 0))] * len(f)); b.sm.append(q)
    def make(b, name, rig, paint):
        me = bpy.data.meshes.new(name + '_Mesh'); me.from_pydata([tuple(v) for v in b.v], [], b.f); me.polygons.foreach_set('use_smooth', b.sm); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array([q for f in b.uv for q in f], 'f').ravel()); me.materials.append(paint); o = bpy.data.objects.new(name + '_Mesh', me); bpy.context.scene.collection.objects.link(o)
        for i, w in enumerate(b.w):
            t = sum(w.values())
            for n, x in w.items(): (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([i], x / t, 'REPLACE')
        o.parent = rig; o.modifiers.new('rig', 'ARMATURE').object = rig; print(name, sum(len(f) - 2 for f in b.f), 'triangles', len(rig.data.bones), 'bones'); return o


def skeleton(name, bones):
    """bones: name, parent, head, tail."""
    a = bpy.data.armatures.new(name); o = bpy.data.objects.new(name, a); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT')
    for n, p, h, t in bones: e = a.edit_bones.new(n); e.head, e.tail, e.roll = h, t, 0; e.parent = a.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT'); [setattr(p, 'rotation_mode', 'QUATERNION') for p in o.pose.bones]; return o


def clip(rig, name, frames, pose):
    """pose(t) gives {bone: (turn in the world around its head, move)} for t from 0 to 1. Every second frame gets a key."""
    act = bpy.data.actions.new(f'{rig.name}|{name}'); rig.animation_data_create().action = act
    if hasattr(act, 'slots') and act.slots: rig.animation_data.action_slot = act.slots[0]
    for f in range(0, frames + 1, 2):
        P = pose(f / frames)
        for b in rig.pose.bones:
            q, m = P.get(b.name, (Matrix(), (0, 0, 0))); r = b.bone.matrix_local.to_3x3(); b.rotation_quaternion = (r.inverted() @ q.to_3x3() @ r).to_quaternion(); b.location = r.inverted() @ V(m); b.keyframe_insert('rotation_quaternion', frame=f + 1); b.keyframe_insert('location', frame=f + 1)
    if act.slots and rig.animation_data.action_slot is None: rig.animation_data.action_slot = act.slots[0]
    slot = rig.animation_data.action_slot; rig.animation_data.action = None; t = rig.animation_data.nla_tracks.new(); t.name = name; s = t.strips.new(name, 1, act); s.name = name; s.action_slot = slot; t.mute = True
def turn(x=0, y=0, z=0): return rot('Z', z) @ rot('Y', y) @ rot('X', x)


# ---------------------------------------------------------------- the rest pose of a sitting surfer, baked once
def sit(rig):
    """Bends the crowd's skeleton onto a bench. Points go along, so the piece's own bones start from here."""
    def aim(n, d):
        b = rig.pose.bones[n]; bpy.context.view_layer.update(); M = b.matrix.copy(); h = M.translation.copy(); q = (M.to_3x3() @ V((0, 1, 0))).rotation_difference(V(d)); b.matrix = Matrix.Translation(h) @ (q.to_matrix() @ M.to_3x3()).to_4x4(); bpy.context.view_layer.update()
    if rig.animation_data: rig.animation_data.action = None; [setattr(t, 'mute', True) for t in rig.animation_data.nla_tracks]
    for b in rig.pose.bones: b.matrix_basis = Matrix()
    for s, e in ((1, 'L'), (-1, 'R')): aim('thigh.' + e, (s * .22, -1, .02)); aim('calf.' + e, (s * .05, -.22, -1)); aim('foot.' + e, (s * .2, -1, -.15))
    aim('upperarm.L', (.55, -.1, -.8)); aim('forearm.L', (-.1, -.85, -.25)); aim('upperarm.R', (-.85, -.1, .45)); aim('forearm.R', (-.25, -.15, 1)); bpy.context.view_layer.update()


def riders(paint):
    bpy.ops.wm.open_mainfile(filepath=str(CREW), load_ui=False); rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); sit(rig); paste('crew', next(i for i in bpy.data.images if 'color' in i.name))
    joint = {b.name: (b.head.copy(), b.tail.copy()) for b in rig.pose.bones}; out = []; low = Matrix.Translation((0, 0, -.60))
    keep = dict(root='hips', pelvis='hips', spine='hips', chest='chest', neck='chest', head='head', board='hips'); name = lambda n: keep.get(n) or (n if n.startswith(('upperarm', 'thigh', 'calf')) else 'chest' if n.startswith('clavicle') else ('upperarm' if n.startswith(('forearm', 'hand')) else 'calf') + n[-2:])
    bones = [('hips', None, low @ joint['pelvis'][0], low @ joint['spine'][0]), ('chest', 'hips', low @ joint['spine'][0], low @ joint['neck'][0]), ('head', 'chest', low @ joint['head'][0], low @ joint['head'][1])]
    for e in 'LR': bones += [('upperarm.' + e, 'chest', low @ joint['upperarm.' + e][0], low @ joint['upperarm.' + e][1]), ('thigh.' + e, 'hips', low @ joint['thigh.' + e][0], low @ joint['thigh.' + e][1]), ('calf.' + e, 'thigh.' + e, low @ joint['calf.' + e][0], low @ joint['calf.' + e][1])]
    for k, who in enumerate(('coco', 'luna', 'june')):
        b = Being(); b.old(bpy.data.objects[f'surfer-{who}_LOD1'], 'crew', lambda n, c: True, low, name, True); o = bpy.data.objects[f'surfer-{who}_LOD1']; g = o.vertex_groups['board'].index
        # the board is gone: its points hang on the bone "board" alone
        board = {i for i, v in enumerate(o.data.vertices) if any(q.group == g and q.weight > .5 for q in v.groups)}; b2 = Being(); b2.old(o, 'crew', lambda n, c: n != 'board', low, lambda n: n, True); b2.w = [{name(n): x for n, x in w.items()} if len({name(n) for n in w}) == len(w) else merge(w, name) for w in b2.w]
        out.append((f'Lift_Rider_{"ABC"[k]}', bones, b2, k))
    return out
def merge(w, name):
    r = {}
    for n, x in w.items(): r[name(n)] = r.get(name(n), 0) + x
    return r
def riding(k):
    """Legs swing, one hand waves, the head looks about."""
    def pose(t):
        a = tau * t; s = [1, -1, 1][k]; w = sin(a * 3) * [22, 14, 26][k]
        return {'hips': (turn(0, 2 * sin(a)), (0, 0, 0)), 'chest': (turn(3 * sin(a * 2), 3 * sin(a + 1)), (0, 0, 0)), 'head': (turn(6 * sin(a * 2 + 1) - 4, 5 * sin(a), 24 * sin(a + k)), (0, 0, 0)), 'upperarm.R': (turn(0, w - 6, 0), (0, 0, 0)), 'upperarm.L': (turn(6 * sin(a * 2)), (0, 0, 0)),
                'calf.L': (turn(26 * sin(a * 2 + k)), (0, 0, 0)), 'calf.R': (turn(26 * sin(a * 2 + pi + k)), (0, 0, 0)), 'thigh.L': (turn(5 * sin(a * 2 + k)), (0, 0, 0)), 'thigh.R': (turn(5 * sin(a * 2 + pi + k)), (0, 0, 0))}
    return pose


def ski(b, x, l, w, col, z=.02, y=0): 
    b.box((x, y, z), (w, l, .035), col, None, .008); t = [(y - l / 2, z), (y - l / 2 - l * .06, z + l * .03), (y - l / 2 - l * .10, z + l * .10)]; q = [w / 2, w / 2, w * .2]
    for u in (.0175, -.0175): L, R = ([(x + s * d, yy, zz + u) for (yy, zz), d in zip(t, q)] for s in (-1, 1)); b.ribbon(*((L, R) if u < 0 else (R, L)), col)


def pupils(paint):
    bpy.ops.wm.open_mainfile(filepath=str(KIDS), load_ui=False); o = bpy.data.objects['small-surfer_LOD0']; out = []
    for tag in 'ABC': paste(tag, next(i for i in bpy.data.images if i.name.replace('.png', '') == 'small-surfer-ski-color' + ('' if tag == 'A' else '-' + tag.lower())))
    up = Matrix.Translation((0, 0, .06)); bones = [('body', None, V((0, 0, .31)), V((0, 0, .50))), ('head', 'body', V((0, 0, .50)), V((0, 0, .96)))] + [(f'arm.{e}', 'body', V((s * .10, 0, .47)), V((s * .2, 0, 1.14))) for s, e in ((1, 'L'), (-1, 'R'))] + [('skis', None, V((0, 0, .02)), V((0, 0, .2)))]
    name = lambda n: {'root': 'body', 'dizzy': 'body', 'board': 'body', 'leg.L': 'skis', 'leg.R': 'skis'}.get(n, n)
    for k, tag in enumerate('ABC'):
        b = Being(); b.old(o, tag, lambda n, c: n not in ('board', 'dizzy'), up, lambda n: n); b.w = [merge(w, name) for w in b.w]; s = Batch(4)
        for x in (.10, -.10): ski(s, x, 1.05, .10, ('ff4f8b', '1fa7a0', 'ffb92e')[k])
        b.new(s, 'skis'); s = Batch(5); s.lathe([(.075, -.004), (.078, .006), (.004, .012)], 12, ['5a1020', '5a1020'], at(0, -.222, .572) @ rot('X', 90) @ Matrix.Diagonal((1, 1.28, 1, 1))); s.lathe([(.042, 0), (.004, .010)], 8, 'ff7a8a', at(0, -.234, .538) @ rot('X', 90)); b.new(s, 'head')       # AAAAH
        s = Batch(6); s.box((0, -.19, .39), (.15, .02, .11), 'ffffff', None, .01); b.new(s, 'body'); out.append((f'Ski_Pupil_{tag}', bones, b, k))
    return out
def screaming(k):
    def pose(t): a = tau * t; return {'body': (turn(10 + 5 * sin(a * 2 + k), 8 * sin(a + k)), (0, .02, -.015 + .02 * sin(a * 2 + k))), 'head': (turn(-14 + 6 * sin(a * 3), 9 * sin(a * 2 + k), 14 * sin(a + 2 * k)), (0, 0, 0)), 'arm.L': (turn(24 * sin(a * 4 + k), 14 + 16 * sin(a * 3)), (0, 0, 0)), 'arm.R': (turn(24 * sin(a * 4 + 2 + k), -14 - 16 * sin(a * 3 + 1)), (0, 0, 0)), 'skis': (turn(0, 0, 5 * sin(a + k)), (0, 0, 0))}
    return pose


def teacher(paint):
    bpy.ops.wm.open_mainfile(filepath=str(KING), load_ui=False); rig = bpy.data.objects['KK_Rig']; rig.animation_data_create(); [setattr(t, 'mute', True) for t in rig.animation_data.nla_tracks]; act = bpy.data.actions['Ride']; rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]; bpy.context.scene.frame_set(1)
    paste('king', next(i for i in bpy.data.images if i.name.startswith('surfer-king-color'))); paste('robe', next(i for i in bpy.data.images if i.name.startswith('surfer-king-robe-color')))
    wanted = {'Body': .16, 'Head': .30, 'Eye.L': .4, 'Eye.R': .4, 'Lid.L': .5, 'Lid.R': .5, 'Brow.L': .6, 'Brow.R': .6, 'Hand.L': .28, 'Hand.R': .28, 'Scepter': .4, 'Shoe.L': .7, 'Shoe.R': .7, 'Stocking.L': .3, 'Stocking.R': .3, 'Teeth': .7, 'Tongue': .6, 'Trunks': .3}; first = {'Crown': .32, 'Robe': .22, 'RobeCloth': .5, 'Wig': .20}
    parts = [('KK_S0123_' + n, r) for n, r in wanted.items()] + [('KK_S0_' + n, r) for n, r in first.items()]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); b = Being(); made = []
    for n, r in parts:         # bent into the pose first, then made lighter
        o = bpy.data.objects[n]; o.hide_viewport = False; o.hide_set(False); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()), preserve_all_data_layers=True, depsgraph=bpy.context.evaluated_depsgraph_get()); q = bpy.data.objects.new('q' + n, me); q.matrix_world = o.matrix_world; bpy.context.scene.collection.objects.link(q)
        [q.vertex_groups.new(name=g.name) for g in o.vertex_groups] if not q.vertex_groups else None; m = q.modifiers.new('D', 'DECIMATE'); m.ratio = r; bpy.context.view_layer.objects.active = q; [k.select_set(k is q) for k in bpy.context.scene.objects]; bpy.ops.object.modifier_apply(modifier='D'); made.append((q, 'robe' if 'Cloth' in n else 'king'))
    soles = min(min((q.matrix_world @ v.co).z for v in q.data.vertices) for q, _ in made if 'Shoe' in q.name); S = .30; mid = V((0, 0, 0)); T = Matrix.Scale(S, 4) @ Matrix.Translation((0, .3, -soles)); T = Matrix.Translation((0, 0, .09)) @ T
    ups = {'neck', 'head', 'jaw', 'eye.L', 'lid.L', 'brow.L', 'eye.R', 'lid.R', 'brow.R', 'wig', 'wig.L', 'wig.R', 'crown', 'dizzy'}; name = lambda n: 'head' if n in ups else 'arm.R' if n in ('upperarm.R', 'forearm.R', 'hand.R', 'fingers.R', 'thumb.R', 'scepter') else 'arm.L' if n in ('upperarm.L', 'forearm.L', 'hand.L', 'fingers.L', 'thumb.L') else 'skis' if n.startswith(('foot', 'calf')) else 'body'
    P = {k: T @ rig.matrix_world @ rig.pose.bones[k].head for k in ('pelvis', 'head', 'upperarm.L', 'upperarm.R')}
    for q, tile in made: b.old(q, tile, M=T, names=lambda n: n)
    b.w = [merge(w, name) for w in b.w]; s = Batch(7); feet = [np.mean([(T @ q.matrix_world @ v.co)[:2] for v in q.data.vertices], 0) for q, _ in made if 'Shoe' in q.name]
    for f, c in zip(feet, ('e23a3a', 'e23a3a')): ski(s, f[0], 3.6, .34, c, .05, f[1]); s.box((f[0], f[1], .10), (.26, .5, .10), 'ffb92e', None, .02)
    b.new(s, 'skis'); s = Batch(8); h = P['head']; s.box((-.0, .62, h.z - 1.0), (1.15, .05, .62), 'ffb92e', None, .03); s.text('L', .55, '20324d', at(0, .66, h.z - 1.0) @ rot('Z', 180) @ rot('X', 90), .03); b.new(s, 'body')        # the learner's plate is on the teacher
    zero = V((0, 0, 0)); bones = [('skis', None, zero, V((0, 0, .4))), ('body', 'skis', P['pelvis'], P['head']), ('head', 'body', P['head'], P['head'] + V((0, 0, .8))), ('arm.L', 'body', P['upperarm.L'], P['upperarm.L'] + V((.6, 0, 0))), ('arm.R', 'body', P['upperarm.R'], P['upperarm.R'] + V((-.6, 0, 0)))]
    return [('Ski_Teacher', bones, b, 0)]
def teaching(k):
    def pose(t): a = tau * t; return {'body': (turn(5 + 4 * sin(a * 2), 5 * sin(a)), (0, 0, .03 * sin(a * 2))), 'head': (turn(5 * sin(a * 2 + 1), 5 * sin(a + 1), 16 * sin(a)), (0, 0, 0)), 'arm.R': (turn(14 * sin(a * 3), 9 * sin(a * 3 + 1)), (0, 0, 0)), 'arm.L': (turn(10 * sin(a * 2), -12 * sin(a * 2)), (0, 0, 0)), 'skis': (turn(0, 0, 4 * sin(a)), (0, 0, 0))}
    return pose


def build():
    todo = [(*q, m, n) for f, m, n in ((riders, riding, ('Wave', 90)), (pupils, screaming, ('Scream', 60)), (teacher, teaching, ('Teach', 90))) for q in f(None)]
    a = np.asarray(sheet).copy(); x, y, s = (int(v * SIZE) for v in FLAT); c = s // 8
    for i, k in enumerate(flat): a[y + i // 8 * c:y + (i // 8 + 1) * c, x + i % 8 * c:x + (i % 8 + 1) * c] = np.clip(np.asarray(k) * 255 + .5, 0, 255)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = FPS; Image.fromarray(a).save(HERE / 'ski-people.png'); im = bpy.data.images.load(str(HERE / 'ski-people.png')); im.name = 'ski-people'; im.pack()
    m = bpy.data.materials.new('Ski people'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = .5; t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; m.node_tree.links.new(t.outputs[0], p.inputs['Base Color'])
    for name, bones, b, k, move, (cl, n) in todo: rig = skeleton(name, bones); b.make(name, rig, m); clip(rig, cl, n, move(k))
    bpy.ops.wm.save_as_mainfile(filepath=str(HERE / 'people.blend'), compress=True); print(len(flat), 'flat colours')


def pictures():
    bpy.ops.wm.open_mainfile(filepath=str(HERE / 'people.blend'), load_ui=False); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 8; s.cycles.max_bounces = 3; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = 1300, 620; s.render.image_settings.file_format = 'JPEG'; s.view_settings.view_transform = 'Standard'
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55, .72, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .6; s.world = w; sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); sun.data.energy = 2.4; sun.rotation_euler = (.75, .2, .6); s.collection.objects.link(sun)
    b = Batch(); b.box((0, 0, -.05), (300, 300, .1), 'c6d6ee'); b.box((-3.6, .35, 1.55), (3.4, 1.3, .12), 'c07a3e'); g = bpy.data.materials.new('g'); g.use_nodes = True; v = g.node_tree.nodes.new('ShaderNodeVertexColor'); g.node_tree.links.new(v.outputs[0], g.node_tree.nodes['Principled BSDF'].inputs[0]); s.collection.objects.link(bpy.data.objects.new('stage', b.save('stage', g)))
    for n, x, y, z in (('Lift_Rider_A', -4.6, 0, 1.61), ('Lift_Rider_B', -3.6, 0, 1.61), ('Lift_Rider_C', -2.6, 0, 1.61), ('Ski_Teacher', .6, 0, 0), ('Ski_Pupil_A', 2.7, .2, 0), ('Ski_Pupil_B', 3.8, .7, 0), ('Ski_Pupil_C', 4.9, 1.2, 0)): r = bpy.data.objects[n]; r.location = x, y, z; r.rotation_euler.z = .35; r.animation_data.nla_tracks[0].mute = False
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 50; cam.location = (0, -15.5, 4.2); cam.rotation_euler = (V((.1, 0, 1.9)) - V(cam.location)).to_track_quat('-Z', 'Y').to_euler(); s.frame_set(12); s.render.filepath = str(HERE / 'renders/people.jpg'); bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    if 'pictures' not in sys.argv or 'build' in sys.argv: build()
    pictures()
