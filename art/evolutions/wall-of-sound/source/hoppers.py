"""Whoever stands near a tower goes up with every beat. One beat long, in step with Tower_A_Beat and Tower_B_Beat.

python hoppers.py          -> surfer-hop.blend and breaker-hop.blend with their .glb. The figure in each file is only there to look at.
"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit.py'), encoding='utf8').read())
BEAT = 24
poses = {'__file__': os.path.join(MORE, 'surfers.py'), '__name__': 'poses'}
_args, sys.argv = sys.argv, ['x']
exec(open(poses['__file__'], encoding='utf8').read(), poses)
sys.argv = _args
pose, grounded = poses['pose'], poses['grounded']


def flight(f, height):
    """Metres above the ground. The hit is frame 1, he leaves on frame 3 and lands on frame 23"""
    u = ((f - 1) % BEAT - 2) / 20
    return height * 4 * u * (1 - u) if 0 < u < 1 else 0


def phases(f):
    t = (f - 1) % BEAT
    crouch = ease([(0, 1), (3, 0), (20, 0), (22, .55), (24, 1)], t)
    air = ease([(0, 0), (2, 0), (7, 1), (16, 1), (22, 0), (24, 0)], t)
    return t, crouch, air


def surfer(arm, f):
    """Lands with bent knees and both hands on his ears, and is thrown up again with everything flying"""
    t, c, a = phases(f)
    q, w = sin(tau * t / 12), cos(tau * t / 12)
    mix_ = lambda x, y: tuple(i + (j - i) * a for i, j in zip(x, y))
    arms = lambda s: (mix_((s * .88, -.20, .10), (s * .74, -.10 + .25 * s * q, .70)), mix_((-s * .50, -.18, .86), (s * .42, -.10 + .35 * s * w, .88)))
    legs = lambda s: (mix_((s * (.24 + .16 * c), -.62 * c - .04, -.95 + .30 * c), (s * .46, -.62 + .30 * s * q, -.55)), mix_((s * .02, .58 * c + .04, -.95 + .22 * c), (s * .20, .55 + .35 * s * q, -.66)))
    pose(arm, (10 * c - 9 * a, 5 * q * a, 7 * q * a), (0, 0, 0), (12 * c - 4 * a, 0, 5 * q * a), (12 * c - 8 * a, 0, 4 * q * a), (4 * c - 10 * a, 7 * q * a, 6 * w * a),
         ua=(arms(-1)[0], arms(1)[0]), fa=(arms(-1)[1], arms(1)[1]), th=(legs(-1)[0], legs(1)[0]), ca=(legs(-1)[1], legs(1)[1]), foot=((30 * a, 0, -14), (30 * a, 0, 14)))


def breaker(arm, f):
    """He is far too heavy to fly, so he only gets off the ground a little. He looks as if he had meant to"""
    t, c, a = phases(f)
    q = sin(tau * t / 12)
    mix_ = lambda x, y: tuple(i + (j - i) * a for i, j in zip(x, y))
    arms = lambda s: (mix_((s * .72, -.30, -.62), (s * .88, -.12, .02)), mix_((s * .10, -.86, .20), (s * .62, -.30, .72)))
    legs = lambda s: (mix_((s * (.34 + .24 * c), -.50 * c - .06, -.95 + .28 * c), (s * .46, -.34, -.80)), mix_((s * .06, .46 * c + .05, -.95 + .18 * c), (s * .14, .42, -.88)))
    pose(arm, (7 * c - 5 * a, 3 * q * a, 0), (0, 0, 0), (9 * c - 5 * a, 0, 0), (9 * c - 6 * a, 0, 0), (8 * c - 12 * a, 4 * q * a, 0),
         ua=(arms(-1)[0], arms(1)[0]), fa=(arms(-1)[1], arms(1)[1]), th=(legs(-1)[0], legs(1)[0]), ca=(legs(-1)[1], legs(1)[1]), foot=((34 * a, 0, -20), (34 * a, 0, 20)))


def save(master, file, name, fn, height):
    bpy.ops.wm.open_mainfile(filepath=ART + master, load_ui=False)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    arm.animation_data_clear()
    for o in list(bpy.data.objects):
        if o is not arm and (o.parent is not arm or o.name.startswith('Riptide')): bpy.data.objects.remove(o)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    old = next((i for i in bpy.data.images if i.name.startswith('face0')), None)
    if old and 'breaker' not in master:                                         # the corrected mouth, with clear skin under the nose
        new = bpy.data.images.load(ART + '/surfers/crowd/source/maps/surfer-face.png')
        new.colorspace_settings.name = old.colorspace_settings.name
        old.user_remap(new); bpy.data.images.remove(old); new.name = 'face0'; new.pack()
    scene = bpy.context.scene
    scene.render.fps = 24
    poses['GROUND'][name] = lambda f: flight(f, height)
    scene.frame_set(1); bpy.context.view_layer.update()                         # or the walk leaks into the first frame
    clip(arm, name, BEAT + 1, lambda f: grounded(arm, fn, name, (f - 1) % BEAT + 1), 1)
    rest(arm)
    for a in bpy.data.actions: a.use_fake_user = True
    play(name)
    scene.frame_start, scene.frame_end = 1, BEAT
    bpy.ops.object.select_all(action='DESELECT')
    for o in (arm, *arm.children): o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=ROOT + '/%s.glb' % file, export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    tidy = {'__name__': 'tidy', '__file__': 'x'}
    exec(open(os.path.join(SUPER, 'tidy.py'), encoding='utf8').read(), tidy)
    tidy['tidy_save'](ROOT + '/%s.blend' % file)
    print('OUT saved', file)


save('/surfers/surfer.blend', 'surfer-hop', 'Surfer_BeatHop', surfer, 1.35)
save('/surfers/tower-breaker.blend', 'breaker-hop', 'Breaker_BeatHop', breaker, .40)
