"""Pictures of the Sand Ferry on the finished corner of Redwater, with the buggy for scale. VIEWS, PCT, SPP and OUT are optional.

  blender -b redwater-look.blend --python-exit-code 1 -P pieces/sand-ferry/photo.py          from art/map-redwater

The dune under the ferry is levelled for the picture only, the way the map will do it."""
import bpy,os,numpy as np
from math import *
from mathutils import Matrix,Vector as V
HERE=os.path.dirname(os.path.abspath(__file__));s=bpy.context.scene;db=bpy.data
FX,FY,FA=54,-142,radians(210)                                            # where it stands and where its bow points
c,k=cos(FA),sin(FA);out=lambda x,y,z=0:V((FX+x*c-y*k,FY+x*k+y*c,FZ+z))
g=s.objects['Redwater • ground'].data;P=np.zeros(len(g.vertices)*3);g.vertices.foreach_get('co',P);P=P.reshape(-1,3);u=(P[:,0]-FX)*c+(P[:,1]-FY)*k;w=-(P[:,0]-FX)*k+(P[:,1]-FY)*c
FZ=float(np.median(P[(abs(u)<18)&(abs(w)<6),2]));d=np.hypot(np.maximum(abs(u)-24,0),np.maximum(abs(w)-7,0));t=np.clip(1-d/12,0,1);t=t*t*(3-2*t);P[:,2]+=(FZ-P[:,2])*t;g.vertices.foreach_set('co',P.ravel());g.update()
for o in list(s.objects):                                                # nothing grows where it parked
 if o.type=='MESH' and o.data is not g:
  a=(o.location.x-FX)*c+(o.location.y-FY)*k;b=-(o.location.x-FX)*k+(o.location.y-FY)*c
  if abs(a)<34 and abs(b)<9 and o.users_collection[0].name[:2] in('03','04','05','06','07'):o.hide_render=True
with db.libraries.load(os.path.join(HERE,'sand-ferry.blend')) as (a,b):b.objects=a.objects
for o in b.objects:
 s.collection.objects.link(o);o.matrix_world=Matrix.Translation((FX,FY,FZ))@Matrix.Rotation(FA,4,'Z')
 for i,m in enumerate(o.data.materials):o.data.materials[i]=db.materials[m.name.split('.')[0]]          # the map's own paint
with db.libraries.load(os.path.join(HERE,'..','..','..','hero-buggy','buggy.blend')) as (a,b):b.collections=['HERO BUGGY']
car=db.objects.new('car',None);s.collection.objects.link(car);car.instance_type='COLLECTION';car.instance_collection=b.collections[0]
hope=db.objects.new('Hope again',db.meshes['Fishing boat Hope']);s.collection.objects.link(hope);hope.location=out(-2,18,-.3);hope.rotation_euler=(radians(9),0,FA+radians(14))
def ht(p,top=60):return s.ray_cast(bpy.context.evaluated_depsgraph_get(),V((p.x,p.y,top)),V((0,0,-1)))[1].z
eye=db.objects.new('eye',db.cameras.new('eye'));s.collection.objects.link(eye);eye.data.clip_end=2600;s.camera=eye
def park(x,y,turn,rise=0.,tilt=0.):
 car.location=out(x,y,rise);car.rotation_euler=(Matrix.Rotation(FA+radians(turn)+pi/2,3,'Z')@Matrix.Rotation(-radians(tilt),3,'X')).to_euler()
def look(a,b,lens):eye.location=a;eye.data.lens=lens;eye.rotation_euler=(b-a).to_track_quat('-Z','Y').to_euler()
def driver():park(27,.9,180);look(out(35.6,1.1,3.4),out(8,.3,3.4),22.2)
def harbour():park(12.4,-.6,180,1.45,19);look(out(27.5,31,8.),out(.6,3.4,4.5),33)
VIEWS=dict(driver=driver,harbour=harbour)
s.render.engine='CYCLES';s.cycles.samples=int(os.getenv('SPP','48'));s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.max_bounces=4;s.cycles.diffuse_bounces=2
s.render.resolution_x,s.render.resolution_y=1600,900;s.render.resolution_percentage=int(os.getenv('PCT','100'));s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=int(os.getenv('Q','88'))
for n in os.getenv('VIEWS','').split() or VIEWS:VIEWS[n]();s.render.filepath=os.path.join(os.getenv('OUT',HERE),n+'.jpg');bpy.ops.render.render(write_still=True)
