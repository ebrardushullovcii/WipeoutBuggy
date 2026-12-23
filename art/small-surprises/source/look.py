"""Close-ups of a finished file on a plain background.
python look.py <file[,file]> <picture> <piece[:clip:frame][@x,y,z[,turn[,size]]]> ... [side=20] [up=10] [px=1400] [asp=1.5] [spp=48] [lod=0] [pad=1.08]   ->   ../work/<picture>.png"""
from pack import *


def load(file):
    out = {}
    if ',' in file: [out.update(load(f)) for f in file.split(',')]; return out
    with bpy.data.libraries.load(os.path.join(HOME, file + '.blend' if '/' in file else os.path.join(file, file + '.blend'))) as (a, b): b.objects = a.objects
    for o in b.objects: bpy.context.scene.collection.objects.link(o); o.hide_render = True; o.hide_set(False); out[o.name.split('.')[0]] = o
    return out
def pose_at(arm, clip, frame):
    """Shows one frame of one clip. Without the tag after frame_set Blender may leave a skeleton that has only NLA tracks where it was."""
    for t in arm.animation_data.nla_tracks: t.mute = t.name != clip
    bpy.context.scene.frame_set(int(frame)); arm.update_tag(refresh={'OBJECT', 'DATA', 'TIME'}); bpy.context.view_layer.update()
def still(O, name, clip=None, frame=1, lod=0):
    """The mesh of a piece, frozen in a clip."""
    o = O['%s_LOD%d' % (name, lod)] if '%s_LOD%d' % (name, lod) in O else O[name]; arm = o.parent if o.parent and o.parent.type == 'ARMATURE' else None
    if arm and clip and not any(t.name == clip for t in arm.animation_data.nla_tracks):      # a clip from another file on the same skeleton
        arm = next(q for q in bpy.data.objects if q.type == 'ARMATURE' and q.animation_data and any(t.name == clip for t in q.animation_data.nla_tracks)); next(m for m in o.modifiers if m.type == 'ARMATURE').object = arm; o.parent = arm
    if arm:
        pose_at(arm, clip, frame)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); return me
def put(me, at=(0, 0, 0), turn_=0, size=1, name='shown'): o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.matrix_world = Matrix.Translation(V(at)) @ Matrix.Rotation(radians(turn_), 4, 'Z') @ Matrix.Scale(size, 4); return o
def room(size, tone=(.40, .50, .60), az=20):
    s = bpy.context.scene; s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; w = s.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.80, .88, 1, 1); w.inputs[1].default_value = .6; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .3
    for a, el, e, col, wide in ((-42, 42, 40, (1, .95, .87), 1), (58, 16, 13, (.8, .9, 1), 1.4), (172, 46, 34, (1, 1, 1), .9)):
        l = bpy.data.lights.new('L', 'AREA'); l.shape = 'DISK'; l.size = size * 1.3 * wide; l.energy = e * (size * 1.3) ** 2; l.color = col; o = bpy.data.objects.new('L', l); s.collection.objects.link(o); a, b = radians(a + az), radians(el); v = V((sin(a) * cos(b), -cos(a) * cos(b), sin(b))); o.location = v * size * 2.8; o.rotation_euler = (-v).to_track_quat('-Z', 'Y').to_euler()
    me = bpy.data.meshes.new('floor'); R_ = size * 60; me.from_pydata([(-R_, -R_, 0), (R_, -R_, 0), (R_, R_, 0), (-R_, R_, 0)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('floor', me); s.collection.objects.link(o); m = bpy.data.materials.new('floor'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs[0].default_value = (*tone, 1); p.inputs['Roughness'].default_value = .95; me.materials.append(m)
def shoot(path, obs, side=20, up=10, px=1400, asp=1.5, spp=48, pad=1.08, lens=85, tone=(.40, .50, .60)):
    s = bpy.context.scene; bpy.context.view_layer.update(); P = [o.matrix_world @ v.co for o in obs for v in list(o.data.vertices)[::3]]; lo, hi = [V([f(p[a] for p in P) for a in range(3)]) for f in (min, max)]; room(max(hi - lo) * .8, tone, side); a, b = radians(side), radians(up); v = V((sin(a) * cos(b), -cos(a) * cos(b), sin(b))); R3 = (-v).to_track_quat('-Z', 'Y').to_matrix(); L = [R3.transposed() @ p for p in P]
    mid = V([(min(q[k] for q in L) + max(q[k] for q in L)) / 2 for k in range(3)]); w = max(max(q.x for q in L) - min(q.x for q in L), (max(q.y for q in L) - min(q.y for q in L)) * asp) * pad; c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c; c.data.lens = lens; c.data.clip_end = 5000; c.rotation_euler = R3.to_euler(); c.location = R3 @ mid + v * (w * lens / 36 + (max(q.z for q in L) - mid.z) * .6)
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.cycles.transparent_max_bounces = 16; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = px, int(px / asp), 100; s.render.filepath = path; bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    A = [a for a in sys.argv[1:] if '=' not in a]; Q = {k: float(v) for k, v in (a.split('=') for a in sys.argv[1:] if '=' in a)}; reset(); O = load(A[0]); lod = int(Q.pop('lod', 0)); row = Q.pop('row', 0); obs = []; x = 0
    for a in A[2:]:
        what, _, at = a.partition('@'); n, clip, fr = (what.split(':') + ['', '1'])[:3]; at = [float(q) for q in at.split(',')] if at else [0, 0, 0]; me = still(O, n, clip or None, int(fr), lod); co = np.array([v.co for v in me.vertices])
        if row: at = [x - co[:, 0].min(), 0, -co[:, 2].min()]; x += np.ptp(co[:, 0]) + row
        obs.append(put(me, at[:3], *at[3:]))
    Q = {k: int(v) if k in ('px', 'spp') else v for k, v in Q.items()}; shoot(os.path.join(WORK, A[1] + '.png'), obs, **Q); print('RESULT', A[1])
