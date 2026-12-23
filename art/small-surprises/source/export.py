"""Writes GLBs from the .blend files alone, loads each one again and compares it: python export.py [file ...]   ->   ../work/glb
One GLB for every piece and version. Pieces with bones bring their skeleton and every clip of their file."""
import bpy, os, sys
import numpy as np
from mathutils.kdtree import KDTree
HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(HOME, 'work', 'glb'); os.makedirs(OUT, exist_ok=True)
FILES = ('plughole-burps', 'lunch-break', 'gull-heist', 'mirage', 'mirage/mirage-dive', 'tumbleweed-derby', 'safety-inspection', 'safety-inspection/beaver-inspector')


def points(o): dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh(); a = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', a); w = np.array(o.matrix_world); a = a.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]; e.to_mesh_clear(); return a
def tris(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def only(arm, clip, f, o):
    """The points of o in one frame of one clip. Without the tag after frame_set Blender may leave a skeleton that has only NLA tracks where it was."""
    for t in arm.animation_data.nla_tracks: t.mute = t.name != clip
    bpy.context.scene.frame_set(f); arm.update_tag(refresh={'OBJECT', 'DATA', 'TIME'}); bpy.context.view_layer.update(); return points(o)
def far(a, b):
    """The largest way from a point of one to the nearest of the other."""
    k = KDTree(len(b)); [k.insert(p, i) for i, p in enumerate(b)]; k.balance(); return max(k.find(p)[2] for p in a[::max(1, len(a) // 1500)])
def export(file):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HOME, file + '.blend' if '/' in file else os.path.join(file, file + '.blend')), load_ui=False); s = bpy.context.scene; s.render.fps = 30; want = []
    for c in bpy.data.collections: c.hide_viewport = False
    for o in bpy.data.objects: o.hide_set(False); o.hide_viewport = False; o.hide_render = False
    for o in sorted((o for o in bpy.data.objects if o.type == 'MESH' and '_LOD' in o.name), key=lambda o: o.name):
        arm = o.parent if o.parent and o.parent.type == 'ARMATURE' else None; q = dict(name=o.name, path=os.path.join(OUT, o.name + '.glb'), tris=tris(o), clips={}, at={})
        if arm:
            q['clips'] = {t.name: int(t.strips[0].frame_end) for t in arm.animation_data.nla_tracks}; q['bones'] = len(arm.data.bones)
            for c, e in q['clips'].items():
                for f in sorted({1, 1 + (e - 1) // 3, e}): q['at'][c, f] = only(arm, c, f, o)
            for t in arm.animation_data.nla_tracks: t.mute = False
            s.frame_set(1)
        else: q['at'][None, 1] = points(o)
        for p in bpy.data.objects: p.select_set(p == o or p == arm)
        bpy.context.view_layer.objects.active = arm or o; bpy.ops.export_scene.gltf(filepath=q['path'], export_format='GLB', use_selection=True, export_yup=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_optimize_animation_size=False, export_rest_position_armature=True, export_image_format='AUTO'); want.append(q)
    for q in want:
        bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.fps = 30; bpy.ops.import_scene.gltf(filepath=q['path']); o = next(o for o in bpy.data.objects if o.type == 'MESH' and '_LOD' in o.name); lost = q['tris'] - tris(o); assert 0 <= lost <= max(8, .03 * q['tris']), 'lost %s %d' % (q['name'], lost); worst = 0; arm = next((a for a in bpy.data.objects if a.type == 'ARMATURE'), None)
        if q['clips']: assert len(arm.data.bones) == q['bones'] and {t.name for t in arm.animation_data.nla_tracks} == set(q['clips']), q['name']; arm.animation_data.action = None
        for (c, f), b in q['at'].items():
            if c:
                st = next(t for t in arm.animation_data.nla_tracks if t.name == c).strips[0]; assert abs(st.frame_end - st.frame_start - q['clips'][c] + 1) < .01, (c, st.frame_start, st.frame_end); a = only(arm, c, int(round(st.frame_start)) + f - 1, o)
            else: a = points(o)
            w = max(far(a, b), far(b, a)); worst = max(worst, w); w > .004 and print('RESULT differs', q['name'], c, f, round(w, 4), flush=True)
        assert worst < .004, (q['name'], worst); print('RESULT', q['name'], round(os.path.getsize(q['path']) / 1e6, 1), 'MB,', tris(o), 'triangles,', len(q['clips']), 'clips, largest difference %.2f mm' % (worst * 1000), 'lost %d' % lost if lost else '', flush=True)
    print('RESULT', file, 'EXPORT PASSED', flush=True)
if __name__ == '__main__': [export(f) for f in (sys.argv[1:] or FILES)]
