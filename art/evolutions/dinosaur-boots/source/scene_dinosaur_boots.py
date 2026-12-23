# The buggy has just landed, and the boots stomp on into the crowd without it. LEVEL5=1 shows today's meteor landing from the same camera. Run by shot.py
import bmesh
ML = AR + '/more-weapons/meteor-landing.blend'; DB = ROOT_ + '/dinosaur-boots.blend'; SQ = AR + '/whale-drop/squashed-surfer.blend'; OLD = os.getenv('LEVEL5') == '1'
stretch(int(os.getenv('RD', '4')), int(os.getenv('I0', '300')), back=10.5, side=2.4, up=6.4, look=(11.5, .4, 1.7)); q = random.Random(8); HERO = []; HOLES = []
def piece(names, clip, f, M):
    for n in names: place(still(ML, n, clip, f), M)
PRINT = ('Footprint_Lava', 'Footprint_Rim', 'Footprint_Chunks')
def print_(m, s_, k, f=25, z=.05): p = road(m, s_)[0]; piece(PRINT[:3 if f < 20 else 2], 'Footprint_Stomp', f, lay(p + Z * z, -d2, 4 * k) @ Matrix.Scale(k, 4)); return p
def flying(m, s_, n, r0, h1, clip='Surfer_Blasted'):
    for i in range(n):
        a = tau * i / n + q.uniform(-.25, .25); r_ = r0 * q.uniform(.9, 1.6); p = road(m + r_ * cos(a) * .8, s_ + r_ * sin(a))[0] + Z * q.uniform(1.7, h1)
        if not hides(p, HERO, -.4): kid(facing(p, CAM, yaw=q.uniform(-100, 100), roll=q.uniform(-30, 30)), clip, 1 + q.randrange(12))
RX = CM @ Matrix.Translation((.07, 1.72, 1.505)) @ Matrix.Rotation(pi, 4, 'Z'); place(still(ML, 'Rex_Mesh', 'Rex_Wave' if not OLD else 'Rex_Brace', 5 if not OLD else 13), RX)
if OLD:
    print_(1.5, 0, 1.0, 25); HOLES.append((1.5, 0, 6.2))
    for m, s_, z, yaw in ((14, -3.6, 3.6, 26), (20, 5.0, 6.4, -24)):
        print_(m, s_, .72, 8); p = road(m, s_)[0]; HOLES.append((m, s_, 4.2)); HERO.append((p + Z * z, 1.6)); M = facing(p + Z * z, CAM, yaw=yaw, pitch=22) @ Matrix.Scale(1.45, 4)
        for n in ('Meteor_Rock', 'Meteor_Collar', 'Meteor_Fire', 'Meteor_Scarf_1', 'Meteor_Scarf_2'): place(still(ML, n, 'Meteor_Fly', 5), M)
        flying(m, s_, 9, 3.2, 5.2)
else:
    place(still(DB, 'RexBoots_Mesh'), RX); print_(-3.2, -1.0, .9, 25)
    M0, S0 = 13.6, -1.7; p = road(M0, S0)[0]; fr = int(os.getenv('F', '5'))
    # the boots walk away from the car. In the picture the ground under both feet decides how they stand
    B_ = lay(p, -d2, 3.4); place(still(DB, 'DinoBoots_Mesh', 'Boots_Walk', fr), B_ @ Matrix.Translation(Z * .10)); HERO += [((B_ @ V((1.6, -1.6, 2.2))), 2.4), ((B_ @ V((-1.6, 1.6, 2.2))), 2.4)]
    def hole(x, y, r): w_ = B_ @ V((x, y, 0)) - j; HOLES.append((-w_.dot(d2), -w_.dot(n2), r))
    hole(1.6, -2.2, 3.0); hole(-1.6, 1.2, 2.8); hole(1.6, 5.6, 2.3); hole(-1.6, 9.8, 2.3)
    for x, y, k, f in ((1.62, -1.7, .43, 9), (1.62, 6.4, .38, 25), (-1.62, 10.4, .38, 25)):
        w_ = B_ @ V((x, y, 0)); c = on(w_.x, w_.y); piece(PRINT[:3 if f < 20 else 2], 'Footprint_Stomp', f, lay(c + Z * .05, -d2, 2) @ Matrix.Scale(k, 4))
    for x, y, yaw, f in ((1.5, 6.6, 195, 3), (-1.5, 10.4, 150, 12), (4.4, 3.6, 215, 20)):      # flat, but fine
        w_ = B_ @ V((x, y, 0)); M = lay(on(w_.x, w_.y) + Z * .12, d2, 1) @ Matrix.Rotation(radians(yaw), 4, 'Z'); place(still(SQ, 'Squashed_LOD0', 'Squashed_Flat_Loop', f), M)
    w_ = B_ @ V((1.6, -2.0, 0)); flying(-(w_ - j).dot(d2), -(w_ - j).dot(n2), 13, 3.0, 5.4); puffs([on(*(w_ + V((cos(t), sin(t), 0)) * 2.5).xy, .2) for t in np.linspace(0, tau, 12)[:-1]], .40)
crowd(int(os.getenv('KIDS', '190')), HOLES, HERO, near=7, far=64)
if OLD: puffs([road(m + 3.4 * cos(t), s_ + 3.4 * sin(t))[0] for m, s_ in ((14, -3.6), (20, 5.0)) for t in np.linspace(0, tau, 10)[:-1]], .36)
views('level-5' if OLD else 'dinosaur-boots', lens=30, ex=-.25)
