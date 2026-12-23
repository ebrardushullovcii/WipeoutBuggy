"""Open an animated master and pack the approved atlases into its game GLB."""
import bpy, json, sys
from pathlib import Path
folder=Path(__file__).resolve().parents[1]
name=sys.argv[-1]
assert name in ('surfer','tower-breaker')
bpy.ops.wm.open_mainfile(filepath=str(folder/(name+'.blend')))
maps=folder.parent/'source'/'maps'
uv=json.loads((maps/(name+'-uv.json')).read_text())
mat=bpy.data.materials.new(name+' | Coast PBR')
mat.use_nodes=True
mat.use_backface_culling=True
nt=mat.node_tree
shader=nt.nodes.get('Principled BSDF')
def texture(kind):
    n=nt.nodes.new('ShaderNodeTexImage')
    n.image=bpy.data.images.load(str(maps/(name+'-'+kind+'.png')))
    return n
base=texture('base')
orm=texture('orm')
orm.image.colorspace_settings.name='Non-Color'
split=nt.nodes.new('ShaderNodeSeparateColor')
nt.links.new(base.outputs[0],shader.inputs[0])
nt.links.new(orm.outputs[0],split.inputs[0])
nt.links.new(split.outputs[1],shader.inputs['Roughness'])
nt.links.new(split.outputs[2],shader.inputs['Metallic'])
for o in bpy.context.scene.objects:
    if o.type!='MESH':continue
    o.hide_set(False)
    o.hide_render=False
    m=o.data
    for p in m.polygons:
        x,y,w,h=uv[m.materials[p.material_index].name]
        for j in p.loop_indices:
            t=m.uv_layers.active.data[j]
            u,v=t.uv
            t.uv=(x+w*u,y+h*v)
        p.material_index=0
    m.materials.clear()
    m.materials.append(mat)
    assert not m.validate(verbose=True)
    print(o.name,len(m.loop_triangles))
bpy.ops.export_scene.gltf(filepath=str(folder/(name+'.glb')),export_format='GLB',
    export_animations=True,export_skins=True,export_animation_mode='ACTIONS',
    export_frame_range=False,export_force_sampling=True,export_rest_position_armature=True,
    export_optimize_animation_size=False,export_anim_slide_to_zero=True,
    export_anim_single_armature=True)
