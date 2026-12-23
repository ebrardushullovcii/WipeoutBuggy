import bpy,sys
f=sys.argv[-1];bpy.ops.wm.open_mainfile(filepath=f,load_ui=False)
for o in bpy.data.objects:
 if o.type=='MESH':o.data.calc_loop_triangles();print('OUT',o.name,len(o.data.loop_triangles),[m.name for m in o.data.materials][:4],'hidden' if o.hide_render else '')
print('OUT clips',[t.name for o in bpy.data.objects if o.type=='ARMATURE' and o.animation_data for t in o.animation_data.nla_tracks])
