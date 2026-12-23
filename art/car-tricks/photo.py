"""Pictures on the coast map: python photo.py crater|scoop [percent] [samples] [folder]      GPU=1 uses the graphics chip.

Map, light, crowd and helpers come from super-weapons/source/shot.py. The tugging surfers come from road-items."""
import os,sys,types
HOME=os.path.dirname(os.path.abspath(__file__));SUPER=os.path.normpath(os.path.join(HOME,'../super-weapons/source'));name,percent,samples,folder=(sys.argv[1:]+['50','16','work'][len(sys.argv)-2:])[:4];sys.dont_write_bytecode=True
try:import openvdb
except ImportError:sys.modules['openvdb']=types.ModuleType('openvdb')
t=open(os.path.join(SUPER,'shot.py'),encoding='utf8').read();t=t[:t.index("exec(open(ROOT_+'/source/scene_%s.py'")]
if not os.getenv('GPU'):t=t.replace("p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX'","p.compute_device_type='NONE'").replace("cycles.device='GPU'","cycles.device='CPU'")
t=t.replace("S.render.filepath='%s/%s/%s.png'%(ROOT_,WH,n)","S.render.filepath='%s/%s/%s.png'%(HOME,WH,n)");__file__=os.path.join(SUPER,'shot.py');sys.argv=['blender','--',name,percent,samples,folder];exec(t)
CRATER,SCOOP,TUG=HOME+'/belly-flop-crater/belly-flop-crater.blend',HOME+'/giant-scoop/giant-scoop.blend',AR+'/road-items/surfer-tug.blend'
def truck(file,coll,driver,M):
 """One of the cars with somebody at the wheel."""
 with D.libraries.load(file) as (x,y):y.collections=[coll]
 c=y.collections[0];seat=next(o for o in c.all_objects if o.name.startswith('Spot_Driver'));f=AR+'/drivers/%s/%s.blend'%(driver,driver)
 with D.libraries.load(f) as (x,y):y.objects=x.objects;y.actions=[n for n in x.actions if 'Seated' in n]
 for o in y.objects:LAB.collection.objects.link(o)
 a=next(o for o in y.objects if o.type=='ARMATURE');a.animation_data_create();a.animation_data.use_nla=False;a.animation_data.action=y.actions[0];a.animation_data.action_slot=y.actions[0].slots[0];LAB.frame_set(1);dg=LAB.view_layers[0].depsgraph;p=Matrix.Translation(seat.matrix_world.translation)
 for o in y.objects:
  if o.type=='MESH' and not o.hide_render:e=o.evaluated_get(dg);me=D.meshes.new_from_object(e,depsgraph=dg);me.transform(p@e.matrix_world);c.objects.link(D.objects.new('driver',me))
 for o in y.objects:LAB.collection.objects.unlink(o)
 e=D.objects.new('truck',None);act.objects.link(e);e.matrix_world=M;e.instance_type='COLLECTION';e.instance_collection=c;return e
def ring_of(M,spots,clip_,seed=1):
 c=M.translation;yaw=M.to_euler().z;r=random.Random(seed)
 for a,d in spots:
  w=yaw+radians(a);v=V((math.sin(w),-math.cos(w),0));g=on(c.x+v.x*d,c.y+v.y*d);kid(Matrix.Translation(g)@Matrix.Rotation(w+pi,4,'Z'),clip_,1+r.randrange(24))
stretch(3,430,back=9.4,side=3.0,up=5.6,look=(16.5,0,1.5));D.objects.remove(car)
exec(open(os.path.join(HOME,'work' if os.getenv('TRY') else '.','scene_%s.py'%name),encoding='utf8').read())
