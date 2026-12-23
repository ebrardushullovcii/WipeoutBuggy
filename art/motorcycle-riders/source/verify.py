"""Export every rider with both clips to a GLB in the temp folder, import it again and compare the shapes."""
import bpy, os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *
import numpy as np

only = os.getenv('ONLY'); names = only.split(',') if only else list(RIDERS)
FRAMES = [1, 5, 9, 13, 17, 21, 25, 29, 33, 37, 41, 45, 49]


def shape(me, f):
    bpy.context.scene.frame_set(f); ob = me.evaluated_get(bpy.context.evaluated_depsgraph_get())
    co = np.empty(len(ob.data.vertices) * 3, np.float32); ob.data.vertices.foreach_get('co', co)
    m = np.array(ob.matrix_world); return co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]


def play(rig, act):
    rig.animation_data_create(); rig.animation_data.use_nla = False
    rig.animation_data.action = act; rig.animation_data.action_slot = act.slots[0]


from mathutils.kdtree import KDTree
for nick in names:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 24
    rig, me = load(nick); clips = [nick + '_Saddle', nick + '_Ride']
    with bpy.data.libraries.load(os.path.join(HERE, 'riding-actions.blend')) as (src, dst): dst.actions = list(clips)
    for a in list(bpy.data.actions):
        if a.name not in clips: bpy.data.actions.remove(a)
    want = {}
    for a in clips:
        play(rig, bpy.data.actions[a]); want[a] = {f: shape(me, f) for f in (FRAMES if a.endswith('Ride') else [1])}
    path = os.path.join(tempfile.mkdtemp(), nick + '.glb')
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_animations=True, export_animation_mode='ACTIONS', export_frame_range=False,
                              export_force_sampling=True, export_optimize_animation_size=False, export_rest_position_armature=True)
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.context.scene.render.fps = 24
    bpy.ops.import_scene.gltf(filepath=path)
    rig = next(o for o in bpy.data.objects if o.type == 'ARMATURE'); me = next(o for o in bpy.data.objects if o.type == 'MESH' and o.parent == rig)
    worst = 0
    for a in clips:
        play(rig, next(x for x in bpy.data.actions if x.name.startswith(a)))
        for f, co in want[a].items():
            got = shape(me, f); tree = KDTree(len(got))   # the importer splits vertices at seams, so compare by place
            for i, c in enumerate(got.tolist()): tree.insert(c, i)
            tree.balance(); worst = max(worst, max(tree.find(c)[2] for c in co[::7].tolist()) * 1000)
    print('%s: %d triangles, back from GLB within %.4f mm' % (nick, sum(len(q.vertices) - 2 for q in me.data.polygons), worst), flush=True)
    assert worst < .05
