f=still('MegaBass_Mesh','Bass_Drop',46,I4);src=O['MegaBass_Mesh'];gn=[g.name for g in src.vertex_groups];bm=bmesh.new();bm.from_mesh(f.data);bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[bm.verts[v.index] for v in src.data.vertices if gn[max(v.groups,key=lambda a:a.weight).group].startswith('eq')],context='VERTS');bm.to_mesh(f.data);bm.free();obs=[f]
# four tiles of the floor under him
for i,(x,y) in enumerate(((-1.35,-1.35),(1.35,-1.35),(-1.35,1.35),(1.35,1.35))):
 t=D.objects.new('t',O['DanceTile_%d'%(1+(0,3,2,1)[i])].data);S.collection.objects.link(t);t.matrix_world=T((x*1.05,y*1.05,-.1));obs.append(t)
az,el=42,20
