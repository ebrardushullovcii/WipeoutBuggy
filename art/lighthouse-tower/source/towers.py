# Puts finished towers from lighthouse-tower.blend into any scene, posed and aimed.
import bpy,os,sys
from math import *
from mathutils import Vector,Matrix
_H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,_H)
import tiers,moves
FILE=os.path.dirname(_H)+'/lighthouse-tower.blend';_T={}
def tower(coll,mix,M=Matrix(),pose='rest',target=None,extra=(),turn={},spin=0):
 """target: a point in the world for her to look at. extra: loose pieces to show. turn: {part: (x,y,z) degrees on top of the pose}"""
 if not _T:
  with bpy.data.libraries.load(FILE) as(a,b):b.objects=a.objects
  _T.update({o.name.split('.')[0]:o for o in b.objects})
 C={n:o.copy() for n,o in _T.items()}
 for n,o in C.items():
  coll.objects.link(o)
  if o.parent:o.parent=C[o.parent.name.split('.')[0]];o.matrix_parent_inverse=Matrix()
  o.rotation_mode='XYZ'
 on=moves.shown(mix,pose)+list(extra)
 for n,o in C.items():o.hide_render=o.hide_viewport=n not in on
 moves.pose(C,mix,pose);C['GL_Root'].matrix_world=M
 for n,r in turn.items():C[n].rotation_euler=[a+radians(b) for a,b in zip(C[n].rotation_euler,r)]
 if target is not None:
  bpy.context.view_layer.update();C['GL_Yaw'].rotation_euler=(0,0,0);bpy.context.view_layer.update();q=C['GL_Yaw'].matrix_world.inverted()@Vector(target);C['GL_Yaw'].rotation_euler.z=atan2(q.x,-q.y);C['GL_Pitch'].rotation_euler.x=0;bpy.context.view_layer.update()
  q=C['GL_Pitch'].matrix_world.inverted()@Vector(target);down=degrees(atan2(-q.z,-q.y));p=max(-10,min(15,down));e=down-p;top=23 if 3<=mix[0]<=5 else 28;print('RESULT aim down',round(down,1),'head',round(p,1),'eye',round(e,1),'too steep' if e>top else '');C['GL_Pitch'].rotation_euler.x=radians(p);C['GL_Eye'].rotation_euler=(radians(e),0,0);C['S3_Glass'].rotation_euler.x=radians(e)
  for n in C:
   if n.endswith('_LidBottom'):C[n].rotation_euler.x+=radians(max(0,e)*.8)       # the lower lid makes room when she looks down
  bpy.context.view_layer.update()
  for n,L in(('GL_FX_Beam',30),('S3_FX_Focus',24)):C[n].scale.y=(Vector(target)-C[n].matrix_world.translation).length/L
 bpy.context.view_layer.update();return C
