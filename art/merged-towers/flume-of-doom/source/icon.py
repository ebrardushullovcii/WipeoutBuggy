"""The sticker, with the light, camera and edge of art/icons: python icon.py [px]    Both of them close together, with the end of the slide over their heads"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); ICONS = os.path.normpath(HERE + '/../../../icons/source'); PX = sys.argv[1] if len(sys.argv) > 1 else '1024'
import shots
import bpy
from math import *
from mathutils import Matrix, Quaternion
from mathutils import Vector as V

bpy.ops.wm.read_factory_settings(use_empty=True); os.environ['PX'] = PX; g = dict(__name__='common', bpy=bpy, os=os, sys=sys, V=V, radians=radians, sin=sin, cos=cos, OUT=HERE + '/work'); t = open(ICONS + '/common.py', encoding='utf8').read(); exec(t[t.index('def view('):], g)
O = shots.tower(Matrix(), 'Ride', 1.3)
for n, o in O.items():
    if n.startswith(('GU_Ground', 'GU_Cistern', 'GU_Lever', 'GU_Chain', 'GU_Yoke', 'GU_Fork', 'GU_UpArm_R', 'GU_Forearm_R', 'GU_Arm_R', 'GU_Hand_R', 'KK_Card', 'KK_Leg', 'KK_Tail', 'KK_Ramp', 'KK_Hips', 'KK_Bumper', 'KK_UpArm_R', 'KK_Forearm_R', 'FD_Ri', 'FD_Ruler', 'FD_Rope', 'FD_Posts', 'FD_Sign', 'FD_Queue', 'FD_Elbow', 'FD_Glove', 'FD_Armband_R')) or n == 'KK_Base': o.hide_render = True
rot = lambda x, y, z: (Matrix.Rotation(radians(z), 4, 'Z') @ Matrix.Rotation(radians(y), 4, 'Y') @ Matrix.Rotation(radians(x), 4, 'X')).to_quaternion()
bpy.context.view_layer.update()


def group(top, move):
    """moves one character or piece as a whole, whatever it hangs on"""
    m = O[top].matrix_world.copy(); O[top].parent = None; O[top].matrix_world = move @ m


O['KK_Head'].rotation_quaternion = rot(-6, 4, -14); O['KK_Jaw'].rotation_quaternion = rot(13, 0, 0)
group('KK_Base', Matrix.Translation((-1.2, 2.2, -8.9)) @ Matrix.Scale(1.42, 4) @ Matrix.Translation((-9, 0, 0)))
end = Matrix.Translation((-3.6, 3.2, -8.5)) @ Matrix.Rotation(radians(0), 4, 'Z')
s = O['FD_Slide']; me = s.data.copy(); s.data = me
import bmesh
b = bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b, geom=[f for f in b.faces if f.calc_center_median().z < 21.6 or f.calc_center_median().x < -9.4 or f.calc_center_median().y > -.3 and f.calc_center_median().z < 23], context='FACES'); b.to_mesh(me); b.free()
m = O['FD_Megaphone']; m.scale = (1, 1, 1); f = O['FD_FX_Splash']; f.hide_render = False; f.scale = (1, 1, 1); f.rotation_quaternion = (1, 0, 0, 0)
for n in ('FD_Slide', 'FD_Megaphone'): group(n, end)
g['stage'](); bpy.context.view_layer.update(); g['snap']('icon', g['view'](-12, 5), g['points']([o for n, o in O.items() if o.type == 'MESH' and not o.hide_render and n != 'FD_FX_TongueWater']), 1.04)
sys.path.insert(0, ICONS)
from finish import finish
from PIL import Image
out = finish(Image.open(HERE + '/work/icon.png').convert('RGBA')); out.save(HERE + '/../icon.png'); print('OUT icon')
