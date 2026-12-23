"""Extra clips on the characters' own 20 bones: python surfers.py <evolution> [look]

static-cling    surfer-cling.blend and breaker-cling.blend
hall-of-mirrors surfer-mirror.blend, with the hand mirror as an extra mesh on the same skeleton
With look, nothing is saved. A picture of every clip lands in work/look-<file>.png.
"""
exec(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'kit.py'), encoding='utf8').read())
# posing tools of the last four weapons, without their own clips being saved
_old = open(LAST + '/source/surfers.py', encoding='utf8').read(); exec(_old[_old.index('def world_turn'):_old.index("if ARGS and ARGS[0]=='save'")])
LOOK = 'look' in ARGS


def hang(arm, bone, point):
    """Moves the whole body so that a point of the resting body, carried by a bone, is at the origin: that is where the peg bites."""
    bpy.context.view_layer.update(); b = arm.pose.bones[bone]; at = b.matrix @ b.bone.matrix_local.inverted() @ V(point)
    p = arm.pose.bones['pelvis']; p.location += p.bone.matrix_local.to_3x3().transposed() @ -at


# ---- Static Cling: root at the bite of the peg
def by_toe(arm, f):
    # upside down on one flip-flop, like a sock. The free leg looks for the ground, on the wrong side
    a = tau * (f - 1) / 48; q = sin(a); w = sin(3 * a)
    pose(arm, (4 * sin(2 * a), 180 + 5 * sin(a - .7), 6 * q), (0, 0, 0), (0, 3 * q, 0), (-6, 5 * q, 0), (-14 + 4 * sin(2 * a), 0, 12 * q),
         ua=((-.62 - .12 * w, -.20, .74), (.62 - .12 * w, -.20, .74)), fa=((-.42 - .28 * w, -.34, .84), (.42 - .28 * w, -.34, .84)),
         th=((-.06, -.04, -1), (.62, -.42 - .20 * w, -.62)), ca=((-.02, .02, -1), (.10, .74 + .18 * w, -.40)), foot=((58, 0, 0), (20 + 14 * w, 0, 10)))
    hang(arm, 'foot.R', (-.225, -.10, .055))


def by_shorts(arm, f):
    # by the seat of the shorts. Still running, and still sure he is getting somewhere
    a = tau * (f - 1) / 24; s, c = sin(a), cos(a)
    pose(arm, (66 + 3 * sin(2 * a), 4 * s, 0), (0, 0, 0), (6, 0, 4 * s), (8, 0, 6 * s), (-46, 0, 5 * s),
         ua=((-.40, -.80 - .10 * s, .42 * s), (.40, -.80 + .10 * s, -.42 * s)), fa=((-.12, -.74, .52 + .3 * s), (.12, -.74, .52 - .3 * s)),
         th=((-.14, -.62 - .30 * s, -.58 + .20 * s), (.14, -.62 + .30 * s, -.58 - .20 * s)), ca=((-.08, .10 - .42 * c, -.90), (.08, .10 + .42 * c, -.90)), foot=((16 * c, 0, 0), (-16 * c, 0, 0)))
    hang(arm, 'pelvis', (0, .175, .76))


def plop(arm, f):
    # the link breaks: lands on his head, tips over, and sits there with stars in his eyes. Plays once
    t = f - 1; w = sin(t * .5) * smoothstep(16, 20, t) * (1 - smoothstep(26, 34, t))
    head = dict(body=(0, 180, 0), at=(0, 0, 0), spine=(0, 0, 0), chest=(-4, 0, 0), head=(0, 0, 0), ua=((-.70, -.20, .55), (.70, -.20, .55)), fa=((-.50, -.30, .80), (.50, -.30, .80)), th=((-.25, -.10, -.96), (.35, -.30, -.88)), ca=((-.20, .30, -.92), (.25, .50, -.82)), foot=((20, 0, 0), (20, 0, 0)))
    squash = dict(head, spine=(16, 0, 0), chest=(20, 0, 0), head=(26, 0, 0), th=((-.60, -.62, -.40), (.60, -.62, -.40)), ca=((-.40, .30, -.80), (.40, .30, -.80)), ua=((-.92, -.10, .30), (.92, -.10, .30)))
    tip = dict(head, body=(-20, 84, 0), th=((-.40, -.70, -.50), (.40, -.60, -.60)))
    sit = dict(body=(-18, 0, 0), at=(0, 0, 0), spine=(8, 0, 0), chest=(14, 0, 0), head=(4, 0, 0), ua=((-.52, .40, -.70), (.52, .40, -.70)), fa=((-.36, .10, -.92), (.36, .10, -.92)), th=((-.46, -.86, -.10), (.46, -.86, -.10)), ca=((-.26, -.94, -.02), (.26, -.94, -.02)), foot=((-52, 0, -20), (-52, 0, 20)))
    k = keyed(t, (0, head), (3, squash), (6, dict(head, body=(0, 172, 0))), (11, tip), (15, sit), (36, sit)); k = dict(k, head=(k['head'][0] + 6 * abs(w), 15 * w, 10 * w), chest=(k['chest'][0], 6 * w, 0)); pose(arm, **k)


def scruff(arm, f):
    # the tower breaker, by the collar like a kitten. Every kitten goes limp then, and so does he
    a = tau * (f - 1) / 72; q = sin(a)
    pose(arm, (14 + 3 * sin(2 * a), 5 * q, 8 * sin(a - .5)), (0, 0, 0), (12, 0, 0), (14, 0, 3 * q), (2 + 3 * sin(2 * a), 5 * q, 5 * q),
         ua=((-.46, -.80, -.42), (.46, -.80, -.42)), fa=((.30, -.76, -.10 + .10 * q), (-.30, -.76, -.10 - .10 * q)), hand=((62, 0, 0), (62, 0, 0)),
         th=((-.42, -.86, -.30 + .06 * q), (.42, -.86, -.30 - .06 * q)), ca=((-.06, .34 + .10 * q, -.90), (.06, .34 - .10 * q, -.90)), foot=((26, 0, 6), (26, 0, -6)))
    hang(arm, 'chest', (0, .40, 1.86))


# ---- Hall of Mirrors: root on the ground
def admire(arm, f):
    # the beam finds him, and he finds himself. That is why it bounces: every surfer carries a mirror
    a = tau * (f - 1) / 48; q = sin(a); w = sin(4 * a) * max(0, sin(a))
    pose(arm, (-4, 5 * q, 10 + 5 * q), (.05 * q, 0, -.03), (-4, -5 * q, 0), (-6, -4 * q, -4), (4 + 3 * sin(2 * a), 14 * q, -22 + 12 * q), ua=((-.62, -.66, .08), (.72, .10, .60)), fa=((.10, -.62, .78), (-.56 + .10 * w, -.18, .80)), hand=((0, 0, 0), (0, -60 + 14 * w, 0)),
         th=((-.20, -.08, -.97), (.26, -.30, -.92)), ca=((-.06, .10, -.99), (.06, .44, -.90)), foot=((0, 0, -10), (24, 0, 16)))


def dazzled(arm, f):
    # and then the light is gone and there are only spots. Feels his way with both hands. Plays once
    t = f - 1; k = smoothstep(0, 5, t); w = sin(t * .7) * k * (1 - smoothstep(26, 36, t))
    pose(arm, (-10 * k + 10 * smoothstep(8, 16, t), 9 * w, 14 * w), (.04 * w, 0, -.05 * k), (4, 5 * w, 0), (6, 0, 8 * w), (-14 * k + 8 * smoothstep(8, 16, t), 10 * w, 20 * w),
         ua=((-.42 - .20 * w, -.84, -.06 + .20 * w), (.42 - .20 * w, -.84, -.06 - .20 * w)), fa=((-.18 - .30 * w, -.94, .26), (.18 - .30 * w, -.94, .26)), hand=((-60, 0, 0), (-60, 0, 0)),
         th=((-.16, -.24 - .25 * w, -.94), (.16, -.24 + .25 * w, -.94)), ca=((-.10, .30, -.94), (.10, .30, -.94)), foot=((0, 0, -10), (0, 0, 10)))


def pocket_mirror(arm):
    """A pink hand mirror in his right hand, as big as his head. Shrink it to nothing, or hide it, when nobody looks into it."""
    global COL
    materials(); COL = bpy.context.scene.collection; b = B(); b.bone = 'hand.R'; h = arm.data.bones['hand.R']; at = h.head_local + V((-.01, -.045, .045))
    with b.on(Matrix.Translation(at) @ T(r=(-8, 0, -24))):
        b.tube([(0, 0, -.13), (0, 0, -.10), (0, 0, .02), (0, 0, .13)], [.026, .034, .026, .032], 'pink', 9, ends=True)
        c = V((0, 0, .335)); b.tube([c + V((.205 * sin(t), 0, .225 * cos(t))) for t in (tau * i / 24 for i in range(24))], (.034, .030), 'pink', 8, up=Y, closed=True)
        b.disc(c + V((0, .012, 0)), Y, (.200, .220), 'pocket', 24, bulge=.012); b.disc(c - V((0, .012, 0)), -Y, (.200, .220), 'ball4', 24, bulge=.030)
        b.prism(star(.115, .5, 5), .020, 'glowgold', 'glowgold', .004, FRONT(c - V((0, .040, 0))))
    b.make('Extra_PocketMirror', None, rig=arm, sharp=60)


SETS = {'static-cling': [('surfer-cling', '/surfers/surfer.blend', {'Surfer_Cling_Toe': (49, by_toe), 'Surfer_Cling_Shorts': (25, by_shorts), 'Surfer_Plop': (37, plop)}, None),
                         ('breaker-cling', '/surfers/tower-breaker.blend', {'Breaker_Cling': (73, scruff)}, None)],
        'hall-of-mirrors': [('surfer-mirror', '/surfers/surfer.blend', {'Surfer_Admire': (49, admire), 'Surfer_Dazzled': (37, dazzled)}, pocket_mirror)]}
GROUND = {'Surfer_Plop': lambda f: .16 * max(0, sin(pi * (f - 7) / 8)) if 7 < f < 15 else 0, 'Surfer_Admire': lambda f: 0, 'Surfer_Dazzled': lambda f: 0}


def picture(arm, clips, name):
    """Four frames of every clip in one row."""
    kids = [o for o in bpy.data.objects if o.type == 'MESH' and o.find_armature() == arm and not o.hide_render]; out = []; big = 1.6 if 'breaker' in name else 1
    for r, (n, (k, fn)) in enumerate(clips.items()):
        play(n)
        for c in range(4):
            bpy.context.scene.frame_set(1 + c * (k - 1) // 4 if n not in ('Surfer_Plop', 'Surfer_Dazzled') else (1, 4, 11, 30)[c]); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
            M = Matrix.Translation((c * 2.3, 0, -r * 2.5 + (1.9 if 'Cling' in n else 0))) @ T(r=(6, 0, 0)) @ T(r=(0, 0, (-25, -25, -25, 60)[c]), s=1 / big)
            for o in kids:
                if 'Extra' in o.name and n == 'Surfer_Dazzled': continue
                m = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); m.transform(M @ o.matrix_world); out.append(m)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    s = bpy.context.scene; s.world = bpy.data.worlds.new('w'); studio(); rows = len(clips)
    for m in out: s.collection.objects.link(bpy.data.objects.new('v', m))
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(9.4, 2.55 * rows); o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o; o.location = (3.45, -40, 1.0 - (rows - 1) * 1.25); o.rotation_euler = (pi / 2, 0, 0); c.clip_end = 200
    s.cycles.device = 'CPU'; s.cycles.samples = 12; s.render.resolution_x = 1500; s.render.resolution_y = int(1500 * 2.55 * rows / c.ortho_scale); s.render.filepath = WORK + f'/look-{name}.png'; bpy.ops.render.render(write_still=True)


for FILE, MASTER, clips, extra_ in SETS[NAME]:
    arm = library()
    if extra_: extra_(arm)
    for n, (k, fn) in clips.items():
        if arm.animation_data:
            for t in arm.animation_data.nla_tracks: t.mute = True       # or an earlier clip leaks into the first frame
        bpy.context.scene.frame_set(1); clip(arm, n, k, lambda f: grounded(arm, fn, n, f), 1)
    for p in arm.pose.bones: p.matrix_basis = I4.copy()
    if LOOK: picture(arm, clips, FILE); continue
    for a in bpy.data.actions: a.use_fake_user = True
    play(next(iter(clips))); bpy.context.scene.render.fps = 24; bpy.context.scene.frame_set(1); bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=f'{ROOT}/{FILE}.blend', compress=True)
    for t in arm.animation_data.nla_tracks: t.mute = False
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.objects:
        if o.type in ('MESH', 'ARMATURE') and (o == arm or o.parent == arm): o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{ROOT}/{FILE}.glb', export_format='GLB', use_selection=True, export_animation_mode='NLA_TRACKS', export_force_sampling=True, export_image_format='JPEG')
    print('OUT saved', FILE)
