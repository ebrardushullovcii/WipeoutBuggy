# bigger head and a shorter neck than the real one, tutu tipped towards the viewer, so face and saws still read at 64 pixels
src = O['SawBallerina_Mesh']; gn = [g.name for g in src.vertex_groups]; f = still('SawBallerina_Mesh', 'Ballerina_Pirouette', 1, I4); dom = [gn[max(v.groups, key=lambda a: a.weight).group] for v in src.data.vertices]
bm = bmesh.new(); bm.from_mesh(f.data); bm.verts.ensure_lookup_table(); top = ('head', 'jaw', 'lids'); c = Matrix.Translation((0, 0, 2.26))
for v in bm.verts:
    n = dom[v.index]; p = v.co
    if n == 'tutu' or n[:4] == 'fish': v.co = V((0, 0, 2.26)) + rot('X', 15).to_3x3() @ (p - V((0, 0, 2.26)))
    elif n in top: q = V((0, -.05, 4.60)); v.co = V((0, -.10, 4.52)) + (p - q) * 1.85
    elif n[:4] == 'neck': v.co.z = 3.3 + (p.z - 3.3) * .80
bmesh.ops.delete(bm, geom=[v for v in bm.verts if dom[v.index] == 'streaks'], context='VERTS'); bm.to_mesh(f.data); bm.free(); f.matrix_world = rot('Z', 14); obs = [f]; az, el = 0, 12
