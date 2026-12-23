"""The sticker, with the light, camera and edge of art/icons: python icon.py [px]    Both heads close together, one with cucumber, one with a finger on his mouth"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ICONS = os.path.normpath(HERE + '/../../../icons/source'); PX = sys.argv[1] if len(sys.argv) > 1 else '1024'
import shots
import bpy
from math import *
from mathutils import Matrix, Quaternion
from mathutils import Vector as V

bpy.ops.wm.read_factory_settings(use_empty=True); os.environ['PX'] = PX; g = dict(__name__='common', bpy=bpy, os=os, sys=sys, V=V, radians=radians, sin=sin, cos=cos, OUT=HERE + '/work'); t = open(ICONS + '/common.py', encoding='utf8').read(); exec(t[t.index('def view('):], g)
O = shots.tower(Matrix(), 'Idle', .9)
KEEP = ('GU_Lid', 'GU_Eye', 'GU_Upper', 'GU_Brow', 'GU_Monocle', 'GU_Crown', 'GU_Bowl', 'GU_Seat', 'GU_Tongue', 'GU_Water', 'GF_Headphones', 'GF_Cucumber', 'MV_Head', 'MV_Hair', 'MV_Eye', 'MV_Lid', 'MV_Brow', 'MV_Cone', 'MV_Torso', 'MV_Robe', 'MV_UpArm_R', 'MV_Forearm_R', 'MV_Hand_R_Point')
for n, o in O.items(): o.hide_render = o.hide_render or not n.startswith(KEEP)


def group(top, move):
    """moves one of them as a whole, whatever he hangs on"""
    m = O[top].matrix_world.copy(); O[top].parent = None; O[top].matrix_world = move @ m


bpy.context.view_layer.update(); O['MV_Head'].rotation_quaternion = Quaternion((0, 0, 1), radians(-6)); O['MV_Lid_L'].rotation_quaternion = O['MV_Lid_R'].rotation_quaternion = Quaternion((1, 0, 0), radians(22))
group('MV_Base', Matrix.Translation((-5.2, -3.4, -2.8)) @ Matrix.Translation((10, 0, 8)) @ Matrix.Scale(1.12, 4) @ Matrix.Translation((-10, 0, -8)))
g['stage'](); bpy.context.view_layer.update(); g['snap']('icon', g['view'](4, 4), g['points']([o for n, o in O.items() if o.type == 'MESH' and not o.hide_render and n.startswith(('GF_Head', 'GU_Lid', 'GU_Seat', 'GU_Crown', 'MV_Head', 'MV_Hair', 'MV_Hand'))]), 1.04)
sys.path.insert(0, ICONS)
from finish import finish
from PIL import Image
im = Image.open(HERE + '/work/icon.png').convert('RGBA'); out = finish(im); out.save(HERE + '/../icon.png'); print('OUT icon')
