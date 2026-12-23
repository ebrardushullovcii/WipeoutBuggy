# touch.py coast | desert | rubber [old]: how deep the noodles, the flag, the mitts or the big ring go into heads, hats, hands and boards, through all clips of the crowd
import os;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kit.py')).read());from mathutils.bvhtree import BVHTree as BV
import numpy as np
D=bpy.data;ART=os.path.dirname(ROOT);W=ARGS[0];OLD=ROOT+('/work/old' if 'old' in ARGS else '');LK=('kip','coco','finn','luna','bo','june');bpy.ops.wm.open_mainfile(filepath=ART+('/surfers/crowd-desert/surfer-desert.blend' if W=='desert' else '/surfers/crowd/surfer-crowd.blend'),load_ui=False);S=bpy.context.scene;ARM=next(o for o in D.objects if o.type=='ARMATURE')
want=['surfer-rubber_LOD1'] if W=='rubber' else ['tough1_LOD1']+['tough2-%s_LOD1'%k for k in LK];keep=[a.name for a in D.actions]
with D.libraries.load(OLD+'/%s.blend'%('rubber' if W=='rubber' else 'tough-'+W)) as (a,b):
 b.objects=[n for n in a.objects if n in want]
 if W=='rubber':b.actions=[n for n in a.actions]
G={o.name:o for o in b.objects};[S.collection.objects.link(o) for o in G.values()]
for o in G.values():
 for m in o.modifiers:m.object=ARM
 o.parent=ARM
def parts(o,f):
 # points and faces of an object whose strongest bone passes f, by point number
 g={v.index:v.name for v in o.vertex_groups};B_=[g[max(v.groups,key=lambda x:x.weight).group] if v.groups else '' for v in o.data.vertices];k=np.array([f(q,v.co) for q,v in zip(B_,o.data.vertices)]);F=[list(p.vertices) for p in o.data.polygons if all(k[i] for i in p.vertices)];return np.nonzero(k)[0],F,B_
def pts(o):e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);e.to_mesh_clear();M=np.array(o.matrix_world);return v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def deep(P,ix,V_,F):
 # deepest point inside a closed shape
 t=BV.FromPolygons([tuple(v) for v in V_],F);w=0
 for i in ix:
  p=V(P[i]);q=t.find_nearest(p,.12)
  if q[0] is not None and (p-q[0]).dot(q[1])<0:
   # really inside: a ray in two directions leaves through a back face
   if all((h:=t.ray_cast(p,d))[0] is not None and h[1].dot(d)>0 for d in(V((.31,.2,.93)).normalized(),V((-.5,.7,-.3)).normalized())):w=max(w,q[3])
 return w
def play(a,f):ARM.animation_data.use_nla=False;ARM.animation_data.action=a;ARM.animation_data.action_slot=a.slots[0];S.frame_set(f);bpy.context.view_layer.update()
J=[]
if W=='rubber':
 o=G['surfer-rubber_LOD1'];high,F,B_=parts(o,lambda q,c:q=='head' and c.z>2.24);hands=[i for i,q in enumerate(B_) if q.startswith(('hand','forearm','board','upperarm'))];J.append(('rubber',o,F,o,hands,high))
else:
 for k in LK:
  s=D.objects['surfer-%s_LOD1'%k];g={v.index:v.name for v in s.vertex_groups};q=[g[max(v.groups,key=lambda x:x.weight).group] if v.groups else '' for v in s.data.vertices];ix=[i for i,n in enumerate(q) if n.startswith(('head','hand','forearm','board'))]
  for t in('tough1','tough2-'+k):o=G[t+'_LOD1'];high,F,_=parts(o,lambda q,c:q=='chest' and c.y>.12 and c.z>.95);J.append((t if t!='tough1' else 'tough1 on '+k,o,F,s,ix,high))
R_={};low={}
for x in {id(o):o for j in J for o in(j[1],j[3])}.values():x.hide_viewport=False;x.hide_set(False)
for a in list(D.actions):
 if W=='rubber' and a.name in('Run',):continue
 for f in range(1,int(a.frame_range[1])+1,4 if W!='rubber' else 2):
  play(a,f);C={}
  for n,o,F,s,ix,high in J:
   for x in(o,s):
    if x.name not in C:C[x.name]=pts(x)
   d=deep(C[s.name],ix,C[o.name],F)
   if d>R_.get((n,a.name),(0,0))[0]:R_[n,a.name]=(d,f)
   z=float(C[o.name][high,2].min())
   if z<low.get((n.split(' ')[0].split('-')[0],a.name),(9,0))[0]:low[n.split(' ')[0].split('-')[0],a.name]=(z,f)
names=sorted({n for n,*_ in J})
for n in names:print('RESULT',n,'|',', '.join('%s %.0f cm (%d)'%(c,v[0]*100,v[1]) for (m,c),v in sorted(R_.items(),key=lambda x:-x[1][0]) if m==n and v[0]>.015) or 'clean')
print('RESULT under the ground:',', '.join('%s %s %.0f cm (%d)'%(n,c,v[0]*100,v[1]) for (n,c),v in low.items() if v[0]<-.03) or 'nothing')
