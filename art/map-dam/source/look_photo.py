"""Pictures of the finished look. blender -b map-dam.blend -P source/look_photo.py   VIEWS, PCT, SPP, OUT, GPU=1"""
import bpy,os,json
from math import *
from mathutils import Matrix,Vector as V
from pathlib import Path
s=bpy.context.scene;want=os.environ.get('VIEWS','').split() or sorted(o.name for o in s.objects if o.type=='CAMERA' and o.get('corner'));bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();ground=s.objects['Dam • ground']
ht=lambda x,y:ground.ray_cast(V((x,y,90)),V((0,0,-1)))[1].z
with bpy.data.libraries.load(str(Path('../hero-buggy/buggy.blend').resolve())) as (a,b):b.collections=['HERO BUGGY']
car=bpy.data.objects.new('car',None);s.collection.objects.link(car);car.instance_type='COLLECTION';car.instance_collection=bpy.data.collections['HERO BUGGY']
with bpy.data.libraries.load(str(Path('../water-tank/water-tank.blend').resolve())) as (a,b):b.objects=[n for n in a.objects if n.startswith('HT_') and '0' in n.split('_')[1] and 'Blink' not in n]
for o in b.objects:                                                     # the real tank instead of the plain one, healthy
 if o.type=='MESH' and not o.name.startswith('HT_S0123_UCX'):s.collection.objects.link(o)
root=bpy.data.objects.new('tank here',None);s.collection.objects.link(root);root.location=(0,0,26)
for o in b.objects:
 if o.parent is None:o.parent=root
for o in s.objects:
 if o.name.startswith(('Garage','Tank ')) and o.type=='MESH':o.hide_render=True
king=[]
if any(int(os.getenv('STAGE') or s.objects[n].get('stage',3))==5 for n in want):                    # the real king, riding down his wave
 with bpy.data.libraries.load(str(Path('../bosses/surfer-king/surfer-king.blend').resolve())) as (a,b):b.objects=[n for n in a.objects if n=='KK_Rig' or n.startswith('KK_S') and '0' in n.split('_')[1] and not n.endswith('Dizzy')];b.actions=['Ride']
 king=[o for o in b.objects if o];rig=next(o for o in king if o.type=='ARMATURE')
 for o in king:s.collection.objects.link(o)
 path=s.objects['KingPath'].data.splines[0].points;q=path[int(os.getenv('KING','158'))].co;rig.animation_data_create();rig.animation_data.action=b.actions[0]
 for t in rig.animation_data.nla_tracks:t.mute=True
 if getattr(b.actions[0],'slots',None):rig.animation_data.action_slot=b.actions[0].slots[0]
 s.frame_set(12);rig.location=(q[0],q[1],q[2]);rig.rotation_euler=(radians(-14) if q[2]>9 else 0,0,radians(-22) if q[2]<=9 else 0)
if os.getenv('GPU'):
 p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.get_devices()
 for d in p.devices:d.use=d.type=='METAL'
 s.cycles.device='GPU'
s.cycles.samples=int(os.getenv('SPP','24'));s.render.resolution_percentage=int(os.getenv('PCT','100'));s.cycles.max_bounces=5;s.view_settings.exposure=float(os.getenv('EXP',s.view_settings.exposure))
def stage(k):                                                           # lake and wave of a stage
 for o in s.objects:
  if o.name.startswith('Ultimate wave'):o.hide_render=o.name!='Ultimate wave %d'%k
  if o.name.startswith('Lake • jade'):o.hide_render=o.name!='Lake • jade preview %d'%k
  if o.name=='Lake Gauge Duck':o.location.z=json.loads(Path('launch.json').read_text())['water_levels_m'][k-1] if k<5 else 4.8
  if o.name.startswith('King stand-in'):o.hide_render=True
 for o in king:o.hide_render=k!=5
if os.getenv('SEAT'):                                                 # another place for one driver's seat, without a new build: x y degrees up
 x_,y_,a_,up=map(float,os.environ['SEAT'].split());q=radians(a_);o=s.objects[want[0]];u,v=x_-6.6*cos(q),y_-6.6*sin(q);o.location=(u,v,max(ht(x_,y_)+2.9,ht(u,v)+1.6));o.rotation_euler=(V((x_+9*cos(q),y_+9*sin(q),ht(x_,y_)+up))-o.location).to_track_quat('-Z','Y').to_euler();o['car']=[x_,y_,q]
for o in s.objects:
 if o.name.endswith(' Solid'):o.hide_render=True                         # the landmarks' invisible collision
for n in want:
 stage(int(os.getenv('STAGE') or s.camera and s.objects[n].get('stage',3)))
 s.camera=s.objects[n];q=s.camera.get('car');car.hide_render=q is None
 if q is not None:
  a,b,t=q;h=[ht(a+cos(t)*u-sin(t)*w,b+sin(t)*u+cos(t)*w) for u in (1.05,-1.05) for w in (-1,1)];car.location=(a,b,sum(h)/4);car.rotation_euler=(Matrix.Rotation(t+pi/2,3,'Z')@Matrix.Rotation(-atan((h[0]+h[1]-h[2]-h[3])/4.2),3,'X')@Matrix.Rotation(-atan((h[1]+h[3]-h[0]-h[2])/4),3,'Y')).to_euler()
 s.render.filepath=str(Path(os.getenv('OUT','work/look'),n+'.png').resolve());bpy.ops.render.render(write_still=True)
