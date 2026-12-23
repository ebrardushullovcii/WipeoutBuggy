"""The people in the line: one, two, three, kick. New clips on the skeletons of the surfer and the tower breaker, in step with Bandleader_Conga.

python dancers.py          -> surfer-conga.blend and breaker-conga.blend with their .glb. The figure in each file is only there to look at.
"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit.py'), encoding='utf8').read())
exec(open(os.path.join(HERE, 'bandleader.py'), encoding='utf8').read())

GAP = .70                                   # metres from one surfer to the next
HOLD = 1.08                                 # from a tower breaker to the surfer in front of him
poses = {'__file__': os.path.join(MORE, 'surfers.py'), '__name__': 'poses'}
_args, sys.argv = sys.argv, ['x']
exec(open(poses['__file__'], encoding='utf8').read(), poses)
sys.argv = _args
pose, bone_to, grounded = poses['pose'], poses['bone_to'], poses['grounded']
shoulders = {}                              # frame -> where the surfers' shoulders are, for the hands of the tower breaker


def steps(arm, f, big=0, **arms):
    """Hips and feet. The hips lead, the shoulders stay almost still, so the hands behind can hold on"""
    t = f - 1
    w, (b, p) = sway(t), beat(t)
    legs = {}
    for s in (1, -1):
        k, up = kick(t, s), lift(t, s)
        out = .14 + .05 * s * w
        th = V((s * (out + .85 * k), -.12 - .62 * up - .55 * k, -.95 + .28 * up + .72 * k))
        ca = V((s * (.02 + .80 * k), .20 + .55 * up - .50 * k, -.95 + .80 * k))
        legs[s] = th, ca, (26 * up - 34 * k, 0, s * 12)
    k = kick(t, 1) - kick(t, -1)
    pose(arm, (4, 9 * w - 5 * k, 13 * w), ((.075 + .04 * big) * w, 0, 0), (5, -7 * w + 3 * k, -6 * w), (6, -8 * w + 3 * k, -11 * w), (-8 + 5 * cos(tau * p), 7 * w + 6 * k, -4 * w),
         th=(legs[-1][0], legs[1][0]), ca=(legs[-1][1], legs[1][1]), foot=(legs[-1][2], legs[1][2]), **arms)


def reach(arm, side, target, point, out):
    """Two-bone reach: the wrist goes to target, the elbow out and down, the hand points along point"""
    P = arm.pose.bones
    I3 = Matrix.Identity(3)
    a = P['upperarm.' + side].head.copy()
    l1, l2 = P['upperarm.' + side].bone.length, P['forearm.' + side].bone.length
    d = target - a
    r = min(d.length, (l1 + l2) * .995)
    d.normalize()
    c = (l1 * l1 + r * r - l2 * l2) / (2 * l1 * r)
    n = V(out)
    n = (n - d * n.dot(d)).normalized()
    e = a + d * l1 * c + n * l1 * sqrt(max(0, 1 - c * c))
    bone_to(arm, 'upperarm.' + side, (e - a).normalized(), I3)
    bone_to(arm, 'forearm.' + side, (a + d * r - e).normalized(), I3)
    bone_to(arm, 'hand.' + side, V(point).normalized(), I3)


def bounce(f):
    b, p = beat(f - 1)
    return .035 * sin(pi * p)


def surfer(arm, f):
    """Hands on the shoulders of the one in front, who dances exactly the same"""
    steps(arm, f)
    front = {}
    for s, side in ((1, 'L'), (-1, 'R')):
        h = arm.pose.bones['upperarm.' + side].head
        front[side] = h.copy()
    for s, side in ((1, 'L'), (-1, 'R')):
        reach(arm, side, front[side] + V((-s * .02, -GAP + .13, .10)), (-s * .10, -.93, -.30), (s * .9, 0, -.6))
    shoulders[f] = front


def first(arm, f):
    """Nobody to hold on to, so both arms go up"""
    t = f - 1
    w, a = sway(t), tau * t / BEAT
    steps(arm, f, ua=((-.50 - .30 * w, -.20, .82), (.50 - .30 * w, -.20, .82)), fa=((-.10 - .55 * w, -.18 - .12 * sin(a), .92), (.10 - .55 * w, -.18 - .12 * sin(a), .92)))


def breaker(arm, f):
    """Enormous, and light on his feet. He holds the little one in front of him very carefully"""
    steps(arm, f, big=1)
    for s, side in ((1, 'L'), (-1, 'R')):
        reach(arm, side, shoulders[f][side] + V((s * .02, -HOLD + .20, .17)), (-s * .12, -.90, -.40), (s, 0, -.25))


def save(master, file, clips):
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
    for name, fn in clips.items():
        poses['GROUND'][name] = bounce
        scene.frame_set(1)
        if arm.animation_data:
            for t in arm.animation_data.nla_tracks: t.mute = True
        clip(arm, name, 8 * BEAT + 1, lambda f: grounded(arm, fn, name, (f - 1) % (8 * BEAT) + 1), 2)
    rest(arm)
    for a in bpy.data.actions: a.use_fake_user = True
    play(next(iter(clips)))
    scene.frame_start, scene.frame_end = 1, 8 * BEAT
    for t in arm.animation_data.nla_tracks: t.mute = False
    bpy.ops.object.select_all(action='DESELECT')
    for o in (arm, *arm.children): o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=ROOT + '/%s.glb' % file, export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='AUTO')
    play(next(iter(clips)))
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    bpy.ops.file.pack_all()
    tidy = {'__name__': 'tidy', '__file__': 'x'}
    exec(open(os.path.join(SUPER, 'tidy.py'), encoding='utf8').read(), tidy)
    tidy['tidy_save'](ROOT + '/%s.blend' % file)
    print('OUT saved', file)


if __name__ == '__main__':
    save('/surfers/surfer.blend', 'surfer-conga', {'Surfer_Conga': surfer, 'Surfer_Conga_First': first})
    save('/surfers/tower-breaker.blend', 'breaker-conga', {'Breaker_Conga': breaker})
