"""The pictures of the six latest towers for the upgrade board: the same camera, light and masks as towers.py, but each tower stands the way its own
source folder puts it, because these six are built with their arms out. One tower per run. Reads the tower files, never writes to them.

    TOWER=max ONLY="0 a1 b6" RESUME=1 PX=1024 SPP=32 DEV=CPU blender -b -P towers_latest.py --
    -> ../work/towers/<tower>-<tier>.png, -new.png (mask of what this tier adds) and -all.png (the same parts as if nothing stood in front of them)
"""
import os
import sys

import bpy
from mathutils import Vector
from math import cos, radians, sin

HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(os.path.dirname(HERE), 'work', 'towers')
os.makedirs(OUT, exist_ok=True)
sys.dont_write_bytecode = True
sys.path.insert(0, HERE)
from towers_frame import ASIDE, LATEST, frame                                   # noqa: E402

KEY = os.environ['TOWER']
HOME = os.path.join(ART, LATEST[KEY])
sys.path.insert(0, os.path.join(HOME, 'source'))
bpy.ops.wm.read_factory_settings(use_empty=True)
ONCE = {}


def once(make):
    """Files are read one time per run, not one time per picture."""
    if make not in ONCE: ONCE[make] = make()
    return ONCE[make]


# ---- one function per tower: {name: object} of everything that shows with a upgrades on the first path and b on the second ----------------
HOMES = {}


def max_(a, b):
    import finished
    parts = once(max_file)
    for n, o in parts.items():
        for c in list(o.users_collection): c.objects.unlink(o)
        o.rotation_mode, o.matrix_basis = 'QUATERNION', HOMES[n]
    finished.fetch = lambda file, want: {n: parts[n] for n in want}
    return finished.speaker(bpy.context.scene.collection, a=a, b=b, move='idle', t=4.55)


def max_file():
    import finished
    parts = finished.fetch(HOME + '/speaker-tower.blend', list(finished.INFO['parts']))
    for n, o in parts.items(): HOMES[n] = o.matrix_basis.copy()
    return parts


def ouch(a, b):
    import finished
    parts = once(ouch_file)
    show = finished.pose(parts, (a, b), 'idle', .3)
    return {n: parts[n] for n in show}


def ouch_file():
    import finished
    return finished.bring(bpy.context.scene, HOME + '/urchin-tower.blend', lambda n: '_Col_' not in n and '_LOD' not in n)


def sublet(a, b):
    from finished import tower
    return tower(bpy.context.scene, a, b, 'idle:0')[1]


def model():
    import stage
    return stage.model()


def topps(a, b):
    import moves
    import stage
    g = once(model)
    pose, show, hide = moves.pose(g, 'Idle', .3)
    return stage.tower(g, a, b, pose=pose, show=show, hide=hide)


def clamantha(a, b):
    import moves
    import stage
    g = once(model)
    pose, show, hide = moves.pose(g, 'Idle', .3)
    return stage.tower(g, a, b, pose=pose, show=show, hide=hide)


def norbert_file():
    import pose
    with bpy.data.libraries.load(HOME + '/signpost-tower.blend') as (there, here): here.objects = [n for n in there.objects if n in pose.J['parts']]
    for o in here.objects:
        bpy.context.scene.collection.objects.link(o)
        o.parent, o.hide_viewport = None, False
    return {o.name: o for o in here.objects}


def norbert(a, b):
    import pose
    parts = once(norbert_file)
    place = pose.matrices(a, b, 'Idle', .3)
    for n, m in place.items(): parts[n].matrix_world = m
    return {n: parts[n] for n in place}


POSE = dict(max=max_, ouch=ouch, sublet=sublet, topps=topps, norbert=norbert, clamantha=clamantha)
SEEN = {'0': (0, 0)} | {'a%d' % i: (i, 0) for i in range(1, 7)} | {'b%d' % i: (0, i) for i in range(1, 7)}
common = {'bpy': bpy, 'os': os, 'sys': sys, 'V': Vector, 'radians': radians, 'sin': sin, 'cos': cos, 'OUT': OUT}
text = open(HERE + '/common.py', encoding='utf8').read()
exec(text[text.index('def view('):], common)


def shoot(name):
    bpy.context.scene.render.filepath = f'{OUT}/{KEY}-{name}.png'
    bpy.ops.render.render(write_still=True)


def main():
    if KEY in ('topps', 'clamantha'): once(model)                          # these two clear the file while they are built
    s = bpy.context.scene
    s.render.image_settings.file_format = 'PNG'
    cam = common['stage']()
    s.cycles.transparent_max_bounces = 16
    s.cycles.texture_limit_render = '2048'
    size, low = frame(KEY)
    names = {}
    for tier in [t for t in SEEN if t in (os.getenv('ONLY') or ' '.join(SEEN)).split()]:
        v = common['view'](ASIDE.get(f'{KEY}-{tier}', -32), 8)              # as in towers.py
        cam.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
        cam.location = cam.rotation_euler.to_matrix() @ Vector((0, 1, 0)) * (size / 2 + low) + v * (size / (36 / 85))
        n = int(tier[-1])
        before = '0' if n < 2 else tier[0] + str(n - 1)
        if os.getenv('RESUME') and os.path.exists(f'{OUT}/{KEY}-{tier}' + ('-all.png' if n else '.png')): continue
        there = {o.name for o in bpy.data.objects}
        for t in (before, tier):                                            # the earlier tier only for its names
            if t in names and t != tier: continue
            on = POSE[KEY](*SEEN[t])
            bpy.context.view_layer.update()
            on = {k: o for k, o in on.items() if o.type == 'MESH' and max(o.matrix_world.to_scale()) > .02}
            names[t] = set(on)
            if t != tier:
                for o in [o for o in bpy.data.objects if o.name not in there]:
                    if KEY not in ('max', 'ouch', 'norbert'): bpy.data.objects.remove(o)
        shown = set(on.values())
        for o in s.objects:
            if o.type == 'MESH': o.hide_render, o.is_holdout = o not in shown, False
        shoot(tier)
        print('OUT', KEY, tier, len(on), flush=True)
        if n:
            for k, o in on.items(): o.is_holdout = k in names[before]       # everything older becomes a hole, so only the new parts stay visible
            glass = {m.node_tree.nodes['Principled BSDF'].inputs['Alpha'] for o in shown for m in o.data.materials if m and m.name.split('.')[0].endswith('_Glass')}
            was = {i: i.default_value for i in glass}
            for i in glass: i.default_value = 1
            q = s.cycles.samples, s.cycles.max_bounces
            s.cycles.samples, s.cycles.max_bounces = 4, 0
            shoot(tier + '-new')
            for o in shown: o.hide_render = o.is_holdout
            shoot(tier + '-all')
            s.cycles.samples, s.cycles.max_bounces = q
            for i, x in was.items(): i.default_value = x
        if KEY not in ('max', 'ouch', 'norbert'):
            for o in [o for o in bpy.data.objects if o.name not in there]: bpy.data.objects.remove(o)


main()
