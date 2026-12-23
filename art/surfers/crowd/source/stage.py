"""Helpers for pictures: frozen poses, a simple lit stage, and the graphics card on the Mac or the PC."""
import bpy, os, sys
import numpy as np
from math import *
from mathutils import Vector as V, Matrix
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); ART = os.path.dirname(os.path.dirname(ROOT)); LOOKS = ['kip', 'coco', 'finn', 'luna', 'bo', 'june']
def gpu(s, samples):
    s.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; s.cycles.samples = samples; s.cycles.device = 'CPU'; s.cycles.use_denoising = True; s.cycles.max_bounces = 4
    for kind in (('METAL',) if sys.platform == 'darwin' else ('OPTIX', 'CUDA', 'HIP')):
        try: p.compute_device_type = kind
        except TypeError: continue
        p.get_devices()
        if any(d.type == kind for d in p.devices):
            for d in p.devices: d.use = d.type == kind
            s.cycles.device = 'GPU'; return
def load():
    """Bring the crowd into the open scene, hidden. Returns the skeleton and {(look, lod): object}."""
    with bpy.data.libraries.load(os.path.join(ROOT, 'surfer-crowd.blend')) as (x, y): y.objects = x.objects; y.actions = x.actions
    c = bpy.data.collections.new('crowd source'); bpy.context.scene.collection.children.link(c)
    for o in y.objects: c.objects.link(o); o.hide_set(False); o.hide_render = True
    arm = next(o for o in y.objects if o.type == 'ARMATURE'); arm['src'] = 1; return arm, {(k, i): next(o for o in y.objects if o.name.startswith('surfer-%s_LOD%d' % (k, i))) for k in LOOKS for i in range(4)}
def pose(arm, clip, frame):
    a = next(a for a in bpy.data.actions if a.name.split('.')[0] == clip); arm.animation_data_create(); arm.animation_data.action = a; arm.animation_data.action_slot = a.slots[0]; bpy.context.scene.frame_set(int(frame)); bpy.context.view_layer.update()
def freeze(o): dg = bpy.context.evaluated_depsgraph_get(); return bpy.data.meshes.new_from_object(o.evaluated_get(dg), depsgraph=dg)
_M, _W = {}, {}
def skinned(arm, o, clip, frame):
    """Same result as pose + freeze, calculated here, so a big scene is not evaluated again for every pose."""
    if (clip, frame) not in _M: pose(arm, clip, frame); _M[clip, frame] = {b.name: np.array(b.matrix @ b.bone.matrix_local.inverted()) for b in arm.pose.bones}
    M = _M[clip, frame]
    if o not in _W:
        n = len(o.data.vertices); v = np.empty(n * 3); o.data.vertices.foreach_get('co', v); names = [g.name for g in o.vertex_groups]; W = np.zeros((n, len(names)))
        for q in o.data.vertices:
            for g in q.groups: W[q.index, g.group] = g.weight
        _W[o] = np.c_[v.reshape(-1, 3), np.ones(n)], W / W.sum(1, keepdims=True), names
    v, W, names = _W[o]; P = np.zeros((len(v), 3))
    for i, b in enumerate(names): k = W[:, i] > 0; P[k] += W[k, i:i + 1] * (v[k] @ M[b][:3].T)
    me = o.data.copy(); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.update(); return me
def put(mesh, loc, ang=0, pitch=0, col=None): o = bpy.data.objects.new('S', mesh); (col or bpy.context.scene.collection).objects.link(o); o.location = loc; o.rotation_euler = (pitch, 0, ang); return o
def aim(loc, tgt, lens, up='Y'):
    s = bpy.context.scene; c = bpy.data.objects.get('CrowdCam') or bpy.data.objects.new('CrowdCam', bpy.data.cameras.new('CrowdCam')); c.name in s.collection.objects or s.collection.objects.link(c); c.location = loc; c.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', up).to_euler(); c.data.lens = lens; c.data.clip_end = 1600; c.data.clip_start = .05; s.camera = c; return c
def shoot(path, size): s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y = size; s.render.resolution_percentage = 100; s.render.image_settings.file_format = 'PNG'; s.render.filepath = path; bpy.ops.render.render(write_still=True); print('SHOT', os.path.basename(path), flush=True)
def plain():
    s = bpy.context.scene; w = bpy.data.worlds.new('W'); s.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.5, .72, 1, 1); b.inputs[1].default_value = .75; l = bpy.data.lights.new('sun', 'SUN'); l.energy = 4.2; l.angle = .06; l.color = (1, .9, .76); q = bpy.data.objects.new('sun', l); s.collection.objects.link(q); q.rotation_euler = (.75, .1, -.45)
    me = bpy.data.meshes.new('fl'); me.from_pydata([(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [], [(0, 1, 2, 3)]); g = bpy.data.objects.new('fl', me); s.collection.objects.link(g); m = bpy.data.materials.new('sand'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.52, .31, .15, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; me.materials.append(m); s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = -.1; return q
