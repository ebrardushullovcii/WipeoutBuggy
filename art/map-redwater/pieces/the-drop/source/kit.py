"""Shared by the scripts of The Drop: Redwater's brush and letters, meshes that remember which bone moves them, and clips made from plain formulas."""
import bpy, os, sys, importlib.util
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PIECES = os.path.abspath(HERE + '/../..'); sys.dont_write_bytecode = True


def regatta():
    """The finished Regatta's own script, with two changes: the oars that were folded back are gone, and OAR ELSE holds its six a little further back, so there's room for a crew."""
    p = PIECES + '/regatta/build.py'; t = open(p, encoding='utf8').read()
    for a, b in ((' if k!=4:\n  for s in (-1,1):                                                     # oars', ' if False:\n  for s in (-1,1):                                                     # oars'), ('V((.7-.62*q,', 'V((.02-.62*q,'), ('V((.45-.62*q,', 'V((-.23-.62*q,')):
        assert t.count(a) == 1, a; t = t.replace(a, b)
    # his flag alone, a little larger, so the new one covers the old one
    for a, b in ((' # the flag\n', ' b.flag=[len(b.v),len(b.f)]\n'), ('F=G@at(.02,0,.86)@rot(\'X\',90);L,h=1.25,.7;', 'F=G@at(.0,0,.86)@rot(\'X\',90);L,h=1.42,.84;'), ('sg*.006', 'sg*.045'), ("F@at(0,0,.014),[('SOON!',DEEP)],1.02,.36", "F@at(0,0,.055),[('NOW!',FOAM)],1.06,.46"), ("F@rot('Y',180)@at(0,0,.014),[('SOON!',DEEP)],1.02,.36", "F@rot('Y',180)@at(0,0,.055),[('NOW!',FOAM)],1.06,.46"), ('[(RED,FOAM,RED)[r]', "[(GOLD,'3f8f5f',GOLD)[r]"), ('bent(b,kk,F,wave)\n', 'bent(b,kk,F,wave);b.flag+=[len(b.v),len(b.f)]\n')):
        assert t.count(a) == 1, a; t = t.replace(a, b)
    s = importlib.util.spec_from_loader('regatta_afloat', loader=None); m = importlib.util.module_from_spec(s); m.__file__ = p; sys.modules['regatta_afloat'] = m; exec(compile(t, p, 'exec'), m.__dict__); return m


R = regatta(); lock = sys.modules['lock']
from brush import *                                                     # noqa: the look's own tools, found through the lock's path
from town import SEA, SEA2, DEEP, FOAM, WOOD, NIGHT
from harbour import BRASS, RED, GOLD
DUSK, STRAW, BONE, GREEN = R.DUSK, R.STRAW, R.BONE, R.GREEN; WATER = '3f9ff0'; LIGHT = '9fdcff'
block, prism, disc, words, plate, mark = R.block, R.prism, R.disc, lock.words, lock.plate, lock.mark
FRONT = rot('X', 90); FPS = 30


def ease(t): t = min(max(t, 0.), 1.); return t * t * (3 - 2 * t)


def track(f, *keys):
    """Value at frame f: (frame, number or vector) one after the other, soft at every key."""
    if f <= keys[0][0]: return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if f <= b: t = ease((f - a) / (b - a)); return x * (1 - t) + y * t if isinstance(x, (int, float)) else V(x).lerp(V(y), t)
    return keys[-1][1]


class Parts(Batch):
    """A Batch in which everything added after on('bone') belongs to that bone."""
    def __init__(s, seed=1): super().__init__(seed); s.owner = []; s.now = None
    def on(s, bone): s.now = bone; return s
    def add(s, *a, **k): super().add(*a, **k); s.owner += [s.now] * (len(s.v) - len(s.owner))
    def mesh(s, name, mats, rig=None, pick=None):
        me = s.save(name, mats); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        if rig:
            for b in dict.fromkeys(s.owner): o.vertex_groups.new(name=b).add([i for i, q in enumerate(s.owner) if q == b], 1., 'REPLACE')
            o.parent = rig; o.modifiers.new('rig', 'ARMATURE').object = rig
        return o


def armature(name, bones):
    """bones: name -> (parent, head, tail)."""
    a = bpy.data.armatures.new(name); o = bpy.data.objects.new(name, a); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT')
    for n, (p, h, t) in bones.items():
        b = a.edit_bones.new(n); b.head, b.tail = h, t
        if p: b.parent = a.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    for b in o.pose.bones: b.rotation_mode = 'QUATERNION'
    o.data.display_type = 'STICK'; return o


def clip(rig, name, n, pose, step=1):
    """pose(frame) gives bone -> 4x4 movement away from its rest place, in the armature's space. Frames 1 to n+1; a loop ends on a copy of frame 1."""
    act = bpy.data.actions.new(name); act.use_fake_user = True; rig.animation_data_create(); rig.animation_data.action = act
    if hasattr(act, 'slots') and not act.slots: rig.animation_data.action_slot = act.slots.new('OBJECT', rig.name)
    rest = {b.name: b.matrix_local.copy() for b in rig.data.bones}; last = {}
    for f in [*range(0, n, step), n]:
        M = pose(f); W = {}
        for b in rig.data.bones:                                        # parents come first
            up = W.get(b.parent.name) if b.parent else Matrix(); free = up @ (rest[b.parent.name].inverted() @ rest[b.name] if b.parent else rest[b.name])
            W[b.name] = M[b.name] @ rest[b.name] if b.name in M else free
            B = free.inverted() @ W[b.name]; l, q, s = B.decompose(); p = rig.pose.bones[b.name]
            if b.name in last and q.dot(last[b.name]) < 0: q.negate()
            last[b.name] = q; p.location, p.rotation_quaternion, p.scale = l, q, s
            for c in ('location', 'rotation_quaternion', 'scale'): p.keyframe_insert(c, frame=f + 1)
    t = rig.animation_data.nla_tracks.new(); t.name = name; st = t.strips.new(name, 1, act); st.name = name; t.mute = True; rig.animation_data.action = None
    if hasattr(st, 'action_slot') and st.action_slot is None: st.action_slot = act.slots[0]
    for p in rig.pose.bones: p.location, p.rotation_quaternion, p.scale = (0, 0, 0), (1, 0, 0, 0), (1, 1, 1)
    act.frame_range; act.use_frame_range = True; act.frame_start, act.frame_end = 1, n + 1; return act


def move(p0, p1, R3=None):
    """Takes point p0 to p1 and turns everything around it."""
    return Matrix.Translation(p1) @ (R3.to_4x4() if R3 is not None else Matrix()) @ Matrix.Translation(-V(p0))


def aim(a0, b0, a1, b1):
    """Takes the bone a0-b0 to a1-b1 without stretching it."""
    return move(a0, a1, (V(b0) - V(a0)).rotation_difference(V(b1) - V(a1)).to_matrix())


def bend(a, c, l1, l2, pole):
    """Elbow or knee between a and c, pointing towards pole."""
    a, c = V(a), V(c); d = c - a; L = min(max(d.length, abs(l1 - l2) + .01), l1 + l2 - .004); u = d.normalized(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = sqrt(max(l1 * l1 - x * x, 0)); p = V(pole) - u * V(pole).dot(u); return a + u * x + p.normalized() * h


def lighter(o, share, name):
    q = o.copy(); q.data = o.data.copy(); q.name = q.data.name = name; bpy.context.scene.collection.objects.link(q); m = q.modifiers.new('less', 'DECIMATE'); m.ratio = share; m.use_collapse_triangulate = True
    bpy.context.view_layer.objects.active = q; q.modifiers.move(len(q.modifiers) - 1, 0); bpy.ops.object.modifier_apply(modifier='less'); q.data.validate()
    for v in q.data.vertices if q.vertex_groups else []:                # every point follows one bone, as before
        w = max(v.groups, key=lambda g: g.weight).group
        for g in [g.group for g in v.groups]: q.vertex_groups[g].remove([v.index]) if g != w else None
        q.vertex_groups[w].add([v.index], 1., 'REPLACE')
    return q


def tris(me): return sum(len(p.vertices) - 2 for p in me.polygons)
