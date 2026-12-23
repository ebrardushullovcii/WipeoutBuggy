# Two sticky balls at work on the coast: one rolls, full of surfers, and one has just gone off. Run by stage.py
SB = HOME + '/sticky-ball.blend'; WP = AR + '/weapons-and-items/weapons.blend'; q = random.Random(4)
stretch(2, 300, back=9.4, side=3.0, up=5.4, look=(13, 1.0, 2.0)); HERO = []; HOLES = []
HOW = ('Feet', 'Head', 'Feet', 'Back', 'Feet', 'Back', 'Feet', 'Head', 'Back', 'Feet', 'Back', 'Feet', 'Head', 'Feet')
TO_SURFER = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0))).transposed().to_4x4()        # bone axes -> surfer axes, the same as in views.py


def ball(m, side, clip, frame, yaw, full=14, mesh='StickyBall_Mesh'):
    p = road(m, side)[0] + Z * 2.0; M = facing(p, CAM, yaw=yaw); place(still(SB, mesh, clip, frame), M)
    rig = lib(SB)['StickyBall_Rig']
    for t_ in rig.animation_data.nla_tracks: t_.mute = t_.name != clip
    LAB.frame_set(frame); e = rig.evaluated_get(LAB.view_layers[0].depsgraph)
    spots = [e.pose.bones['stick_%02d' % (i + 1)].matrix.normalized() @ TO_SURFER for i in range(full)]
    for i, B_ in enumerate(spots):
        W_ = M @ B_; place(look(LOOKS[(i * 5 + i // 6) % 6], 'Surfer_Stuck' + HOW[i], 1 + i * 7, 0 if m < 20 else 1, False), W_)
    HERO.append((p + Z * .6, 3.4)); HOLES.append((m, side, 3.4))


ball(10.6, -3.9, 'Sticky_Roll', 30, 16)
bm_, bs_ = 15.5, 5.6; p = road(bm_, bs_)[0]; place(still(SB, 'GumBurst_Mesh', 'Gum_Burst', 7), facing(p, CAM)); HERO.append((p + Z * 2.4, 3.0)); HOLES += [(bm_, bs_, 4.4), (bm_ - 4, bs_ - .6, 2.4)]
for i in range(12):           # everybody who was stuck to it
    a = tau * i / 12 + .2; r = 3.4 + 1.1 * (i % 3); h = (2.6, 4.4, 3.4, 5.4)[i % 4]; w_ = p + V((cos(a) * r, sin(a) * r, h))
    kid(facing(w_, p, yaw=180) @ Matrix.Rotation(radians(-25 + 17 * (i % 4)), 4, 'X'), ('Surfer_Blasted', 'Surfer_BassDrop', 'Surfer_Swatted')[i % 3], 1 + 5 * i); HERO.append((w_, .8))
place(lib(WP)['BeachBlaster_Body'].data, CM @ Matrix.Translation((0, -.42, 2.13))); place(lib(WP)['BeachBlaster_Plunger'].data, CM @ Matrix.Translation((-.31, -.42, 2.53))); place(still(SB, 'BlasterGum_Mesh'), CM @ Matrix.Translation((0, -.42, 2.13)))
place(still(SB, 'StickyBall_LOD1', 'Sticky_Roll', 1), CM @ Matrix.Translation((0, -.42, 2.97)) @ Matrix.Rotation(pi, 4, 'Z') @ Matrix.Scale(.15, 4))
crowd(int(os.getenv('KIDS', '170')), HOLES, HERO, near=7, far=60)
views('sticky-ball')
