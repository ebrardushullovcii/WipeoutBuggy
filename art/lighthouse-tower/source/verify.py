# Reopens the finished files and checks them. blender -b -P verify.py
import bpy,os,sys,json
from math import degrees
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);sys.dont_write_bytecode=True
import tiers
D=os.path.dirname(HERE);J=json.load(open(D+'/parts.json',encoding='utf8'));ok=True
def check(c,m):
 global ok;ok&=bool(c);print('ok  ' if c else 'FAIL',m)
def scene(tag,k,tex):
 bpy.context.view_layer.update();O={o.name:o for o in bpy.data.objects if o.type in('MESH','EMPTY')};want=set(J['parts']);check(set(O)==want,f'{tag}: {len(O)} parts and pivots match the table {sorted(set(O)^want)[:6]}')
 def world(o):
  from mathutils import Matrix
  m=Matrix.LocRotScale(o.location,o.rotation_quaternion if o.rotation_mode=='QUATERNION' else o.rotation_euler,o.scale);return world(o.parent)@o.matrix_parent_inverse@m if o.parent else m
 off=[n for n,p in J['parts'].items() if max(abs(a-b) for a,b in zip(world(O[n]).translation,p['pivot']))>.002];check(not off,f'{tag}: pivots in place {off[:5]}')
 turned=lambda o:[round(degrees(a),1) for a in (o.rotation_quaternion.to_euler() if o.rotation_mode=='QUATERNION' else o.rotation_euler)];check(all(max(abs(a-b) for a,b in zip(turned(O[n]),p['tilt']))<.2 for n,p in J['parts'].items()),tag+': rings keep their tilt')
 check(all((O[n].parent.name if O[n].parent else None)==p['parent'] for n,p in J['parts'].items()),tag+': parents match');check(all(max(abs(v-1) for v in o.scale)<1e-4 for o in O.values()),tag+': every scale is 1')
 T={n:sum(len(p.vertices)-2 for p in o.data.polygons) if o.type=='MESH' else 0 for n,o in O.items()};t={m:sum(T[n] for n in tiers.visible(*m)) for m in tiers.MIXES};h=max(t,key=t.get);print('    base',t[0,0],'heaviest S%d L%d'%h,t[h])
 if k==0:check(t[0,0]<=50000 and t[h]<=90000,tag+': triangle budget')
 im=[i for i in bpy.data.images if i.size[0]];print('    pictures',[(i.name,*i.size,bool(i.packed_file)) for i in im],'materials',sorted(m.name for m in bpy.data.materials if m.users))
 if tex:check(sorted(i.size[0] for i in im)==[2048,4096] and all(i.packed_file for i in im),tag+': one color map and one roughness/metal map, packed')
 bad=[n for n,o in O.items() if o.type=='MESH' and any(p.area<1e-9 for p in o.data.polygons)] if k==0 else [];print('    parts with empty faces:',bad)
bpy.ops.wm.open_mainfile(filepath=D+'/lighthouse-tower.blend');scene('blend',0,True);seen={o.name for o in bpy.data.objects if o.type=='MESH' and not o.hide_render};check(seen==set(tiers.visible(0,0)),'blend opens on the base tower')
for f,k in(('lighthouse-tower',0),('lighthouse-tower-lod1',1),('lighthouse-tower-lod2',2)):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f'{D}/{f}.glb');scene(f+'.glb',k,k==0)
print('ALL GOOD' if ok else 'PROBLEMS');sys.exit(not ok)
