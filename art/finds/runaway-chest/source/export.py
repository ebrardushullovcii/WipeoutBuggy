"""Writes the GLBs from the .blend alone, then loads each one again and compares it: python export.py [folder]   ->   ../glb
RunawayChest, Spill and Sand each get <name>.glb, -lod1.glb and -lod2.glb, with the same bones and clips."""
import bpy, os, sys
import numpy as np
HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, 'glb'); os.makedirs(OUT, exist_ok=True); BLEND = os.path.join(HOME, 'runaway-chest.blend'); FILES = {'RunawayChest': 'runaway-chest', 'Spill': 'spill', 'Sand': 'sand'}
def points(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh(); a = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', a); w = np.array(o.matrix_world); a = a.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]; e.to_mesh_clear(); return a
def box(a): return np.concatenate([a.min(0), a.max(0), a.mean(0) * 0])
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def only(arm, clip, how=None):
    for t in arm.animation_data.nla_tracks: t.mute = t.name != clip
    arm.update_tag(); bpy.context.view_layer.update()
bpy.ops.wm.open_mainfile(filepath=BLEND, load_ui=False); s = bpy.context.scene; s.render.fps = 30; want = {}
for o in bpy.data.objects: o.hide_set(False); o.hide_viewport = False
for n in FILES:
    for t in bpy.data.objects[n].animation_data.nla_tracks: t.mute = False
for c in (2, 1): s.frame_set(c)
for n in FILES:
    arm = bpy.data.objects[n]
    for l in (0, 1, 2):
        q = want[n, l] = dict(tris=tris(bpy.data.objects['%s_LOD%d' % (n, l)]), bones=len(arm.data.bones), clips={t.name: int(t.strips[0].frame_end) for t in arm.animation_data.nla_tracks}, box={})
        for c, e in q['clips'].items():
            only(arm, c)
            for f in sorted({1, 1 + (e - 1) // 3, 1 + (e - 1) // 2, e}): s.frame_set(f); q['box'][c, f] = box(points(bpy.data.objects['%s_LOD%d' % (n, l)]))
for n, f in FILES.items():
    arm = bpy.data.objects[n]
    for t in arm.animation_data.nla_tracks: t.mute = False
    s.frame_set(1)
    for l in (0, 1, 2):
        for o in bpy.data.objects: o.select_set(o == arm or o.name == '%s_LOD%d' % (n, l))
        bpy.context.view_layer.objects.active = arm; bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f + ('-lod%d' % l if l else '') + '.glb'), export_format='GLB', use_selection=True, export_yup=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_optimize_animation_size=False, export_rest_position_armature=True, export_image_format='AUTO')
for (n, l), q in want.items():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 30; p = os.path.join(OUT, FILES[n] + ('-lod%d' % l if l else '') + '.glb'); bpy.ops.import_scene.gltf(filepath=p); arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); o = next(o for o in bpy.data.objects if o.type == 'MESH' and '_LOD' in o.name); assert arm.name == n and len(arm.data.bones) == q['bones'], (arm.name, len(arm.data.bones)); lost = q['tris'] - tris(o); assert 0 <= lost <= max(8, .03 * q['tris']), (n, l, lost); names = {t.name for t in arm.animation_data.nla_tracks}; assert names == set(q['clips']), names; worst = 0; shift = None; arm.animation_data.action = None
    for (c, f), b in q['box'].items():
        only(arm, c); st = next(t for t in arm.animation_data.nla_tracks if t.name == c).strips[0]; assert abs((st.frame_end - st.frame_start) - (q['clips'][c] - 1)) < .01, (c, st.frame_start, st.frame_end); s.frame_set(int(round(st.frame_start)) + f - 1); w = float(np.abs(box(points(o)) - b).max()); worst = max(worst, w); w > .004 and print('RESULT differs', n, l, c, f, st.frame_start, np.round(box(points(o)), 2), np.round(b, 2))
    assert worst < .004, (n, l, worst); print('RESULT', os.path.basename(p), round(os.path.getsize(p) / 1e6, 1), 'MB,', tris(o), 'triangles,', q['bones'], 'bones,', len(names), 'clips, largest difference %.2f mm' % (worst * 1000), [m.name for m in o.data.materials], flush=True)
print('RESULT EXPORT PASSED', flush=True)
