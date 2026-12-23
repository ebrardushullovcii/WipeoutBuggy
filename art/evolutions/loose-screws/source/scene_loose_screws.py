"""Two are still on the car, two have let go, and the boards come in halves. Run by stage.py."""
LS = HOME + '/loose-screws.blend'; MW = AR + '/more-weapons/saw-wheels.blend'
stretch(3, 430, back=8.6, side=2.0, up=5.4, look=(6.5, .4, 1.0))
look('kip', 'Run', 1)
HUBS = (((1.19, -1.045, .493), -16, 0), ((1.225, 1.04, .569), 16, 1), ((-1.19, -1.045, .493), 196, 1), ((-1.225, 1.04, .569), 164, 0))      # place, turn, still on the car?
for i, (p, a, on_) in enumerate(HUBS):
    M = CM @ Matrix.Translation(p) @ Matrix.Rotation(radians(a), 4, 'Z'); place(still(LS, 'SawHub_Mesh', 'Hub_Hold' if on_ else 'Hub_Wait', 5), M)
    if on_: place(still(LS, 'RoundSaw_Mesh', 'Round_Cut', 1 + 2 * i), M @ Matrix.Translation((1.32, 0, 0)))
HERO = []; HOLES = [(1.5, 0, 4.2)]
for m, s_, dm, ds, f, c, k in ((4.6, -4.4, .55, -1, 4, 'Round_Roll', 1.3), (7.6, 3.2, .9, .8, 7, 'Round_Roll', 1.3)):
    p, q_ = road(m, s_)[0], road(m + dm, s_ + ds)[0]; w = p + Z * 1.04 * k; place(still(LS, 'RoundSaw_Mesh', c, f), facing(w, V((q_.x, q_.y, w.z))) @ Matrix.Scale(k, 4)); HERO.append((w, 1.5)); HOLES += [(m, s_, 1.8), (m + dm * 2, s_ + ds * 2, 1.2)]
    puffs([p - (q_ - p).normalized() * (.5 + .5 * i) + Z * .12 for i in range(4)], .28)
for m, s_, f in ((8.6, -.6, 7), (6.6, -7.0, 13), (10.2, 5.4, 19), (4.0, 5.6, 1)):      # one foot on each half
    p = road(m, s_)[0]; M = facing(p, CAM, yaw=90 + 6 * s_); kid(M, 'Surfer_Sawn', f); [place(still(MW, 'HalfBoard_' + n, None, 1), M @ Matrix.Translation((0, .115 if n == 'A' else -.115, .05))) for n in 'AB']; HOLES.append((m, s_, 1.2)); HERO.append((p + Z, .8))
for m, s_, z, f in ((6.4, -2.2, 2.4, 5), (9.4, 2.2, 3.0, 9)): p = road(m, s_)[0] + Z * z; kid(facing(p, CAM, yaw=20 * s_, roll=12 * s_), 'Surfer_Blasted', f); HERO.append((p, .8))
crowd(150, HOLES, HERO, near=8, far=62)
views('loose-screws', lens=27)
