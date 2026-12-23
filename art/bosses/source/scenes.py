"""What stands where in each still. Run by shots.py."""
if NAME == 'lineup':
    boss('van', 'Drive', 3, 0, (-13.2, 1.5, 0), radians(26)); boss('giant', 'Walk', 4, 0, (4.6, .5, 0), radians(-6))
    cannon((16.2, 5.5, 0), radians(-25), 6); surfer((-5.6, -3.4, 0), radians(6), True, 1); buggy((-2.1, -4.2, 0), radians(14)); surfer((10.9, -4.2, 0), radians(-14), False, 1)
    shoot((1.2, -41, 5.6), (1.2, 0, 7.3), 40, -.2)
if NAME == 'damage':   # two strips, stacked by stack.py
    D.collections['HERO BUGGY'].hide_render = True
    half = a[4] if len(a) > 4 else 'van'
    for i in range(4):
        if half == 'van': boss('van', ('Drive', 'Drive', 'Drive', 'Breakdown')[i], (3, 9, 15, 90)[i], i, (-20.4 + 13.6 * i, (0, 0, 0, 1)[i], 0), radians(30))
        else: boss('giant', ('Walk', 'Walk', 'Stunned', 'Wipeout')[i], (4, 4, 14, 118)[i], i, ((-20.2, -8.6, 2.6, 16.2)[i], (0, 0, 0, 6.5)[i], 0), radians((-8, -8, -4, 32)[i]))
    if half == 'van': shoot((0, -58, 11), (0, 0, 5.2), 36.5, -.2, (1600, 500), '-van')
    else: shoot((0, -58, 11), (0, 0, 6.7), 36.5, -.2, (1600, 500), '-giant')
if NAME == 'wipeout':
    boss('van', 'Breakdown', 90, 3, (-11, 3, 0), radians(34)); puddle((-11, 1.6, 0), 9.6, 7); splash((-11, 4.4, 0), (6.6, 4.6), 5.2, dirs=(.15 * pi, 1.02 * pi), w=.24, drops=40); froth((-11, 1, 0), (8.6, 5.6), 80)
    boss('giant', 'Wipeout', 58, 3, (9.6, 5.2, 0), radians(-16)); c = V((8.4, .8, 0)); puddle(c, 10, 7.4, seed=3); splash(c + Y * 1.6, (7.4, 4.8), 8.2, dirs=(-.12 * pi, 1.12 * pi), w=.34, drops=110); froth(c - Y * .6, (8.8, 6.4), 100, .45)
    for x, y, z, f, p_, r_, g in ((-1.2, 4.5, 7.2, 5, .7, .8, .4), (1.4, 7, 10.6, 15, -.9, -.6, 1.9), (-3.8, 7, 9.6, 10, 2.4, .3, -.5)): surfer((x, y, z), g, False, f, p_, r_)
    buggy((-1.4, -9.2, 0), radians(150)); shoot((-1, -37, 9.5), (-.4, 0, 5.8), 36, -.2)
if NAME == 'van':
    p, ang, d, n = at(2, 262); prune(p, 85); boss('van', 'Doors_Drop_Loop', 8, 0, p, face_(ang), pitch=-grade(p, d, 3.4))
    q = line(2); go = face_(ang)
    # (metres sideways, metres ahead, height, pose, turn, pitch, tower breaker)
    team = ((3.7, .2, 1.45, 5, .9, .1, 0), (5.7, -.5, 1.9, 15, 1.0, -.35, 0), (7.4, .5, .9, 10, .7, .2, 0), (6.4, 2.6, 0, 1, .2, 0, 0), (8.2, 3.4, 0, 19, .1, 0, 0), (5.6, 5.2, 0, 10, 0, 0, 0), (7.2, 6.6, 0, 5, -.1, 0, 0), (9.4, 5.6, 0, 15, .1, 0, 0), (5.2, 8.6, 0, 19, -.1, 0, 0), (8.8, 9.0, 0, 1, 0, 0, 1))
    for s_ in (-1, 1):
        for u, v, z, f, t_, pi_, big in team:
            if big and s_ > 0: continue
            w = p + n * s_ * u + d * (v + (.6 if s_ < 0 else 0)); surfer(on(w.x, w.y, z), go - s_ * t_, bool(big), f, pi_)
    j, a2, d2, n2 = at(2, 300, 1.2); buggy(j, face_(a2 + pi) - .1)
    cam = j + d2 * 8.6 - n2 * .35; shoot(on(cam.x, cam.y, 3.9), p + Z * 3.5 + d * 2 + n * .6, 26)
if NAME == 'giant':
    best = None; q = line(3)
    for o in D.objects:
        if not o.name.startswith('TowerSquare_'): continue
        for i in range(60, len(q) - 90, 3):
            g = o.location - q[i]; g.z = 0
            if abs(g.length - 17) < .6:
                sc = g.normalized().dot(V((.35, .94, 0)))
                if best is None or sc > best[0]: best = (sc, o.name, o.location.copy(), i)
    print('SITE', best, flush=True); site, i = best[2], best[3]; p = on(*q[i].xy); prune(p, 80)
    d = site - p; d.z = 0; d.normalize(); n = V((d.y, -d.x, 0)); ang = math.atan2(d.y, d.x)
    boss('giant', 'Block_Loop', 8, 1, p, face_(ang)); f = -d; cannon(site + Z * .1, math.atan2(f.y, f.x) + pi / 2, 23); mz = site + Z * 12.2
    pos = lambda t: mz + f * (4.95 + 14.8 * t) - Z * ((4.95 + 14.8 * t) * math.tan(radians(23)) + 4.28 * t * t)
    T_ = next(t for t in np.linspace(0, 1, 400) if (pos(t) - p).dot(d) < 4.75); hit = pos(T_); print('HIT height', hit.z - p.z, 'T', T_, flush=True)
    jet(pos, n, T_); burst(hit, d, 4.2, 150, .17); burst(hit, d, 2.4, 60, .26); puddle(p + d * 6.2, 4.2, 3.4, height)
    sgn = 1 if n.dot(V((-.6, -.8, 0))) > 0 else -1; b = p - d * 9.6 + n * sgn * 1.6; buggy(on(b.x, b.y, .55), face_(ang) + .06, pitch=.12)
    for u, v, f_, big in ((-7.5, 1, 5, 0), (-9, -2.5, 15, 0), (-7, -5, 10, 1), (-10.5, 2.5, 19, 0), (8.2, 7.5, 1, 0), (9.6, 5.5, 10, 0)): w = p + n * sgn * u + d * v; surfer(on(w.x, w.y), face_(ang), bool(big), f_)
    for o in D.objects:
        if o.name.startswith(('Port flag', 'Course stake')) and (o.location.xy - b.xy).length < 11: o.hide_render = True
    cam = p - d * 12.5 + n * sgn * 24; shoot(on(cam.x, cam.y, 4.6), p + Z * 6.9 + d * 1.6, 28.5)
