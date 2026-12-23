bpy.context.view_layer.update()
for f,p in mixes:
 ob=[o for o in s.objects if visible(o,f,p) and o.type=='MESH']
 print('mix',f,p,sum(len(o.data.loop_triangles) for o in ob),round(max((o.matrix_world@V(c)).z for o in ob for c in o.bound_box),2))
