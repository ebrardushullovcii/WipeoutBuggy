# Flo in a round scoop of her wave
w=still('FloWave_Water','Flo_StadiumWave',12,I4);f=still('FloWave_Flo','Flo_StadiumWave',12,I4)
bm=bmesh.new();bm.from_mesh(w.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if abs(v.co.x)>7 or v.co.y>1.6 or v.co.z<-.4],context='VERTS')
for _ in range(3):bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.25],cuts=1,use_grid_fill=True)
q=lambda v:(abs(v.co.x)/4.5)**2.4+(abs(min(0,v.co.z-3.0))/2.6)**2.4
bmesh.ops.delete(bm,geom=[v for v in bm.verts if q(v)>1.4],context='VERTS')
for v in bm.verts:      # pull the rest onto the round edge
 k=q(v)
 if k>1:k=k**(-1/2.4);v.co.x*=k;v.co.z=3+(v.co.z-3)*k if v.co.z<3 else v.co.z
bm.to_mesh(w.data);bm.free();obs=[w,f];az,el=8,12
