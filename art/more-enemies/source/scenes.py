"""What stands where in each still. Run by shots.py."""
if NAME == 'lineup':
    enemy('small-surfer', 'Run', 3, (-9.4, -1.6, 0), radians(16), 'b'); enemy('small-surfer', 'Run', 7, (-8.1, -.4, 0), radians(12)); surfer((-6.7, -1.2, 0), radians(10), False, 1); surfer((-4.2, -.4, 0), radians(8), True, 1)
    enemy('crowd-carrier', 'Shuffle', 4, (-.6, .4, 0), radians(4)); enemy('car-hunter', 'Run', 7, (3.4, -1.6, 0), radians(-24)); buggy((7.6, .3, 0), radians(-20)); enemy('kite-surfer', 'Fly', 5, (5.4, 2.6, 2.7), radians(-10))
    shoot((-.8, -25, 3.4), (-.8, 0, 3.55), 44, -.2, (1600, 860))
def road(k, i, side=0): p, ang, d, n = at(k, i, side); return p, face_(ang), d, n
if NAME == 'hunter':     # the chase: seen past the front of the buggy, flock right behind it
    p, go, d, n = road(3, 300); prune(p, 90); buggy(p + Z * .25, go + .1, pitch=-grade(p, d, 1.6) - .06)
    for u, v, f, r in ((1.0, -4.5, 14, .0), (4.2, -6.2, 4, .1), (-2.6, -7.0, 9, -.05), (1.2, -10.5, 6, 0), (5.2, -12.6, 11, 0)): w = p + n * u + d * v; enemy('car-hunter', 'Attack' if f == 14 else 'Run', f if f != 14 else 13, on(w.x, w.y), go + r, pitch=-grade(w, d, 1.2))
    puffs([on(*(p + n * u + d * v).xy, .1) for u, v in ((-1.1, -2.4), (-1.3, -3.1), (4.2, -8.2), (-2.6, -9.2), (1.2, -12.6), (5.2, -14.6))], .34); cam = p + d * 6.4 + n * 5.0; shoot(on(cam.x, cam.y, 2.3), p - d * 4.2 + Z * 1.5 - n * .2, 30)
if NAME == 'kite':       # the squadron cuts across the land above the road, one of them has just been brought down
    p, go, d, n = road(4, 300); prune(p, 95)
    for u, v, z, f, r in ((-.6, 1, 3.7, 5, .0), (-7.0, 6, 5.0, 14, .1), (6.6, 7, 4.6, 24, -.08), (2.4, 17, 7.6, 31, .05), (-13, 17, 7.2, 9, 0)): w = p + n * u - d * v; enemy('kite-surfer', 'Fly', f, on(w.x, w.y, z), go + r + .35)
    w = p + n * 3.2 + d * 1.6; enemy('kite-surfer', 'Crash', 44, on(w.x, w.y), go + 1.2); w = p - n * 4.2 + d * 1.0; buggy(on(w.x, w.y, .1), go + pi + .5)
    cam = p + d * 13.5 - n * 1.0; shoot(on(cam.x, cam.y, 2.4), p + Z * 4.2 + n * .2, 25)
if NAME in ('carrier', 'small'):
    p, go, d, n = road(2, 250); prune(p, 85)
    if NAME == 'carrier':    # one walks on as if nothing happened, the other has just popped
        enemy('crowd-carrier', 'Shuffle', 4, on(*(p - n * 2.6 + d * .6).xy), go + .12); w = p + n * 3.0 - d * 2.6; enemy('crowd-carrier', 'Burst', 21, on(w.x, w.y), go - .15); c = on(w.x, w.y, 1.9)
        for i in range(9): t_ = tau * i / 9 + .2; r_ = 2.3 + .5 * (i % 3); o = c + n * cos(t_) * r_ + Z * (1.0 + sin(t_) * 1.75) + d * (1.2 + .5 * (i % 2)); enemy('small-surfer', 'Tumble', 1 + (i * 5) % 14, o, go + rand(-.6, .6), ('', 'b', 'c')[i % 3], roll=rand(-.6, .6))
        stars(c + Z * 1.6 + d * .4, 1.8, 6, .3); cam = p + d * 10.5 + n * .6; shoot(on(cam.x, cam.y, 2.2), p + Z * 2.35 + n * .3, 29)
    else:                    # a swarm of them pours down the road
        for i in range(46): u, v = (i % 6 - 2.5) * 1.35 + rand(-.35, .35), -(i // 6) * 1.7 + rand(-.45, .45); w = p + n * u + d * v; enemy('small-surfer', 'Run', 1 + rnd.randrange(10), on(w.x, w.y), go + rand(-.15, .15), ('', 'b', 'c')[rnd.randrange(3)])
        w = p + n * 1.3 + d * 2.0; enemy('small-surfer', 'Wipeout', 22, on(w.x, w.y), go + .3, 'c'); w = p - n * 1.1 + d * 2.2; enemy('small-surfer', 'Attack', 9, on(w.x, w.y), go - .15, 'b'); cam = p + d * 7.2 + n * .3; shoot(on(cam.x, cam.y, 1.5), p + Z * .75 - d * 1.5, 32)
if NAME in ('far', 'far-behind'):        # can you tell them apart at 60 m, in a crowd?
    p, go, d, n = road(2, 200); prune(p, 90); go += pi * (NAME == 'far-behind')
    for i in range(40): w = p + n * ((i % 8 - 3.5) * 1.25 + rand(-.3, .3)) - d * (i // 8 * 2.2 + rand(-.6, .6)); surfer(on(w.x, w.y), go, False, (1, 5, 10, 15)[i % 4])
    for i, (u, v, k) in enumerate(((-3, 1.5, 'b'), (3.4, 2, 'c'), (-5.6, -1.5, 'h'), (6.6, -1, 'h'), (1.2, -3.5, 'h'), (-5, 8, 'b'), (.6, 11, 'c'), (-2, 2, 'k'), (5, 5, 'k'), (-7, 9, 'k'), (0, 1, 's'), (.9, 1.6, 's'), (1.6, .6, 's'), (-1.2, .4, 's'))):
        w = p + n * u - d * (v - 3); q = on(w.x, w.y)
        if k == 'b': surfer(q, go, True, 5)
        else: enemy(*{'c': ('crowd-carrier', 'Shuffle', 4), 'h': ('car-hunter', 'Run', 5), 'k': ('kite-surfer', 'Fly', 7 + 9 * i % 30), 's': ('small-surfer', 'Run', 3)}[k], q + Z * (4.5 if k == 'k' else 0), go)
    c = on(*(p + d * 60).xy, 6)
    for o in S.objects:      # clear plants out of the sightline
        if o.type == 'MESH' and o != G and max(o.dimensions) < 30 and not o.parent: k = (o.matrix_world.translation - c).dot(-d); o.hide_render |= -4 < k < 50 and abs((o.matrix_world.translation - c).dot(n)) < 9
    shoot(c, p + Z * 3, 45, size=(1600, 700))
