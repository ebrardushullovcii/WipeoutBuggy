"""Builds ../tank-hats.blend: nine hats with three versions each, the shared clip and the three places. Then one GLB per hat and version in ../glb, loaded again as a check.

python package.py            python package.py check   only looks at the GLBs
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); _me = __file__; __name__ = 'package'
exec(open(HERE + '/fit.py', encoding='utf8').read())
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.fps = 30; S.unit_settings.system = 'METRIC'
LIMIT = (5000, 1800, 600)

# Hat_Bounce: frame, height, lean to the front, lean to the side, how flat
BOUNCE = [(1, 0, 0, 0, 1), (3, 0, 0, 0, .84), (6, 1.05, 5, 4, 1.10), (9, 1.75, 10, 8, 1.03), (12, 1.25, 8, 5, 1.05), (15, 0, 0, -2, .86), (18, .45, -4, -4, 1.05), (20, .55, -3, -3, 1.0), (23, 0, 0, 1, .95), (26, 0, .8, 0, 1.015), (30, 0, 0, 0, 1)]


def collection(n, up=None):
    c = bpy.data.collections.new(n); (up or S.collection).children.link(c); return c


def rig(name, col):
    a = bpy.data.armatures.new(name + '_Rig'); o = bpy.data.objects.new(name + '_Rig', a); col.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT')
    r = a.edit_bones.new('Root'); r.head, r.tail = (0, 0, 0), (0, 0, 1); h = a.edit_bones.new('Hat'); h.head, h.tail = (0, 0, 0), (0, 0, 3); h.parent = r; bpy.ops.object.mode_set(mode='OBJECT'); return o


def clip(o):
    """Keys on the bone Hat only. The other eight rigs use the same action."""
    b = o.pose.bones['Hat']; b.rotation_mode = 'QUATERNION'; act = bpy.data.actions.new('Hat_Bounce'); o.animation_data_create(); o.animation_data.action = act
    for f, up, front, side, flat in BOUNCE:
        w = flat ** -.5; b.matrix = Matrix.Translation((0, 0, up)) @ Matrix.Rotation(radians(front), 4, 'X') @ Matrix.Rotation(radians(side), 4, 'Y') @ o.data.bones['Hat'].matrix_local @ Matrix.Diagonal((w, flat, w, 1))
        for p in ('location', 'rotation_quaternion', 'scale'): b.keyframe_insert(p, frame=f)
    act.frame_range = (1, 30); act.use_fake_user = True; return act


if 'check' not in sys.argv:
    places = collection('Places on the tank'); act = None
    for n, m in PLACES.items():
        e = bpy.data.objects.new(n, None); places.objects.link(e); e.matrix_world = m; e.empty_display_type = 'ARROWS'; e.empty_display_size = 4
    total = {}
    for i, name in enumerate(HATS):
        col = collection('%d %s' % (i + 1, name)); r = rig('Hat_' + name, col); act = act or clip(r)
        for l in range(3):
            me = mesh_of(name, l); o = bpy.data.objects.new(me.name, me); col.objects.link(o); o.parent = r; g = o.vertex_groups.new(name='Hat'); g.add(range(len(me.vertices)), 1, 'REPLACE'); o.modifiers.new('Rig', 'ARMATURE').object = r; o.hide_render = o.hide_viewport = l > 0; total.setdefault(name, []).append(tris(me))
            assert tris(me) <= LIMIT[l], (name, l, tris(me))
        r.animation_data_create(); t = r.animation_data.nla_tracks.new(); t.name = 'Hat_Bounce'; r.animation_data.action = None; s = t.strips.new('Hat_Bounce', 1, act); s.action_slot = act.slots[0]
        r.location = ((i % 3) * 24 - 24, 60 + (i // 3) * 24, 0)
    S.frame_start, S.frame_end = 1, 30; S.frame_set(1)
    for n, t in total.items(): print('OUT', n, t, flush=True)
    for c in [m for m in bpy.data.materials if m.name.startswith('_b')]: bpy.data.materials.remove(c)
    for m in [m for m in bpy.data.meshes if m.users == 0]: bpy.data.meshes.remove(m)
    code = open(ART + '/super-weapons/source/tidy.py', encoding='utf8').read(); __file__ = _me; exec(compile(code, 'tidy', 'exec')); tidy_save(HOME + '/tank-hats.blend')
    bpy.ops.wm.open_mainfile(filepath=HOME + '/tank-hats.blend', load_ui=False); shutil.rmtree(HOME + '/glb', ignore_errors=True); os.makedirs(HOME + '/glb')
    for name in HATS:
        r = bpy.data.objects['Hat_%s_Rig' % name]; at_ = r.location.copy(); r.location = (0, 0, 0)
        for l in range(3):
            o = bpy.data.objects['Hat_' + name + ('_LOD%d' % l if l else '')]; hidden = o.hide_viewport; o.hide_viewport = False
            for q in bpy.context.view_layer.objects: q.select_set(q in (o, r))
            bpy.ops.export_scene.gltf(filepath=HOME + '/glb/%s%s.glb' % (o.name.split('_LOD')[0], '-lod%d' % l if l else ''), use_selection=True, export_animations=True, export_animation_mode='NLA_TRACKS', export_yup=True); o.hide_viewport = hidden
        r.location = at_

# ---- load each one again and compare points, triangles and the clip
bpy.ops.wm.open_mainfile(filepath=HOME + '/tank-hats.blend', load_ui=False); want = {}
def cloud(o):
    d = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(d); me = e.to_mesh(); r = o.find_armature().matrix_world.inverted(); p = np.array([r @ o.matrix_world @ v.co for v in me.vertices]); me.calc_loop_triangles(); return np.r_[p.min(0), p.max(0), p.mean(0) * 0], len(me.loop_triangles)
for name in HATS:
    for l in range(3):
        o = bpy.data.objects['Hat_' + name + ('_LOD%d' % l if l else '')]; o.hide_viewport = False; k = []
        for f in (1, 3, 9, 15, 30): bpy.context.scene.frame_set(f); k.append(cloud(o))
        want[name, l] = k
worst = 0
for (name, l), k in want.items():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 30; bpy.ops.import_scene.gltf(filepath=HOME + '/glb/Hat_%s%s.glb' % (name, '-lod%d' % l if l else '')); o = next(o for o in bpy.data.objects if o.type == 'MESH' and o.find_armature()); r = o.find_armature(); names = [a.name for a in bpy.data.actions]; assert len(names) == 1 and 'Hat_Bounce' in names[0], names
    r.animation_data.action = bpy.data.actions[0]; r.animation_data.action_slot = bpy.data.actions[0].slots[0]; assert len(o.data.materials) == 1 and len(bpy.data.images) == 1 and len(r.data.bones) == 2
    for (box, n), f in zip(k, (1, 3, 9, 15, 30)):
        bpy.context.scene.frame_set(f); b, m = cloud(o); assert m == n, (name, l, m, n); worst = max(worst, float(abs(b - box).max()))
print('OUT 27 GLBs match, largest difference %.4f m. The bounce lifts the sun hat by %.2f m' % (worst, want['SunHat', 0][2][0][5] - want['SunHat', 0][0][0][5]))
