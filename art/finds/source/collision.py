"""Simple closed shapes for everything that should stop a car. Writes ../collision.blend and one collision.glb per file. blender -b -P collision.py
Names are <Find>_Col_<what>. Everything that is not here has no collision."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import castle, cart, wheel


def drum(c, r0, r1, z0, z1, n=16): m = kit.Mesh(); m.lathe(V(c), Z, [(z0, r0), (z1, r1)], M('stone'), n); return m
def block(c, h): m = kit.Mesh(); m.box(c, h, M('stone'), .02); return m
def hull(pts):
    me = bpy.data.meshes.new('h'); bm = bmesh.new(); [bm.verts.new(p) for p in pts]; r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new('h', me); bpy.context.scene.collection.objects.link(o); return o
def hill():      # the real surface, closed below. Fine enough that no wheel feels an edge
    m = kit.Mesh(); r = [x for x in castle.RINGS if x >= 5.6]; m.lathe((0, 0, 0), Z, [(-1.2, r[0])] + [(castle.height(x) - (.9 if x > castle.FOOT + .1 else 0), x) for x in r] + [(castle.H, .01)], M('sand'), 72); return m
def far(c, h): k, o = wheel.FAR; return tuple(a * k + b for a, b in zip(c, o)), tuple(a * k for a in h)
L = lambda t, sx, sy: tuple(cart.corner(t, sx, sy))
SHAPES = {
    'golden-duck': dict(Nest_Col_Step=lambda: drum((0, 0, 0), 1.52, 1.42, -.5, .25)),
    'wheel-of-misfortune': dict(Wheel_Col_Platform=lambda: drum((0, 0, 0), 6.5, 4.6, -.02, .335, 40), Wheel_Col_Booth=lambda: block(*far((0, 5.5, .62), (3.4, 1.0, .78))), Wheel_Col_Disc=lambda: block(*far((0, 4.75, 5.3), (3.6, .55, 3.9)))),
    'sandcastle': dict(Hill_Col_Ground=hill),
    'leap-of-shame': dict(Jury_Col_Counter=lambda: block((0, -.9, 2.0), (6.8, .5, 2.1)), Jury_Col_Bench=lambda: block((0, 1.2, 1.8), (6.5, 1.1, 1.95)), Sign_Col_Post_L=lambda: drum((2.55, 0, 0), .22, .22, -1.2, 5.4, 8), Sign_Col_Post_R=lambda: drum((-2.55, 0, 0), .22, .22, -1.2, 5.4, 8)),
    'shopping-cart': dict(Cart_Col_Basket=lambda: hull([L(t, sx, sy) for t in (0, 1) for sx in (1, -1) for sy in (1, -1)]), Cart_Col_Frame=lambda: block((0, .15, .86), (.84, 1.62, .18)), Bricks_Col=lambda: block((0, 0, .27), (.26, .26, .27))),
    'gnorman': dict(Gnorman_Col=lambda: drum((0, 0, 0), .42, .30, -.05, 1.05, 12))}
if __name__ == '__main__':
    reset(); forget(); out = {}
    for f, S_ in SHAPES.items():
        c = bpy.data.collections.new('collision ' + f); bpy.context.scene.collection.children.link(c); out[f] = []
        for n, fn in S_.items():
            o = fn(); o = o.build(n) if isinstance(o, kit.Mesh) else o; o.name = o.data.name = n; o.data.materials.clear()
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); assert all(e.is_manifold for e in bm.edges), n; vol = bm.calc_volume(); assert vol > 0, n; bm.to_mesh(o.data); bm.free(); [q.objects.unlink(o) for q in list(o.users_collection)]; c.objects.link(o); out[f].append(o); print('RESULT', n, tri_count(o), 'triangles, %.1f cubic metres' % vol)
    bpy.data.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/collision.blend', compress=True)
    for f, O in out.items():
        for o in bpy.data.objects: o.select_set(o in O)
        os.makedirs(ROOT + '/' + f, exist_ok=True); bpy.ops.export_scene.gltf(filepath=ROOT + '/%s/collision.glb' % f, export_format='GLB', use_selection=True, export_yup=True, export_animations=False, export_materials='NONE'); print('RESULT exported', f, len(O))
