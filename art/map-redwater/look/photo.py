"""Pictures of the finished corner, with the buggy at every driver's seat. VIEWS, PCT, SPP, OUT and GPU=1 are optional.

  blender -b look.blend -P look/photo.py"""
import bpy,os,json
from math import *
from mathutils import Matrix,Vector as V
s=bpy.context.scene;dg=bpy.context.evaluated_depsgraph_get()
# name, car x, y, heading in degrees, how far the camera looks up, optional: height of a deck or roof the car stands on
SEATS=[('look-harbour',109,-92,187,2.4),('look-dunes',95,-90,173,1.4),('look-rock',28,-172,-22,3.2),('look-roofs',14,-107,2,1.2,11.),('look-street',-22,-119,3,1.6),('look-drip',79,-110,99,4.6),('look-pier',52,-114,12,1.2,3.6),
 ('look-plaza',-6,-62,80,4.5),('look-plug',30,-26,32,2.2),('look-lane',-176,67,1,1.6,13.9),('look-whale',290,-61.5,60,2.4),('look-duck',76,263,163,3.4),('look-castle',-262,118,154,2.6),('look-race',-62,-171,2,2.2),('look-arch',-60,150,6,4.),('look-lock',196,14,0,4.),('look-mine',-202,64,4,3.2),('look-regatta',140,-134,48,3.4),('look-sub',-296,-6,38,2.8),('look-sandferry',-216,-109,205,3.),('look-ferry',-128,24,180,4.),('look-roof',-150,67,0,1.4,14.6),('look-huts',231,-190,178,1.8)]
def ht(x,y,top=60):r=s.ray_cast(dg,V((x,y,top)),V((0,0,-1)));return r[1].z
with bpy.data.libraries.load(os.path.abspath('../hero-buggy/buggy.blend')) as (a,b):b.collections=['HERO BUGGY']
# The real water tank stands in for the layout's plain one. Only linked for the picture.
with bpy.data.libraries.load(os.path.abspath('../map-coast/map-coast.blend'),link=True) as (a,b):b.collections=[n for n in a.collections if n.startswith('12')];b.objects=['Tank']
tank=bpy.data.objects.new('tank',None);s.collection.objects.link(tank);tank.instance_type='COLLECTION';tank.instance_collection=b.collections[0];tank.location=s.objects['Tank'].location-b.objects[0].location
for o in next(c for c in s.collection.children if c.name.startswith('12')).objects[:]:o.hide_render=True
want=os.environ.get('VIEWS','').split() or [q[0] for q in SEATS]
if os.getenv('GPU'):
 p=bpy.context.preferences.addons['cycles'].preferences
 for kind in ('OPTIX','CUDA','METAL'):
  try:p.compute_device_type=kind;p.get_devices()
  except TypeError:continue
  if any(d.type==kind for d in p.devices):break
 for d in p.devices:d.use=d.type==kind
 s.cycles.device='GPU'
s.render.engine='CYCLES';s.cycles.samples=int(os.getenv('SPP','16'));s.cycles.use_denoising=True;s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2
s.render.resolution_x,s.render.resolution_y=1600,900;s.render.resolution_percentage=int(os.getenv('PCT','60'));s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
car=bpy.data.objects.new('car',None);s.collection.objects.link(car);car.instance_type='COLLECTION';car.instance_collection=bpy.data.collections['HERO BUGGY']
eye=bpy.data.objects.new('eye',bpy.data.cameras.new('eye'));s.collection.objects.link(eye);eye.data.lens=22.2;eye.data.clip_end=2600;s.camera=eye
for q in SEATS:
 if q[0] not in want:continue
 n,a,b,d,up=q[:5];top=q[5]+2 if len(q)>5 else 60;t=radians(d);car.location=(0,0,-500);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
 h=[ht(a+cos(t)*i-sin(t)*j,b+sin(t)*i+cos(t)*j,top) for i in (1.05,-1.05) for j in (-1,1)];z=sum(h)/4
 e=(a-6.6*cos(t),b-6.6*sin(t));eye.location=(*e,max(z+2.9,ht(*e,top+3)+1.5));look=V((a+9*cos(t),b+9*sin(t),z+up));eye.rotation_euler=(look-eye.location).to_track_quat('-Z','Y').to_euler()
 car.location=(a,b,z);car.rotation_euler=(Matrix.Rotation(t+pi/2,3,'Z')@Matrix.Rotation(-atan((h[0]+h[1]-h[2]-h[3])/4.2),3,'X')@Matrix.Rotation(-atan((h[1]+h[3]-h[0]-h[2])/4),3,'Y')).to_euler()
 s.render.filepath=os.path.abspath(os.path.join(os.getenv('OUT','renders'),n+'.png'));bpy.ops.render.render(write_still=True)
