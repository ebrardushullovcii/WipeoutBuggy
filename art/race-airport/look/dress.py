# Puts every piece in its place beside the road. Runs inside look.py. Places are metres along the road and to its left, or the plain race's own objects, so all of it follows a new layout.
from scipy.spatial import cKDTree
import pieces as air, scenes as own, flight, ski
from skins import LIVERY
G_ = ground(); X0, X1, Y0, Y1 = G_['x0'], G_['x1'], G_['y0'], G_['y1']; kinds = {}; COLD, RUN = R.J[2], R.J[3]
_a = np.arange(-60, R.L + 81, 1.); _x, _y, _ = R.line(_a); _r = R.shoulder(_a); _c = [(R.short(i, l)[:2], float(R.shortcut_width(i, l)) + 7) for i in (0, 1) for l in np.arange(0, R.cutlen(i), 1.)]
WAY = cKDTree(np.r_[np.c_[_x, _y], np.array([[float(v) for v in p] for p, _ in _c])]); WIDE = np.r_[_r, [w for _, w in _c]]
taken = []                                                                                    # x, y, radius: where something big stands, so no tree grows through it


def beside(x, y): d, i = WAY.query((x, y), k=12); return float(np.min(d - WIDE[i]))          # metres to the edge of what cars use
def free(x, y, r=1.): return beside(x, y) > r and all(hypot(x - p, y - q) > k + r for p, q, k in taken)
def model(name, f=None):
    """A piece by name, drawn once."""
    if name not in kinds: q = (f or AIR[name])(); kinds[name] = q if isinstance(q, bpy.types.Mesh) else mesh(name, q)
    return kinds[name]


def stand(name, M, f=None, c='07', size=1., room=0.):
    taken.append((*M.translation[:2], room)) if room else c == '07' and taken.append((*M.translation[:2], 1.6))
    return put(name, model(name, f), M, c, size)


def far_off(name, a, w, turn=0., f=None, size=1., room=0., h=0., c='07'):
    """On the ground beside the road. turn 0 looks at whoever comes along, 90 to the right of the road, -90 to its left."""
    M = place(a, w, h, 180 + turn, 'ground'); d = beside(M.translation.x, M.translation.y)
    if d < room * .7 and room > 5: print('CLOSE', name, a, w, round(d, 1), room)
    for p, q, k in taken:
        if room > 5 and k > 5 and hypot(M.translation.x - p, M.translation.y - q) < .8 * (k + room): print('CROWDED', name, a, w, room, 'with', round(k), 'at', round(hypot(M.translation.x - p, M.translation.y - q)))
    return stand(name, M, f, c, size, room)


AIR = air.everything(); AIR.update({k: own.with_posts(AIR[k]) for k in AIR if k.startswith('Hall roof') or k == 'Departure board'}); gate = lambda a, w=0., h=0.: place(a, w, h, 180); old = lambda n: [o for o in sorted(plain, key=lambda o: o.name) if o.name.split('.')[0] == n]; FACE = rot('Z', -90); snowy = lambda p: float(ht(p.x, p.y) > -99 and tint(p.x, p.y)[2] > .8 and p.x > float(R.line(COLD)[0]))
# ---- Start: the check-in hall
stand('Check-in gate', gate(4.), own.check_in); stand('Check-in roof', gate(31.5), own.hall_roof)
for p in (20, 34, 48): [stand('Hall post', gate(p, w), own.hall_post) for w in (-21.5, 21.5)]
for i in range(4):
    for e in (-1, 1): k = 2 * i + (e > 0); far_off('Check-in desk %d' % k, 14.5 + 9.6 * i, e * 26.5, e * 62, lambda k=k: own.desk(k)); taken.append((*place(14.5 + 9.6 * i, e * 26.5).translation[:2], 6))
far_off('Departure board', 92, 47, -26, room=20); far_off('Arrivals sign', 74, -52, 32, room=16)
for a, w, t in ((-14, 26, -70), (-22, 26, -70), (-30, 26.5, -70), (-14, -26, 70), (-24, -26, 70)): far_off('Seat row', a, w, t + 90, room=4)
for n, a, w, t, r in (('Bags 0', -6, -27, 30, 5), ('Bags 1', 58, 28, -20, 6), ('Bags 2', 60, -28.5, 40, 6), ('Trolley', 66, 24, 30, 3), ('Trolley', 68, 27, 200, 3), ('Trolley', -40, -25, 80, 3), ('Bags 3', -42, 30, 10, 6), ('Baggage train', -46, -34, 100, 9)): far_off(n, a, w, t, room=r)
far_off('Main hall', -120, 0, 180, room=60, h=-.4, size=1.1)
# ---- Duty Free
l0 = float(R.cutlen(0)); C0 = cut_point(0); shop = lambda l, w=0., h=0., t=0.: (lambda p: Matrix.Translation((float(p[0]), float(p[1]), float(p[2]) + h)) @ rot('Z', degrees(float(p[3])) + t))(C0(np.array(float(l)), np.array(float(w))))
long_ = l0 - 78; roof = shop(l0 / 2); roof.translation.z = float(R.deck(0, l0 / 2)); stand('Duty Free roof', roof, lambda: own.shop_roof(long_)); taken.append((*roof.translation[:2], 30))
for l, t, w in ((39.4, 180, ('DUTY FREE', 'WATER SOLD OUT')), (l0 - 39.4, 0, ('THANK YOU', 'COME BACK WITH MONEY'))): M = shop(l, 0, 0, t); M.translation.z = roof.translation.z; stand('Shop sign %s' % w[0].title(), M, lambda w=w: own.shop_sign(w, TEAL if t else CORAL))
line_ = np.c_[R.line(np.arange(0, R.L, 2.))[0], R.line(np.arange(0, R.L, 2.))[1]]
for l in np.arange(44, l0 - 40, 14):
    for e in (-1, 1):
        x, y = (float(v) for v in C0(np.array(l), np.array(e * (float(R.shortcut_width(0, l)) + 4.5)))[:2])
        if np.hypot(*(line_ - (x, y)).T).min() > 21: stand('Shop post', at(x, y, ht(x, y)) @ rot('Z', degrees(float(C0(0., 0.)[3]))), own.shop_post)
b_ = Batch(120); S_ = np.arange(44, l0 - 43, 2.)                                             # the shop's floor has an edge
for a, b in zip(S_, S_[1:]):
    for e in (-1, 1):
        P = [V(tuple(float(v) for v in C0(np.array(l), np.array(e * (float(R.shortcut_width(0, l)) + .02)))[:3])) for l in (a, b)]; mid = V(tuple(float(v) for v in C0(np.array((a + b) / 2), np.array(0.))[:3]))
        for h0, h1, c in ((.02, -.5, ORANGE if int(a / 2) % 2 else CREAM), (-.5, -4.6, 'e8d3c6' if int(a / 2) % 4 else 'd8bfb4')): b_.add([P[0] + V((0, 0, h0)), P[1] + V((0, 0, h0)), P[1] + V((0, 0, h1)), P[0] + V((0, 0, h1))], [[0, 1, 2, 3]], c, False, None, .01, mid - V((0, 0, 2)))
put('Duty Free edge', mesh('Duty Free edge', dict(paint=b_)), Matrix())
n = 0
for l in np.arange(54, l0 - 47, 7.):
    for e in (-1, 1):
        w = e * (float(R.shortcut_width(0, l)) + 1.55); M = shop(l, w, 0, 90 if e < 0 else -90); q = M.translation
        if np.hypot(*(line_ - (q.x, q.y)).T).min() < 18 or e * w > 9: continue
        k = (0, 2, 1, 3, 2, 1)[(n // 2 + (e > 0)) % 6]; stand('Shop shelf %d' % k, M, lambda k=k: own.shelf(k)); stand('Shop plinth', M, own.plinth); n += 1
for a, w, t in ((214, 25, 20), (252, 25.5, -20)): far_off('Giant perfume', a, w, t, own.giant_perfume, size=1.5, room=6)
far_off('Water kiosk', 128, 34, -40, room=8); far_off('Poster 3', 236, 27, -10, room=5); far_off('Way sign 0', 176, 22, 0); far_off('Way sign 3', 304, -22, 0)
# ---- Security, and the ditch full of what it took away
stand('Security gate', gate(436), own.security); far_off('Poster 0', 408, 25, -14, room=5); far_off('Cone', 402, 17, 0); far_off('Cone', 402, -17, 0); far_off('Trolley', 428, -26, 40, room=3); far_off('Bags 0', 446, -27, 60, room=6)
q = place(R.J[0] + 4.6); q.translation.z = min(ht(*place(R.J[0] + 4.6, w).translation[:2]) for w in (-9, 0, 9)) + .55; stand('Confiscated bottles', q @ rot('Z', 90), lambda: own.confiscated(1))
far_off('Engine test sign', 560, 52, -30, room=20); far_off('Windsock', 598, -30, 0, room=3); far_off('Fuel tanks', 640, 92, -60, room=36); far_off('Poster 1', 572, 26, -8, room=5); far_off('Lamp', 610, 21, 0); far_off('Way sign 4', 655, -21, 0)
# ---- Baggage sorter and oversize baggage
for k, i in enumerate((0, 2, 4)): stand('Baggage sorter %d' % i, gate(R.flaps[i][0]), lambda k=k: own.sorter(k))
for i, a, w, t in ((0, 818, 33, -58), (1, 836, -35, 40), (2, 872, -54, 65), (3, 884, 53, -65), (0, 912, -58, 105), (1, 926, 58, 30)): far_off('Giant suitcase %d' % i, a, w, t, lambda i=i: own.giant_bag(i), room=12)
for n_, a, w, t, r in (('Baggage train', 746, 30, 96, 12), ('Hall roof A', 752, -52, 90, 26), ('Hall roof D', 700, 60, 60, 26), ('Bags 1', 690, -26, 20, 6), ('Bags 2', 790, 25, 60, 6), ('Poster 2', 800, -26, 8, 5), ('Cone', 806, 20, 0, 1), ('Cone', 806, -20, 0, 1)): far_off(n_, a, w, t, room=r)
# ---- Carousel
o = old('Baggage carousel')[0]; stand('Baggage carousel', o.matrix_world.copy() @ FACE, own.carousel, room=20); stand('Carousel bags • turning', o.matrix_world.copy() @ FACE, own.carousel_bags)
for n_, a, w, t, r in (('Hall roof B', 1046, -46, 90, 26), ('Hall roof C', 1100, -48, 90, 26), ('Bags 3', 1072, -27, 0, 6), ('Poster 5', 1022, -26, -14, 5), ('Baggage train', 1160, -30, 85, 12), ('Trolley', 1206, 21.5, 10, 3), ('Poster 6', 1168, 24, -10, 5), ('Way sign 5', 1294, -21, 0, 2), ('Radar', 1236, 88, 0, 10), ('Poster 7', 1254, 24, -6, 5), ('Windsock', 1300, 32, 0, 3)): far_off(n_, a, w, t, room=r)
o = old('Control tower')[0]; stand('Control tower', o.matrix_world.copy(), own.tower, room=14)
# ---- Containers over the road, and what the game drops
for o in old('Breakaway • trestle'): stand('Cargo crane', o.matrix_world @ FACE, own.crane)
def moves(name, me): o = put(name + ' look', me, Matrix(), '09'); o['stands_for'] = name
for i in range(len(R.bridges)): moves('DROP %d • cargo span' % (i + 1), model('Breakaway • cargo container', own.cargo))
moves('Flight 10 • floor', model('Flight 10 • floor look', flight.floor)); moves('Flight 10 • hull', model('Flight 10 • hull look', flight.hull))
# ---- Jet bridge, jump 3 and the planes
put('Jet bridge', mesh('Jet bridge', own.jet_bridge()), Matrix())
for i, o in enumerate(old('Parked plane')):
    M = o.matrix_world @ rot('Z', 90); cold = snowy(M.translation); k = i % len(LIVERY); stand(('Snowed-in plane %d' if cold else 'Parked plane %d') % k, M, lambda k=k, cold=cold: (own.snowed_jet if cold else air.jet)(LIVERY[k]), size=1.09, room=27)
o = old('Plane in the ditch')[0]; stand('Plane in the ditch', o.matrix_world @ rot('Z', 90) @ at(0, 0, -1.), lambda: air.jet(LIVERY[4]), size=1.02)
for a, w, t, k in ((1388, 74, 200, 'Hangar 1'), (1566, -92, 90, 'Hangar 0'), (1566, 74, -60, 'Hangar 2')): far_off(k, a, w, t - 90, room=32)
for n_, a, w, t, r in (('Baggage train', 1366, 27, 86, 12), ('Poster 4', 1390, 25, -10, 5), ('Lamp', 1420, 21, 0, 2), ('Fuel tanks', 1318, -92, 60, 32), ('Bags 0', 1540, 25, 0, 6), ('Way sign 1', 1480, -21, 0, 2)): far_off(n_, a, w, t, room=r)
# ---- Winter. Somebody left the snow cannon on
far_off('Snow gun', 1716, 44, -62, own.snow_gun, size=1.35, room=12); far_off('Snow gun', 1872, -34, 60, own.snow_gun, size=1.35, room=12)
for i, a, w, t in ((1, 1668, 24, -25), (0, 1754, -20.5, 12), (2, 1826, 20.5, -12), (0, 2040, -30, 14), (0, 2040, 30, -14), (1, 2126, -24, 20), (0, 2196, 23, -10), (2, 2300, 24, -15), (0, 2420, -24, 12)): far_off('Snowman %d' % i, a, w, t, lambda i=i: own.snowman(i), size=1.25, room=4)
for n_, f, a, w, t, z in (('Runway plough', own.plough, 2084, 28, 172, 1.4), ('Runway plough', own.plough, 2272, -27, 184, 1.4), ('Ski rack', own.ski_rack, 1772, 24, -30, 1.3), ('Ski rack', own.ski_rack, 2006, -46, 30, 1.3), ('Ski rack', own.ski_rack, 2170, -24, 25, 1.2)): far_off(n_, a, w, t, f, z, 6)
J_ = ski.small.jokes(ski.M); S2 = ski.small.signs(ski.M)
for n_, a, w, t, z in (('Skis in the snow', 1700, -23, 0, 1.5), ('Surfer in the snow', 1980, 50, 0, 2.2), ('Surfer in the snow', 1788, -22, 0, 1.8), ('Sledge', 1810, -23, 30, 1.6), ('Snowballs', 2060, 28, 0, 1.6), ('Soup dog', 1850, 21, 0, 2.), ('Bobble hat', 1742, 20, 0, 2.2), ('Frozen bar', 2150, 27, 0, 1.5), ('Skis in the snow', 2240, 23, 0, 1.6), ('Soup dog', 2350, -24, 0, 2.), ('Sledge', 2120, 24, -20, 1.6), ('Skis in the snow', 1960, -48, 0, 2.), ('Snowballs', 2380, 24, 0, 1.6)): far_off(n_, a, w, t, lambda n_=n_: J_[n_], z, 4)
for n_, a, w, t in (('Sign heating', 1762, 23, -20), ('Sign last ski', 1846, -22, 20), ('Sign slope', 1948, 40, -10), ('Sign sneeze', 2016, 34, -10), ('Sign record', 2260, 26, -14)):
    if n_ in S2: far_off(n_, a, w, t + 90, lambda n_=n_: S2[n_], 1.35, 5)                    # the valley's signs look to their -Y
r_h = np.random.default_rng(8)
for a in np.arange(COLD + 70, R.L + 70, 9.):                                                 # the ploughed snow lies along the road
    for e in (-1, 1):
        w = e * (float(R.shoulder(a)) + r_h.uniform(3., 6.))
        if r_h.uniform() < .8 and snowy(place(a, w).translation): i = int(r_h.integers(3)); far_off('Ploughed snow %d' % i, a, w, 90 * e + r_h.uniform(-20, 20), lambda i=i: own.snow_heap(i), r_h.uniform(.7, 1.25))
# a chairlift along the runway, down from the mountains
L_ = [place(a, 62, 0, 0, 'ground') for a in np.arange(2030, R.L + 90, 66.)]; rope = Batch(130); top = lambda M, e: M @ V((0, e * 4.2, 15.6))
for i, M in enumerate(L_): stand('Lift pylon', M, own.lift_pylon, room=5)
for i, (p, q) in enumerate(zip(L_, L_[1:])):
    for e in (-1, 1):
        P = [top(p, e).lerp(top(q, e), t) - V((0, 0, 2.6 * 4 * t * (1 - t))) for t in np.linspace(0, 1, 7)]; rope.tube(P, .09, 4, NIGHT)
        for j in (2, 5) if (i + (e > 0)) % 2 else (1, 4): d = P[j + 1] - P[j - 1]; k = (i + j) % 3; stand('Lift chair %d' % k, Matrix.Translation(P[j]) @ rot('Z', degrees(atan2(d.y, d.x)) + (180 if e > 0 else 0)), lambda k=k: own.chair(k))
put('Lift ropes', mesh('Lift ropes', dict(paint=rope)), Matrix())
for a, w, t, k in ((2080, -96, 60, 'Hangar 1'), (2206, -122, 90, 'Hangar 2'), (2330, 104, -80, 'Hangar 0')): far_off(k, a, w, t, room=32)
# ---- Signs, with the plain race's words
SIGNS = [('DUTY FREE', 98, 17, .12, 9, 2.6, TEAL, 4.2, 'STRAIGHT ON. SOLD OUT'), ('JET BRIDGE', R.cuts[1][0] - 13, -17, -.12, 9, 2.6, TEAL, 4.2, 'STAFF ONLY. YOU ARE STAFF NOW'), ('NO LIQUIDS', R.J[0] - 34, 18, 0, 8, 2.6, NIGHT, 4.4, 'DROP THEM IN THE DITCH'), ('OVERSIZE BAGGAGE', R.J[1] - 36, 18, 0, 11, 2.6, NIGHT, 4.4, 'THAT MEANS YOU'), ('MIND THE PLANE', R.J[2] - 32, 18, 0, 9, 2.6, NIGHT, 4.4, 'IT DIDN\'T MIND US'), ('ALL FLIGHTS', R.J[3] - 34, -18, 0, 9, 2.6, NIGHT, 4.4, 'DOWN THERE'),
         ('WRONG WAY', R.belts[3][1] - 12, 18, 0, 9, 2.6, 'e0332f', 4.4, 'BUT GO ON'), ('RUNWAY 2', R.J[3] + 112, 20, 0, 9, 2.6, NIGHT, 4.4, 'MIND THE BUMPS'), ('YOUR PLANE IS LEAVING', R.CALL - 14, -20, 0, 14, 2.8, 'e0332f', 4.6, 'NO REALLY'), ('LAST CALL', R.LAST, 21, 0, 10, 3., 'e0332f', 4.6, None), ('TOO LATE', R.L - 2, 21, 0, 8, 2.4, NIGHT, 4.4, None)]
for t, a, u, turn, w, h, c, up, t2 in SIGNS: M = place(a, -u, 0, 180 + degrees(turn), 'ground'); put('Course sign ' + t.title(), mesh('Course sign ' + t.title(), own.course_sign([t, t2], w + 1.5, h + .5, c, up, a > COLD)), M, '08'); taken.append((*M.translation[:2], 6))
# ---- Small things along the road, one for one
for n_, warm, cold in (('PASS_Post', ('Road bollard', own.bollard), ('Snow pole', own.snow_pole)), ('Runway light', ('Snowed runway light', own.snow_lamp), ('Snowed runway light', own.snow_lamp)), ('Sail 0', ('Jump flag', lambda: own.sail(0)), ('Ski flag', lambda: own.sail(1)))):
    for o in old(n_): p = o.matrix_world.translation; k = cold if snowy(p) and p.x > float(R.line(COLD + 50)[0]) else warm; stand(k[0], o.matrix_world.copy(), k[1], '08')
for o in plain:                                                                              # the ends of the gaps, in earth or ice
    if o.name.startswith('Landing edge'):
        me = o.data.copy(); me.name = o.name + ' look'; me.materials.clear(); me.materials.append(material('floor')); a = me.color_attributes[0]; q = np.ones((len(a.data), 4), 'f'); q[:, :3] = rgb('9fb9e0' if snowy(o.matrix_world @ me.vertices[0].co) else 'a97f78') ** 2.2; a.data.foreach_set('color', q.ravel()); put(o.name, me, o.matrix_world.copy())
exec(compile((HERE / 'beyond.py').read_text(encoding='utf8'), 'beyond.py', 'exec')); exec(compile((HERE / 'garden.py').read_text(encoding='utf8'), 'garden.py', 'exec'))
