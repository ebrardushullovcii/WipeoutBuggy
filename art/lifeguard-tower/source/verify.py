"""Opens the finished files again and compares them with parts.json.   sh run.sh "whistler verify" verify.py blend|glb|lod1|lod2|collision"""
import bpy,sys,os,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.dont_write_bytecode=True
from mathutils import Matrix,Quaternion,Vector as V
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));what=sys.argv[-1];J=json.load(open(D+'/parts.json'));bad=0
def check(ok,t):
 global bad;bad+=not ok;print('OUT','ok  ' if ok else 'FAIL',what,t)
if what=='blend':bpy.ops.wm.open_mainfile(filepath=D+'/lifeguard-tower.blend');ext=''
else:
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=D+'/lifeguard-tower'+('' if what=='glb' else '-'+what)+'.glb');ext={'lod1':'_LOD1','lod2':'_LOD2'}.get(what,'')
O={o.name:o for o in bpy.data.objects if o.type=='MESH'};T=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons)
def world(o):
 r=o.rotation_quaternion if o.rotation_mode=='QUATERNION' else o.rotation_euler.to_quaternion();m=Matrix.LocRotScale(o.location,r,o.scale);return world(o.parent)@o.matrix_parent_inverse@m if o.parent else m
if what=='collision':
 import bmesh
 names=set(J['collision']);check(names<=set(O),'all %d shapes are there'%len(names))
 for n in names:
  b=bmesh.new();b.from_mesh(O[n].data);bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-4);op=sum(len(e.link_faces)!=2 for e in b.edges);sharp=0
  check(op==0,n+': closed, %d triangles'%T(O[n]));b.free()
else:
 P=J['parts'];miss=[n for n in P if n+ext not in O];check(not miss,'%d parts %s'%(len(P),miss[:4]))
 off=[n for n,p in P.items() if (world(O[n+ext]).translation-V(p['pivot_on_the_tower'])).length>.003];check(not off,'pivots match '+str(off[:5]))
 q=[n for n,p in P.items() if world(O[n+ext]).to_quaternion().rotation_difference(Quaternion(p['rotation_wxyz'])).angle>.01 and world(O[n+ext]).to_quaternion().rotation_difference(-Quaternion(p['rotation_wxyz'])).angle>.01];check(not q,'rest rotations match '+str(q[:5]))
 check(all((O[n+ext].parent.name if O[n+ext].parent else None)==(p['parent']+ext if p['parent'] else None) for n,p in P.items()),'parents match')
 k={'':0,'_LOD1':1,'_LOD2':2}[ext];mx=0
 for m,v in J['visible'].items():
  t=sum(T(O[n+ext]) for n in v);mx=max(mx,t);
  if abs(t-J['triangles'][m][k])>.02*t:                       # importing drops triangles that shrank to nothing
   check(False,'triangles of '+m)
 b=sum(T(O[n+ext]) for n in J['visible']['0,0']);check(b<=[50500,22000,9500][k] and mx<=[90000,40000,16000][k],'base %d, heaviest mix %d triangles'%(b,mx))
 im=[i for i in bpy.data.images if i.size[0]];check(len(im)==2 and all(i.packed_file for i in im),'textures packed: '+', '.join('%s %d'%(i.name,i.size[0]) for i in im))
 if what=='blend':check(all(max(abs(c-1) for c in o.scale)<1e-4 for o in O.values()),'every scale is 1')
print('OUT',what,'ALL GOOD' if not bad else '%d PROBLEMS'%bad);sys.exit(bad>0)
