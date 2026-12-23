import os,json,bpy
N='tower-breaker' if int(os.getenv('BIG',0)) else 'surfer'
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(N+'.blend'))
s=bpy.context.scene;s.frame_set(1)
assert all(i.packed_file for i in bpy.data.images if i.source=='FILE')
uv=json.load(open('source/maps/'+N+'-uv.json'))
mat=bpy.data.materials.new(N+' | Coast PBR');mat.use_nodes=True;mat.use_backface_culling=True;nt=mat.node_tree
node=nt.nodes.get('Principled BSDF')
def texture(name,y):
 t=nt.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.abspath('source/maps/'+N+'-'+name+'.png'));t.location=(-800,y);return t
base=texture('base',320);orm=texture('orm',-180);orm.image.colorspace_settings.name='Non-Color'
sep=nt.nodes.new('ShaderNodeSeparateColor');sep.location=(-410,-200)
nt.links.new(base.outputs[0],node.inputs[0]);nt.links.new(orm.outputs[0],sep.inputs[0]);nt.links.new(sep.outputs[1],node.inputs['Roughness']);nt.links.new(sep.outputs[2],node.inputs['Metallic'])
for o in s.objects:
 if o.type!='MESH':continue
 m=o.data
 for p in m.polygons:
  x,y,w,h=uv[m.materials[p.material_index].name]
  for j in p.loop_indices:
   t=m.uv_layers.active.data[j];u,v=t.uv;t.uv=(x+w*u,y+h*v)
  p.material_index=0
 m.materials.clear();m.materials.append(mat)
 print(o.name,len(m.loop_triangles),min(sum(g.weight for g in v.groups) for v in m.vertices),max(len(v.groups) for v in m.vertices))
 assert not m.validate(verbose=True)
bpy.ops.export_scene.gltf(filepath=os.path.abspath(N+'.glb'),export_format='GLB',export_animations=True,export_skins=True,export_animation_mode='ACTIVE_ACTIONS',export_frame_range=True,export_force_sampling=True,export_rest_position_armature=True)
