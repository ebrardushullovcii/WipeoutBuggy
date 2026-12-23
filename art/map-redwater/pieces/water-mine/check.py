"""Measures the finished file against the brief, without looking at build.py: blender -b --factory-startup --python-exit-code 1 -P check.py"""
import bpy,os,sys,tempfile,numpy as np
from math import *
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__));bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE,'water-mine.blend'));bad=[]
def say(ok,text):print('  ok ' if ok else 'BAD  ',text);ok or bad.append(text)
SOLID,TRIM='Water mine portal','Water mine portal • trim';M=bpy.data.meshes
def tris(me):me.calc_loop_triangles();co=np.array([v.co[:] for v in me.vertices]);return co[np.array([t.vertices[:] for t in me.loop_triangles])]
def cut(poly,axis,at,keep):
 """The part of an outline on one side of a plane. keep: 1 for above, -1 for below."""
 out=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  p,q=keep*(a[axis]-at),keep*(b[axis]-at)
  if p>0:out.append(a)
  if (p>0)!=(q>0):out.append(a+(b-a)*p/(p-q))
 return out
def inside(t,box):
 """What is left of a triangle in a box of (axis, limit, side)."""
 p=list(t)
 for q in box:
  p=cut(p,*q) if p else p
 return p
T={n:tris(M[n]) for n in (SOLID,TRIM)};A=np.vstack(list(T.values()));n={k:len(t) for k,t in T.items()};P=A.reshape(-1,3)
print('Size and budget');say(sum(n.values())<=9000,'%d triangles: %d stop the car, %d are trim'%(sum(n.values()),n[SOLID],n[TRIM]))
for k,t in T.items():lo,hi=t.reshape(-1,3).min(0),t.reshape(-1,3).max(0);print('      %-24s X %.2f to %.2f, Y %.2f to %.2f, Z %.2f to %.2f'%(k,lo[0],hi[0],lo[1],hi[1],lo[2],hi[2]))
say(all(o.location.length<1e-6 and tuple(o.scale)==(1,1,1) and tuple(o.rotation_euler)==(0,0,0) for o in bpy.data.objects),'scale 1, no rotation, origin at 0')
print('Free space, cutting every triangle')
hit=[p for p in (inside(t,((1,-11,1),(1,11,-1),(2,5,-1))) for t in A) if p];say(not hit,'nothing in the opening, 22 m wide and 5 m high, at any depth (%d triangles)'%len(hit))
low=[q for t in A for q in inside(t,((1,-11,1),(1,11,-1)))];say(True,'the lowest point over the road is at %.2f m'%min(q[2] for q in low))
side=[abs(q[1]) for t in A for q in inside(t,((2,5,-1),))];say(min(side)>=11,'below 5 m the frame starts at Y %.2f'%min(side))
hit=[q for t in A for q in inside(t,((1,-8,1),(1,8,-1),(2,8.2,1)))];say(not hit,'nothing above 8.2 m within 8 m of the middle (%d points)'%len(hit))
mid=[q[2] for t in A for q in inside(t,((1,-8,1),(1,8,-1)))];hard=[q[2] for t in T[SOLID] for q in inside(t,((1,-8,1),(1,8,-1)))];say(max(mid)<=8.2 and max(hard)<=8.2,'there the sign ends at %.2f m, and what stops the car at %.2f m'%(max(mid),max(hard)))
say(P[:,0].max()<=1e-4,'everything stands outside the hall: X ends at %.3f'%P[:,0].max())
deep=[q[0] for t in A for q in inside(t,((1,-11,1),(1,9,-1),(2,8.2,-1)))];say(min(deep)>=-1.5,'the frame is %.2f m deep over the road'%-min(deep))
tall=[q[1] for t in A for q in inside(t,((1,0,1),(2,8.2,1)))];say(min(tall)>=9,'the winding tower, its bucket included, starts at Y %.2f'%min(tall))
print('Faces')
g=np.random.default_rng(1);D=[V(q).normalized() for q in g.normal(size=(40,3))];tree=BVHTree.FromPolygons([V(p) for p in P],[(3*i,3*i+1,3*i+2) for i in range(len(A))])
def looks(c,m):
 """From just in front of a face: how many views end on the back of something, and how many nowhere."""
 back=free=0
 for q in D:
  q=q if q.dot(m)>0 else -q;h=tree.ray_cast(c+m*.002,q)
  if h[0] is None:free+=1
  else:back+=h[1].dot(q)>0
 return back/len(D),free/len(D)
wrong=[];thin=0
for i,(a,b,c) in enumerate(A):
 m=np.cross(b-a,c-a);l=np.linalg.norm(m)
 if l<1e-7:thin+=1;continue
 m=V(m/l);o=V((a+b+c)/3)
 if looks(o,m)[0]>.6 and looks(o,-m)[1]>.4:wrong.append((i,o.to_tuple(2)))
say(not wrong,'%d of %d faces look inwards %s'%(len(wrong),len(A),wrong[:8]));say(not thin,'%d faces without a surface'%thin)
# what stops the car: every closed part encloses a positive volume, so its faces point outwards
ids={};R=np.array([[ids.setdefault(tuple(np.round(p,4)),len(ids)) for p in t] for t in T[SOLID]]);link=list(range(len(ids)));vol={};use={}
def root(i):
 while link[i]!=i:link[i]=link[link[i]];i=link[i]
 return i
for t in R:link[root(t[0])]=root(t[1]);link[root(t[1])]=root(t[2])
for t,q in zip(R,T[SOLID]):
 r=root(t[0]);vol[r]=vol.get(r,0)+np.dot(q[0],np.cross(q[1],q[2]))/6
 for i,j in ((0,1),(1,2),(2,0)):use[t[i],t[j]]=use.get((t[i],t[j]),0)+1
say(min(vol.values())>0 and all(use.get((j,i))==k for (i,j),k in use.items()),'the %d parts that stop the car are closed and face outwards'%len(vol))
print('File')
for m in (M[SOLID],M[TRIM]):say('Dye' in m.color_attributes and not m.uv_layers,m.name+': painted in Dye, '+', '.join(k.name for k in m.materials))
say(len(M)==2 and not [i for i in bpy.data.images if i.type!='RENDER_RESULT'] and not bpy.data.fonts and not bpy.data.lights and not bpy.data.cameras,'only the two meshes, no pictures, no fonts')
f=os.path.join(tempfile.mkdtemp(),'x.glb');bpy.ops.export_scene.gltf(filepath=f,export_format='GLB',export_vertex_color='ACTIVE');old=set(M);bpy.ops.import_scene.gltf(filepath=f);back=[m for m in M if m not in old]
say(sum(len(tris(m)) for m in back)==sum(n.values()) and all(m.color_attributes for m in back),'GLB out and in again: %d triangles, colours still there'%sum(len(tris(m)) for m in back))
print('ALL GOOD' if not bad else 'PROBLEMS: %d'%len(bad));sys.exit(bool(bad))
