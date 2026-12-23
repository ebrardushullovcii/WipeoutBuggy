"""Checks the finished files: python check.py [full|light]   Loops, weights, how clips follow each other, faces, the ramp, and a GLB of each piece that is loaded again."""
from wave import *

bad = []; say = lambda ok, text: (print(('ok    ' if ok else 'WRONG ') + text, flush=True), None if ok else bad.append(text))
def points(o): me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', a); return a.reshape(-1, 3).copy()
def clips(rig): return {t.name: t.strips[0].action for t in rig.animation_data.nla_tracks}
LOOPS = {'Cheese_Peek': 121, 'Cheese_Watch': 97, 'Cheese_Wait': 97, 'Wave_Run': 49, 'Barry_Idle': 61, 'Barry_Hold': 61}
ONCE = {'Cheese_Come': 61, 'Cheese_Ooh': 46, 'Cheese_Score': 46, 'Cheese_Laugh': 76, 'Wave_Break': 41, 'Barry_Puff': 91, 'Barry_Pop': 76}
AFTER = [('Cheese_Peek', 1, 'Cheese_Come', 1), ('Cheese_Come', 61, 'Cheese_Watch', 1), ('Cheese_Watch', 1, 'Cheese_Ooh', 1), ('Cheese_Ooh', 46, 'Cheese_Watch', 1), ('Cheese_Watch', 1, 'Cheese_Score', 1), ('Cheese_Score', 46, 'Cheese_Wait', 1), ('Cheese_Wait', 1, 'Cheese_Laugh', 1), ('Cheese_Laugh', 76, 'Cheese_Wait', 1), ('Wave_Run', 1, 'Wave_Break', 1), ('Barry_Idle', 1, 'Barry_Puff', 1), ('Barry_Puff', 91, 'Barry_Hold', 1), ('Barry_Hold', 1, 'Barry_Pop', 1), ('Barry_Pop', 76, 'Barry_Idle', 1)]

for file in [f for f, k in (('storm-tide.blend', 'full'), ('storm-tide-light.blend', 'light')) if len(sys.argv) < 2 or sys.argv[1] == k]:
    bpy.ops.wm.open_mainfile(filepath=os.path.join(ROOT, file)); meshes = [o for o in bpy.data.objects if o.type == 'MESH']; print('\n' + file, len(meshes), 'meshes'); say(not bpy.data.fonts and not bpy.data.images, 'no fonts, no pictures inside')
    for o in meshes: o.hide_set(False)
    for o in meshes:
        me = o.data; v = np.array([q.co[:] for q in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); area = np.array([p.area for p in me.polygons]); say(f.shape[1] == 3 and 'Dye' in me.color_attributes, '%s: %d triangles, %d slots, %s m, %d slivers' % (o.name, len(f), len(me.materials), ' x '.join('%.1f' % q for q in np.ptp(v, 0)), (area < 1e-8).sum()))
        if o.parent: say(all(abs(sum(g.weight for g in q.groups) - 1) < .01 and len(q.groups) <= 5 for q in me.vertices), '%s: weights add up to 1' % o.name)
        if o.name.startswith('Big Cheese') or o.name.startswith('Barry'):                                # closed shells: more volume outside in than inside out
            vol = np.einsum('ij,ij->i', v[f[:, 0]], np.cross(v[f[:, 1]], v[f[:, 2]])).sum() / 6; say(vol > 0, '%s: faces look outwards' % o.name)
        if o.name.startswith('Storm Wave'):
            up = np.array([p.normal.z for p in me.polygons]); say(o.name != 'Storm Wave Solid' or up.min() > .5, '%s: steepest place of the ramp %.0f degrees' % (o.name, math.degrees(math.acos(max(-1, min(1, up.min()))))))
    for rig in [o for o in bpy.data.objects if o.type == 'ARMATURE']:
        C = clips(rig); big = max((o for o in meshes if o.parent == rig), key=lambda o: len(o.data.vertices)); at = {}
        for n, a in C.items(): last = {**LOOPS, **ONCE}[n]; say(int(a.frame_range[1]) == last, '%s ends at frame %d' % (n, last))
        for n in C:
            if n in LOOPS: play(rig, n, 1); a = points(big); play(rig, n, LOOPS[n]); say(abs(points(big) - a).max() < 1e-3, '%s closes' % n)
        for a, i, b, j in AFTER:
            if a in C: play(rig, a, i); p = points(big); play(rig, b, j); d = np.linalg.norm(points(big) - p, axis=1).max(); say(d < .02 * max(big.dimensions), '%s %d into %s %d: %.2f m apart' % (a, i, b, j, d))
    os.makedirs(ROOT + '/work/glb', exist_ok=True); before = {}
    for o in meshes:
        if '_LOD' in o.name and not o.name.endswith('_LOD1') or o.name.startswith('Score') and not o.name.startswith('Score 10'): continue
        rig = o.parent; n = o.name
        if rig: rig.location = (0, 0, 0); pick = {'Storm Wave': 'Wave_Break', 'Barry Barome': 'Barry_Pop'}.get(n.split('_')[0][:12].strip(), 'Cheese_Laugh'); play(rig, pick, 20); before[n] = (points(o), len(o.data.polygons), pick); rig.animation_data.action = None; [setattr(t, 'mute', False) for t in rig.animation_data.nla_tracks]
        else: o.location = (0, 0, 0); before[n] = (points(o), len(o.data.polygons), None)
        for q in bpy.data.objects: q.select_set(False)
        o.select_set(True); rig and rig.select_set(True); bpy.ops.export_scene.gltf(filepath=ROOT + '/work/glb/%s.glb' % n.replace(' ', '-'), use_selection=True, export_animation_mode='NLA_TRACKS', export_vertex_color='ACTIVE', export_yup=True, export_force_sampling=True)
        if rig: [setattr(t, 'mute', True) for t in rig.animation_data.nla_tracks]
    for n, (a, tris, pick) in before.items():
        bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=ROOT + '/work/glb/%s.glb' % n.replace(' ', '-')); o = max((q for q in bpy.data.objects if q.type == 'MESH' and not q.name.startswith('Icosphere')), key=lambda q: len(q.data.vertices)); rig = o.find_armature()
        if rig: play(rig, pick, 20)
        bpy.context.view_layer.update(); b = np.array([(o.matrix_world @ V(p))[:] for p in points(o)]); g = BVHTree.FromPolygons(b.tolist(), [p.vertices[:] for p in o.data.polygons]); d = max(g.find_nearest(V(p))[3] for p in a[::5]); say(len(o.data.polygons) == tris and d < .02 and len(o.data.color_attributes) > 0, 'GLB of %s: %d of %d triangles, at most %.4f m off, colours kept' % (n, len(o.data.polygons), tris, d))
print('\n%d problems' % len(bad), *bad, sep='\n'); sys.exit(bool(bad))
