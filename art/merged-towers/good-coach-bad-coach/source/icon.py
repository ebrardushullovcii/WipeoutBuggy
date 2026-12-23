"""The sticker, with the light, camera and edge of art/icons: python icon.py [px]    Both heads in one sweatband, both cards up"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ICONS = os.path.normpath(HERE + '/../../../icons/source'); PX = sys.argv[1] if len(sys.argv) > 1 else '1024'
import shots
import bpy
from math import *
from mathutils import Matrix, Quaternion
from mathutils import Vector as V

bpy.ops.wm.read_factory_settings(use_empty=True); os.environ['PX'] = PX; g = dict(__name__='common', bpy=bpy, os=os, sys=sys, V=V, radians=radians, sin=sin, cos=cos, OUT=HERE + '/work'); t = open(ICONS + '/common.py', encoding='utf8').read(); exec(t[t.index('def view('):], g)
O = shots.tower(Matrix(), 'Score', 2.3)
KEEP = ('KK_Head', 'KK_Jaw', 'KK_Eye', 'KK_Lid', 'KK_Brow', 'KK_Ear', 'KK_Fringe', 'KK_Card', 'KK_UpArm', 'KK_Forearm', 'KK_Hand', 'MV_', 'GB_Band', 'GB_Torso', 'KK_Kid', 'GB_Board')
for n, o in O.items(): o.hide_render = o.hide_render or not n.startswith(KEEP)
bpy.context.view_layer.update()
for n, d in (('KK_Card', V((2.0, -2.2, .6))), ('MV_Card', V((-1.7, -2.2, .6))), ('KK_UpArm_R', V((2.0, -1.4, .6))), ('MV_UpArm_L', V((-1.7, -1.4, .6)))): O[n].location += d      # closer to their faces
g['stage'](); bpy.context.view_layer.update(); g['snap']('icon', g['view'](4, 4), g['points']([o for n, o in O.items() if o.type == 'MESH' and not o.hide_render and n.startswith(('KK_Head', 'KK_Jaw', 'KK_Ear', 'KK_Card', 'KK_Hand', 'MV_Head', 'MV_Hair', 'MV_Hand', 'MV_Card', 'GB_Band', 'GB_Board'))]), 1.04)
sys.path.insert(0, ICONS)
from finish import finish
from PIL import Image
im = Image.open(HERE + '/work/icon.png').convert('RGBA'); out = finish(im); out.save(HERE + '/../icon.png'); print('OUT icon')
