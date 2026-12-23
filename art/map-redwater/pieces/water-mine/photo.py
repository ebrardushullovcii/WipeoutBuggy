"""Pictures of the Water Mine where it belongs on the map: blender -b --factory-startup -P photo.py

VIEWS, PCT, SPP and OUT are optional. The buggy from art/hero-buggy is there for scale. The map file itself stays as it is."""
import bpy,os
from math import *
from mathutils import Matrix,Vector as V
HERE=os.path.dirname(os.path.abspath(__file__));MAP=os.path.join(HERE,'..','..');db=bpy.data
bpy.ops.wm.open_mainfile(filepath=os.path.join(MAP,'redwater-look.blend'));s=bpy.context.scene
for o in [o for o in s.objects if o.name.startswith('Mine portal')]:db.objects.remove(o)      # the plain frames from the layout make room
with db.libraries.load(os.path.join(HERE,'water-mine.blend')) as (a,b):b.meshes=a.meshes
with db.libraries.load(os.path.join(MAP,'..','hero-buggy','buggy.blend')) as (a,b):b.collections=['HERO BUGGY']
WEST,EAST=V((-171.,67,5.4)),V((-103.,67,5.4))                          # the two mouths of the hall
for m in [m for m in db.meshes if m.name.startswith('Water mine')]:
 for p,t in ((WEST,0),(EAST,180)):o=db.objects.new(m.name,m);s.collection.objects.link(o);o.location=p;o.rotation_euler.z=radians(t)
car=db.objects.new('car',None);s.collection.objects.link(car);car.instance_type='COLLECTION';car.instance_collection=db.collections['HERO BUGGY']
eye=db.objects.new('eye',db.cameras.new('eye'));s.collection.objects.link(eye);eye.data.clip_end=2600;s.camera=eye
s.render.engine='CYCLES';s.cycles.samples=int(os.getenv('SPP','48'));s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2
s.render.resolution_x,s.render.resolution_y=1600,900;s.render.resolution_percentage=int(os.getenv('PCT','100'));s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=88;s.render.use_persistent_data=True
def ht(x,y,top):return s.ray_cast(bpy.context.evaluated_depsgraph_get(),V((x,y,top)),V((0,0,-1)))[1].z
def park(x,y,deg,top=9.):
 """Sets the buggy down on whatever is under its wheels. top: look for the ground from this height down."""
 car.location=(0,0,-500);bpy.context.view_layer.update();t=radians(deg)
 h=[ht(x+cos(t)*i-sin(t)*j,y+sin(t)*i+cos(t)*j,top) for i in (1.05,-1.05) for j in (-1,1)];z=sum(h)/4;car.location=(x,y,z);car.rotation_euler=(Matrix.Rotation(t+pi/2,3,'Z')@Matrix.Rotation(-atan((h[0]+h[1]-h[2]-h[3])/4.2),3,'X')@Matrix.Rotation(-atan((h[1]+h[3]-h[0]-h[2])/4),3,'Y')).to_euler();return z
def shoot(n,p,q,lens):
 eye.location=p;eye.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler();eye.data.lens=lens;s.render.filepath=os.path.join(os.path.abspath(os.getenv('OUT',os.path.join(HERE,'renders'))),n+'.jpg');bpy.ops.render.render(write_still=True)
def seat(n,x,y,deg,up,top=9.):
 """The camera behind the car, as in look/photo.py."""
 z=park(x,y,deg,top);t=radians(deg);shoot(n,(x-6.6*cos(t),y-6.6*sin(t),z+2.9),(x+9*cos(t),y+9*sin(t),z+up),22.2)
want=os.getenv('VIEWS','overview driver').split()                      # also: far, inside, roof, east, compare
if 'overview' in want:park(-183,64.5,12);shoot('overview',WEST+V((-37,-9,7.2)),WEST+V((0,1.2,7.0)),30)
if 'driver' in want:seat('driver',-199,66,1,3.6)
if 'far' in want:seat('far',-228,66,1,2.4)
if 'inside' in want:seat('inside',-150,67,180,2.6)
if 'roof' in want:seat('roof',-160,67,180,.4,40.)
if 'east' in want:seat('east',-80,64,176,3.4)
if 'compare' in want:                                                  # with finished pieces of the harbour, in the same light
 for n,x,y,z,t in (('The Drip',-14,-19,None,25),('Fishing boat Hope',-15,8,None,205),('Bathtub',-17,-6,None,30),('Sign • no diving',-14,3.5,None,-80)):o=db.objects.new(n,db.meshes[n]);s.collection.objects.link(o);o.location=(WEST.x+x,WEST.y+y,ht(WEST.x+x,WEST.y+y,40.));o.rotation_euler.z=radians(t)
 park(-196,66,8);shoot('compare',WEST+V((-46,-5,9)),WEST+V((0,-2,8.2)),25)
