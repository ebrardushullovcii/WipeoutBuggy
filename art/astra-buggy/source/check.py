import bpy,os,struct,json
from mathutils import Vector,Quaternion
from math import pi
from mathutils.bvhtree import BVHTree
f=open('buggy.glb','rb');magic,ver,size,n,t=struct.unpack('<4sIIII',f.read(20));j=json.loads(f.read(n))
assert magic==b'glTF' and ver==2 and size==os.path.getsize('buggy.glb')
print('EMBEDDED',len(j['images']),all('bufferView' in i for i in j['images']))
print('NORMALS',sum('normalTexture' in i for i in j['materials']),'MR',sum('metallicRoughnessTexture' in i['pbrMetallicRoughness'] for i in j['materials']))
print('TRIANGLES',sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives']))
print('IMAGES', [i.name for i in bpy.data.images if i.type=='IMAGE' and not i.packed_file])
print('PACKED',sum(bool(i.packed_file) for i in bpy.data.images))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath('buggy.glb'))
obs=list(bpy.context.scene.objects)
assert len(obs)==16
vs=[o.matrix_world@v.co for o in obs for v in o.data.vertices]
print('SIZE',[(round(min(l),4),round(max(l),4)) for l in zip(*vs)])
print('FACES',sum(len(o.data.polygons) for o in obs))
for o in obs:
 if 'Wheel' in o.name:
  print('PIVOT',o.name,tuple(round(c,4) for c in o.location),[round(k,4) for k in o.dimensions])
  assert (o.location-bpy.data.objects['Caliper_'+o.name[-2:]].location).length<.00001
  assert abs(abs(o.location.x)-.988)<.0001 and o.rotation_euler.to_matrix().is_identity
  print('RAD',round(max((v.co.y**2+v.co.z**2)**.5 for v in o.data.vertices),5))
print('IMPORT OK')
