import bpy,os,sys,struct,json
from pathlib import Path
from mathutils import Vector
d=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(d/'source'))
from tiers import *
def info():
 data={}
 for o in bpy.context.scene.objects:
  tri=len(o.data.loop_triangles) if o.type=='MESH' else 0
  data[o.name]=(o.parent.name if o.parent else None,tri,Vector(o.matrix_world.translation),o['module'])
  if tri:
   assert len(o.data.uv_layers) and not o.data.validate(verbose=False)
 return data
def counts(items):
 for f,p in mixes:
  objects=[v for v in items.values() if v[-1] in parts(f,p)]
  assert {v[-1] for v in objects}==parts(f,p)
  assert sum(v[1] for v in objects)<90000
name='water-cannon-upgrades'
bpy.ops.wm.open_mainfile(filepath=str(d/(name+'.blend')))
for o in bpy.context.scene.objects:
 assert o.hide_viewport==(not visible(o,0,0))
 o.hide_viewport=False
bpy.context.view_layer.update()
original=info();counts(original)
assert all(im.packed_file for im in bpy.data.images if im.type=='IMAGE')
script=bpy.data.texts['show_tier.py'].as_string()
for f,p in mixes:
 exec(script.replace('FLOOD = 6',f'FLOOD = {f}').replace('PRESSURE = 0',f'PRESSURE = {p}'),{})
 active=[o for o in bpy.context.scene.objects if not o.hide_viewport]
 assert all(o.hide_viewport==o.hide_render and visible(o,f,p)==(o in active) for o in bpy.context.scene.objects)
 assert all(o.parent is None or o.parent in active for o in active)
 mn=Vector((100,100,100));mx=-mn
 for o in active:
  if o.type=='MESH':
   for v in o.bound_box:
    q=o.matrix_world@Vector(v)
    for i in range(3):mn[i]=min(mn[i],q[i]);mx[i]=max(mx[i],q[i])
 assert abs(mn.z)<.0001
 print('VERIFIED',f,p,sum(original[o.name][1] for o in active),tuple(round(v,3) for v in mx-mn))
with (d/(name+'.glb')).open('rb') as g:
 g.seek(12);n,t=struct.unpack('<II',g.read(8));j=json.loads(g.read(n))
 assert len(j['images'])==2 and all('bufferView' in im for im in j['images'])
 print('Packed GLB',len(j['nodes']),len(j['meshes']),len(j['materials']))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(d/(name+'.glb')))
loaded=info()
assert set(loaded)==set(original),(set(original)-set(loaded),set(loaded)-set(original))
for k,(par,tri,loc,tag) in original.items():
 p,t,v,m=loaded[k]
 assert (par,tri,tag)==(p,t,m) and (loc-v).length<.0001,(k,original[k],loaded[k])
counts(loaded)
print('Round trip passed for all parts and all 33 builds')
# Compare the three untouched stock meshes directly against the approved file.
bpy.ops.wm.open_mainfile(filepath=str(d/(name+'.blend')))
approved=d.parent/'water-cannon'/'water-cannon.blend'
with bpy.data.libraries.load(str(approved),link=False) as (src,dst):
 dst.objects=src.objects
for orig in dst.objects:
 stock=bpy.context.scene.objects[orig.name.rsplit('.',1)[0]]
 a,b=orig.data,stock.data
 assert len(a.vertices)==len(b.vertices)
 assert all(x.co==y.co for x,y in zip(a.vertices,b.vertices))
 assert len(a.polygons)==len(b.polygons)
 assert all(x.vertices[:]==y.vertices[:] for x,y in zip(a.polygons,b.polygons))
 assert all(x.uv==y.uv for x,y in zip(a.uv_layers[0].data,b.uv_layers[0].data))
print('Stock positions, polygons and UVs match approved meshes')
