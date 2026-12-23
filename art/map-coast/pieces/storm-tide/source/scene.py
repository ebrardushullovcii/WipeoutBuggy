"""Pictures of the storm tide on the real coast: python scene.py <name> [percent] [samples]  -> work/scene-<name>.png   Names are at the end."""
import math
import sys

import numpy as np

import tide
from kit import ART, ROOT, V, Matrix, bpy, play, radians

NAME = sys.argv[1]; PCT = int(sys.argv[2]) if len(sys.argv) > 2 else 45; SPP = int(sys.argv[3]) if len(sys.argv) > 3 else 12
MOON = V((379, 577, 0)); BIG = 7.; LOOKS = ('kip', 'coco', 'finn', 'luna', 'bo', 'june')
bpy.ops.wm.open_mainfile(filepath=ART + '/map-coast/map-coast.blend', load_ui=False); s = bpy.context.scene; H, B, x0, y0 = tide.grid(); LEVEL = 0.


def ground(x, y): i, j = int(x - x0), int(y - y0); return float(H[j, i]) if 0 <= j < H.shape[0] and 0 <= i < H.shape[1] else -9.
def top(x, y): return max(ground(x, y), LEVEL)
def high(level): globals()['LEVEL'] = level; tide.flood(level, .12)


def dark(far=.96, haze=(.10, .17, .36, 1)):
    """The storm behind the moon: the sky there turns dark blue, the rest stays as it is."""
    t = s.world.node_tree; N = t.nodes; L = t.links; out = next(q for q in N if q.type == 'OUTPUT_WORLD'); old = out.inputs['Surface'].links[0].from_socket; co = next(q for q in N if q.type == 'TEX_COORD'); dot = N.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'; dot.inputs[1].default_value = (V((MOON.x, MOON.y - 200, 0)).normalized() + V((0, 0, .15))).normalized(); L.new(co.outputs['Generated'], dot.inputs[0])
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'EASE'; r.color_ramp.elements[0].position = .25; r.color_ramp.elements[0].color = (0, 0, 0, 1); r.color_ramp.elements[1].position = .95; r.color_ramp.elements[1].color = (far,) * 3 + (1,); L.new(dot.outputs['Value'], r.inputs[0]); b = N.new('ShaderNodeBackground'); b.inputs[0].default_value = (.030, .060, .20, 1); m = N.new('ShaderNodeMixShader'); L.new(r.outputs[0], m.inputs[0]); L.new(old, m.inputs[1]); L.new(b.outputs[0], m.inputs[2]); L.new(m.outputs[0], out.inputs['Surface']); s.compositing_node_group.nodes['Mix'].inputs[7].default_value = haze


def fetch(path, names, actions=()):
    with bpy.data.libraries.load(path) as (a, b): b.objects = [n for n in a.objects if n in names]; b.actions = [n for n in a.actions if n in actions]
    out = {}
    for o in b.objects:
        s.collection.objects.link(o); out[o.name.split('.')[0]] = o; o.hide_render = True
        if o.parent and o.parent.name not in s.objects: s.collection.objects.link(o.parent)
        if o.parent: o.parent.location = (0, 0, 0)
    return out, {q.name.split('.')[0]: q for q in b.actions}


MINE, _ = fetch(ROOT + '/storm-tide.blend', ['Big Cheese', 'Storm Wave', 'Barry Barometer', 'Score 7', 'Score 9', 'Giant Popcorn 1', 'Giant Popcorn 2', 'Giant Popcorn 3']); _bank = {}
def frozen(o, key):
    if key not in _bank: bpy.context.view_layer.update(); _bank[key] = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    return _bank[key]


def put(me, m): o = bpy.data.objects.new(me.name, me); s.collection.objects.link(o); o.matrix_world = m; return o
def held(name, clip=None, frame=1):
    o = MINE[name]
    if clip and (name, clip, frame) not in _bank: play(o.parent, clip, frame)
    return frozen(o, (name, clip, frame))


def moon(clip, frame, score=None, z=0., dist=1.):
    d = V((20, 200, 0)) - MOON; m = Matrix.Translation(V((20, 200, z + LEVEL)) - V((d.x, d.y, 0)) * dist) @ Matrix.Rotation(math.atan2(d.y, d.x) + math.pi / 2, 4, 'Z') @ Matrix.Scale(BIG, 4); put(held('Big Cheese', clip, frame), m)
    if score: put(held('Score %d' % score, clip, frame), m)


_crowd = {}
def surfer(who, clip, frame, lod=1):
    global _crowd
    if not _crowd: _crowd = fetch(ART + '/surfers/crowd/surfer-crowd.blend', ['surfer-%s_LOD%d' % (n, l) for n in LOOKS for l in (0, 1)], ('Ride', 'Wipeout_A', 'Wipeout_B', 'Cheer', 'Run'))
    o = _crowd[0]['surfer-%s_LOD%d' % (who, lod)]; k = (who, clip, frame, lod)
    if k not in _bank:
        r = o.find_armature(); a = _crowd[1][clip]; r.animation_data_create(); r.animation_data.use_nla = False; r.animation_data.action = a; r.animation_data.action_slot = a.slots[0]; s.frame_set(frame); bpy.context.view_layer.update(); frozen(o, k); _bank[k].transform(o.matrix_world)
    return _bank[k]


def wave(at, to, clip='Wave_Run', frame=1, skip=(), lod=1, riders=True):
    """A wave with its surfers. at: middle of the crest, to: where it is going."""
    d = V(to) - V(at); m = Matrix.Translation(V((at[0], at[1], LEVEL))) @ Matrix.Rotation(math.atan2(d.y, d.x) + math.pi / 2, 4, 'Z'); put(held('Storm Wave', clip, frame), m); rig = MINE['Storm Wave'].parent; play(rig, clip, frame); bpy.context.view_layer.update(); seats = [(rig.pose.bones['seat_%02d' % (i + 1)].matrix @ rig.data.bones['seat_%02d' % (i + 1)].matrix_local.inverted() @ Matrix.Translation(rig.data.bones['seat_%02d' % (i + 1)].head_local)).copy() for i in range(16)]
    if riders:
        for i, q in enumerate(seats):
            if i not in skip: put(surfer(LOOKS[(i * 5 + int(at[0])) % 6], 'Ride', 1 + (i * 11) % 42, lod), m @ q @ Matrix.Rotation(radians((-14, 9, 20, -6)[i % 4]), 4, 'Z'))
    return m


def buggy(p, deg, pitch=0, roll=0):
    if 'HERO BUGGY' not in bpy.data.collections:
        with bpy.data.libraries.load(ART + '/hero-buggy/buggy.blend') as (a, b): b.collections = ['HERO BUGGY']
    o = bpy.data.objects.new('car', None); s.collection.objects.link(o); o.instance_type = 'COLLECTION'; o.instance_collection = bpy.data.collections['HERO BUGGY']; o.matrix_world = Matrix.Translation(V(p)) @ Matrix.Rotation(radians(deg), 4, 'Z') @ Matrix.Rotation(radians(pitch), 4, 'X') @ Matrix.Rotation(radians(roll), 4, 'Y'); return o


def corn(i, p, turn, tilt=0, size=1.): put(held('Giant Popcorn %d' % i), Matrix.Translation(V(p)) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X') @ Matrix.Scale(size, 4))


def storm():
    """The view while driving: a wave full of surfers comes in and the moon watches."""
    high(6); dark(); moon('Cheese_Watch', 34); wave((-3, 306), (11, 264), frame=9); wave((-20, 356), (11, 264), frame=30); buggy((20, 292, 6), 152); tide.camera((14, 274, 12), (25, 306, 17), 18.5)
def ride():
    """On top of the wave, among the surfers."""
    high(6); dark(); moon('Cheese_Ooh', 20); m = wave((-2, 316), (11, 264), frame=17, skip=(3, 4, 11, 12), lod=0); p = m @ V((.6, -1.4, 4.0)); buggy(p, 15, 24); tide.camera((-24, 291, 10.5), (12, 324, 17.5), 23)
def score():
    """The sea falls and popcorn rains."""
    high(3.4); dark(.7); moon('Cheese_Laugh', 18, 9); r = np.random.default_rng(4); buggy((31, 297, top(31, 297)), 135)
    for i in range(27): k = 24 + 55 * r.random(); a = r.uniform(.25, 1.35); x, y = 9 + k * math.sin(a), 271 + k * math.cos(a); corn(1 + i % 3, (x, y, top(x, y) + (r.uniform(3, 9 + .2 * k) if i % 2 else .6)), r.uniform(0, 6), r.uniform(-1, 1))
    tide.camera((14, 274, 11), (45, 306, 17), 23)
def peek():
    """Waves 1 to 10: he looks over the edge of the sea, 1,500 m away."""
    moon('Cheese_Peek', 15, z=-114, dist=2.9); buggy((23, 283, top(23, 283) + .05), 140); tide.camera((9, 271, 7), (40, 299, 7.4), 40)
def above(): high(6); dark(.5); moon('Cheese_Watch', 1); wave((-14, 342), (11, 264), frame=9); wave((255, 218.5), (175.5, 204.5), frame=25); tide.camera((-170, -120, 190), (110, 330, 25), 27)
def barry(): buggy((31.5, 74, top(31.5, 74) + .05), 185); put(held('Barry Barometer', 'Barry_Puff', 61), Matrix.Translation(V((41.5, 82, top(41.5, 82)))) @ Matrix.Rotation(radians(-22), 4, 'Z')); tide.camera((35, 62, 20.4), (37.5, 82, 19.9), 27)


globals()[NAME](); eye = s.camera.location; eye.z = max(eye.z, top(eye.x, eye.y) + 1.5); 
for o in s.objects:                          # the map's own clouds would hang in front of him, so the storm hides those
    if o.name.startswith('Cumulus') and NAME in ('storm', 'ride', 'score', 'above'):
        c = o.matrix_world @ (sum((V(q) for q in o.bound_box), V()) / 8)
        if ((c - eye) * V((1, 1, 0))).angle((MOON - eye) * V((1, 1, 0))) < .52: o.hide_render = True; print('HID', o.name, [round(q) for q in c], flush=True)
tide.render(ROOT + '/work/scene-%s.png' % NAME, PCT, SPP)
