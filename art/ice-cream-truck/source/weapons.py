"""Loads every weapon part that bolts onto a car, with all its clips. Used by fit.py and shots.py."""
from kit import *
FILES = {'weapons-and-items/weapons.blend': ('WaveTap_L', 'WaveTap_R', 'ChumBucket', 'BeachBlaster', 'Mortar', 'DuckDispenser', 'Catcher'), 'more-weapons/tornado-drift.blend': ('Washer',), 'more-weapons/bubble-blower.blend': ('Tuba',),
         'more-weapons/meteor-landing.blend': ('Rex',), 'more-weapons/fire-trail.blend': ('HotSauce',), 'more-weapons/loud-speakers.blend': ('Speakers',), 'more-weapons/disco-ball.blend': ('Podium',), 'more-weapons/giant-octopus.blend': ('Octopus',), 'whale-drop/whale-signal.blend': ('WhaleSignal',), 'super-weapons/pinball.blend': ('PinballMachine',)}
SKIP = ('RoofArms', 'BumperArms', 'HitchArms', 'Beam', 'Studio', '_LOD')


def load(only=None):
    """name -> root object, linked to the scene."""
    out = {}
    for f, names in FILES.items():
        want = [n for n in names if not only or n in only]
        if not want or not os.path.exists(os.path.join(ART, f)): continue
        with bpy.data.libraries.load(os.path.join(ART, f)) as (a, b): b.objects = a.objects
        obs = [o for o in b.objects if o]; keep = set()
        for n in want:
            r = next(o for o in obs if o.name.split('.')[0] == n and not o.name.startswith('Spot')); keep |= {r, *r.children_recursive}; out[n] = r
        for o in obs:
            if o in keep: bpy.context.scene.collection.objects.link(o); o.hide_viewport = False; o.hide_render = any(k in o.name for k in SKIP)
            else: bpy.data.objects.remove(o)
    bpy.context.view_layer.update(); return out


def play(root, clip):
    for o in (root, *root.children_recursive):
        if o.animation_data:
            for t in o.animation_data.nla_tracks: t.mute = t.name != clip


def clips(root): return sorted({t.name for o in (root, *root.children_recursive) if o.animation_data for t in o.animation_data.nla_tracks})


def snapshot(root):
    dg = bpy.context.evaluated_depsgraph_get(); inv = root.matrix_world.inverted(); v, f = [], []
    for o in (root, *root.children_recursive):
        if o.type != 'MESH' or o.hide_render: continue
        e = o.evaluated_get(dg); me = e.to_mesh(); k = len(v); M = inv @ e.matrix_world; v += [M @ q.co for q in me.vertices]; f += [[k + i for i in p.vertices] for p in me.polygons]; e.to_mesh_clear()
    return v, f
