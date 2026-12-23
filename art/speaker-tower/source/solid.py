"""Collision: two simple closed shapes. Runs inside build.py last."""
def hull(name, pts, parent='MV_Stage'):
    bm = bmesh.new(); [bm.verts.new(p) for p in pts]; bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.verts.index_update(); G.vs = [v.co.copy() for v in bm.verts]
    for f in bm.faces: face([v.index for v in f.verts], 'teal', smooth=False)
    bm.free(); o = done(name, O, parent); o['collision'] = 'convex'
hull('MV_Col_Stage', [polar(tau * i / 16, 4.05) + Z * z for i in range(16) for z in (-.8, STAGE)])
hull('MV_Col_Body', [(x, y, STAGE) for x in (-3.6, 3.9) for y in (-2.6, 2.2)] + [(x, y, 10.2) for x in (-4.6, 4.6) for y in (-2.0, 2.0)])
