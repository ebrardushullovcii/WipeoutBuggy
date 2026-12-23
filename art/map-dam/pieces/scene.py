"""Pictures of a piece on the dam's map, with the buggy for scale. Used by the photo.py of every piece.

PCT (size in percent), SPP (samples) and OUT (folder) are optional."""
import bpy,os
from math import *
from mathutils import Matrix,Vector as V
PIECES=os.path.dirname(os.path.abspath(__file__));MAP=os.path.join(PIECES,'..');ART=os.path.join(MAP,'..')
class Scene:
 def __init__(q):
  bpy.ops.wm.open_mainfile(filepath=os.path.join(MAP,'map-dam.blend'));q.s=s=bpy.context.scene;q.g=s.objects['Dam • ground']
  with bpy.data.libraries.load(os.path.join(ART,'hero-buggy/buggy.blend')) as (a,b):b.collections=['HERO BUGGY']
  q.car=bpy.data.objects.new('car',None);s.collection.objects.link(q.car);q.car.instance_type='COLLECTION';q.car.instance_collection=b.collections[0];q.car.location=(0,0,-900)
  q.tank();q.eye=bpy.data.objects.new('eye',bpy.data.cameras.new('eye'));s.collection.objects.link(q.eye);q.eye.data.clip_end=4000;s.camera=q.eye
  r=s.render;r.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(os.getenv('SPP','32'));s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=5;s.cycles.diffuse_bounces=2;r.use_persistent_data=True
  r.resolution_x,r.resolution_y=1600,900;r.resolution_percentage=int(os.getenv('PCT','100'));r.image_settings.file_format='JPEG';r.image_settings.quality=88;r.image_settings.color_mode='RGB'
 def tank(q):
  """The real water tank instead of the plain one."""
  with bpy.data.libraries.load(os.path.join(ART,'water-tank/water-tank.blend')) as (a,b):b.objects=[n for n in a.objects if n.startswith('HT_') and '0' in n.split('_')[1] and 'Blink' not in n]
  root=bpy.data.objects.new('tank here',None);q.s.collection.objects.link(root);root.location=(0,0,26)
  for o in b.objects:
   if o.type=='MESH' and not o.name.startswith('HT_S0123_UCX'):q.s.collection.objects.link(o)
   if o.parent is None:o.parent=root
  for o in q.s.objects:
   if o.name.startswith(('Garage','Tank ')) and o.type=='MESH':o.hide_render=True
 def stage(q,k):
  """Lake and wave of a stage: 1 is full, 5 is empty."""
  for o in q.s.objects:
   for n in ('Ultimate wave','Lake • jade preview'):
    if o.name.startswith(n):o.hide_render=o.name!='%s %d'%(n,k)
   if o.name.startswith('King stand-in'):o.hide_render=True
 def ground(q,x,y):return q.g.ray_cast(V((x,y,90)),V((0,0,-1)))[1].z
 def top(q,x,y,z=90.):bpy.context.view_layer.update();return q.s.ray_cast(bpy.context.evaluated_depsgraph_get(),V((x,y,z)),V((0,0,-1)))[1].z
 def put(q,file,name,x,y,z,turn=0.):
  with bpy.data.libraries.load(os.path.join(PIECES,file)) as (a,b):b.objects=[name]
  for k in q.s.objects:
   if k.name==name:k.hide_render=True                                   # the map's own copy, now that it has one
  o=b.objects[0];q.s.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler.z=radians(turn);return o
 def level(q,x,y,z,r,soft=8.,turn=0.):
  """Levels the ground under a piece, only for the picture. r: half sizes."""
  c,s_=cos(radians(turn)),sin(radians(turn))
  for v in q.g.data.vertices:
   a,b=v.co.x-x,v.co.y-y
   if hypot(a,b)>hypot(*r)+soft*1.5:continue
   u,w=a*c+b*s_,-a*s_+b*c;d=hypot(max(abs(u)-r[0],0),max(abs(w)-r[1],0))/soft
   if d<1:t=d*d*(3-2*d);v.co.z=z*(1-t)+v.co.z*t
  q.g.data.update()
 def clear(q,x,y,r,keep=()):
  """Hides small loose things that stand where the piece goes."""
  for o in q.s.objects:
   if o.type=='MESH' and o not in keep and max(o.dimensions)<12 and hypot(o.location.x-x,o.location.y-y)<r and o.location.length>1:o.hide_render=True
 def drive(q,x,y,d,solid=False):
  """The buggy on the ground, or with solid on whatever is under its wheels."""
  t=radians(d);q.car.location=(0,0,-900);f=q.top if solid else q.ground;h=[f(x+cos(t)*i-sin(t)*j,y+sin(t)*i+cos(t)*j) for i in (1.05,-1.05) for j in (-1,1)];z=sum(h)/4;q.car.location=(x,y,z)
  q.car.rotation_euler=(Matrix.Rotation(t+pi/2,3,'Z')@Matrix.Rotation(-atan((h[0]+h[1]-h[2]-h[3])/4.2),3,'X')@Matrix.Rotation(-atan((h[1]+h[3]-h[0]-h[2])/4),3,'Y')).to_euler();return z
 def look(q,p,t,lens=28.):q.eye.location=p;q.eye.data.lens=lens;q.eye.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
 def seat(q,x,y,d,up=3.4,lens=22.2):
  """The game's camera behind the car."""
  z=q.drive(x,y,d);t=radians(d);e=(x-6.6*cos(t),y-6.6*sin(t));q.look((*e,max(z+2.9,q.ground(*e)+1.6)),(x+9*cos(t),y+9*sin(t),z+up),lens)
 def shoot(q,name):q.s.render.filepath=os.path.join(os.path.abspath(os.getenv('OUT','.')),name+'.jpg');bpy.ops.render.render(write_still=True)
