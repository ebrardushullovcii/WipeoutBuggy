"""Measures a finished piece: python check.py lake-gauge        Stops with an error if anything is off.

Names, origins, sizes, triangles, paint, materials, which way the faces look, the solid shape, the lighter versions, and a GLB there and back.
A piece's own rules (ramps, gaps, clearances) are in the check.py of its folder, which calls run()."""
import bpy,os,sys,tempfile
import numpy as np
from math import *
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
PIECES=os.path.dirname(os.path.abspath(__file__));bad=[]
MATERIALS={'Concrete • wet','Dam enamel','Rusty steel','Soaked timber','Signal lamp','Autumn leaves'}
def ok(what,good,value=''):
 print('ok ' if good else 'BAD',what,value)
 if not good:bad.append(what)
def shape(o):me=o.data;me.calc_loop_triangles();return np.array([v.co[:] for v in me.vertices]),np.array([t.vertices[:] for t in me.loop_triangles])
def tree(P,T):return BVHTree.FromPolygons([tuple(p) for p in P],[tuple(map(int,t)) for t in T])
def wrong_side(P,T,n=60000,below=False):
 """Share of looks from outside, and from about a car's height, that see the back of a face first."""
 t=tree(P,T);r=np.random.default_rng(1);lo,hi=P.min(0),P.max(0);c,R=(lo+hi)/2,np.linalg.norm(hi-lo);w=h=0
 for _ in range(n):
  d=r.normal(size=3);d/=np.linalg.norm(d)
  if d[2]<0 and not below:d[2]*=-1
  a=c+d*R;b=lo+(hi-lo)*r.random(3);v=V(b-a).normalized();q=t.ray_cast(V(a),v)
  if q[0] is not None and (below or a[2]>.1 and q[0].z>.02):h+=1;w+=q[1].dot(v)>1e-4
 return w/max(h,1)
def run(folder,file,models,solids,below=(),origin=None):
 """models: {name: (most triangles, size W x L x H)}, solids: names. below: names of the models you can also see from underneath.
 Returns {name: (points, triangles)}."""
 path=os.path.join(PIECES,folder,file);bpy.ops.wm.open_mainfile(filepath=path+'.blend');O=bpy.data.objects;names=list(models)+solids
 ok('objects',sorted(o.name for o in O)==sorted(names),sorted(o.name for o in O));ok('origins at 0, no turn, no scale',all(o.matrix_world.is_identity for o in O));S={o.name:shape(o) for o in O};full={}
 for n,(most,size) in models.items():
  P,T=S[n];full[n]=len(T);ok(n+': at most %d triangles'%most,len(T)<=most,len(T));d=np.ptp(P,axis=0);top=P[:,2].max();print('    size %.2f x %.2f x %.2f, from %.2f to %.2f'%(*d,P[:,2].min(),top));ok(n+': size',all(a<=b*1.06+.05 for a,b in zip((d[0],d[1],top if origin is None else d[2]),size)))
 for n in solids:P,T=S[n];ok(n+': under 300 triangles',len(T)<300,len(T));ok(n+': marked solid',O[n]['solid']==1)
 for o in O:
  a=o.data.color_attributes.get('Dye');ok(o.name+': Dye in the points, materials of the map',a is not None and a.domain=='POINT' and {m.name for m in o.data.materials}<=MATERIALS,[m.name for m in o.data.materials]);w=wrong_side(*S[o.name],20000,o.name in below);ok(o.name+': front faces look out',w<.004,round(w,5))
 ok('no pictures, no fonts',not [i for i in bpy.data.images if i.type!='RENDER_RESULT'] and not [f for f in bpy.data.fonts if f.filepath!='<builtin>'])
 q=os.path.join(tempfile.mkdtemp(),'q.glb');bpy.ops.export_scene.gltf(filepath=q,export_apply=True,use_renderable=False);bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=q);back={o.name:o for o in bpy.data.objects if o.type=='MESH'}
 ok('GLB there and back',all(n in back and abs(len(shape(back[n])[1])-len(S[n][1]))<=.001*len(S[n][1]) and len(back[n].data.color_attributes)>0 for n in names))
 bpy.ops.wm.open_mainfile(filepath=path+'-lods.blend')
 for n in models:
  k=[len(shape(bpy.data.objects['%s_LOD%d'%(n,i)])[1])/full[n] for i in (1,2,3)];ok(n+': lighter versions about a half, a fifth, a twentieth',.35<k[0]<.66 and .1<k[1]<.3 and k[2]<.11,[round(x,3) for x in k])
 return S
def done():
 print('FAILED' if bad else 'ALL GOOD',bad)
 if bad:sys.exit(1)
