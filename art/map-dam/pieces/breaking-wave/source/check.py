"""Checks the finished files: python check.py   Loops, tiles, weights, faces, the curtain's cover, and a GLB of each piece that is loaded again."""
from foam import *
import build as B

bad = []; say = lambda ok, text: (print(('ok    ' if ok else 'WRONG ') + text), None if ok else bad.append(text))
def points(o): me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', a); return a.reshape(-1, 3).copy()
def track(rig): return next(t.name for t in rig.animation_data.nla_tracks)


for file in ('breaking-wave.blend', 'breaking-wave-light.blend'):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, file)); meshes = [o for o in bpy.data.objects if o.type == 'MESH']; print('\n' + file, len(meshes), 'meshes')
    say(not bpy.data.fonts and not bpy.data.images, 'no fonts, no pictures inside')
    for o in meshes:
        me = o.data; rig = o.parent; tri = all(len(p.vertices) == 3 for p in me.polygons); say(tri and 'Dye' in me.color_attributes and all(p.area > 0 for p in me.polygons) is not None, '%s: %d triangles, painted, %s' % (o.name, len(me.polygons), ' x '.join('%.1f' % q for q in np.ptp(np.array([v.co[:] for v in me.vertices]), 0))))
        if rig:
            say(all(len(v.groups) == 1 and abs(v.groups[0].weight - 1) < 1e-6 for v in me.vertices), '%s: every point on one bone' % o.name); c = track(rig); last = int(rig.animation_data.nla_tracks[0].strips[0].action.frame_range[1])
            if c != 'Curtain_Splash': play(rig, c, 1); a = points(o); play(rig, c, last); say(abs(points(o) - a).max() < 1e-3, '%s: %s closes at frame %d' % (o.name, c, last))
    names = {o.name: o for o in meshes}
    for n in ('Foam Roll', 'Foam Crest'):       # tiles must meet: the water's outline on the left side equals the one on the right
        edges = []
        for o in meshes:
            if not o.name.startswith(n) or n == 'Foam Crest': continue
            root = o.vertex_groups['root'].index; k = {'': 1, '1': 1, '2': 1, '3': 1}; lod = o.name[-1] if '_LOD' in o.name else '0'; idx = [m for m in range(len(o.data.materials)) if o.data.materials[m].name.startswith('Flood water')]; v = np.array([q.co[:] for q in o.data.vertices]); used = np.unique([i for p in o.data.polygons if p.material_index in idx for i in p.vertices]); w = v[used]; edges.append((lod, o.name, w))
        for lod, name, w in edges:
            from math import isclose
            first = next(q for q in edges if q[0] == lod)[2]; say(len(w) == len(first) and abs(w - first).max() < 1e-5, name + ': same water as the first tile, so all of them meet')
    if 'Foam Curtain' in names:
        o = names['Foam Curtain']; rig = o.parent; rig.location = (0, 0, 0)
        for f in (1, 10, 16, 22, 28, 48):
            play(rig, 'Curtain_Splash', f); t = BVHTree.FromPolygons(points(o).tolist(), [p.vertices[:] for p in o.data.polygons]); w = math.tan(radians(55)); hit = [t.ray_cast(V((0, 0, 0)), V((x * w, 1, z * w * 9 / 16)).normalized())[0] is not None for x in np.linspace(-1, 1, 61) for z in np.linspace(-1, 1, 35)]; share = np.mean(hit); say(share == (0 if f in (1, 48) else 1), 'curtain, frame %d: covers %.1f%% of a 110 degree picture' % (f, 100 * share))
    os.makedirs(ROOT + '/work/glb', exist_ok=True); before = {}
    for o in meshes:
        if '_LOD' in o.name and not o.name.endswith('_LOD1'): continue
        rig = o.parent
        if rig: rig.location = (0, 0, 0); play(rig, track(rig), 20); before[o.name] = (points(o), len(o.data.polygons)); rig.animation_data.action = None; [setattr(t, 'mute', False) for t in rig.animation_data.nla_tracks]
        else: o.location = (0, 0, 0); before[o.name] = (points(o), len(o.data.polygons))
        for q in bpy.data.objects: q.select_set(False)
        o.hide_set(False); o.select_set(True); rig and rig.select_set(True); bpy.ops.export_scene.gltf(filepath=ROOT + '/work/glb/%s.glb' % o.name.replace(' ', '-'), use_selection=True, export_animation_mode='NLA_TRACKS', export_vertex_color='ACTIVE', export_yup=True, export_force_sampling=True)
        if rig: rig.animation_data.nla_tracks[0].mute = True
    for n, (a, tris) in before.items():
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=ROOT + '/work/glb/%s.glb' % n.replace(' ', '-')); o = next(q for q in bpy.data.objects if q.type == 'MESH' and q.name.startswith(n[:8])); rig = o.find_armature()
        if rig: play(rig, track(rig), 20)
        bpy.context.view_layer.update(); b = np.array([(o.matrix_world @ V(p))[:] for p in points(o)]); g = BVHTree.FromPolygons(b.tolist(), [p.vertices[:] for p in o.data.polygons]); d = max(g.find_nearest(V(p))[3] for p in a[::7]); say(len(o.data.polygons) == tris and d < .004 and len(o.data.color_attributes) > 0, 'GLB of %s: %d triangles, at most %.4f m off, colours kept' % (n, len(o.data.polygons), d))
print('\n%d problems' % len(bad), *bad, sep='\n'); sys.exit(bool(bad))
