"""Pictures of the Express Ferry where it belongs on the map: blender -b --factory-startup -P photo.py

VIEWS, PCT, SPP and OUT are optional. The buggy from art/hero-buggy is there for scale. The map file itself stays as it is."""
import bpy,os
from math import *
from mathutils import Matrix,Vector as V
HERE=os.path.dirname(os.path.abspath(__file__));MAP=os.path.join(HERE,'..','..');db=bpy.data
bpy.ops.wm.open_mainfile(filepath=os.path.join(MAP,'redwater-look.blend'));s=bpy.context.scene
for o in list(s.objects):                                              # the plain cannon from the layout makes room
 if o.name.startswith(('Blowhole • spring','Spring • ')):o.hide_render=True;o.hide_set(True);o.location.z-=400
with db.libraries.load(os.path.join(HERE,'express-ferry.blend')) as (a,b):b.meshes=a.meshes
with db.libraries.load(os.path.join(MAP,'..','hero-buggy','buggy.blend')) as (a,b):b.collections=['HERO BUGGY']
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def ht(x,y,top=60):return s.ray_cast(dg,V((x,y,top)),V((0,0,-1)))[1].z
CX,CY=-172,24;LX,LY=141,24;C=V((CX,CY,ht(CX,CY)));L=V((LX,LY,ht(LX,LY)+.35))
for m in [m for m in db.meshes if m.name.startswith('Express ferry')]:o=db.objects.new(m.name,m);s.collection.objects.link(o);o.location=L if 'landing' in m.name else C
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
car=db.objects.new('car',None);s.collection.objects.link(car);car.instance_type='COLLECTION';car.instance_collection=db.collections['HERO BUGGY']
eye=db.objects.new('eye',db.cameras.new('eye'));s.collection.objects.link(eye);eye.data.clip_end=2600;s.camera=eye
s.render.engine='CYCLES';s.cycles.samples=int(os.getenv('SPP','48'));s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2
s.render.resolution_x,s.render.resolution_y=1600,900;s.render.resolution_percentage=int(os.getenv('PCT','100'));s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88;s.render.use_persistent_data=True
def park(x,y,deg):
 """Sets the buggy down on whatever is under its wheels."""
 car.location=(0,0,-500);bpy.context.view_layer.update();g=bpy.context.evaluated_depsgraph_get();t=radians(deg);r=lambda a,b:s.ray_cast(g,V((x+cos(t)*a-sin(t)*b,y+sin(t)*a+cos(t)*b,C.z+6 if x<0 else L.z+8)),V((0,0,-1)))[1].z
 h=[r(i,j) for i in (1.05,-1.05) for j in (-1,1)];z=sum(h)/4;car.location=(x,y,z);car.rotation_euler=(Matrix.Rotation(t+pi/2,3,'Z')@Matrix.Rotation(-atan((h[0]+h[1]-h[2]-h[3])/4.2),3,'X')@Matrix.Rotation(-atan((h[1]+h[3]-h[0]-h[2])/4),3,'Y')).to_euler();return z
def shoot(n,p,q,lens):
 eye.location=p;eye.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler();eye.data.lens=lens;s.render.filepath=os.path.join(os.path.abspath(os.getenv('OUT',os.path.join(HERE,'renders'))),n+'.jpg');bpy.ops.render.render(write_still=True)
def seat(n,x,y,deg,up):
 """The camera behind the car, as in look/photo.py."""
 z=park(x,y,deg);t=radians(deg);e=(x-6.6*cos(t),y-6.6*sin(t));shoot(n,(*e,max(z+2.9,ht(*e)+1.5)),(x+9*cos(t),y+9*sin(t),z+up),22.2)
want=os.getenv('VIEWS','overview driver').split()                      # also: compare, landing
if 'overview' in want:park(CX,CY,0);shoot('overview',C+V((22,-17,6.5)),C+V((-7.2,.2,4.1)),29)
if 'driver' in want:seat('driver',CX+13.5,CY-6.5,159,3.4)
if 'compare' in want:                                                  # with finished pieces of the harbour corner, in the same light
 more=[]
 for n,x,y,t in (('The Drip',-6,25,28),('Fishing boat Hope',7,17,205),('Bathtub',10.5,9.5,30)):o=db.objects.new(n,db.meshes[n]);s.collection.objects.link(o);o.location=(CX+x,CY+y,ht(CX+x,CY+y)-(.3 if 'Hope' in n else 0));o.rotation_euler.z=radians(t);more.append(o)
 park(CX,CY,0);shoot('compare',C+V((33,-13,9)),C+V((-5,7.5,5.2)),27)
 for o in more:db.objects.remove(o)
if 'landing' in want:park(LX-1,LY+.6,4);shoot('landing',L+V((-13,-9,6.5)),L+V((1,0,.6)),29)
