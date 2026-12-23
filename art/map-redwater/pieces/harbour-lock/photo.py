"""Pictures of the lock where it will stand, and beside finished pieces of the harbour. Needs harbour-lock.blend.

  blender -b --factory-startup --python-exit-code 1 -P photo.py          VIEWS, PCT, SPP and OUT are optional

The ground under the gate is still a hump on the map, so it is levelled here, only for the pictures."""
import bpy,os,sys
from math import *
from mathutils import Matrix,Vector as V
HERE=os.path.dirname(os.path.abspath(__file__));MAP=os.path.join(HERE,'../..');OUT=os.path.abspath(os.getenv('OUT',HERE));bpy.ops.wm.open_mainfile(filepath=os.path.join(MAP,'redwater-look.blend'));s=bpy.context.scene;db=bpy.data
want=os.getenv('VIEWS','driver beside').split();GX,GY=224,14;H=7.3
with db.libraries.load(os.path.join(HERE,'harbour-lock.blend')) as (a,b):b.objects=list(a.objects)
with db.libraries.load(os.path.join(MAP,'../hero-buggy/buggy.blend')) as (a,b2):b2.collections=['HERO BUGGY']
lock,trim,gate=(next(o for o in b.objects if o.name.split('.')[0]==n) for n in ('Harbour lock','Harbour lock • trim','LOCK • rising barrier'))
for o in list(s.objects):                                              # the plain stand-ins go
 if o.name.startswith(('Race post','Arch • gate')) or o.name.startswith('LOCK') and o is not gate:db.objects.remove(o)
for o in (lock,trim,gate):s.collection.objects.link(o)
def stand(x,y,z,turn=0.,lift=0.):
 for o in (lock,trim,gate):o.location=(x,y,z+(lift if o is gate else 0));o.rotation_euler.z=radians(turn)
def level(x,y,h,rx,ry,soft):
 g=s.objects['Redwater • ground'].data
 for v in g.vertices:
  d=hypot(max(abs(v.co.x-x)-rx,0),max(abs(v.co.y-y)-ry,0))/soft
  if d<1:t=d*d*(3-2*d);v.co.z=h*(1-t)+v.co.z*t
 g.update()
car=db.objects.new('car',None);s.collection.objects.link(car);car.instance_type='COLLECTION';car.instance_collection=b2.collections[0]
eye=db.objects.new('eye',db.cameras.new('eye'));s.collection.objects.link(eye);eye.data.clip_end=2600;s.camera=eye
def look(p,t,lens):eye.location=p;eye.data.lens=lens;eye.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
def ground(x,y):
 bpy.context.view_layer.update();return s.ray_cast(bpy.context.evaluated_depsgraph_get(),V((x,y,60)),V((0,0,-1)))[1].z
def drive(x,y,d):
 """The buggy and the camera behind it, as in look/photo.py."""
 t=radians(d);car.location=(0,0,-500);h=[ground(x+cos(t)*i-sin(t)*j,y+sin(t)*i+cos(t)*j) for i in (1.05,-1.05) for j in (-1,1)];z=sum(h)/4;car.location=(x,y,z)
 car.rotation_euler=(Matrix.Rotation(t+pi/2,3,'Z')@Matrix.Rotation(-atan((h[0]+h[1]-h[2]-h[3])/4.2),3,'X')@Matrix.Rotation(-atan((h[1]+h[3]-h[0]-h[2])/4),3,'Y')).to_euler();return z
r=s.render;r.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=int(os.getenv('SPP','32'));s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2;r.use_persistent_data=True
r.resolution_x,r.resolution_y=1600,900;r.resolution_percentage=int(os.getenv('PCT','100'));r.image_settings.file_format='JPEG';r.image_settings.quality=88;r.image_settings.color_mode='RGB'
def shoot(n):r.filepath=os.path.join(OUT,n+'.jpg');bpy.ops.render.render(write_still=True)
if {'driver','open'}&set(want):level(GX,GY,H,26,15,14)
if 'driver' in want:
 stand(GX,GY,H);z=drive(198,15.5,-2);look((191.4,15.8,z+2.9),(212,14.6,z+5.6),22.2);shoot('driver')
if 'open' in want:                                                     # after the win: the barrier is up
 stand(GX,GY,H,0,6.2);z=drive(211,11,14);look((201,8.6,z+3.4),(GX,14.4,z+6.4),22.2);shoot('open')
if 'beside' in want:                                                   # on plain sand between finished pieces of the harbour
 n=120;me=db.meshes.new('floor');me.from_pydata([(x*2-120,y*2-90,.05*sin(x*.6)*sin(y*.5)) for y in range(n+1) for x in range(n+1)],[],[(j*(n+1)+i,j*(n+1)+i+1,j*(n+1)+n+2+i,j*(n+1)+n+1+i) for j in range(n) for i in range(n)])
 me.polygons.foreach_set('use_smooth',[True]*n*n);q=me.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='POINT');q.data.foreach_set('color',[1.,.79,.33,1.]*len(me.vertices));me.materials.append(db.materials['Redwater • dunes and rock'])
 keep=[o for o in s.objects if o.type in ('LIGHT','CAMERA')]+[lock,trim,gate,car]
 for o in s.objects:o.hide_render=o not in keep
 def put(m,x,y,t=0.,z=0.,k=1.):o=db.objects.new(m,me if m=='floor' else db.meshes[m]);s.collection.objects.link(o);o.location=(x,y,z);o.rotation_euler.z=radians(t);o.scale=(k,)*3
 sun=next(o for o in s.objects if o.type=='LIGHT');sun.rotation_euler=V((-.55,-.62,.56)).to_track_quat('Z','Y').to_euler();stand(0,0,0,90)
 for q in (('floor',0,0),('The Drip',27,10),('The Drip • drop',27,-5,0,6.6,1.2),('Mining house 0',-26,8,0,5.6),('Fishing boat Hope',20,-9,205,.2),('Sign • no diving',-24.5,-11,8),('Lifeguard chair',-18,-7,-15)):put(*q)
 car.location=(-5,-13,0);car.rotation_euler=(0,0,radians(35));look((2,-47,9),(2,0,8.3),22.5);shoot('beside')
