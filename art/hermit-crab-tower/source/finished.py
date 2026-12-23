"""Puts the finished tower into any scene, at any tier and in any moment of a move. Used by studio.py, stage.py, icon.py and verify.py."""
import json
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
ART = os.path.dirname(HOME)
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import moves  # noqa: E402
import tiers  # noqa: E402


def tower(scene, prop=0, move=0, pose=None, lod='', only=None, extra=()):
    """The parts that show, by name. pose is 'walk:0.3'."""
    names = list(json.load(open(HOME + '/parts.json'))['parts'])
    with bpy.data.libraries.load(HOME + '/hermit-crab-tower.blend') as (there, here): here.objects = [n + lod for n in names]
    P = dict(zip(names, here.objects))
    for o in P.values():
        scene.collection.objects.link(o)
        o.hide_viewport = False
    moves.setup(P)
    house = tiers.house(prop, move)
    moves.settle(P, house)
    show = set(tiers.visible(prop, move)) | set(extra)
    if pose:
        name, t = pose.split(':')
        moves.apply(P, name, float(t), tiers.mode(prop, move), house)
        show |= {'HC_Mouth_Wow', 'HC_Mouth_Breath'}
        if name == 'home': show.add('HC_Cloth')
        if name in ('knocked_out', 'revive'): show.add('HC_KO_Shutter')
        if name == 'ship': show |= {'M6_Tape_Mouth', 'M6_FX_Tape'}
    if only: show = set(only)
    for n, o in P.items(): o.hide_render = n not in show
    return P, {n: o for n, o in P.items() if n in show and o.type == 'MESH'}


def nightcap(scene, P):
    place = json.load(open(HOME + '/parts.json'))['nightcap']
    with bpy.data.libraries.load(ART + '/lullaby-singer/sleep.blend') as (there, here): here.objects = ['nightcap', 'nightcap_LOD0']
    rig, cap = here.objects
    for o in here.objects: scene.collection.objects.link(o)
    rig.parent = P[place['node']]
    rig.matrix_parent_inverse.identity()
    rig.rotation_mode = 'XYZ'
    rig.location, rig.rotation_euler, rig.scale = place['position'], [x * 3.14159265 / 180 for x in place['rotation']], (place['scale'],) * 3
    for n in place['hide']: P[n].hide_render = True
    for n in 'LR':
        P['HC_Lid_' + n].rotation_mode = 'XYZ'
        P['HC_Lid_' + n].rotation_euler = (place['shut_eyes']['HC_Lid_' + n] * 3.14159265 / 180, 0, 0)
    return cap
