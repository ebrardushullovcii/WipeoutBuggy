# The jug goes over on road 3: one flying gulp, one splash, and the Board Giant is a milkshake. Run by shot.py
FB = ROOT_ + '/flamingo-blender.blend'; SM = ROOT_ + '/smoothie.blend'; SB = ROOT_ + '/surfer-ballet.blend'; BG = AR + '/bosses/board-giant.blend'
stretch(3, int(os.getenv('I0', '430')), back=10.5, side=3.6, look=(16, .8, 5.7), up=6.6)
T4 = Matrix.Translation; ON = CM @ T4((0, .28, 2.18)) @ Matrix.Rotation(pi, 4, 'Z'); HOLES = []; HERO = []; q = random.Random(5)
place(still(FB, 'MusicBlender_Mesh', 'MusicBlender_Blend', 2), ON); place(still(SM, 'SmoothieJug_Mesh', 'SmoothieJug_Pour', 9), ON)
m, s_ = 17, -3.6; p = road(m, s_)[0]; B = lay(p, Matrix.Rotation(radians(6), 3, 'Z') @ (CAM - p), 2)
for n in [n for n, o in lib(BG).items() if o.type == 'MESH' and n.startswith('BG_S') and '0' in n[4:].split('_')[0] and not n.endswith(('LOD1', 'LOD2'))]: place(still(BG, n), B)
HERO.append((p + Z * 9, 4.5)); HOLES.append((m, s_, 5.2))
place(still(SM, 'SmoothieHat_Mesh', 'SmoothieHat_Idle', 10), B @ T4((0, -.35, 13.1)) @ Matrix.Scale(2.35, 4))
FY = -3.3; F = B @ V((0, FY, 10.4)); place(still(SM, 'SmoothieSplash_Mesh', 'SmoothieSplash_Burst', 7), B @ T4((0, FY, 9.5)) @ Matrix.Scale(1.15, 4))
A_ = ON @ V((0, 0, .9)); d = F - A_
for t, k, c in ((.33, .85, 4),):     # a gulp on its way, nose first along the arc
    a = A_ + d * t + Z * 5.0 * 4 * t * (1 - t) * .5; w = (d + Z * 10 * (1 - 2 * t)).normalized(); place(still(SM, 'SmoothieBlob_Mesh', 'SmoothieBlob_Fly', c), T4(a) @ (-w).to_track_quat('Y', 'Z').to_matrix().to_4x4() @ Matrix.Scale(k, 4)); HERO.append((a, 1.2))
for dm, ds, k in ((-3.6, -2.6, 1.7), (-4.4, 2.4, 1.2), (-1.0, -4.4, 1.0)):
    g, h = road(m + dm, s_ + ds)[0], road(m + dm + 1, s_ + ds)[0]; place(still(SM, 'SmoothiePuddle_Mesh'), lay(g, g - h, 1) @ T4(Z * .03) @ Matrix.Rotation(q.uniform(0, 6), 4, 'Z') @ Matrix.Scale(k, 4)); HOLES.append((m + dm, s_ + ds, k + .5))
for a, c, f in ((-75, 'Ballerina_Pirouette', 2), (70, 'Ballerina_Curtsy', 9), (180 - 40, 'Ballerina_Pirouette', 9)):
    x, y = 5.9 * cos(radians(a)), 5.9 * sin(radians(a)); g = road(x, y)[0]; place(still(FB, 'SawBallerina_Mesh', c, f), facing(g, CAM, yaw=q.uniform(-14, 14))); HOLES.append((x, y, 2.7)); HERO.append((g + Z * 3.2, 1.7))
crowd(150, HOLES, HERO, near=8, far=66)
views('smoothie')
