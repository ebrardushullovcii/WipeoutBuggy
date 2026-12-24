"""Snow Cat: a snow groomer that is really a huge orange cat. Four fluffy paws with pink pads instead of tracks, and a blade it doesn't like to be seen with."""
from base import *
NAME, TITLE = 'SnowCat', 'SNOW CAT'
C = V((.299, .42, .25))
F_, R_ = (.86, -1.05, .50), (.86, 1.12, .50)
HEAD, TAIL = V((0, -1.02, 1.12)), V((-.26, 1.46, 1.16))
PIVOT = dict(Head=HEAD, Tail=TAIL)


def paints():
    paint('fur', 'f08a24', .78, wear=0, grain=.7, ao=.75); paint('stripe', 'a9430f', .8, wear=0, grain=.6, ao=.6); paint('cream', 'fff0d6', .8, wear=0, grain=.4, ao=.7); paint('pink', 'ff8fa3', .5, wear=0)
    paint('eye', 'd9ef3a', .15, wear=0, ao=.3); paint('ink', '1c1420', .3, wear=0); paint('white', 'ffffff', .2, wear=0, ao=0); paint('blade', '1f7fd6', .35, wear=.5, wear_col='d7e3ee'); paint('steel', 'c3ced9', .28, .8); paint('dark', '30313c', .6)
    paint('gold', 'ffb91f', .25, .6); paint('collar', 'd8203e', .4); paint('seat', '2b6c8f', .6); paint('dial', 'fff5d8', .4); paint('lamp', 'fff1b0', .2, wear=0, ao=.1); paint('red', 'ff3b30', .25, wear=0, ao=.1); paint('claw', 'fdf3dc', .3, wear=0)
    decal('blade', 'snow-cat', (0, -2.14, .54), X, Z, 1.95, .40)
    decal('blade', 'snow-cat-hazard', (0, -2.14, .245), X, Z, 2.36, .10)
    decal('cream', 'meow', (0, 1.82, .84), -X, Z, .52, .27, .5)


def fluff(at, way, r, n, size, spread=.8):
    """A tuft: fat locks that share a root."""
    out = []; w = V(way).normalized(); s = w.cross(Z if abs(w.z) < .9 else X).normalized(); t = s.cross(w)
    for i in range(n):
        a = tau * i / n; d = (w + (s * cos(a) + t * sin(a)) * spread).normalized(); p = V(at) + (s * cos(a) + t * sin(a)) * r; out.append(('+', cone(p, p + d * size, size * .42, size * .07), .05))
    return out


def stripes(ob, bands, f=None):
    """Paints faces by a rule on their middle: how a tabby gets its stripes without a single extra shape."""
    me = ob.data
    for k in bands: me.materials.append(m(k))
    for p in me.polygons:
        k = f(p.center, p.normal)
        if k: p.material_index = 1 + list(bands).index(k)


def parts():
    paints(); c = C + PILOT; O = {}
    body = [('+', ell((0, .28, .98), (.80, 1.42, .50)), 0), ('+', ell((0, 1.05, 1.02), (.86, .80, .56)), .22), ('+', ell((0, -.62, .92), (.72, .62, .46)), .22)]
    for s in (-1, 1): body += [('+', ell((s * .60, 1.10, .78), (.36, .56, .42)), .14), ('+', ell((s * .52, -.80, .74), (.32, .42, .36)), .12)]
    body += fluff((0, -1.00, .84), (0, -1, -.5), .20, 7, .30) + [('-', rbox((c.x, c.y - .16, 1.34), (.315, .50, .60), .10), .07), ('-', rbox((c.x, c.y - .42, 1.02), (.24, .26, .36), .06), .04)]
    b = solid('body', body, 15000, m('fur'), .028)

    def coat(p, n):
        if abs(p.x - c.x) < .33 and c.y - .70 < p.y < c.y + .36 and p.z > .55 and n.z > -.3 and (abs(p.x) < .30 and p.z < 1.30) and (V((p.x, p.y, 0)) - V((c.x, c.y - .16, 0))).length < .62 and p.z < 1.22 - .2 * (n.z < .5): return 'cream' if n.z > .8 else None
        if p.z < .66 or (p.y < -.88 and p.z < 1.15 and abs(p.x) < .42): return 'cream'
        w = p.y * 2.9 + .16 * sin(p.z * 9 + p.x * 3) + .35 * abs(p.x); q = w - math.floor(w)
        return 'stripe' if q < .34 - .16 * max(0, (1.05 - p.z) * 2) and p.z > .84 and p.y > -.75 else None
    stripes(b, ['cream', 'stripe'], coat); O['Body'] = [b] + driver_place(C, 'seat', 'dark', 'dark', 'gold', dial='dial')
    g = Mesh()
    # the blade, on two arms from under the belly
    rows = [[(x, -2.14 - .16 * ((z - .49) / .36) ** 2 * (1 if z > .49 else .6) + .16 * (abs(x) / 1.2) ** 3, z) for x in np.linspace(-1.2, 1.2, 15)] for z in np.linspace(.17, .85, 9)]
    g.sheet(rows, m('blade'), -.05, m('blade')); g.tube([V(rows[-1][i]) + V((0, .025, .01)) for i in range(15)], .034, m('gold'), 8)
    for s in (-1, 1):
        g.tube([(s * .40, -2.02, .46), (s * .42, -1.65, .44), (s * .40, -1.0, .50)], .062, m('dark'), 8); g.tube([(s * .36, -2.04, .64), (s * .30, -1.5, .66)], .040, m('steel'), 8); g.tube([(s * .32, -1.70, .652), (s * .26, -1.15, .72)], .058, m('gold'), 8); g.box((s * .39, -2.04, .54), (.075, .05, .20), m('dark'), .02)
        for q in (-.25, .25): g.bolt((s * .97, -2.13, .54 + q), -Y, .035, m('steel'))
        g.tube([(s * .60, 0, .55), (s * .86, 0, .52)], .05, m('dark'), 8)
        for e, (x, y, r) in (('F', F_), ('R', R_)): g.tube([(s * .30, y, r + .06), (s * (x - .18), y, r)], .075, m('dark'), 10)
    # rear: two lamps, a bumper and the two exhausts
    for s in (-1, 1): g.lathe((s * .56, 1.72, 1.02), V((s * .35, 1, .05)), [(-.08, .10), (.02, .11), (.035, .09)], m('steel'), 18); g.lathe((s * .57, 1.755, 1.022), V((s * .35, 1, .05)), [(0, .088), (.03, .07), (.045, 0)], m('red'), 16, False); g.tube(curve([(s * .34, 1.2, .52), (s * .36, 1.6, .50), (s * .37, 1.86, .54)], 4), .062, m('steel'), 12); g.lathe((s * .37, 1.86, .54), Y, [(0, .046), (.004, .046)], m('ink'), 12)
    g.box((0, 1.815, .84), (.27, .025, .145), m('cream'), .02); g.tube([(-.62, 1.70, .60), (-.3, 1.86, .58), (.3, 1.86, .58), (.62, 1.70, .60)], .055, m('blade'), 8)
    # collar and bell belong to the body, the head turns above them
    O['Body'].append(g.build('gear'))
    # ---- the head
    h = [('+', ell((0, -1.42, 1.22), (.62, .50, .46)), 0), ('+', ell((0, -1.40, 1.06), (.70, .42, .30)), .12), ('+', ell((.15, -1.84, 1.08), (.20, .15, .15)), .05), ('+', ell((-.15, -1.84, 1.08), (.20, .15, .15)), .05), ('+', ell((0, -1.80, .96), (.16, .12, .10)), .05), ('+', cone((0, -1.05, 1.12), (0, -1.35, 1.14), .34, .40), .1)]
    for s in (-1, 1):
        h += [('+', cone((s * .36, -1.34, 1.50), (s * .50, -1.30, 1.92), .20, .035, (Y, .55)), .07), ('-', cone((s * .375, -1.44, 1.56), (s * .49, -1.40, 1.84), .11, .02, (Y, .6)), .03)] + [('+', cone((s * .54, -1.38, 1.10 - .13 * i), (s * (.86 - .05 * i), -1.36 + .03 * i, 1.10 - .20 * i), .12, .015), .05) for i in range(3)]
    H = solid('head', h, 9000, m('fur'), .022)

    def face(p, n):
        if ((abs(p.x) - .15) / .21) ** 2 + ((p.z - 1.06) / .17) ** 2 < 1 and p.y < -1.68: return 'cream'
        if p.z < 1.0 and p.y < -1.45 and abs(p.x) < .5: return 'cream'
        s = 1 if p.x > 0 else -1
        if p.z > 1.52 and n.y < -.25 and abs(abs(p.x) - (.375 + (p.z - 1.56) * .41)) < .105 * (1.9 - p.z) / .34 and p.y > -1.52: return 'pink'
        if p.z > 1.34 and p.y > -1.80 and p.y < -1.10 and (abs(p.x) < .045 + .02 * sin(p.y * 11) or abs(abs(p.x) - .19) < .042) and p.z < 1.70: return 'stripe'
        if abs(p.x) > .46 and p.y > -1.62 and 1.02 < p.z < 1.42 and ((p.z - 1.02) % .15) < .062: return 'stripe'
        if p.y > -1.12: return None
    stripes(H, ['cream', 'pink', 'stripe'], face); f = Mesh()
    for s in (-1, 1):
        e = V((s * .255, -1.765, 1.315)); d = V((s * .30, -1, .10)).normalized(); r = V((0, 0, 1)).cross(d).normalized(); u = d.cross(r)
        Q = Matrix((r, -d, u)).transposed(); f.ball(e, (.150, .115, .125), m('eye'), 20, 10, Q); f.ball(e + d * .062, (.030, .066, .095), m('ink'), 12, 8, Q); f.ball(e + d * .116 + u * -.030 + r * .030, .016, m('white'), 8, 5)
        # heavy lids: it has seen better jobs
        f.ball(e + d * .006 + u * .052, (.168, .126, .086), m('stripe'), 20, 8, Q @ Matrix.Rotation(s * .26, 3, 'Y'))
        for i in range(3): p = V((s * .25, -1.93, 1.10 - .055 * i)); f.tube([p, p + V((s * .26, -.05, .05 - .05 * i)), p + V((s * .48, .03, .06 - .10 * i))], [.013, .011, .004], m('white'), 6)
        f.tube(curve([(0, -1.975, 1.075), (s * .05, -1.985, 1.015), (s * .13, -1.985, 1.000), (s * .20, -1.95, 1.04)], 4), [.015] * 13, m('ink'), 6)
    f.ball((0, -1.985, 1.145), (.072, .045, .048), m('pink'), 14, 8); f.tube([(0, -1.99, 1.11), (0, -1.985, 1.07)], .013, m('ink'), 6)
    # one tooth that doesn't fit
    f.lathe((.085, -1.955, 1.02), -Z, [(0, .030), (.05, .020), (.085, 0)], m('claw'), 8, False)
    # collar, bell, and a beacon between the ears like every groomer has
    f.tube(ring((0, -1.12, 1.08), X, V((0, -.18, .98)).normalized(), .395, 28), (.055, .035), m('collar'), 8, closed=True, axis=X); f.ball((0, -1.24, .70), .105, m('gold'), 18, 10); f.tube(ring((0, -1.24, .70), X, Y, .107, 18), .014, m('gold'), 6, closed=True); f.box((0, -1.335, .672), (.055, .02, .012), m('ink'), .004)
    f.lathe((0, -1.36, 1.655), Z, [(0, .105), (.035, .105), (.045, .085)], m('dark'), 18); f.lathe((0, -1.36, 1.70), Z, [(0, .082), (.11, .076), (.145, .045), (.155, 0)], m('lamp'), 18, False)
    O['Head'] = [H, f.build('face')]
    # ---- the tail, up like a flag
    pts = curve([(-.24, 1.36, 1.14), (-.42, 1.66, 1.20), (-.66, 1.84, 1.38), (-.84, 1.80, 1.66), (-1.00, 1.84, 1.92)], 4); rs = [.13, .135, .14, .145, .15, .155, .16, .165, .17, .175, .18, .185, .19, .19, .18, .16, .10][:len(pts)]
    T_ = solid('tail', [('+', chain(pts, rs, .03), 0)] + fluff(pts[-1], (-.35, .05, 1), .05, 6, .20, .5), 2600, m('fur'), .024)
    stripes(T_, ['stripe', 'cream'], lambda p, n: 'cream' if p.z > 1.86 else 'stripe' if (p.z * 4.2 - p.x * 2.2) % 1 < .42 else None); O['Tail'] = [T_]
    # ---- a paw
    r, w = F_[2], .235; paw = [('+', cyl((0, 0, 0), 0, r - .055, w, .15), 0)]
    for i in range(9): a = tau * i / 9; paw.append(('+', ell((0, cos(a) * (r - .13), sin(a) * (r - .13)), (w * .98, .150, .150), (a, 0, 0)), .05))
    pw = solid('paw', paw, 4200, m('cream'), .024); stripes(pw, ['fur'], lambda p, n: 'fur' if n.x < -.5 or (p.x < -w * .55) else None); b = Mesh()
    for i in range(9):
        a = tau * i / 9; d = V((0, cos(a), sin(a))); e = V((0, -sin(a), cos(a))); Q = Matrix((X, e, d)).transposed(); b.ball(d * (r - .028), (.115, .095, .040), m('pink'), 12, 6, Q)
        a += pi / 9; d = V((0, cos(a), sin(a))); b.lathe(d * (r - .10) + X * w * .60, (d + X * .25), [(0, .034), (.07, .024), (.125, 0)], m('claw'), 8, False); b.lathe(d * (r - .10) - X * w * .60, (d - X * .25), [(0, .034), (.07, .024), (.125, 0)], m('claw'), 8, False)
    # the side you see: one big pad and four toes
    b.ball((w - .005, .0, -.075), (.050, .165, .120), m('pink'), 18, 8)
    for i, q in enumerate((-62, -21, 21, 62)): a = radians(90 + q); b.ball((w - .005, cos(a) * .235, sin(a) * .235 - .035), (.045, .062, .078), m('pink'), 14, 7, (a - pi / 2, 0, 0))
    b.lathe((0, 0, 0), X, [(-w - .02, 0), (-w - .02, .13), (-w + .03, .14)], m('dark'), 16, False)
    O['Paw'] = [pw, b.build('pads')]
    done(); return {k: join(k, v) for k, v in O.items()}


def place(A):
    W = A.pop('Paw'); O = dict(A); O.update(wheels(W, W, F_, R_)); return O


def pose(O, steer=0, spin=0, head=0, nod=0, tail=0):
    """Degrees. The head looks where it steers, the tail swishes."""
    O['Head'].rotation_euler = (radians(nod), 0, radians(head)); O['Tail'].rotation_euler = (0, radians(tail), radians(tail * .6))
