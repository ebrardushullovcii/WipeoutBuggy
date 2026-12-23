# fit.py <weapon...>: puts every part on the buggy in both places and tests real triangles against the car, the driver, the older parts and each other
import os;exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read())
from mathutils.bvhtree import BVHTree
ART=os.path.dirname(ROOT);begin();S=bpy.context.scene;P={};ALL={}
for w in ARGS:
 exec(open(SRC+'/%s.py'%w).read());build()
 for n,q in SPOTS.items():ALL[n]=q
def mesh(obs,M):
 v,f=[],[]
 for o in obs:
  if o.type=='MESH':k=len(v);v+=[M@o.matrix_world@p.co for p in o.data.vertices];f+=[[k+i for i in p.vertices] for p in o.data.polygons]
 return v,f
def tree(obs,M=I4,grow=0):
 v,f=[],[];dg=bpy.context.evaluated_depsgraph_get()
 for o in obs:
  if o.type!='MESH':continue
  k=len(v);v+=[M@o.matrix_world@p.co for p in o.data.vertices];f+=[[k+i for i in p.vertices] for p in o.data.polygons]
 return BVHTree.FromPolygons(v,f),v
def moved(p,a):return T(p,(0,0,a) if not isinstance(a,tuple) else a)
bpy.context.view_layer.update();TR={}
for n,q in ALL.items():
 r=bpy.data.objects[n];inv=r.matrix_world.inverted();obs=list(r.children_recursive)
 # every clip, several frames each: the space the part really needs
 cl={t.name for o in [r,*obs] if o.animation_data for t in o.animation_data.nla_tracks} or {''};V_,F_=[],[]
 for c_ in cl:
  play(c_)
  for f in range(1,50,3):
   S.frame_set(f);v,g=mesh([o for o in obs if 'RoofArms' not in o.name],r.matrix_world.inverted());k=len(V_);V_+=v;F_+=[[k+i for i in x] for x in g]
 NF=len(F_);AR=[o for o in obs if 'RoofArms' in o.name]
 for i,(p,a,w) in enumerate(q):
  M=moved(p,a);v=[M@x for x in V_];TR['%s %d'%(n,i+1)]=(BVHTree.FromPolygons(v,F_),v)
with bpy.data.libraries.load(ART+'/weapons-and-items/weapons.blend') as (a,b):b.objects=a.objects
W={o.name:o for o in b.objects if o};[S.collection.objects.link(o) for o in W.values()];bpy.context.view_layer.update()
for n,o in W.items():
 if n.startswith('Spot_'):r=W[n[5:]];TR['old '+n[5:]]=tree(r.children_recursive,T(o.location,(0,0,180 if 'Chum' in n else 0))@r.matrix_world.inverted())
# the first super weapon, which fills the whole roof
if os.path.exists(ART+'/super-weapons/pinball.blend'):
 with bpy.data.libraries.load(ART+'/super-weapons/pinball.blend') as (a,b):b.objects=a.objects
 pb=[o for o in b.objects if o];[S.collection.objects.link(o) for o in pb];bpy.context.view_layer.update();r=next((o for o in pb if o.name.startswith('PinballMachine')),None)
 if r:TR['old Pinball machine']=tree(r.children_recursive,T((0,.30,2.18))@r.matrix_world.inverted())
 else:print('RESULT no PinballMachine root in',[o.name for o in pb][:20])
# the whale's searchlight is still being made: its planned place as a box
b=B();b.box((.5,.5,.75),'navy',.02,T((.75,-1.12,1.55)));o=b.make('light');bpy.context.view_layer.update();TR['old Whale light']=tree([o])
with bpy.data.libraries.load(ART+'/hero-buggy/buggy.blend') as (a,b):b.collections=['HERO BUGGY']
c=b.collections[0];S.collection.children.link(c);bpy.context.view_layer.update();CAR={o.name:tree([o]) for o in c.all_objects if o.type=='MESH'}
with bpy.data.libraries.load(ART+'/drivers/nana-nitro/nana-nitro.blend') as (a,b):b.objects=a.objects;b.actions=[n for n in a.actions if 'Seated' in n]
na=[o for o in b.objects if o];[S.collection.objects.link(o) for o in na];r=next(o for o in na if o.type=='ARMATURE');r.animation_data.use_nla=False;r.animation_data.action=b.actions[0];r.animation_data.action_slot=b.actions[0].slots[0];S.frame_set(1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();v,f=[],[]
for o in na:
 if o.type=='MESH':m=o.evaluated_get(dg).to_mesh();k=len(v);v+=[o.matrix_world@p.co for p in m.vertices];f+=[[k+i for i in p.vertices] for p in m.polygons]
CAR['NANA']=(BVHTree.FromPolygons(v,f),v)
K=list(TR);new=[k for k in K if not k.startswith('old')]
for k in new:
 v=TR[k][1];print('RESULT %-14s x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%(k,*[f(p[i] for p in v) for i in range(3) for f in(min,max)]),'| parts:',[j for j in K if j[:-2]!=k[:-2] and TR[k][0].overlap(TR[j][0])],'| car:',{n:len(TR[k][0].overlap(t[0])) for n,t in CAR.items() if TR[k][0].overlap(t[0])})

# the motorcycle, for parts that also go there
if any(k in globals() for k in('MOTO',)):
 with bpy.data.libraries.load(ART+'/motorcycle/motorcycle.blend') as (a,b):b.objects=a.objects
 mo=[o for o in b.objects if o];[S.collection.objects.link(o) for o in mo];bpy.context.view_layer.update();MT={o.name:tree([o]) for o in mo if o.type=='MESH'}
 for n,q in MOTO.items():
  r=bpy.data.objects[n];obs=list(r.children_recursive);V_,F_=[],[]
  for c_ in {t.name for o in obs if o.animation_data for t in o.animation_data.nla_tracks}:
   play(c_)
   for f in range(1,50,3):S.frame_set(f);v,g=mesh(obs,r.matrix_world.inverted());k=len(V_);V_+=v;F_+=[[k+i for i in x] for x in g]
  for i,(p,a,w) in enumerate(q):v=[moved(p,a)@x for x in V_];t=BVHTree.FromPolygons(v,F_);print('RESULT MOTO',n,w,{m:len(t.overlap(x[0])) for m,x in MT.items() if t.overlap(x[0])})
