"""Shared set-up of Bouncy Whale: the mesh builder of the weapons with this evolution's own small map, and the poses of Belly Flo.

Only reads whale-drop, weapons-and-items, bosses and super-weapons. Metres, Z up, she looks towards -Y.
"""
import glob
import importlib.util
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
ART = os.path.dirname(os.path.dirname(HOME))
SUPER = os.path.join(ART, 'super-weapons', 'source')
sys.dont_write_bytecode = True

# The mesh builder B, clip() and the maths helpers
__file__ = os.path.join(ART, 'weapons-and-items', 'source', 'kit.py')
exec(open(__file__, encoding='utf8').read())
_rig = open(os.path.join(SUPER, 'pinball.py'), encoding='utf8').read()
exec(_rig[_rig.index('def P(az,el'):_rig.index("STRIPE=((")])      # move(), about(), rot(), scl(), keys(), bone_table()
_kit = open(os.path.join(SUPER, 'kit.py'), encoding='utf8').read()
exec(_kit[_kit.index('def new_mouth'):])                         # the surfers' corrected face
ROOT = HOME


import types

_r = types.ModuleType('nap_regions'); exec(open(os.path.join(HERE, 'regions.py'), encoding='utf8').read(), _r.__dict__); REG = _r.R
MATS = ['paint', 'bubble', 'shine']


def materials():
    """M_Nap_Paint is the sleep mask, M_Nap_Bubble the see-through bubble and M_Nap_Shine the light on it. All three share one picture."""
    i = bpy.data.images.load(os.path.join(HERE, 'maps', 'Nap_Paint.png'), check_existing=True); i.pack()
    for key, name in zip(MATS, ('M_Nap_Paint', 'M_Nap_Bubble', 'M_Nap_Shine')):
        m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; p = t.nodes['Principled BSDF']; MAT[key] = m
        c = t.nodes.new('ShaderNodeTexImage'); c.image = i; c.location = (-700, 300); t.links.new(c.outputs[0], p.inputs['Base Color'])
        p.inputs['Roughness'].default_value = {'paint': .38, 'bubble': .06, 'shine': .3}[key]
        if key != 'paint':
            t.links.new(c.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = .25 if key == 'bubble' else .9; m.surface_render_method = 'BLENDED'
        if key == 'bubble':         # clear in the middle and denser at the rim. A GLB cannot hold this, so the game's material needs a Fresnel of its own
            f = t.nodes.new('ShaderNodeLayerWeight'); f.inputs[0].default_value = .32; r = t.nodes.new('ShaderNodeMapRange'); r.inputs[3].default_value = .20; r.inputs[4].default_value = .80
            t.links.new(f.outputs['Facing'], r.inputs[0]); t.links.new(r.outputs[0], p.inputs['Alpha'])
        if key == 'shine': p.inputs['Alpha'].default_value = .92


def belly_flo():
    """Her skeleton table and poses, from whale-drop/source/rig.py. Blender as a Python module keeps openvdb in a folder of its own."""
    for p in glob.glob(os.path.join(os.path.dirname(bpy.utils.resource_path('LOCAL')), '**', 'python3*', 'site-packages'), recursive=True):
        if p not in sys.path: sys.path.append(p)
    sys.path.insert(0, os.path.join(ART, 'whale-drop', 'source')); old, sys.argv = sys.argv, ['x']
    import rig as flo
    sys.argv = old; return flo
