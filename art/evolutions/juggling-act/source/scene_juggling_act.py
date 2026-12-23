# Three in the air, one on his way, and the octopus finally watching. Run by stage.py
PIECE = HOME + '/juggling-act.blend'; UP = V((0, .08, .25)); FRAME = int(os.getenv('F', '30'))
stretch(3, 450, back=float(os.getenv('BACK', '9.4')), side=1.2, up=4.6, look=(9, .5, 3.5))
seat = CM @ Matrix.Translation((0, .35, 2.18))
octo = seat @ Matrix.Rotation(pi, 4, 'Z'); SIZE = .92      # at .92 he does not touch the parts beside him
if os.getenv('L5'):                 # the finished weapon at level 5, from the same place
    OLD = AR + '/more-weapons/giant-octopus.blend'; HOLES = []; base = octo @ UP; k = 14 / 9
    for m in ('Octopus_Mesh', 'Octopus_Chair'): place(still(OLD, m, 'Octopus_Swat', 8), octo)
    for turn, f in ((58, 1), (20, 12), (-22, 20), (-60, 7)):
        tip = (2.4 * k - base.z + CM.translation.z) / (9 * k)
        place(still(OLD, 'OctoArm_Mesh', 'Arm_Swat', f), Matrix.Translation(base) @ CM.to_quaternion().to_matrix().to_4x4() @ Matrix.Rotation(radians(turn), 4, 'Z') @ Matrix.Rotation(-tip, 4, 'X') @ Matrix.Scale(k, 4))
    for m, s_ in ((12.5, -4), (12.5, 4.6), (7, -8)):
        c = road(m, s_)[0]; HOLES.append((m, s_, 2.4))
        for i in range(4): t = tau * i / 4 + m; g = on(c.x + 1.5 * math.cos(t), c.y + 1.5 * math.sin(t), .25 * (i % 2)); kid(facing(g, CAM, yaw=70 * i), 'Surfer_Swatted', 4 + 5 * i)
else:
    for m in ('Juggler_Mesh', 'Juggler_Chair'): place(still(PIECE, m, 'Juggler_Juggle', FRAME), octo @ Matrix.Scale(SIZE, 4))
    base = octo @ (UP * SIZE); ahead = Matrix.Translation(base) @ CM.to_quaternion().to_matrix().to_4x4()
    K = 1.
    def arm(clip, f, turn=0., k=K): place(still(PIECE, 'GrabArm_Mesh', clip, f), ahead @ Matrix.Rotation(radians(turn), 4, 'Z') @ Matrix.Scale(k, 4))
    def carried(rig, clip, f, bone, M): B_, h = bone_at(PIECE, rig, clip, f, bone); return M @ B_ @ Matrix.Translation(h)
    def upright(M, k=1.): return Matrix.Translation(M.translation) @ M.to_quaternion().to_matrix().to_4x4() @ Matrix.Scale(k, 4)
    arm('Juggle_L', FRAME); arm('Juggle_R', FRAME)
    for j in range(3):
        M = ahead @ Matrix.Scale(K, 4); kid(upright(carried('JuggledSurfers_Rig', 'Juggle_Surfers', FRAME, 'surfer_%d' % (j + 1), M)), 'Surfer_Juggled', 1 + 7 * j)
    HOLES = [(6, 0, 3.2)]
    # the third arm has just picked one up, the fourth has just thrown one into the crowd
    if not os.getenv('PLAIN'):
        side = ahead @ Matrix.Rotation(radians(66), 4, 'Z') @ Matrix.Scale(K, 4); arm('Arm_Grab', 18, 66)
        B_, h = bone_at(PIECE, 'GrabArm_Rig', 'Arm_Grab', 18, 'hold'); kid(upright(side @ B_ @ Matrix.Translation(h) @ Matrix.Rotation(radians(90), 4, 'Y')), 'Surfer_Juggled', 12)
        arm('Arm_Throw', 16, -82)
        p, a = road(17, 5.6); q = p + Z * 2.6; kid(facing(q, road(24, 4)[0] + Z * .5), 'Surfer_Thrown', 4)
        hit = road(22, 4.4)[0]
        for k in range(6):
            t = tau * k / 6; g = on(hit.x + 1.7 * math.cos(t), hit.y + 1.7 * math.sin(t), .7 + .5 * (k % 3)); kid(facing(g, CAM, yaw=60 * k, pitch=30 - 20 * k, roll=25 * k), 'Surfer_Blasted', 1 + 2 * k)
        HOLES += [(22, 4.4, 3.2)]
crowd(int(os.getenv('CROWD', '120')), HOLES, [], near=9.5, far=60)
shots([(scene + ('-level-5' if os.getenv('L5') else ''), CAM, TGT, 24, -.35)])
