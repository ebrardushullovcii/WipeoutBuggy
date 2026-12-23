"""The six pictures. pictures.py runs this with a map, the car and its helpers already there."""
LUNCH, NEST, MIRAGE, DIVE, DERBY, SAFE, BEAVER, BURPS = map(FILE, ('lunch-break/lunch-break', 'gull-heist/gull-heist', 'mirage/mirage', 'mirage/mirage-dive', 'tumbleweed-derby/tumbleweed-derby', 'safety-inspection/safety-inspection', 'safety-inspection/beaver-inspector', 'plughole-burps/plughole-burps'))
if name == 'lunch':
    stretch(3, 430, look=(11, 1.0, 1.9)); EYE = CAM; p = road(15, -5.2)[0]; show(frozen_(LUNCH, 'LunchHorn_LOD0', 'Horn_Blow', 14), turned(p, towards(p, CAM) + .25))
    r = random.Random(3)
    for f, l in spots(70, lambda: (4.5 + 45 * r.random() ** .85, r.uniform(-1, 1) * 7.5), 1.75):
        if hypot(f - 15, l + 5.2) < 1.5 or f < 6 and abs(l) < 3: continue
        w, a = road(f, l); fast = r.random() < .2; clip = 'Lunch_ChewFast' if fast else 'Lunch_Chew'; person(w, towards(w, CAM) + r.uniform(-.7, .7), clip, r.randrange(1, 24 if fast else 60, 4), LUNCH, ('SandwichBite',))
    shots([('map-lunch', CAM, on(*road(10, -.6)[0].xy, 2.6), 28, -.35)])
if name == 'nest':
    best = min(((i, k) for k in (1, 2, 3, 4) for i in range(10, len(line(k)) - 10)), key=lambda a: (line(a[1])[a[0]].xy - V((126, 40))).length); print('OUT nearest', best, line(best[1])[best[0]])
    c = on(126, 40); g = line(best[1])[best[0]]; stretch(best[1], best[0] + int(os.getenv('BACK', '24')), look=(13, 1, 1.8)); to = V((c.x - j.x, c.y - j.y, 0)).normalized(); to.rotate(Matrix.Rotation(radians(float(os.getenv('ROUND', '40'))), 3, 'Z')); [bpy.data.objects.remove(o) for o in list(D.objects) if o.location.z > -50 and (o.location.xy - c.xy).length < 9 and any(q.name.startswith('05 |') for q in o.users_collection)]; s_ = V((-to.y, to.x, 0))
    j0 = on(*(c - to * 17.5).xy); a_ = atan2(to.y, to.x); [setattr(o, 'hide_render', True) for o in ([car] if hasattr(car, 'hide_render') else [])]; car2 = buggy(j0 + Z * .02, face_(a_) - .1); EYE = CAM = on(*(j0 - to * 9.6 - s_ * 3.2).xy, 5.4)
    M = plane([on(c.x + r * cos(a), c.y + r * sin(a)) for r in (3, 6, 8.5) for a in [i * pi / 8 for i in range(16)]], c, atan2(-to.y, -to.x) + pi / 2); show(frozen_(NEST, 'Nest_LOD0', 'Nest_Sway', 20), M); GULL = ART_ + '/finds/leap-of-shame.blend'; r = random.Random(4)
    for i in range(12): t = i / 12 * 6.283; w = c + V((cos(t) * r.uniform(5, 12), sin(t) * r.uniform(5, 12), r.uniform(4.0, 8.5))); show(frozen_(GULL, 'Gull_LOD0', 'Gull_Fly', 1 + 3 * r.randrange(8)), turned(w, t + pi + r.uniform(-.4, .4), 1.25, (0, 12, 0)))
    shots([('map-nest', CAM, c + Z * 1.6, 30, -.35)])
if name in ('mirage', 'bar'):
    c = on(-186, -104); EYE = cam = car.matrix_world @ V((1.6, 8.8, 5.6)); show(frozen_(MIRAGE, 'Mirage_LOD0', 'Mirage_Idle', 30), turned(c, pi / 2)); r = random.Random(8)
    for i, (f, l) in enumerate(spots(25, lambda: (r.uniform(7, 34), r.uniform(-11, 11)), 2.0)):
        w = on(*ground(f, l).xy, .02)
        if i % 4 == 1: person(w, r.uniform(0, 6), 'Mirage_Dive', r.choice((13, 16, 18, 20)), DIVE)
        else: person(w, r.uniform(0, 6), 'Mirage_Stuck', r.randrange(1, 40, 3), DIVE); show(frozen_(DIVE, 'DiveHeap_LOD0'), turned(w, r.uniform(0, 6)))
    for f, l in spots(26, lambda: (r.uniform(34, 60), r.uniform(-9, 9)), 1.7): name == 'bar' or person(ground(f, l), face + r.uniform(-.2, .2), 'Run', r.randrange(1, 18), board=True)
    if name == 'bar': final(RESULT_ + '/map-bar.png', c + V((3.5, -3.0, 2.6)), c + V((-13.4, 1.6, 2.5)), 30, (1600, 1000))
    else: final(RESULT_ + '/map-mirage.png', cam, ground(14, 0) + Z_ * 1.2, 25, (1600, 1000))
if name == 'derby':
    EYE = cam = car.matrix_world @ V((2.6, 7.8, 3.6)); r = random.Random(12); W = ART_ + '/wildlife/Tumbleweed.blend'
    for i, (f, l) in enumerate([(9.5, 2.2)] + spots(30, lambda: (6 + 36 * r.random() ** .8, r.uniform(-9, 11)), 3.0)):
        if i and hypot(f - 9.5, l - 2.2) < 3.4: continue
        ang = face + radians(75) + r.uniform(-.25, .25) if i else towards(ground(f, l), cam) + .35; fr = 1 if not i else r.randrange(1, 30, 3); k = 1.3; me = frozen_(W, 'Tumbleweed_LOD0' if f < 26 else 'Tumbleweed_LOD1', 'RollLoop', fr - 1 if fr > 1 else 0); w = ground(f, l); w.z -= min(v.co.z for v in me.vertices) * k + .05
        if not i: [show(frozen_(DERBY, n + '_LOD0', 'RollLoop', fr), turned(w, ang, k)) for n in ('GoldenTumbleweed', 'ChestInside')]; continue
        show(me, turned(w, ang, k)); show(frozen_(DERBY, 'StartNumber_%02d_LOD0' % (1 + i % 12), 'RollLoop', fr), turned(w, ang, k))
    final(RESULT_ + '/map-derby.png', cam, ground(12, 1.0) + Z_ * 1.0, 28, (1600, 1000))
if name == 'inspection':
    EYE = cam = car.matrix_world @ V((2.9, 6.4, 3.3)); B = ART_ + '/wildlife/Beaver.blend'; b = ground(7.0, 2.3); t = towards(b, cam) - .1
    show(frozen_(B, 'Beaver_LOD0', 'Beaver_Whistle', 28, BEAVER), turned(b, t, 1.15)); [show(frozen_(BEAVER, n + '_LOD0', 'Beaver_Whistle', 28), turned(b, t, 1.15)) for n in ('Checklist', 'Whistle')]
    p = ground(12.0, 6.0); show(frozen_(SAFE, 'InspectionSign_LOD0'), turned(p, towards(p, cam) + .1)); p = ground(8.6, 4.9); show(frozen_(SAFE, 'HatCrate_LOD0'), turned(p, towards(p, cam) + .3)); r = random.Random(5)
    for i in range(30):      # one long queue. The ones in front already have their hats
        u = i * 1.45; f, l = 10.6 + .16 * u, .6 - u * .62
        if i > 13: v = (i - 13) * 1.45; f, l = 13.6 + .4 * v + (2.4 if v > 1 else 1), -11.2 + .9 * v
        w = ground(f, l); person(w, towards(w, ground(10.6, .6)) + (r.uniform(-.2, .2) if i % 3 else .8), 'Idle', r.randrange(1, 45), None, ((SAFE, 'HardHat'),) if i < 9 else (), board=True)
    final(RESULT_ + '/map-inspection.png', cam, ground(11, .6) + Z_ * 1.35, 27, (1600, 1000))
if name == 'burps':
    EYE = cam = car.matrix_world @ V((1.0, 8.6, 6.0)); r = random.Random(9); T = (('Piano', 13, 3.4, 5.4, (18, -14, 30)), ('Fridge', 10.5, -4.6, 3.6, (-24, 20, -20)), ('LeftBoot', 19, -2.6, 7.4, (30, 20, 60)), ('TelephoneBox', 22, 7.6, 7.0, (16, 24, 10)), ('Bathtub', 25, -9.5, 8.5, (24, -30, 200)), ('Sofa', 17.5, -8.8, 6.4, (-16, 18, 30)), ('FishingRod', 27, 1.5, 9.8, (12, 40, 80)), ('WeedyChest', 14.8, 9.6, 6.8, (-10, 20, 0)))
    for n, f, l, up, tilt in T: w = ground(f, l); show(frozen_(BURPS, n + '_LOD0'), turned(w + Z_ * up, face, 1, tilt)); n == 'WeedyChest' or show(frozen_(BURPS, 'Shadow'), lying(f, l, 3.4, 0, .85, .16))
    for f, l in spots(64, lambda: (r.uniform(6, 42), r.gauss(0, 5)), 1.6): person(ground(f, l), face + r.uniform(-.3, .3), 'Run', r.randrange(1, 18), board=True)
    final(RESULT_ + '/map-burps.png', cam, ground(15, 0) + Z_ * 2.4, 24, (1600, 1000))
