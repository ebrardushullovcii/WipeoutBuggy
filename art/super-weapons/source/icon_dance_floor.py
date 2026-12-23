# upside down on his record, in the middle of the spin
f=still('MegaBass_Mesh','Bass_Drop',63,I4);src=O['MegaBass_Mesh'];gn=[g.name for g in src.vertex_groups];bm=bmesh.new();bm.from_mesh(f.data);bm.verts.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[bm.verts[v.index] for v in src.data.vertices if gn[max(v.groups,key=lambda a:a.weight).group]=='eq_3'],context='VERTS');
for v in bm.verts:v.co.z=max(v.co.z,-.12)     # a thin record, not a cake
bm.to_mesh(f.data);bm.free();obs=[f]
az,el=58,16
