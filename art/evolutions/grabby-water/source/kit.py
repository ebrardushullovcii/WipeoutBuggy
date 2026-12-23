"""Shared set-up of Grabby Water: the modelling kit and the two maps of the weapon it grows out of, plus the bosses' distance fields for soft shapes.

Only reads weapons-and-items, bosses and super-weapons. Metres, Z up, the car looks towards -Y.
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

# The mesh builder B, clip() and materials() with M_Arsenal_Paint and M_Arsenal_Water, so the hands are the same water as the wave
__file__ = os.path.join(ART, 'weapons-and-items', 'source', 'kit.py')
exec(open(__file__, encoding='utf8').read())
_rig = open(os.path.join(SUPER, 'pinball.py'), encoding='utf8').read()
exec(_rig[_rig.index('def P(az,el'):_rig.index("STRIPE=((")])      # move(), about(), rot(), scl(), keys(), bone_table()
_kit = open(os.path.join(SUPER, 'kit.py'), encoding='utf8').read()
exec(_kit[_kit.index('def new_mouth'):])                         # the surfers' corrected face
ROOT = HOME


def fields():
    """The distance fields of the bosses. Blender as a Python module keeps openvdb in a folder of its own."""
    for p in glob.glob(os.path.join(os.path.dirname(bpy.utils.resource_path('LOCAL')), '**', 'python3*', 'site-packages'), recursive=True):
        if p not in sys.path: sys.path.append(p)
    spec = importlib.util.spec_from_file_location('boss_kit', os.path.join(ART, 'bosses', 'source', 'kit.py'))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m
