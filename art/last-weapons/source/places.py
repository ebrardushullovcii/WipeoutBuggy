# Fits the last four parts in with all the others: places.py [table]. Reads the shapes that more-weapons/source/places.py has saved and never writes there.
import pickle,glob,itertools,json,time;exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/kit.py').read())
from mathutils.bvhtree import BVHTree
T0=time.time();ART=os.path.dirname(ROOT);_p={};exec(open(ART+'/more-weapons/source/place_list.py').read(),_p);PARTS=dict(_p['PARTS']);exec(open(SRC+'/place_list.py').read());OWN=list(MINE)
def place(v,f,q):M=T(q[0],(0,0,q[1]) if not isinstance(q[1],tuple) else q[1]);w=[M@x for x in v];return BVHTree.FromPolygons(w,f),[min(p[i] for p in w) for i in range(3)],[max(p[i] for p in w) for i in range(3)],BVHTree.FromPolygons(w,f[::97] or f)
def thin(path):
 # one triangle per 1.5 cm cell and direction, or the same spot in thirty frames counts thirty times
 c=WORK+'/thin_'+os.path.basename(path)
 if os.path.exists(c):return pickle.load(open(c,'rb'))
 v,f=pickle.load(open(path,'rb'));seen=set();G=[]
 for q in f:
  a,b,d=v[q[0]],v[q[1]],v[q[2]];n=[abs((b[i-2]-a[i-2])*(d[i-1]-a[i-1])-(b[i-1]-a[i-1])*(d[i-2]-a[i-2])) for i in range(3)];L=len(q);k=(*(round(sum(v[i][j] for i in q)/L/.015) for j in range(3)),n.index(max(n)),sum(n)>.002)
  if k not in seen:seen.add(k);G.append(q)
 u=sorted({i for q in G for i in q});w={i:j for j,i in enumerate(u)};r=([v[i] for i in u],[[w[i] for i in q] for q in G]);pickle.dump(r,open(c,'wb'));return r
NODE={};SIZE={}
for n in list(PARTS):
 g=sorted(glob.glob(ART+'/more-weapons/work/sweeps/%s-*.pickle'%n),key=os.path.getmtime)
 if not g:print('RESULT no shape yet for',n);PARTS.pop(n);continue
 v,f=thin(g[-1]);v=[V(p) for p in v]
 for i,q in enumerate(PARTS[n]['spots']):NODE[n,i]=place(v,f,q);SIZE[n]=len(f)
for n in OWN:
 PARTS[n]=MINE[n];v,f=pickle.load(open(WORK+'/sweep_%s.pickle'%n,'rb'));v=[V(p) for p in v]
 for i,q in enumerate(MINE[n]['spots']):NODE[n,i]=place(v,f,q);SIZE[n]=len(f)
# the buggy and Nana, once, then from a file
cp=WORK+'/sweep_buggy.pickle'
if not os.path.exists(cp):
 exec(open(SRC+'/cars.py').read());bpy.ops.wm.read_factory_settings(use_empty=True);C={}
 def grab(obs,key=None):
  dg=bpy.context.evaluated_depsgraph_get()
  for o in obs:
   if o.type!='MESH':continue
   e=o.evaluated_get(dg);m=e.to_mesh();v,f=C.setdefault(key or o.name,([],[]));k=len(v);v+=[tuple(e.matrix_world@p.co) for p in m.vertices];f+=[[k+i for i in p.vertices] for p in m.polygons];e.to_mesh_clear()
 grab(car_meshes('buggy'))
 with bpy.data.libraries.load(ART+'/drivers/nana-nitro/nana-nitro.blend') as (a,b):b.objects=a.objects;b.actions=[n for n in a.actions if 'Seated' in n]
 na=[o for o in b.objects if o];[bpy.context.scene.collection.objects.link(o) for o in na];r=next(o for o in na if o.type=='ARMATURE');r.animation_data.use_nla=False;r.animation_data.action=b.actions[0];r.animation_data.action_slot=b.actions[0].slots[0];bpy.context.scene.frame_set(1);bpy.context.view_layer.update();grab(na,'NANA');pickle.dump(C,open(cp,'wb'))
CAR={n:place([V(p) for p in v],f,((0,0,0),0)) for n,(v,f) in pickle.load(open(cp,'rb')).items()}
def hit(a,b):return all(a[1][i]<b[2][i] and b[1][i]<a[2][i] for i in range(3)) and len(a[0].overlap(b[0]))
# deep overlaps list millions of pairs, so ask a few triangles first
def touch(a,b):return all(a[1][i]<b[2][i] and b[1][i]<a[2][i] for i in range(3)) and bool(a[3].overlap(b[3]) or a[3].overlap(b[0]) or b[3].overlap(a[0]) or a[0].overlap(b[0]))
K=list(NODE);X_={k:set() for k in K};print('RESULT shapes ready %.0f s'%(time.time()-T0),flush=True)
# pairs without one of the four are already known from more-weapons. Their results are kept between runs
import hashlib;MP=WORK+'/pairs.pickle';MEM=pickle.load(open(MP,'rb')) if os.path.exists(MP) else {};KEY={k:hashlib.md5(repr((k[0],SIZE[k[0]],[round(x,4) for x in NODE[k][1]+NODE[k][2]])).encode()).hexdigest() for k in K}
for a,b in itertools.combinations(K,2):
 if a[0]==b[0]:continue
 h=KEY[a]+KEY[b]
 if h not in MEM:MEM[h]=touch(NODE[a],NODE[b])
 if MEM[h]:X_[a].add(b);X_[b].add(a)
pickle.dump(MEM,open(MP,'wb'));print('RESULT pairs %.0f s'%(time.time()-T0),flush=True)
for k in K:
 if k[0] in OWN:
  lo,hi=NODE[k][1:3];t={n:hit(NODE[k],c) for n,c in CAR.items() if hit(NODE[k],c)};print('RESULT %-12s %d %-18s x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f'%(k[0],k[1]+1,PARTS[k[0]]['spots'][k[1]][2],lo[0],hi[0],lo[1],hi[1],lo[2],hi[2]),'car',t,'| parts',sorted('%s %d'%(a,b+1) for a,b in X_[k]))
BIT={k:1<<i for i,k in enumerate(K)};BAN={n:[((n,i),BIT[n,i],sum(BIT[b] for b in X_[n,i])) for i in range(len(PARTS[n]['spots'])) if (n,i) in BIT] for n in PARTS}
def solve(s,i=0,used=0):
 if i==len(s):return ()
 for k,bit,ban in BAN[s[i]]:
  if not used&ban:
   r=solve(s,i+1,used|bit)
   if r is not None:return (k,)+r
# every set of six with at least one of the four. A part whose first place nobody can block always fits, so only the others count
names=list(PARTS);free={n for n in names if not X_[n,0]};nn=[n for n in names if n not in free];sets=fail=0;FAIL=[];first={n:0 for n in OWN}
for s in itertools.combinations(nn,min(6,len(nn))):
 if not any(n in s for n in OWN) or any(p in s for n in s for p in PARTS[n].get('replaces',())):continue
 sets+=1;r=solve(s)
 if r is None:fail+=1;FAIL.append(s)
 else:
  for n,i in r:
   if n in first and i==0:first[n]+=1
from collections import Counter
print('RESULT SETS',sets,'fail',fail,'never blocked',sorted(free),'first place used',first,'| in failures',Counter(n for s in FAIL for n in s).most_common(9),Counter(tuple(n for n in s if len([1 for z in FAIL if n in z])>len(FAIL)*.15) for s in FAIL).most_common(12),'%.0f s'%(time.time()-T0))
if not fail:json.dump({'note':'Blender axes, buggy space, metres and degrees about Z, like more-weapons/places.json','parts':{n:{'weapon':PARTS[n]['weapon'],'places':[{'name':q[2],'at':list(q[0]),'turn_z':q[1],'blocked_by':sorted('%s %d'%(a,b+1) for a,b in X_[n,i])} for i,q in enumerate(PARTS[n]['spots'])]} for n in OWN}},open(ROOT+'/places.json','w'),indent=1)
