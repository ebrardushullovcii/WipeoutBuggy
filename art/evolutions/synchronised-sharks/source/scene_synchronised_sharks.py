# The pool has just opened round a group. ACT=leap: noses in. ACT=circle: fins up. Run by stage.py
PIECE = HOME + '/synchronised-sharks.blend'; OLD = AR + '/weapons-and-items/weapons.blend'; ACT = os.getenv('ACT', 'leap'); FRAME = int(os.getenv('F', '14' if ACT == 'leap' else '16'))
stretch(3, 450, back=float(os.getenv('BACK', '8.4')), side=.8, up=float(os.getenv('UP', '5.9')), look=(10.5, .55, 1.45))
AT = (11.6, float(os.getenv('SIDE', '1.4'))); c, a = road(*AT); h = max(height(c.x + 5 * math.cos(t), c.y + 5 * math.sin(t)) for t in (tau * i / 12 for i in range(12))); c = V((c.x, c.y, (c.z + h) / 2))
d = CAM - c; P_ = Matrix.Translation(c) @ Matrix.Rotation(math.atan2(d.y, d.x) + pi / 2 - .10, 4, 'Z')
HOLES = [(AT[0], AT[1], 6.0)]
if os.getenv('L5'):                 # the finished weapon at level 5, from the same place: six sharks, one of them huge, each after his own surfer
    HOLES = []
    for i, (m, s_, k, f) in enumerate(((10.5, .4, 2.0, 12), (7, -3.6, 1.15, 11), (8.5, 4.4, 1.15, 13), (13.5, -4.8, 1.15, 9), (15, 4.8, 1.15, 14), (17, -.4, 1.15, 12))):
        p, _ = road(m, s_); M = facing(p, CAM, yaw=(35, -50, 60, -70, 40, 10)[i]) @ Matrix.Scale(k, 4); place(still(OLD, 'Shark_Mesh', 'Shark_Bite', f), M); place(still(OLD, 'Shark_Ripple'), M); HOLES.append((m, s_, 1.2 + k * .8))
        kid(facing(M @ V((0, -1.75, .1)), M @ V((0, -9, 0))), 'Surfer_Blasted', 1 + 2 * i)
else:
    place(still(PIECE, 'SynchroPool_Mesh', 'Pool_Loop', 7), P_)
    for i in range(6):
        t = tau * (i + .5) / 6; p = V((3.4 * math.sin(t), -3.4 * math.cos(t), .30)); turn = Matrix.Rotation(t, 4, 'Z')
        M = P_ @ Matrix.Translation(p) @ turn @ (Matrix.Rotation(pi, 4, 'Z') if ACT == 'leap' else Matrix.Rotation(pi / 2, 4, 'Z'))
        for m in ('SynchroShark_Mesh', 'SynchroShark_Cap'): place(still(PIECE, m, 'Synchro_Leap' if ACT == 'leap' else 'Synchro_Circle', FRAME), M)
        if ACT == 'circle': place(still(OLD, 'Shark_Ripple'), M @ Matrix.Translation(Z * .02))
        else: place(still(OLD, 'Shark_Ripple'), P_ @ Matrix.Translation(V((2.6 * math.sin(t), -2.6 * math.cos(t), .30))) @ turn @ Matrix.Scale(.8, 4))
    for k in range(7):
        t = tau * k / 6 + .2; r = .80 if k else 0; q = P_ @ V((r * math.sin(t), -r * math.cos(t), 0)); kid(facing(q, P_ @ V((9 * math.sin(t), -9 * math.cos(t), 0)) if k else CAM), 'Surfer_Huddled', 1 + 3 * k)
b_ = CM @ Matrix.Translation((0, 1.98, .44)) @ Matrix.Rotation(pi, 4, 'Z'); place(still(OLD, 'ChumBucket_Mesh'), b_); os.getenv('L5') or place(still(PIECE, 'ChumBucket_Flowers_Mesh'), b_)
crowd(int(os.getenv('CROWD', '120')), HOLES, [], near=8, far=62)
if os.getenv('NEAR'):
    f = (c - CAM); f.z = 0; f.normalize(); shots([('pool-near', c - f * 9.0 + Z * 5.0, c + Z * 1.1, 32, -.35)]); raise SystemExit
shots([(scene + '-level-5' if os.getenv('L5') else scene if ACT == 'leap' else scene + '-circle', CAM, TGT, float(os.getenv('LENS', '26')), -.35)])
