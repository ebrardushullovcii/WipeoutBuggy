"""Puts the finished tower into a picture: from speaker-tower.blend, parts.json, moves.json and sweatband.json only. Used by studio.py, coast.py and shots.py."""
import bpy, os, json, sys
from math import *
from mathutils import Vector as V, Matrix, Quaternion, Euler
SRC = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(SRC); ART = os.path.dirname(HOME); sys.path.insert(0, SRC); sys.dont_write_bytecode = True
import tiers
INFO, MOVES, BANDS = (json.load(open(HOME + '/' + n)) for n in ('parts.json', 'moves.json', 'sweatband.json')); X, Y, Z = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)); TOWERS_ = {}
def value(k, t):
    if t <= k[0][0]: return k[0][1:]
    for a, b in zip(k, k[1:]):
        if a[0] <= t <= b[0]: q = (t - a[0]) / ((b[0] - a[0]) or 1); return [x + (y - x) * q for x, y in zip(a[1:], b[1:])]
    return k[-1][1:]
def fetch(file, names):
    with bpy.data.libraries.load(file) as (a, b): b.objects = list(names)
    return dict(zip(names, b.objects))
def speaker(coll, M=Matrix(), a=0, b=0, move=None, t=0, sheet='Nobody', lod='', only=None):
    "Max in tiers a and b, frozen in a move. Returns his parts"
    P = INFO['parts']; names = [n for n in (only or tiers.visible(a, b)) if not n.startswith('MV_Sheet_') or n == 'MV_Sheet_' + sheet]; O = {n[:-len(lod)] if lod else n: o for n, o in fetch(HOME + '/speaker-tower.blend', [n + lod for n in names]).items()}
    for n, o in O.items(): coll.objects.link(o); o.hide_render = o.hide_viewport = False; o.rotation_mode = 'QUATERNION'; o.scale = (.001,) * 3 if P[n].get('starts_hidden') else (1, 1, 1)
    if move:
        for n, p in MOVES['moves'][move]['parts'].items():
            if n in O:
                for c, prop in (('position', 'location'), ('rotation_wxyz', 'rotation_quaternion'), ('scale', 'scale')):
                    if c in p: setattr(O[n], prop, value(p[c], t))
    if a >= INFO['raised']['from_big_talk']:
        for n in INFO['raised']['parts']:
            if n in O: O[n].location.z += INFO['raised']['metres']
    if 'MV_Stage' in O: O['MV_Stage'].matrix_world = M
    for o in O.values(): o.hide_render = o.scale.x < .01
    return O
def extra(coll, name, M, lod=''):
    "the cassette (with its reels), the sweatband or a drop"
    names = [n for n in INFO['extras'] if n.startswith(name)]; O = fetch(HOME + '/speaker-tower.blend', [n + lod for n in names])
    for o in O.values(): coll.objects.link(o); o.hide_render = o.hide_viewport = False
    O[name + lod].matrix_world = M; return O
def neighbour(coll, name, M, a=0, b=0, band=True):
    "one of the nine other towers, with or without its sweatband"
    import towers, band as fit
    T = towers.load(name, coll); vis = towers.tier(name, T, a, b)
    for n, o in list(T.items()):
        if n != '_z' and o.type == 'MESH' and n not in vis: o.hide_render = True
    if band:
        for w in fit.worn(name, a, b):
            e = BANDS[name][w[0]]; o = extra(coll, 'X_Band', Matrix())['X_Band']; o.parent = T[e['parent']]; o.matrix_parent_inverse = Matrix(); o.location = e['position']; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = e['rotation_wxyz']; o.scale = e['scale']
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    for n, o in T.items():
        if n != '_z' and o.parent is None: o.parent = root
    root.matrix_world = M; bpy.context.view_layer.update(); return T
def still(o): return bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
def cycles(s, spp, bounces=5):
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'
    if os.getenv('GPU'):
        p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL' if sys.platform == 'darwin' else 'OPTIX'; p.get_devices(); s.cycles.device = 'GPU'
        for d in p.devices: d.use = d.type == p.compute_device_type
    s.cycles.samples = int(os.getenv('SPP', spp)); s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = bounces; s.render.image_settings.file_format = 'PNG'
