"""Reads the finished files, for the pictures and the checks: poses come from parts.json and moves.json, as the game gets them."""
import json
import os

import bpy
from mathutils import Quaternion, Vector as V

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.dirname(HOME)
INFO = json.load(open(HOME + '/parts.json'))
MOVES = json.load(open(HOME + '/moves.json'))['moves']


def at(keys, t, turn=False):
    if t <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            k = (t - a[0]) / (b[0] - a[0])
            if turn: return Quaternion(a[1:]).slerp(Quaternion(b[1:]), k)
            return [x + (y - x) * k for x, y in zip(a[1:], b[1:])]
    return keys[-1][1:]


def pose(objects, mix=(0, 0), move=None, t=0, tag=''):
    """Puts the tower of one mix into a pose. Gives back the names of the meshes that show."""
    key = '%d,%d' % mix
    for n, p in INFO['parts'].items():
        o = objects[n + tag]
        o.rotation_mode = 'QUATERNION'
        o.location, o.rotation_quaternion, o.scale = p['position'], (1, 0, 0, 0), (p['scale_at_rest'],) * 3
    objects['AO_Lift' + tag].location.z = INFO['AO_Lift_height'][key]
    if move:
        for n, p in MOVES[move]['parts'].items():
            throne = n.endswith(' (throne)')
            if throne and mix[1] < 6 or n == 'AO_Rock' and mix[1] >= 6: continue
            o = objects[n.split(' ')[0] + tag]
            if 'position' in p: o.location = at(p['position'], t)
            if 'rotation_wxyz' in p: o.rotation_quaternion = at(p['rotation_wxyz'], t, True)
            if 'scale' in p: o.scale = at(p['scale'], t)
    return [n + tag for n in INFO['visible'][key] if objects[n + tag].scale.x > .01]


def bring(scene, file, names=None, collection=None):
    """Objects out of a finished file: {name: object}"""
    with bpy.data.libraries.load(file) as (there, here): here.objects = [n for n in there.objects if names is None or names(n)]
    out = {}
    for o in here.objects:
        (collection or scene.collection).objects.link(o)
        o.hide_viewport = False
        out[o.name.split('.0')[0]] = o
    return out


def play(rig, clip):
    rig.animation_data.action = None
    for t in rig.animation_data.nla_tracks: t.mute = t.name != clip


def corners(objects):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    out = []
    for o in objects:
        e = o.evaluated_get(dg)
        m = e.to_mesh()
        out += [o.matrix_world @ v.co for v in m.vertices]
        e.to_mesh_clear()
    return out
