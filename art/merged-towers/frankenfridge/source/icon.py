"""The sticker, with the light, camera and edge of art/icons: python icon.py [px]    His head and chest in the lightning, and a snowman who wants a hug"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ICONS = os.path.normpath(HERE + '/../../../icons/source'); PX = sys.argv[1] if len(sys.argv) > 1 else '1024'
import shots
import bpy
from math import *
from mathutils import Matrix
from mathutils import Vector as V

bpy.ops.wm.read_factory_settings(use_empty=True); os.environ['PX'] = PX; g = dict(__name__='common', bpy=bpy, os=os, sys=sys, V=V, radians=radians, sin=sin, cos=cos, OUT=HERE + '/work'); t = open(ICONS + '/common.py', encoding='utf8').read(); exec(t[t.index('def view('):], g)
O = shots.tower(Matrix(), 'Attack', 1.0)
for n, o in O.items(): o.hide_render = o.hide_render or n.startswith(('FF_Ground', 'FF_Flipper_Leg', 'FF_Coil_Leg', 'FF_FX_Strike', 'FF_FX_Shock', 'FF_FX_Fog', 'FF_Snowman', 'FF_Sleepers', 'FF_Bottle'))
rot = lambda x, y, z: (Matrix.Rotation(radians(z), 4, 'Z') @ Matrix.Rotation(radians(y), 4, 'Y') @ Matrix.Rotation(radians(x), 4, 'X')).to_quaternion()
O['FF_Head'].scale = (1.22,) * 3; O['FF_Head'].rotation_quaternion = rot(-2, -4, 3)
c = shots.Cast(); c.man(Matrix.Translation((-4.2, -5.2, 8.2)) @ Matrix.Rotation(radians(12), 4, 'Z') @ Matrix.Scale(1.75, 4), 0, 'March', 8)
g['stage'](); bpy.context.view_layer.update(); g['snap']('icon', g['view'](-10, 4), g['points']([o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.hide_render]), 1.04)
sys.path.insert(0, ICONS)
from finish import finish
from PIL import Image
out = finish(Image.open(HERE + '/work/icon.png').convert('RGBA')); out.save(HERE + '/../icon.png'); print('OUT icon', out.size)
