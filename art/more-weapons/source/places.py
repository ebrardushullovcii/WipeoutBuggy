# Every weapon part in every place it may have on the buggy, swept through all its clips, tested on real triangles against the car, Nana and
# every other part. Then every possible set of six weapons is checked. places.py [table] writes ../places.json and the table for the README.
import os,json,itertools,time,pickle,hashlib;exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read())
from mathutils.bvhtree import BVHTree
ART=os.path.dirname(ROOT);bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;T0=time.time()
exec(open(SRC+'/place_list.py').read())
def load(path,keep=lambda n:True):
 with bpy.data.libraries.load(path) as (a,b):b.objects=[n for n in a.objects if keep(n)]
 o=[x for x in b.objects if x];[S.collection.objects.link(x) for x in o if x.name not in S.collection.objects];return o
def tris_of(obs,inv,ev=True):
 dg=bpy.context.evaluated_depsgraph_get();v,f=[],[]
 for o in obs:
  if o.type!='MESH':continue
  e=o.evaluated_get(dg) if ev else o;m=e.to_mesh();M=inv@e.matrix_world;k=len(v);v+=[M@p.co for p in m.vertices];f+=[[k+i for i in p.vertices] for p in m.polygons];e.to_mesh_clear()
 return v,f
def sweep(root,obs,step,aim_=None,skip=()):
 clips=sorted({t.name for o in obs if o.animation_data for t in o.animation_data.nla_tracks if t.name not in skip}) or [''];V_,F_=[],[]
 for c in clips:
  end=1
  for o in obs:
   if o.animation_data:
    for t in o.animation_data.nla_tracks:
     t.mute=t.name!=c
     if t.name==c:end=max(end,int(t.strips[0].frame_end))
  for f in range(1,end+1,step):
   S.frame_set(f)
   for a in (range(0,360,30) if aim_ else (0,)):
    if aim_:aim_.rotation_euler.z=radians(a);bpy.context.view_layer.update()
    v,g=tris_of(obs,root.matrix_world.inverted());k=len(V_);V_+=v;F_+=[[k+i for i in x] for x in g]
 return V_,F_
def place(v,f,q):M=T(q[0],(0,0,q[1]) if not isinstance(q[1],tuple) else q[1]);w=[M@x for x in v];return BVHTree.FromPolygons(w,f),[min(p[i] for p in w) for i in range(3)],[max(p[i] for p in w) for i in range(3)]
NODE={};SHAPE={};MEM=ROOT+'/work/sweeps';os.makedirs(MEM,exist_ok=True)
for path,names in FILES.items():
 if not os.path.exists(ART+'/'+path):print('RESULT missing',path);continue
 # a part is swept again only when its file or its entry in the list has changed. work/sweeps can be deleted at any time
 h=hashlib.md5(open(ART+'/'+path,'rb').read()+open(__file__,'rb').read().split(b'NODE={}')[0]).hexdigest();key={n:MEM+'/%s-%s.pickle'%(n,hashlib.md5((h+repr({k:v for k,v in PARTS[n].items() if k!='spots'})).encode()).hexdigest()[:12]) for n in names}
 if any(not os.path.exists(k) for k in key.values()):load(ART+'/'+path)
 for n in names:
  P=PARTS[n]
  if os.path.exists(key[n]):
   v,f=pickle.load(open(key[n],'rb'));v=[V(p) for p in v];SHAPE[n]=v,f
   for i,q in enumerate(P['spots']):NODE[n,i]=place(v,f,q)
   continue
  r=bpy.data.objects[P['root']];obs=[r]+[o for o in r.children_recursive if not any(k in o.name for k in('RoofArms','BumperArms','HitchArms','Beam','_LOD'))]
  v,f=sweep(r,obs,P.get('step',4),bpy.data.objects.get(P.get('aim','')),P.get('skip',()))
  if P.get('copies'):   # the same part several times, like one on every wheel
   v0,f0=v,f;v,f=[],[]
   for c in P['copies']:M2=T(c[0],(0,0,c[1]));k=len(v);v+=[M2@x for x in v0];f+=[[k+i for i in x] for x in f0]
  if P.get('root2'):v2,f2=sweep(bpy.data.objects[P['root2']],list(bpy.data.objects[P['root2']].children_recursive),4);M2=T(P['shift2']);k=len(v);v+=[M2@x for x in v2];f+=[[k+i for i in x] for x in f2]
  pickle.dump(([tuple(p) for p in v],f),open(key[n],'wb'));SHAPE[n]=v,f
  for i,q in enumerate(P['spots']):NODE[n,i]=place(v,f,q)
 for o in list(bpy.data.objects):bpy.data.objects.remove(o)
print('RESULT parts swept %.0f s'%(time.time()-T0))
load(ART+'/hero-buggy/buggy.blend',lambda n:n in CARMESH);bpy.context.view_layer.update();CAR={o.name:place(*tris_of([o],I4),((0,0,0),0)) for o in list(S.objects) if o.type=='MESH'}
with bpy.data.libraries.load(ART+'/drivers/nana-nitro/nana-nitro.blend') as (a,b):b.objects=a.objects;b.actions=[n for n in a.actions if 'Seated' in n]
na=[o for o in b.objects if o];[S.collection.objects.link(o) for o in na];r=next(o for o in na if o.type=='ARMATURE');r.animation_data.use_nla=False;r.animation_data.action=b.actions[0];r.animation_data.action_slot=b.actions[0].slots[0];S.frame_set(1);bpy.context.view_layer.update();CAR['NANA']=place(*tris_of(na,I4),((0,0,0),0))
def hit(a,b):return all(a[1][i]<b[2][i] and b[1][i]<a[2][i] for i in range(3)) and len(a[0].overlap(b[0]))
K=list(NODE);X_={k:set() for k in K}
for a,b in itertools.combinations(K,2):
 if a[0]!=b[0] and hit(NODE[a],NODE[b]):X_[a].add(b);X_[b].add(a)
for k in K:
 lo,hi=NODE[k][1:];touch={n:hit(NODE[k],c) for n,c in CAR.items() if hit(NODE[k],c)};bad=[n for n in touch if n in('NANA',) or n.startswith('Wheel') and not PARTS[k[0]].get('copies')]
 print('RESULT %-10s %d x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%(k[0],k[1]+1,lo[0],hi[0],lo[1],hi[1],lo[2],hi[2]),'BAD' if bad else '','car',touch,'| parts',sorted('%s %d'%(a,b+1) for a,b in X_[k]))
BIT={k:1<<i for i,k in enumerate(K)};BAN={n:[((n,i),BIT[n,i],sum(BIT[b] for b in X_[n,i])) for i in range(len(PARTS[n]['spots'])) if (n,i) in BIT] for n in PARTS}
def solve(s,got=(),used=0):
 # first free place for each, earliest places first
 if len(got)==len(s):return got
 for k,bit,ban in BAN[s[len(got)]]:
  if not used&ban:
   r=solve(s,got+(k,),used|bit)
   if r:return r
names=[n for n in PARTS if (n,0) in NODE];sets=fail=0;worst={};FAIL=[];moves=0
for s in itertools.combinations(names,min(6,len(names))):
 if any(p in s for n in s for p in PARTS[n].get('replaces',())):continue
 sets+=1;r=solve(s)
 if not r:
  fail+=1;FAIL.append(s)
  for a,b in itertools.combinations(s,2):
   if not solve((a,b)):worst[a,b]=worst.get((a,b),0)+1
 else:moves+=any(i for _,i in r)
from collections import Counter
print('RESULT SETS',sets,'fail',fail,'need a second place',moves,'pairs that never fit',worst,'names in failures',Counter(n for s in FAIL for n in s).most_common(8),FAIL[:4],'%.0f s'%(time.time()-T0))
json.dump({'note':'Blender axes, buggy space, metres and degrees about Z. Use the first place that is not blocked by a part already on the car; if that fails, move the others (source/places.py shows how).','parts':{n:{'weapon':PARTS[n]['weapon'],'replaces':list(PARTS[n].get('replaces',())),'places':[{'name':q[2],'at':list(q[0]),'turn_z':q[1],'blocked_by':sorted('%s %d'%(a,b+1) for a,b in X_[n,i])} for i,q in enumerate(PARTS[n]['spots'])]} for n in names}},open(ROOT+'/places.json','w'),indent=1)
