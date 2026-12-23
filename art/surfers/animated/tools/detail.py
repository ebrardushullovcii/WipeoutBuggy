import bpy,bmesh
from distance import shells

def levels(body,name,big):
    for i in (1,2,3):
        o=body.copy()
        o.name=name+'_LOD'+str(i)
        bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.objects.active=o
        bpy.ops.object.select_all(action='DESELECT')
        o.select_set(True)
        if i==1:
            o.data=body.data.copy()
            simplify(o,big)
        else:
            rest={b.name:b.head_local[:] for b in body.parent.data.bones}
            points,weights,faces,materials,uv=shells(big,rest,i==2)
            mesh=bpy.data.meshes.new(o.name)
            mesh.from_pydata(points,[],faces)
            mesh.update()
            slots=list(dict.fromkeys(materials))
            for slot in slots:mesh.materials.append(bpy.data.materials[slot])
            mesh.polygons.foreach_set('material_index',[slots.index(m) for m in materials])
            mesh.polygons.foreach_set('use_smooth',[True]*len(faces))
            mesh.uv_layers.new(name='Surf').data.foreach_set('uv',[x for pair in uv for x in pair])
            o.data=mesh
            for idx,w in enumerate(weights):
                for bone,influence in (w if isinstance(w,dict) else {w:1}).items():
                    group=o.vertex_groups.get(bone) or o.vertex_groups.new(name=bone)
                    group.add([idx],influence,'REPLACE')
        print(o.name,len(o.data.loop_triangles),flush=True)
        o.hide_set(True)
        o.hide_render=True

def simplify(o,big):
    bm=bmesh.new()
    bm.from_mesh(o.data)
    # Cull small disconnected ornaments before collapsing edges.
    seen=set()
    discard=[]
    for v in bm.verts:
        if v in seen:continue
        part=[v]
        seen.add(v)
        for a in part:
            for e in a.link_edges:
                w=e.other_vert(a)
                if w not in seen:
                    part.append(w)
                    seen.add(w)
        size=max(max(p)-min(p) for p in zip(*(x.co for x in part)))
        mat=o.data.materials[next(iter(v.link_faces)).material_index].name
        if mat in ('Lagoon iris','Porcelain','Brow','Freckles','Riptide • wax'):continue
        if size<(.093 if big else .052):discard.extend(part)
    bmesh.ops.delete(bm,geom=discard,context='VERTS')
    bm.to_mesh(o.data)
    bm.free()
    dec=o.modifiers.new('Distance','DECIMATE')
    bpy.ops.object.modifier_move_to_index(modifier=dec.name,index=0)
    dec.ratio=min(1,4000/len(o.data.loop_triangles))
    dec.use_collapse_triangulate=True
    bpy.ops.object.modifier_apply(modifier=dec.name)
    # Edge collapse can leave coincident faces in the thin wrist-guard trim.
    o.data.validate()
    bpy.ops.object.vertex_group_normalize_all(lock_active=False)
