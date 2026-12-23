import os,struct,bpy,json
from mathutils import Vector
g=open('../water-cannon.glb','rb')
g.seek(12);n,t=struct.unpack('<II',g.read(8));j=json.loads(g.read(n))
print('glb textures',j['images'],j['materials'])
print('triangles',sum(j['accessors'][p['indices']]['count']//3 for m in j['meshes'] for p in m['primitives']))
print(j['nodes'])
def info():
 for o in bpy.context.scene.objects:
  print(o.name,o.parent.name if o.parent else None,tuple(round(x,4) for x in o.matrix_world.translation),tuple(round(x,4) for x in o.dimensions),len(o.data.loop_triangles) if o.type=='MESH' else '')
 print([(i.name,tuple(i.size),bool(i.packed_file)) for i in bpy.data.images if i.type=='IMAGE'])
info()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.abspath('../water-cannon.glb'))
info()
