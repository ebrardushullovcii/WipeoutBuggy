# mount.py check|picture pinball|tsunami [percent] [samples] [work|renders]
# check: does the car part touch the other weapons' parts or the driver at any frame of its clips? picture: the buggy wearing everything
import os,sys;D_=os.path.dirname(os.path.abspath(__file__));exec(open(D_+'/kit.py').read())
from mathutils.bvhtree import BVHTree
A=sys.argv[sys.argv.index('--')+1:];MODE,SET=A[0],A[1];ART=os.path.dirname(ROOT);D=bpy.data
CAR={'WaveTap_L':(1.12,.02,.72),'WaveTap_R':(-1.12,.02,.72),'ChumBucket':(0,1.98,.44),'BeachBlaster':(0,-.42,2.13),'Mortar':(.93,1.02,1.31),'DuckDispenser':(-.93,1.02,1.31),'Catcher':(0,1.0,2.24)}
MORE={'Washer':('tornado-drift',(0,.28,2.18),0),'Tuba':('bubble-blower',(-.76,-1.24,1.165),32),'Rex':('meteor-landing',(0,1.72,1.505),180),'HotSauce':('fire-trail',(-.56,1.835,.78),0)}
TURN=0;SHOW=13
if SET=='pinball':OUT_=('BeachBlaster','Catcher','Washer');PART='PinballMachine';SPOT=(0,.30,2.18);CLIPS={'Machine_Fire':33}
else:exec(open(D_+'/mount_%s.py'%SET.replace('-','_')).read())
if os.getenv('AT'):q_=[float(v) for v in os.environ['AT'].split(',')];SPOT,TURN=tuple(q_[:3]),q_[3]   # try another place: AT=x,y,z,turn
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;S.render.fps=30
def load(f,cols=None):
 with D.libraries.load(f) as (x,y):
  if cols:y.collections=cols
  else:y.objects=x.objects
 if cols:
  for c in y.collections:S.collection.children.link(c)
  return {o.name.split('.')[0]:o for c in y.collections for o in c.all_objects}
 for o in y.objects:S.collection.objects.link(o)
 return {o.name.split('.')[0]:o for o in y.objects}
W=load(ART+'/weapons-and-items/weapons.blend');P=load(ROOT+'/%s.blend'%SET);keepW=set();keepP=set(P[PART].children_recursive)|{P[PART]}
for n,p in CAR.items():
 if n in OUT_:continue
 o=W[n];q=o
 M=T(p,(0,0,180 if n in('ChumBucket','DuckDispenser') else 0))
 o.parent=None;o.matrix_world=M;keepW|={o}|set(o.children_recursive)
for n,(f,p,z) in MORE.items():
 if n in OUT_:continue
 q=load(ART+'/more-weapons/%s.blend'%f);o=q[n];o.parent=None;o.matrix_world=T(p,(0,0,z));mine={o}|set(o.children_recursive)
 for k,x in list(q.items()):
  if x not in mine or 'RoofArms' in x.name:mine.discard(x);D.objects.remove(x,do_unlink=True)
 keepW|=mine;W.update({x.name+'~':x for x in mine})
P[PART].parent=None;P[PART].location=SPOT;P[PART].rotation_euler.z=radians(TURN)
for n,o in list(W.items())+list(P.items()):
 if o not in keepW and o not in keepP:D.objects.remove(o,do_unlink=True)
W={o.name:o for o in keepW};rig=next(o for o in keepP if o.type=='ARMATURE');ARMS=bool(os.getenv('ARMS'));[setattr(o,'hide_render',True) for o in keepP if 'HitchArms' in o.name and not ARMS];NOARMS=bool(os.getenv('NOARMS'));[setattr(o,'hide_render',True) for o in keepP if 'Arms' in o.name and NOARMS];body=[o for o in keepP if o.type=='MESH' and '_LOD' not in o.name and (ARMS or 'HitchArms' not in o.name) and not (NOARMS and 'Arms' in o.name)];[setattr(o,'hide_render',True) for o in keepP if '_LOD' in o.name]
C=load(ART+'/hero-buggy/buggy.blend',['HERO BUGGY'])
with D.libraries.load(ART+'/drivers/nana-nitro/nana-nitro.blend') as (x,y):y.objects=x.objects;y.actions=[n for n in x.actions if 'Seated' in n]
for o in y.objects:S.collection.objects.link(o)
r=next(o for o in y.objects if o.type=='ARMATURE');r.animation_data.use_nla=False;r.animation_data.action=y.actions[0];r.animation_data.action_slot=y.actions[0].slots[0];nana=[o for o in y.objects if o.type=='MESH']
def tree(o):
 dg=bpy.context.evaluated_depsgraph_get();e=o.evaluated_get(dg);m=e.to_mesh();m.calc_loop_triangles();return BVHTree.FromPolygons([e.matrix_world@v.co for v in m.vertices],[t.vertices[:] for t in m.loop_triangles])
def use(c):
 for t in rig.animation_data.nla_tracks:t.mute=t.name!=c
bpy.context.view_layer.update()
if MODE=='check':
 fixed=[(o.name,tree(o)) for o in list(W.values())+nana if o.type=='MESH' and not o.name.startswith('Mortar_')];turnt=next((o for n,o in W.items() if n.startswith('Mortar_Turntable')),None);mor=[o for n,o in W.items() if n.startswith('Mortar_') and o.type=='MESH']
 if turnt:
  for a in range(0,360,30):turnt.rotation_euler.z=radians(a);bpy.context.view_layer.update();fixed+=[('%s at %d'%(o.name,a),tree(o)) for o in mor]
 hit={}
 for c,n in CLIPS.items():
  use(c)
  for f in range(1,n+1):
   S.frame_set(f);bpy.context.view_layer.update()
   for b in body:
    t=tree(b)
    for k,u in fixed:
     z=len(t.overlap(u))
     if z:hit.setdefault((c,k),[]).append((f,z))
 car=[(o.name,sum(len(tree(q).overlap(tree(o))) for q in body)) for o in C.values() if o.type=='MESH'];print('OUT touches weapons or driver:',{k:'%d frames, worst %s'%(len(v),max(v,key=lambda a:a[1])) for k,v in hit.items()} or 'nothing');print('OUT stands on:',[x for x in car if x[1]]);sys.exit()
PC,SP,WH=int(A[2]),int(A[3]),A[4];use(list(CLIPS)[0]);S.frame_set(SHOW)
if D.objects.get('Mortar_Turntable'):D.objects['Mortar_Turntable'].rotation_euler.z=radians(150)
me=D.meshes.new('floor');me.from_pydata([(-900,-900,0),(900,-900,0),(900,900,0),(-900,900,0)],[],[(0,1,2,3)]);m=D.materials.new('floor');m.use_nodes=True;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.10,.42,.44,1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8;me.materials.append(m);S.collection.objects.link(D.objects.new('floor',me))
def lite(r,e,c,a=.25):l=D.lights.new('L','SUN');l.energy=e;l.color=c;l.angle=a;o=D.objects.new('L',l);S.collection.objects.link(o);o.rotation_euler=[radians(x) for x in r]
S.world=D.worlds.new('w');S.world.use_nodes=True;w=S.world.node_tree.nodes['Background'];w.inputs[0].default_value=(.35,.62,.70,1);w.inputs[1].default_value=.65
S.render.engine='CYCLES';p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL' if sys.platform=='darwin' else 'OPTIX';p.get_devices()
for d in p.devices:d.use=d.type!='CPU'
S.cycles.device='GPU';S.cycles.samples=SP;S.cycles.use_denoising=True;S.cycles.max_bounces=5;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=-.1;S.render.resolution_x,S.render.resolution_y,S.render.resolution_percentage=800,1000,PC
lite((44,0,150),3.6,(1,.94,.84));lite((50,0,-40),2.2,(.95,.95,1));cam=D.objects.new('c',D.cameras.new('c'));S.collection.objects.link(cam);S.camera=cam;cam.data.lens=50
for n,pos,tg in(('back',(-3.9,7.6,4.6),(0,.15,1.55)),('front',(4.3,-7.4,4.2),(0,-.1,1.5))):
 cam.location=pos;cam.rotation_euler=(V(tg)-V(pos)).to_track_quat('-Z','Y').to_euler();S.render.filepath=ROOT+'/work/mount-%s-%s.png'%(SET,n);render_retry()
print('OUT mounted')
