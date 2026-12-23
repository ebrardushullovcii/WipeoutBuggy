"""What stands where in each picture. Run by redwater_shots.py."""
SUN = next(o for o in D.objects if o.type == 'LIGHT' and o.data.type == 'SUN').matrix_world.to_3x3() @ Z; SUN = V((SUN.x, SUN.y, 0)).normalized()
def _solids():
    v, f = [], []
    for o in D.objects:
        if o.type == 'MESH' and any(k in o.name for k in ('Mining house', 'Roof', 'Tailings', 'Rock arch', 'Mine', 'Arch', 'Tank', 'tank')): n = len(v); v += [o.matrix_world @ q.co for q in o.data.vertices]; f += [tuple(a + n for a in p.vertices) for p in o.data.polygons]
    return BVHTree.FromPolygons(v, f)
ROCK = _solids()
def free(a, b):
    """How far the line of sight from a to b stays above the ground. -9 when something solid is in the way."""
    d = b - a
    if ROCK.ray_cast(a, d.normalized(), d.length)[0]: return -9
    return min(a.lerp(b, t).z - height(*a.lerp(b, t).xy) for t in np.linspace(.12, .97, 18))
def relief(p, r): h = [height(p.x + r * k * cos(e), p.y + r * k * sin(e)) for k in (.5, 1) for e in np.linspace(0, tau, 11)[:-1]] + [height(p.x, p.y)]; return max(h) - min(h)
def rock(p): h = ROCK.find_nearest(p + Z * 3, 60); return h[3] if h[0] else 60
_b = {}
SQ = [o.matrix_world.translation.xy.copy() for o in D.objects if o.name.startswith('TowerSquare_')]
def stage():
    """An open, flat place in the sun for close-ups and rows. Whoever stands there faces the light."""
    if 's' not in _b:
        c = []
        for x in range(-300, 301, 15):
            for y in range(-220, 241, 15):
                p = on((x, y)); g = rock(p)
                if g > 24 and V((x, y)).length > 75 and min((V((x, y)) - t).length for t in SQ) > 34: c.append((relief(p, 22) + relief(p, 9) - .02 * min(g, 50), x, y))
        c.sort(); print('STAGE', c[:3]); _b['s'] = on(c[0][1:])
    d = Matrix.Rotation(radians(28), 3, 'Z') @ SUN; return stand(_b['s'], d, 0, 6), _b['s'], d
def open_road(gap, tail):
    """The road point where a driver 'gap' metres ahead sees the boss and the crowd 'tail' metres behind it best."""
    k_ = (gap, tail)
    if k_ not in _b:
        c = []
        for k, q in ROAD.items():
            for i in range(40, len(q) - 60, 4):
                p, d, n = road(k, i); j = i
                while j < len(q) - 8 and (q[j] - p).length < gap: j += 1
                a = on(q[j]); b = on(p - d * tail); e = a + (a - p).normalized() * 8; e = on(e, 3.8); dd = V((a.x - p.x, a.y - p.y, 0)).normalized(); s_ = min(free(e, p + Z * 2.2), free(e, b + Z * 1.6) , 2.2) - .35 * relief(p, 6) - .3 * relief(a, 4) + 1.1 * dd.dot(SUN) - (4 if rock(p) < 12 or rock(a) < 9 else 0) + 1.2 * d.dot(dd); c.append((s_, k, i, j))
        c.sort(reverse=True); print('OPEN ROAD', gap, tail, c[:3]); _b[k_] = c[0][1:]
    k, i, j = _b[k_]; p, d, n = road(k, i); a = on(ROAD[k][j]); return k, i, p, a, V((a.x - p.x, a.y - p.y, 0)).normalized()
def open_tower():
    """A tower square with a clear, sunny view from 46 m and room for the shark beside it."""
    if 't' not in _b:
        c = []
        for t in range(1, 36):
            T = on(D.objects['TowerSquare_%02d' % t].matrix_world.translation)
            if T.xy.length < 85: continue
            for e in np.linspace(0, tau, 25)[:-1]:
                a = V((cos(e), sin(e), 0)); s_ = a.cross(Z); cam = on(T + a * 45 + s_ * 4, 3.8); r = on(T + s_ * 11.5 + a * 3); f = on(T + a * 24 + s_ * 3); c.append((min(free(cam, T + Z * 2), free(cam, r + Z * 1.5), free(cam, f + Z * 1.2), 2.4) - .3 * relief(r, 6) - .3 * relief(f, 5) - .3 * relief(on(T + a * 36), 4) + 1.2 * a.dot(SUN) - (5 if min(rock(r), rock(f), rock(on(T + a * 37))) < 9 else 0), t, float(e)))
        c.sort(reverse=True); print('OPEN TOWER', c[:3]); _b['t'] = c[0][1:]
    t, e = _b['t']; a = V((cos(e), sin(e), 0)); return t, a, a.cross(Z)
def shark(k, i, side=0, clip='Swim', f=8, step=0, wake=True, turn=0):
    p, d, n = road(k, i, side); d = Matrix.Rotation(turn, 3, 'Z') @ d; M = stand(p, d, 0, 5); cast(SH, clip, f, M, step)
    if wake: cast(WAK, 'Wake', f, M)
    return M, p, d, n
def driver():           # what the player sees: she comes up the road
    k, i, p, a, d = open_road(21, 14); M = stand(p, d, 0, 5); cast(SH, 'Swim', 9, M); cast(WAK, 'Wake', 9, M); n = d.cross(Z); q = on(a + n * 3.4); buggy(stand(q, p - q, 0, 1.3)); crowd(k, i - 22, 30, gap=1.3); e = q + d * 8.4 - n * .8; shoot('shark-rider', on(e, 4.7), p + Z * 2.7, 30, exposure=.15)
def face(): M, p, d = stage(); cast(SH, 'Swim', 9, M); cast(WAK, 'Wake', 9, M); shoot('shark-rider-face', far(M, (6.4, -19, 4.2)), far(M, (0, -1.6, 3.6)), 40, exposure=.15)
def joanie(): M, p, d = stage(); cast(SH, 'Swim', 9, M); shoot('shark-rider-joanie', far(M, (2.2, -7.6, 7.2)), far(M, (0, -.6, 6.35)), 50, exposure=.15)
def fin():
    t, a, s = open_tower(); _, T = tower(t); q = on(T + a * 21 + s * 4.5); cast(FIN, 'Fin_Run', 5, stand(q, T - q, 0, 4)); b = on(T + a * 36 - s * 1.5); buggy(stand(b, T - b, 0, 1.3)); e = on(b + a * 8.4 + s * 1.0, 3.9); shoot('shark-fin', e, T + Z * 3.4 + s * 1.5, 30, exposure=.15)
def pop():
    t, a, s = open_tower(); _, T = tower(t); q = on(T + s * 11.5 + a * 3); M = stand(q, T - q, 0, 4); cast(SH, 'Pop', 37, M, 0); cast(BUL, 'Bulge_Burst', 39, M); b = on(T + a * 32 - s * 2); buggy(stand(b, T - b + s * 5, 0, 1.3)); e = on(b + a * 8.4 + s * 2.4, 3.6); shoot('shark-pop', e, T + Z * 5.6 + s * 5.5, 28, exposure=.15)
def damage():
    M0, p, d = stage()
    for s in range(4): x = -18 + 12 * s; M = M0 @ Matrix.Translation((x, 0, 0)); M = stand(M.translation, Matrix.Rotation(radians(36), 3, 'Z') @ d, 0, 5); cast(SH, 'Swim' if s < 3 else 'Wipeout', (9, 9, 9, 60)[s], M, s)
    shoot('shark-damage', far(M0, (0, -50, 11)), far(M0, (0, 0, 3.6)), 34, (1600, 560), exposure=.15)
def wipeout():
    M0, p, d = stage()
    for j, f in enumerate((30, 80, 112, 125)): clear(); cast(SH, 'Wipeout', f, M0, 0 if f < 40 else 3); A, B, L = ((9, -22, 7), (0, -1, 6.2), 34) if j == 0 else ((4.4, -9.8, 8.0), (0, -.7, 6.6), 44); shoot('shark-wipeout-%d' % (j + 1), far(M0, A), far(M0, B), L, (800, 640), exposure=.15)
def above():
    k, i, p, a, d = open_road(21, 14); M = stand(p, d, 0, 5); cast(SH, 'Swim', 9, M); cast(WAK, 'Wake', 9, M); n = d.cross(Z); q = on(a + n * 3); buggy(stand(q, p - q, 0, 1.3)); crowd(k, i - 22, 30, gap=1.3); f = p - n * 17 + d * 6; cast(FIN, 'Fin_Run', 5, stand(f, d, 0, 4)); c = p - n * 5 + d * 5; shoot('shark-above', V((c.x, c.y - 1, c.z + 64)), c, 30, exposure=.15)
SCENES = dict(driver=driver, face=face, joanie=joanie, fin=fin, pop=pop, damage=damage, wipeout=wipeout, above=above)


# ------------------------------------------------------------------ the kite captain
def captain(k, i, up=4.5, clip='Fly', f=1, step=0, side=0, ahead=0):
    p, d, n = road(k, i, side, ahead); M = Matrix.Translation(Z * up) @ stand(p, d, 0, 5, 0); cast(KC, clip, f, M, step); return M, p, d, n
def recruits(M, spots):
    for j, (x, y, z, a) in enumerate(spots): cast('more-enemies/kite-surfer.blend', 'Fly', 1 + 7 * j % 34, M @ Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(a), 4, 'Z'))
def k_driver():
    k, i, p, a, d = open_road(21, 14); M = Matrix.Translation(Z * 4.3) @ stand(p, d, 0, 5, 0); cast(KC, 'Fly', 6, M); recruits(M, ((-11, 8, .6, 8), (12, 10, 1.6, -10), (-6.5, 20, 2.6, 0), (7, 24, 3.4, 0))); n = d.cross(Z); q = on(a + n * 3.2); buggy(stand(q, p - q, 0, 1.3)); crowd(k, i - 14, 26, gap=1.3); e = q + d * 8.2 - n * .8; shoot('kite-captain', on(e, 3.4), p + Z * 7.4, 27, exposure=.15)
def k_stage(up, clip, f, step=0): M, p, d = stage(); M = Matrix.Translation(Z * up) @ stand(p, d, 0, 5, 0); cast(KC, clip, f, M, step); return M, p, d
def k_face(): M, p, d = k_stage(4.3, 'Fly', 6); shoot('kite-captain-face', far(M, (-1.6, -8.4, 4.3)), far(M, (.15, -.3, 4.25)), 44, exposure=.15)
def k_swoop(): M, p, d = k_stage(3.4, 'Swoop', 43); q = on(p + d * 13); buggy(stand(q, -d, 0, 1.3)); s = d.cross(Z); shoot('kite-swoop', on(p + d * 15 + s * 19, 2.8), p + d * 6 + Z * 5.2, 27, exposure=.15)
def k_down(): M, p, d = k_stage(0, 'Down_Loop', 36); s = d.cross(Z); q = on(p + s * 12 + d * 2); buggy(stand(q, p - q, 0, 1.3)); shoot('kite-down', far(M, (-15, -9, 5)), far(M, (-.8, 3.4, 1.7)), 30, exposure=.15)
def k_damage():
    M0, p, d = stage()
    for s in range(4): M = M0 @ Matrix.Translation((-19.5 + 13 * s, 0, 0)); M = stand(M.translation, Matrix.Rotation(radians(-12), 3, 'Z') @ d, 0, 5, 0); cast(KC, 'Fly' if s < 3 else 'Wipeout', 6 if s < 3 else 98, M, s)
    shoot('kite-damage', far(M0, (0, -50, 7)), far(M0, (0, 0, 5.4)), 34, (1600, 560), exposure=.15)
def k_wipeout():
    M0, p, d = stage(); M0 = stand(p, d, 0, 5, 0)
    for j, (f, A, B, L) in enumerate(((52, (9, -20, 5), (0, 0, 6.2), 32), (94, (6, -18, 4.5), (.8, 0, 5.4), 36), (142, (3.6, -16.5, 3.2), (1.1, 0, 5.3), 32), (186, (1.8, -7.6, 2.8), (-.4, 0, 1.9), 40))): clear(); cast(KC, 'Wipeout', f, M0, 0 if f < 59 else 3); shoot('kite-wipeout-%d' % (j + 1), far(M0, A), far(M0, B), L, (800, 640), exposure=.15)
def k_above():
    k, i, p, a, d = open_road(21, 14); M = Matrix.Translation(Z * 4.3) @ stand(p, d, 0, 5, 0); cast(KC, 'Fly', 6, M); recruits(M, ((-11, 8, .6, 8), (12, 10, 1.6, -10))); n = d.cross(Z); q = on(a + n * 3); buggy(stand(q, p - q, 0, 1.3)); crowd(k, i - 18, 26, gap=1.3); c = p + d * 6; shoot('kite-above', V((c.x, c.y - 1, c.z + 62)), c, 30, exposure=.15)
SCENES.update(k_driver=k_driver, k_face=k_face, k_swoop=k_swoop, k_down=k_down, k_damage=k_damage, k_wipeout=k_wipeout, k_above=k_above)
def lineup():
    M0, p, d = stage(); at = lambda x, y, a=0, z=0: Matrix.Translation(Z * z) @ stand((M0 @ V((x, y, 0))), Matrix.Rotation(radians(a), 3, 'Z') @ d, 0, 4, 0)
    cast(SH, 'Swim', 9, at(-15, 0, 26)); cast(KC, 'Fly', 6, at(1, 2, 0, 1.2)); cast('bosses/board-giant.blend', 'Walk', 4, at(16, 2, -8)); buggy(at(-4.5, -8, 12)); put_(surfer('kip', 0)[0], at(8.6, -7)); shoot('lineup-redwater', far(M0, (0, -60, 8)), far(M0, (0, 0, 7)), 38, exposure=.15)
SCENES['lineup'] = lineup
