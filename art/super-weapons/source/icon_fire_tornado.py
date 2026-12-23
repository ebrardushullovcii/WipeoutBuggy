f=still('FireTornado_Mesh','FireTornado_Loop',8,I4);bm=bmesh.new();bm.from_mesh(f.data)
for v in bm.verts:v.co.z=(v.co.z*.55 if v.co.z<4.7 else 2.585+(v.co.z-4.7)*1.06)
bm.to_mesh(f.data);bm.free();obs=[f];az,el=6,5
