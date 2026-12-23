# stockier than the real one, without boxers and with only two riders, so the face still reads at 64 pixels
src=O['Sharknado_Mesh'];gn=[g.name for g in src.vertex_groups];F_=12;f=still('Sharknado_Mesh','Sharknado_Loop',F_,I4);keep=('seat_4','tail_4','jaw','seat_1','tail_1');S.frame_set(12);drop=set()
for v in src.data.vertices:
 n=gn[max(v.groups,key=lambda a:a.weight).group]
 if (n[:4] in('seat','tail') or n=='jaw') and n not in keep:drop.add(v.index)
bm=bmesh.new();bm.from_mesh(f.data);bm.verts.ensure_lookup_table()
for q,ns in((.66,('seat_4','tail_4','jaw')),(.80,('seat_1','tail_1'))):   # shorter ropes
 g={i for i,v in enumerate(src.data.vertices) if gn[max(v.groups,key=lambda a:a.weight).group] in ns};h=max((bm.verts[i].co for i in g),key=lambda c:c.z).copy()
 for i in g:
  c=bm.verts[i].co;c_=c-h;c.xyz=h+c_*q*1.0
bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index in drop or v.co.z<4.2],context='VERTS');bmesh.ops.scale(bm,vec=(.94,.94,.80),verts=[v for v in bm.verts if v.co.z>10.6],space=Matrix.Translation((0,0,-10.6)));bm.to_mesh(f.data);bm.free();obs=[f];az,el=0,4
