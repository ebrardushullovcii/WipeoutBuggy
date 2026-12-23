import os,sys,bpy,math,random
from mathutils import Vector as V,Matrix,Euler
from math import *
def add(k,j,pos,yaw,frame=1,wipe=False):
 path=os.path.abspath(['dart','float','tug'][k]+'.blend')
 with bpy.data.libraries.load(path) as (a,b):
  b.collections=[sorted(a.collections,key=lambda x:int(x[-2:]))[j]]
 c=b.collections[0];sc.collection.children.link(c)
 pair=next(o for o in c.objects if '_Grid' in o.name);pair.location=pos;pair.rotation_euler.z=yaw
 arm=next(o for o in c.objects if o.type=='ARMATURE');ride=next(o for o in c.objects if '_Ride' in o.name and o.type=='EMPTY')
 if arm.animation_data:
  for track in arm.animation_data.nla_tracks:
   track.mute=('Wipe' in track.name)!=wipe
   if not track.mute:
    track.strips[0].use_animated_time=True;track.strips[0].strip_time=frame
 return pair,arm,ride
def beach():
 global sc,car
 bpy.ops.wm.open_mainfile(filepath=os.path.abspath('../hero-buggy/buggy.blend'))
 sc=bpy.context.scene;car=bpy.data.collections['HERO BUGGY'];car.hide_render=True
 sc.cycles.device='CPU';sc.view_settings.exposure=-.27
 sc.world.node_tree.nodes.get("Background").inputs[1].default_value=.44
 bpy.data.objects["Edge"].data.energy=690;bpy.data.objects["Sun"].rotation_euler.x=.88
 bpy.data.objects['Shoreline • turntable'].rotation_euler.z=0
def shoot(view,loc,target,lens=50,ap=6):
 cam=sc.camera;cam.location=loc;cam.rotation_euler=(V(target)-V(loc)).to_track_quat('-Z','Y').to_euler();cam.data.lens=lens
 cam.data.dof.use_dof=bool(ap);cam.data.dof.focus_distance=(V(loc)-V(target)).length;cam.data.dof.aperture_fstop=ap or 6
 sc.render.resolution_x=1600;sc.render.resolution_y=1000;sc.render.resolution_percentage=int(os.getenv('PCT','48'));sc.cycles.samples=int(os.getenv('SPP','3'));sc.cycles.use_denoising=True;sc.cycles.use_adaptive_sampling=False
 sc.render.filepath=os.path.abspath(os.getenv('OUT','work')+'/'+view+'.png');sc.frame_set(1);bpy.ops.render.render(write_still=True)
for view in os.getenv('VIEWS','test').split():
 if view=='poses':
  beach()
  for k in range(3):
   pair,a,r=add(k,0,((k-1)*2.9,0,0),.08,3,True)
   for child in r.children:child.hide_render=True
  shoot(view,(0,-10.21,3.216),(0,0,1.49),39)
 elif view in ['test','back','faces']:
  beach()
  for k,x in enumerate([-2.51,-.309,2.441] if view!='faces' else [-1.37,0,1.52]):add(k,0,(x,0,-.29 if k==2 and view=='faces' else 0),[.57,.45,-.5][k] if view=='test' else pi-.23 if view=='back' else .17)
  if view=='faces':shoot(view,(0,-5.81,2.44),(0,-.22,1.89),47)
  else:shoot(view,(0,-10.15,3.95),(.43,0,1.263),40)
 elif view=='lineup':
  beach();car.hide_render=False;bpy.data.objects['Palms'].scale.x=2.15
  for ob in car.objects:
   if not ob.parent:
    ob.location=Matrix.Rotation(-.435,3,'Z')@ob.location+V((5.012,.21,0))
    ob.rotation_euler.rotate_axis('Z',-.435)
  for k,(x,y,r) in enumerate([(-4.91,-.89,.606),(-1.994,-.47,.425),(1.273,.055,-.338)]):add(k,0,(x,y,0),r,[5,21,13][k])
  shoot(view,(0,-15.8,4.746),(.125,-.08,1.212),39,9)
 elif view=='variations':
  beach();bpy.data.objects['Palms'].scale.x=3.26
  for i,(k,j,x,y,r) in enumerate([(2,1,-3.726,1.531,.414),(0,1,-1.161,1.63,.282),(0,2,.979,1.618,-.325),(2,0,3.64,1.51,-.383),(1,0,-2.81,-2.588,.446),(0,0,-.05,-2.661,.675),(1,1,2.81,-2.495,-.446)]):
   add(k,j,(x,y,0),r,1+6*i)
  shoot(view,(0,-14.91,8.601),(0,-.446,1.131),48,20)
 elif view=='wipeout':
  beach();pair,rider,sled=add(1,0,(0,0,0),0,3,True)
  rider.rotation_euler=(.073,.755,.13);rider.location=(-.245,.047,1.397)
  sled.location=(-1.084,0,.809);sled.rotation_euler=(.304,-.509,.592)
  if os.path.exists('source/foam.py'):exec(open('source/foam.py').read())
  shoot(view,(.25,-8.236,2.482),(.119,-.02,1.843),42,6)
 elif view in ['behind','race']:
  exec(open('source/road.py').read())
