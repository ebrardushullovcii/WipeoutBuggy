# The whole company around the car on road 3, the road of Sharknado, with the same camera and light. Run by shot.py
FB = ROOT_ + '/flamingo-blender.blend'; SB = ROOT_ + '/surfer-ballet.blend'; stretch(3, int(os.getenv('I0', '430')), look=(15, 1.5, 3.6), up=6.0)
place(still(FB, 'MusicBlender_Mesh', 'MusicBlender_Blend', 2), CM @ Matrix.Translation((0, .28, 2.18)) @ Matrix.Rotation(pi, 4, 'Z')); q = random.Random(5); HERO = []; HOLES = []
# two rings, turning against each other: four dancers close to the car, seven further out. (angle from straight ahead, distance, clip, frame)
RINGS = [(-46 + 90 * i, 5.9, *c) for i, c in enumerate((('Ballerina_Pirouette', 2), ('Ballerina_Pirouette', 9), ('Ballerina_Curtsy', 9), ('Ballerina_Curtsy', 30)))] + [(-3 + 360 / 7 * i, 11.1, *c) for i, c in enumerate((('Ballerina_Leap', 11), ('Ballerina_Pirouette', 24), ('Ballerina_Pirouette', 5), ('Ballerina_Curtsy', 20), ('Ballerina_Curtsy', 5), ('Ballerina_Pirouette', 7), ('Ballerina_Pirouette', 3)))]
for a, r_, c, f in RINGS:
    m, s_ = r_ * cos(radians(a)), r_ * sin(radians(a)); p = road(m, s_)[0] if abs(m) > .1 else j.copy(); w = j - d2 * m - n2 * -s_ if 0 else p
    far = 0 if (w - CAM).length < 24 else 1; place(still(FB, 'SawBallerina_Mesh' if not far else 'SawBallerina_LOD1', c, f), facing(w, CAM, yaw=q.uniform(-14, 14))); HOLES.append((m, s_, 2.7)); HERO.append((w + Z * 3.2, 1.7))
for i in range(int(os.getenv('KIDS', '15'))):   # the ones they have caught leave on tiptoe
    for _ in range(60):
        m, s_ = q.uniform(5, 24), q.uniform(-10, 10)
        if all(math.hypot(m - a, s_ - b_) > e + .9 for a, b_, e in HOLES): break
    else: continue
    HOLES.append((m, s_, .8)); f = 1 + q.choice((0, 2, 4, 6, 19, 21)); l_ = deal(road(m, s_)[0], _kq); M = facing(road(m, s_)[0], CAM, yaw=q.uniform(-25, 25)) @ Matrix.Translation(Z * (q.uniform(.5, 1.6) if i % 3 == 0 else 0)); place(look(l_, 'Surfer_Pirouette', f, 0, False), M); place(still(SB, 'Extra_Tutu', 'Surfer_Pirouette', f), M)
crowd(170, HOLES, HERO, near=6, far=66)
views('flamingo-blender')
