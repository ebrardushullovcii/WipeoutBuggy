"""The ice pop on the surfers' own skeleton, and what the surfer does inside it: python surfers.py -> surfer-ice-pop.blend and .glb

Like the beach ball of Pinball (Extra_BeachBall): the pop hangs on the bone root, so it follows every clip by itself. The surfer in the file is only there to look at.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + '/kit.py', encoding='utf8').read())
exec(open(HERE + '/pop.py', encoding='utf8').read())
poses = {'__file__': ART + '/more-weapons/source/surfers.py', '__name__': 'poses'}
args, sys.argv = sys.argv, ['x']
exec(open(poses['__file__'], encoding='utf8').read(), poses)
sys.argv = args
pose = poses['pose']
bpy.ops.wm.open_mainfile(filepath=ART + '/surfers/surfer.blend', load_ui=False)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
arm.animation_data_clear()
kip = next(o for o in bpy.data.objects if o.name.startswith('Kip'))
for o in list(bpy.data.objects):
    if o not in (arm, kip): bpy.data.objects.remove(o, do_unlink=True)
for a in list(bpy.data.actions): bpy.data.actions.remove(a)
ROOT = os.path.join(ART, 'super-weapons')            # new_mouth() looks for the surfers next to this folder
new_mouth()
ROOT = HOME
S = bpy.context.scene
S.render.fps = 30
COL = kip.users_collection[0]
materials()

LIFT = .69                                           # how high he hangs in the ice


def inside(f, panic=1.):
    """Only his head, hands and feet still move. Two shivers a second at the head, waving hands, paddling feet."""
    a = tau * (f - 1) / 24; q = sin(6 * a) * panic; w = sin(2 * a) * panic; v = sin(2 * a + 1.9) * panic; k = sin(3 * a)
    pose(arm, (0, 0, 0), (0, -.10, LIFT), (0, 0, 0), (9, 0, 0), (-9 + 1.6 * sin(8 * a + 1), 1.6 * q, 11 * sin(a) + 1.8 * q),
         ua=((-.98, -.02, .06), (.98, -.02, .06)), fa=((-.96, -.06, .16 + .20 * w), (.96, -.06, .16 + .20 * v)),
         th=((-.50, -.12, -.88), (.50, -.12, -.88)), ca=((-.15, .03 + .10 * k, -1), (.15, .03 - .10 * k, -1)), foot=((26 + 20 * k, 0, -10), (26 - 20 * k, 0, 10)))


def root(M):
    p = arm.pose.bones['root']; p.matrix_basis = p.bone.matrix_local.inverted() @ M @ p.bone.matrix_local


def freeze(f):
    """Shoots up out of the splash, too tall at first, then settles. Ends on frame 1 of the loop."""
    inside(1); z = keys(f, [(1, .16), (6, 1.22), (9, .90), (12, 1.05), (15, 1)]); r = keys(f, [(1, 1.35), (6, .88), (9, 1.07), (12, .98), (15, 1)]); root(scl(r, r, z))


def shiver(f): inside(f); root(I4)


def bump(f):
    """Somebody ran into him: rocks on his stick like a doorstop. Falls towards his left (+X). Ends on frame 1 of the loop."""
    t = (f - 1) / 24; k = 0 if f in (1, 25) else sin(tau * 3 * t) * exp(-2.6 * t) * (1 - t)
    inside(f, 1.); root(rot('Y', 15 * k) @ rot('X', -4 * k))


clip(arm, 'Surfer_IcePop', 25, shiver, 1)
clip(arm, 'Surfer_IcePop_Freeze', 15, freeze, 1)
clip(arm, 'Surfer_IcePop_Bump', 25, bump, 1)
rest(arm)

b = B(); whole_pop(b)
first = b.make('Extra_IcePop_' + FLAVOURS[0], rig=arm, sharp=58)
exec(open(HERE + '/lighter.py', encoding='utf8').read())
made = [no_loose(first)] + [thinner(first, n, share) for n, share in ((1, .36), (2, .13))]
for k, name in enumerate(FLAVOURS[1:], 1):
    for o in list(made[:3]):
        q = bpy.data.objects.new(o.name.replace(FLAVOURS[0], name), flavour(o, k)); COL.objects.link(q); q.parent = arm
        for g in o.vertex_groups: q.vertex_groups.new(name=g.name)
        q.modifiers.new('Rig', 'ARMATURE').object = arm; made.append(q)
for o in made:
    if '_LOD' in o.name: o.hide_render = True
    print('OUT', o.name, tris(o), [round(x, 2) for x in o.dimensions], flush=True)
for a in bpy.data.actions: a.use_fake_user = True
S.world = S.world or bpy.data.worlds.new('World')
S.frame_start, S.frame_end = 1, 24
for t in arm.animation_data.nla_tracks: t.mute = False


def export(name, meshes, clips):
    bpy.ops.object.select_all(action='DESELECT')
    for o in [arm] + meshes: o.hide_set(False); o.select_set(True)
    bpy.ops.export_scene.gltf(filepath='%s/%s.glb' % (HOME, name), export_format='GLB', use_selection=True, export_animations=clips, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')


export('surfer-ice-pop', [kip] + [o for o in made if '_LOD' not in o.name], True)
for n in (1, 2): export('surfer-ice-pop-lod%d' % n, [o for o in made if o.name.endswith('_LOD%d' % n)], False)
for t in arm.animation_data.nla_tracks: t.mute = t.name != 'Surfer_IcePop'
for o in made:
    if o is not first: o.hide_set(True)
tidy_file(HOME + '/surfer-ice-pop.blend')
print('OUT saved surfer-ice-pop')
