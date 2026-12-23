"""Measures the finished file: blender -b --factory-startup --python-exit-code 1 -P check.py

The opening, the stand's size, the boats' places, which way the faces look, names, materials, triangles, and a trip through GLB and back.
Stops with an error if anything is off."""
import bpy,os,sys,tempfile,numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__));bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE,'regatta.blend'));bad=[]
def ok(what,good,value=''):print('ok ' if good else 'BAD',what,value);bad.extend([] if good else [what])
MAIN=['Regatta stand','Regatta stand • trim','Regatta start','Regatta start • trim'];BOATS=['Regatta boat %d'%k for k in range(1,9)];OB=bpy.data.objects;E=1e-4
ok('twelve meshes with the right names',sorted(o.name for o in OB)==sorted(MAIN+BOATS))
def shape(o,world=True):
 me=o.data;me.calc_loop_triangles();return np.array([(o.matrix_world@v.co if world else v.co)[:] for v in me.vertices]),np.array([t.vertices[:] for t in me.loop_triangles])
L={o.name:shape(o,False) for o in OB};G={o.name:shape(o) for o in OB};span=lambda P:(P.min(0).round(2).tolist(),P.max(0).round(2).tolist())
def pieces(S,box):
 """Triangles that reach into a box, by clipping them against its six sides."""
 lo,hi=np.array(box,float);P,T=S;n=0
 for t in P[T][((P[T].min(1)<hi-E)&(P[T].max(1)>lo+E)).all(1)]:
  poly=list(t)
  for a in range(3):
   for s,c in ((1,lo[a]+E),(-1,-(hi[a]-E))):
    out=[]
    for i,q in enumerate(poly):
     p=poly[i-1];d,e=s*p[a]-c,s*q[a]-c
     if (d>=0)!=(e>=0):out.append(p+(q-p)*d/(d-e))
     if e>=0:out.append(q)
    poly=out
    if not poly:break
   if not poly:break
  n+=bool(poly)
 return n
way=((-60,-11,-6),(60,11,7));high=((-60,-11,7),(60,11,30))
for n in MAIN+BOATS:c=pieces(G[n],way);ok('nothing of "%s" in the way, 22 m wide and 7 m high'%n,c==0,c)
ok('no boat over the track at any height',not any(pieces(G[n],high) for n in BOATS))
low=min(L[n][0][abs(L[n][0][:,1])<11][:,2].min() for n in MAIN[2:]);ok('the arch starts above 7 m',low>=7,round(float(low),2))
P=L['Regatta start'][0];foot=P[P[:,2]<6];ok('slim posts, at most 0.7 m',all(np.ptp(foot[foot[:,1]*s>0],0)[:2].max()<=.7 for s in (-1,1)),[span(foot[foot[:,1]*s>0]) for s in (-1,1)])
S=np.vstack([L[n][0] for n in MAIN[:2]]);T=S[S[:,2]<8.1];ok('stand 18 x 7 m, 8 m high',abs(np.ptp(T[:,0])-18)<.4 and abs(np.ptp(T[:,1])-7)<.3 and abs(T[:,2].max()-8)<.05,(span(S),'the two pennants go higher'))
for n in BOATS:P=L[n][0];ok('%s stands on its wheels'%n,abs(P[:,2].min())<.03,span(P))
# The game only collides with front faces: from outside, every ray has to meet one first.
rng=np.random.default_rng(1)
def fronts(S,n,paint):
 P,T=S;t=BVHTree.FromPolygons([tuple(p) for p in P],[tuple(map(int,q)) for q in T]);tri=P[T];N=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);A=np.linalg.norm(N,axis=1);w=rng.choice(len(T),n,p=A/A.sum()*.5+.5/len(T));u=rng.random((n,2));u[u.sum(1)>1]=1-u[u.sum(1)>1]
 aim=tri[w,0]+(tri[w,1]-tri[w,0])*u[:,:1]+(tri[w,2]-tri[w,0])*u[:,1:];q=rng.normal(size=(n,3));q/=np.linalg.norm(q,axis=1)[:,None];q[:,2]=np.where(q[:,2]<-.1,-q[:,2],q[:,2]);eye=q*rng.uniform(22,50,(n,1))+(P.min(0)+P.max(0))/2;eye[:,2]=np.maximum(eye[:,2],.4);back={};hits=0
 for e,g in zip(eye,aim):
  if g[2]<0:continue
  d=V(g-e).normalized();loc,nor,i,dist=t.ray_cast(V(e),d)
  if i is None:continue
  hits+=1
  if N[i]@np.array(d)>1e-3*A[i]:
   a=d.orthogonal().normalized()*.003;q=[t.ray_cast(V(e)+k,d) for k in (a,d.cross(a))]   # on an edge a ray can slip through, so two more beside it have to agree
   if all(h[2] is not None and N[h[2]]@np.array(d)>1e-3*A[h[2]] for h in q):
    m=V(N[i]/A[i]);b=t.ray_cast(loc-m*1e-4,-m,.12) if paint else (None,)*4                # paint and letters lie a little in front of their board
    if b[2] is None or V(N[b[2]]).dot(m)<=0:back[i]=back.get(i,0)+1
 return hits,back,P[T]
def both(a,b):return np.vstack([L[a][0],L[b][0]]),np.vstack([L[a][1],L[b][1]+len(L[a][0])])
# What stops the car has to be perfect. In the trim, thin things made of two sheets (flags, awning) show a sliver of the far one now and then.
for what,S,n,paint in [('Regatta stand',L['Regatta stand'],30000,False),('Regatta start',L['Regatta start'],20000,False),('stand and trim',both(*MAIN[:2]),40000,True),('start and trim',both(*MAIN[2:]),25000,True)]+[(n,L[n],8000,True) for n in BOATS]:
 h,b,tri=fronts(S,n,paint);ok('only front faces, '+what,sum(b.values())<=h*(.0025 if paint else 0),'%d rays, %d backs %s'%(h,sum(b.values()),[(c,tri[i].mean(0).round(2).tolist()) for i,c in sorted(b.items(),key=lambda q:-q[1])[:5]]))
tri={n:len(L[n][1]) for n in MAIN+BOATS};ok('at most 12,000 triangles together',sum(tri.values())<=12000,(tri,sum(tri.values())))
want={'Redwater enamel','Redwater cedar','Redwater brass','Redwater stone','Redwater clay'};ok('only the five materials',{m.name for m in bpy.data.materials}<=want,sorted(m.name for m in bpy.data.materials))
ok('paint in Dye, no textures, no fonts',all('Dye' in o.data.color_attributes for o in OB) and not [i for i in bpy.data.images if i.name!='Render Result'] and not bpy.data.fonts)
ok('solid or not',[OB[n]['solid'] for n in MAIN+BOATS]==[1,0,1,0]+[0]*8);ok('scale 1',all(tuple(o.scale)==(1,1,1) for o in OB))
flat=[(o.name,p.index,[round(q,2) for q in p.center]) for o in OB for p in o.data.polygons if p.area<1e-7];ok('no faces without an area',not flat,flat[:6])
with tempfile.TemporaryDirectory() as d:
 f=os.path.join(d,'regatta.glb');bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',export_vertex_color='ACTIVE');bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f)
 got={o.name:sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.data.objects if o.type=='MESH'};ok('GLB comes back with the same triangles and its colours',got==tri and all(o.data.color_attributes for o in bpy.data.objects if o.type=='MESH'),sum(got.values()))
if bad:sys.exit('NOT READY: '+', '.join(bad))
print('ALL GOOD')
