"""Simple convex shapes that a car or a shot should hit. Part of build.py. WHEN says at which tiers each one counts."""


def ring_of(x, y, r, z, n=10): return [(x + r * cos(tau * (k + .5) / n), y + r * sin(tau * (k + .5) / n), z) for k in range(n)]


def block(x, y, z): return [(a, b, c) for a in x for b in y for c in z]


def hull(name, points, parent, when):
    import bmesh
    bm = bmesh.new()
    at = V(P[parent]['pivot'])
    for p in points: bm.verts.new(V(p) - at)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    m = bpy.data.meshes.new(name)
    bm.to_mesh(m)
    bm.free()
    o = bpy.data.objects.new(name, m)
    bpy.context.scene.collection.objects.link(o)
    o.parent = P[parent]
    o['pivot'], o['collision'], o['when'] = tuple(at), 'convex', when
    o.display_type = 'WIRE'
    P[name] = o


hull('AO_Col_Lawn', block((-4., 4.), (-4., 4.), (-.4, .30)), 'AO_Root', 'always')
hull('AO_Col_Chair', block((-3.0, 3.0), (-3.0, 3.6), (.1, 3.4)), 'AO_Lift', 'always, goes up with AO_Lift')
hull('AO_Col_Body', ring_of(0, 0, 2.6, 3.4) + ring_of(0, 0, 4.0, 6.2) + ring_of(0, 0, 2.2, 9.6) + ring_of(0, 0, 1.0, 11.6), 'AO_Lift', 'always, goes up with AO_Lift')
hull('P1_Col_Bunk', block((-5.4, -2.3), (2.25, 4.1), (.1, 11.6)), 'AO_Lift', 'Playtime 1 to 6, goes up with AO_Lift')
hull('P3_Col_Frame', ring_of(0, 0, 4.7, -.4, 8) + ring_of(0, 0, 4.7, 7.2, 8), 'AO_Root', 'Playtime 3 to 5')
hull('P6_Col_School', block((-4.6, 4.6), (-3.9, 4.2), (-.4, 11.0)), 'AO_Root', 'Playtime 6')
hull('P6_Col_Tower', block((3.8, 7.1), (1.4, 4.9), (11.0, 20.0)) + [(5.4, 3.2, 24.4)], 'AO_Root', 'Playtime 6')
hull('S6_Col_Desks', block((-4.6, 4.6), (-3.6, 4.4), (-.4, 6.7)), 'AO_Root', 'Sharp lessons 6')
hull('S4_Col_Chart', block((3.5, 6.0), (2.6, 3.4), (.1, 14.2)), 'AO_Lift', 'Sharp lessons 4 to 6, goes up with AO_Lift')
hull('S5_Col_Shoes', block((-6.6, -3.6), (.2, 1.8), (.1, 10.4)), 'AO_Lift', 'Sharp lessons 5, goes up with AO_Lift')
