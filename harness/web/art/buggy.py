"""The hero buggy for the page, with small pictures. python buggy.py <buggy.blend> <out folder>"""
import bpy, os, sys
src, out = sys.argv[1:3]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src)); os.makedirs(out, exist_ok=True)
keep = [o for o in bpy.data.collections['HERO BUGGY'].all_objects if o.type == 'MESH']
for m in bpy.data.materials:
    if not m.node_tree: continue
    for l in list(m.node_tree.links):
        if l.to_node.type == 'BSDF_PRINCIPLED' and l.to_socket.name in ('Normal', 'Metallic', 'Roughness'): m.node_tree.links.remove(l)
    for n in m.node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED': n.inputs['Metallic'].default_value *= .4
for i in bpy.data.images:
    if max(i.size) > 256: k = 256 / max(i.size); i.scale(max(1, int(i.size[0] * k)), max(1, int(i.size[1] * k)))
bpy.ops.object.select_all(action='DESELECT')
for o in keep:
    o.hide_set(False); o.hide_viewport = False; o.select_set(True); d = o.modifiers.new('Less', 'DECIMATE'); d.ratio = .45
bpy.ops.export_scene.gltf(filepath=os.path.join(os.path.abspath(out), 'buggy.glb'), use_selection=True, export_apply=True, export_animations=False, export_image_format='JPEG', export_yup=True)
