# The army from the driver's seat, road 3. Run by stage.py. Level 5 on the same spot: eight ducks, the last one a giant
NE = EVO + '/nest-egg.blend'; WI = AR + '/weapons-and-items/weapons.blend'; stretch(3, int(os.getenv('I0', '430')), back=8.6, side=2.6, up=5.0, look=(11, 1.2, 1.4)); q = random.Random(6); HERO = []; HOLES = []; K = 1.25
DM = CM @ Matrix.Translation((-.93, 1.02, 1.31))
for n in ('DuckDispenser_Body', 'DuckDispenser_Globe', 'DuckDispenser_Crank'):
    o = lib(WI)[n]; me = o.data.copy(); me.transform(o.matrix_basis); place(me, DM)
def duck(m, s_, i, k=1.22, yaw=0):      # marches away from the car, looking back over its shoulder at you now and then
    p = road(m, s_)[0]; a = sin(i * 2.1); place(still(WI, 'Duck'), facing(p + Z * .08 * abs(a), CAM, yaw=yaw, roll=11 * a) @ Matrix.Scale(k, 4)); HOLES.append((m, s_, .75 * k)); HERO.append((p + Z * .5 * k, .55 * k))
def piece(mesh, clip, f, m, s_, yaw=0, z=0, k=K, room=.95): p = road(m, s_)[0]; place(still(NE, mesh, clip, f), facing(p + Z * z, CAM, yaw=yaw) @ Matrix.Scale(k, 4)); HOLES.append((m, s_, room)); HERO.append((p + Z * (z + .6 * k), .7 * k))
if L5:
    for i, (m, s_, y) in enumerate(((4.4, -2.6, 20), (6.2, .6, -10), (7.4, 3.6, -30), (9.0, -1.4, 10), (10.2, 2.0, -16), (12.2, 5.2, -20), (12.6, -4.2, 24))): duck(m, s_, i, yaw=y)
    duck(14.4, .6, 9, 2.7, -6)
else:
    # the shelf turned to the back and outside, as in places.json
    place(still(NE, 'BroodShelf_Mesh'), DM @ Matrix.Rotation(radians(-120), 4, 'Z')); place(still(NE, 'BroodNest_Mesh', 'Brood_Guard', 1), DM @ Matrix.Translation((.76 * sin(radians(-120)), -.76 * cos(radians(-120)), .39)) @ Matrix.Rotation(pi, 4, 'Z') @ Matrix.Scale(.8, 4))
    for m, s_, f, y in ((3.6, -2.7, 3, 26), (5.0, 4.1, 11, -34), (6.6, -4.9, 7, 30)): piece('Recruit_Mesh', 'Recruit_March', f, m, s_, y)
    piece('NestEgg_Mesh', 'Egg_Wait', 20, 6.4, .5, -4, room=1.1); piece('NestEgg_Mesh', 'Egg_Hatch', 18, 9.4, 3.8, -20, room=1.1); piece('NestEgg_Mesh', 'Egg_Wait', 1, 10.4, -3.2, 14, room=1.1); piece('NestEgg_Mesh', 'Egg_Wait', 30, 13.4, 1.0, -8, room=1.1)
    for m, s_, f, y, z in ((9.6, -.6, 16, 0, .9), (14.0, 5.0, 14, -16, 1.3), (15.0, -4.6, 20, 14, 2.4), (20.5, .8, 14, 0, 2.6), (22.0, 8.0, 18, -10, 2.2)):
        for n in ('NestEgg_Mesh', 'NestEgg_Chute'): piece(n, 'Egg_Drop', f, m, s_, y, z, room=.3)
    duck(17.5, -1.6, 1, yaw=10); duck(16.4, 3.0, 2, yaw=-12)
for i, (m, s_, h) in enumerate(((17.5, 6.4, 3.6), (19.0, -6.2, 3.0), (21.5, -3.0, 4.6), (18.2, 1.6, 2.4), (25, 4.2, 5.2))):       # where the last ducks went off
    p = road(m, s_)[0] + Z * h; kid(facing(p, CAM, yaw=(-120, 100, 160, 70, -60)[i], roll=(-24, 20, 8, -14, 16)[i]), 'Surfer_Blasted', 1 + 3 * i)
crowd(190, HOLES, HERO, near=11, far=62, width=8.5, seed=5)
views('nest-egg-level-5' if L5 else 'nest-egg', lens=27)
