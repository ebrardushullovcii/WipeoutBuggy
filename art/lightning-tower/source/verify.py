# reopens the delivered files and checks them. blender -b -P verify.py
import bpy,os,sys,json,struct
from mathutils import Matrix
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.dont_write_bytecode=True
from tiers import *
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));ok=True
def check(c,m):
 global ok;ok&=bool(c);print('ok  ' if c else 'FAIL',m)
def T(o):return sum(len(p.vertices)-2 for p in o.data.polygons)
def world(o):   # hidden parts are not evaluated on load, so walk the parents
 m=Matrix.LocRotScale(o.location,o.rotation_euler if o.rotation_mode!='QUATERNION' else o.rotation_quaternion,o.scale)
 return world(o.parent)@o.matrix_parent_inverse@m if o.parent else m
names=[n for n,_,_ in PARTS]
def scene(tag):
 O={o.name:o for o in bpy.data.objects if o.type=='MESH'}
 check(set(names)==set(O),f'{tag}: {len(O)} parts match the table {set(names)^set(O)}')
 check(all(max(abs(v-1) for v in o.scale)<1e-4 for o in O.values()),tag+': every scale is 1')
 tr={(s,o):sum(T(O[n]) for n in visible(s,o)) for s in range(7) for o in range(7) if legal(s,o)}
 check(tr[0,0]<=50000,f'{tag}: base {tr[0,0]} triangles');k=max(tr,key=tr.get);check(tr[k]<=90000,f'{tag}: heaviest combination S{k[0]} O{k[1]} {tr[k]} triangles')
 b=O['LW_Body'];check(b.matrix_world.translation.length<1e-4 and abs(min((b.matrix_world@v.co).z for v in b.data.vertices))<.01,tag+': root at the origin, resting on the ground')
 im=[i for i in bpy.data.images if i.size[0]];check(len(im)==2 and all(i.packed_file for i in im),f'{tag}: textures packed {[(i.name,tuple(i.size)) for i in im]}')
 print('    materials',[m.name for m in bpy.data.materials if m.users]);return {n:tuple(round(x,3) for x in world(o).translation) for n,o in O.items()},tr
bpy.ops.wm.open_mainfile(filepath=D+'/lightning-tower.blend');a,tr=scene('blend')
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=D+'/lightning-tower.glb');b,_=scene('glb')
off={n:(a[n],b[n]) for n in a if max(abs(x-y) for x,y in zip(a[n],b[n]))>=.002}
if off:print(off)
check(not off,'pivots identical in both files')
f=open(D+'/lightning-tower.glb','rb');f.seek(12);n,_=struct.unpack('<II',f.read(8));j=json.loads(f.read(n))
for m in j['materials']:print('    ',m['name'],'double sided' if m.get('doubleSided') else 'single sided',m.get('alphaMode','OPAQUE'),'base tex' if 'baseColorTexture' in m['pbrMetallicRoughness'] else '-','emissive tex' if 'emissiveTexture' in m else '-')
os.makedirs('work',exist_ok=True);json.dump({'pivots':a,'tris':{f'{s},{o}':v for (s,o),v in tr.items()}},open('work/facts.json','w'))
print('ALL GOOD' if ok else 'PROBLEMS');sys.exit(not ok)
