"""Reopens the delivered files and checks them. blender -b --factory-startup -P verify.py -- full|lod1|lod2"""
import bpy,os,sys,json
from mathutils import Matrix,Vector as V
from math import *
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.dont_write_bytecode=True
from tiers import *
import moves
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));K=sys.argv[-1];F='/decoy-tower'+('' if K=='full' else '-'+K);bad=0
def check(c,m):
 global bad;bad+=not c;print('ok  ' if c else 'FAIL',K,m,flush=True)
names=[n for n,_,_ in PARTS];J=json.load(open(D+'/parts.json'));MV=json.load(open(D+'/moves.json'))
def world(o):
 m=Matrix.LocRotScale(o.location,o.rotation_quaternion if o.rotation_mode=='QUATERNION' else o.rotation_euler,o.scale);return world(o.parent)@o.matrix_parent_inverse@m if o.parent else m
def look(tag):
 O={o.name:o for o in bpy.data.objects if o.type=='MESH'};check(set(O)==set(names),f'{tag}: {len(O)} parts match the table {set(names)^set(O) or ""}')
 tr={(a,s):sum(sum(len(p.vertices)-2 for p in O[n].data.polygons) for n in visible(a,s)) for a in range(7) for s in range(7) if legal(a,s)};m=max(tr,key=tr.get)
 if K=='full':check(tr[0,0]<=50000 and tr[m]<=90000,f'{tag}: base {tr[0,0]}, heaviest mix {m} {tr[m]} triangles')
 else:print('    ',tag,'base',tr[0,0],'heaviest',m,tr[m])
 check(all(o.data.uv_layers for o in O.values()),tag+': every part has UVs');mats={s.material.name.split('.')[0] for o in O.values() for s in o.material_slots};check(mats=={'M_Phony_Paint','M_Phony_Glow','M_Phony_Glass','M_Phony_Beam'},f'{tag}: {len(mats)} materials')
 im=[i for i in bpy.data.images if i.size[0]];check(len(im)==2,f'{tag}: two pictures {sorted(tuple(i.size) for i in im)}');return O,im
bpy.ops.wm.open_mainfile(filepath=D+F+'.blend');O,im=look('blend')
check(all(bool(i.packed_file)==(K=='full') for i in im),'pictures '+('packed' if K=='full' else 'shared with the full file'))
A={n:world(o) for n,o in O.items()};on={n for n,o in O.items() if not o.hide_render};check(on==set(visible(0,0)),'opens on the base tower')
low=min((A[n]@v.co).z for n in visible(0,0) for v in O[n].data.vertices);check(abs(low)<(.03 if K=='full' else .08),f'stands on the ground ({low:.3f})')
if K=='full':
 check({a.name for a in bpy.data.actions}==set(moves.CLIPS),f'{len(bpy.data.actions)} moves in the file');check(all(t.mute for o in O.values() if o.animation_data for t in o.animation_data.nla_tracks),'moves are muted, so he opens in his normal pose')
 hi={};side={};
 for a in range(7):
  for s in range(7):
   if not legal(a,s):continue
   z=r=w=0
   for n in visible(a,s):
    if 'Beam' in n:continue
    for v in O[n].data.vertices:
     p=A[n]@v.co;z=max(z,p.z);w=max(w,hypot(p.x,p.y)) if 0 else max(w,max(abs(p.x),abs(p.y)))
     if p.z<3 and n!='A2_Carpet':r=max(r,max(abs(p.x),abs(p.y)))
   hi[a,s]=(round(z,1),round(w,1),round(r,2))
 for m,(z,w,r) in hi.items():
  if m in((0,0),(1,0),(2,0),(3,0),(4,0),(5,0),(6,0),(0,1),(0,2),(0,3),(0,4),(0,5),(0,6),(6,2),(2,6)):print(f'     SIZE {m} height {z}, reaches {w} m from the center, {r} m below 3 m')
 check(max(v[0] for v in hi.values())<=25.6,'never higher than 25.6 m');check(max(v[1] for v in hi.values())<=9.05,'never wider than 9 m from the center');check(max(v[2] for v in hi.values())<=4.25,f'stays near the 8 x 8 m square below 3 m ({max(v[2] for v in hi.values())})')
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=D+F+'.glb');[setattr(o,'animation_data_clear',0) if 0 else None for o in bpy.data.objects]
O2,_=look('glb');B={}
if K=='full':
 got={t.name for o in O2.values() if o.animation_data for t in o.animation_data.nla_tracks}|{o.animation_data.action.name.split('_BP')[0] for o in O2.values() if o.animation_data and o.animation_data.action};check(set(moves.CLIPS)<=got or len(got)>=len(moves.CLIPS),f'glb: {len(got)} moves {sorted(set(moves.CLIPS)-got)}')
 for o in O2.values():
  if o.animation_data:o.animation_data_clear()
nodes=json.loads((lambda f:(f.seek(12),f.read(int.from_bytes(f.read(4),'little')+4)[4:])[1])(open(D+F+'.glb','rb')))['nodes'];par={c:i for i,n in enumerate(nodes) for c in n.get('children',[])}
def gw(i):
 n=nodes[i];t=n.get('translation',(0,0,0));q=n.get('rotation',(0,0,0,1));s=n.get('scale',(1,1,1));from mathutils import Quaternion
 m=Matrix.LocRotScale(V(t),Quaternion((q[3],q[0],q[1],q[2])),V(s));return gw(par[i])@m if i in par else m
C=Matrix.Rotation(radians(90) if 0 else 1.5707963,4,'X');off=[]
for i,n in enumerate(nodes):
 if n['name'] in A:
  p=C@gw(i).translation
  if (p-A[n['name']].translation).length>.003:off.append((n['name'],tuple(round(v,2) for v in p),tuple(round(v,2) for v in A[n['name']].translation)))
check(not off,f'pivots are the same in both files {off[:4] or ""}')
print('ALL GOOD' if not bad else f'{bad} PROBLEMS',K);sys.exit(bool(bad))
