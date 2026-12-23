"""The babies of Glare and Gurgle, and what they shoot. Same seat, same 14 bones and same clips as the first six in last-weapons/source/babies.py.

Glare's baby has inherited the eye. It has not slept for nine days, and neither has anybody else.
Gurgle's baby is a potty, of course. A golden one, with a chain of its own, and it did it."""
MOUTH = V((0, -.215, .505))                                    # where every baby shoots from, and where the pacifier sits
NECK, SNOUT, BODY = V((0, .03, .40)), V((0, -.05, .505)), V((0, .03, .17))
EYE, EYE_R = V((0, -.004, .626)), .120                         # Glare's one eye
RIBBON = V((.066, -.102, .398))                                 # the corner of the bib, where the pacifier's ribbon is tied
GAZE = (0, -.06, -.01)                                         # along the bone `jaw`, or it couldn't stretch cleanly. The clips look 6.6 degrees higher
IRIS = 37                                                      # half of the iris, in degrees
HINGE = V((0, .135, .535))                                     # where the potty's lid opens
BONES = {'root': ((0, 0, 0), (0, 0, .1), None), 'body': ((0, .03, .17), (0, .03, .36), 'root'), 'head': ((0, .03, .38), (0, .03, .60), 'body'), 'gun': ((0, -.05, .505), (0, -.20, .505), 'head'),
         'lids': ((0, -.06, .60), (0, -.12, .60), 'head'), 'brows': ((0, -.06, .66), (0, -.12, .66), 'head'), 'spin': ((0, -.10, .52), (0, -.18, .52), 'head'), 'hair': ((0, .03, .66), (0, .03, .76), 'head'),
         'jaw': ((0, -.10, .46), (0, -.16, .45), 'head'), 'foot.L': ((.085, -.08, .20), (.10, -.20, .22), 'body'), 'foot.R': ((-.085, -.08, .20), (-.10, -.20, .22), 'body'),
         'paci': ((0, -.215, .505), (0, -.27, .505), 'head'), 'cord.1': ((.02, -.150, .330), (.02, -.200, .400), 'body'), 'cord.2': ((.02, -.200, .400), (0, -.250, .480), 'cord.1')}


# ---- what both share

def wind(b, first, origin, axis, turns=3, pitch=.16):
    """Winds the stripes of the lighthouse around everything added since face `first`."""
    axis = V(axis).normalized(); u = axis.orthogonal().normalized(); w = axis.cross(u); zs = [(b.v[i] - V(origin)).dot(axis) for f in b.f[first:] for i in f]; low, high = min(zs), max(zs)
    for f, uv in zip(b.f[first:], b.uv[first:]):
        ph = []
        for i in f:
            p = b.v[i] - V(origin); h = p.dot(axis); r = p - axis * h; ph.append((atan2(r.dot(w), r.dot(u)) / tau * turns if r.length > 1e-5 else None, h / pitch, (h - low) / (high - low)))
        a0 = next(a for a, _, _ in ph if a is not None); known = [a0 + (a - a0 + turns / 2) % turns - turns / 2 for a, _, _ in ph if a is not None]; mid = sum(known) / len(known); q = []
        for a, h, v in ph: q.append(((mid if a is None else a0 + (a - a0 + turns / 2) % turns - turns / 2) + h, v))
        base = floor(min(x for x, _ in q)); uv[0] = 'spiral'; uv[1] = [(min(1, (x - base) / 2), .06 + .88 * v) for x, v in q]


def body(b, cloth, hoop, foot, bib, trim, paws=False):
    """Nappy with a safety pin, bib, belts and booties, like the first six. cloth=None is the striped one."""
    b.bone = 'body'; k = len(b.f); b.ball((0, .030, .290), (.128, .118, .130), cloth or 'navy', 18 if not cloth else 14, 8)
    if not cloth: wind(b, k, (0, .030, .290), Z)
    b.ball((0, .022, .220), (.142, .132, .072), 'white', 16, 6); b.ring((0, .022, .262), (.134, .124), .011, 'white', 16, 4)
    b.tube([(-.030, -.114, .232), (0, -.120, .226), (.030, -.114, .232)], .0055, 'chrome', 4); b.ball((.034, -.112, .234), (.012, .009, .011), 'pink', 6, 4)
    b.prism([(-.062, .058), (-.032, .070), (.032, .070), (.062, .058), (.075, -.010), (.056, -.064), (0, -.079), (-.056, -.064), (-.075, -.010)], .012, bib, trim, .003, T((0, -.107, .337), (-14, 0, 0)) @ frame(X, Z, -Y), art=(bib, -.079, -.083, .079, .075), back=False)
    if hoop: b.ring((0, .022, .392), (.092, .088), .012, hoop, 16, 4)
    for s, n in ((-1, 'R'), (1, 'L')):
        b.bone = 'foot.' + n; k = len(b.f); b.tube([(s * .070, -.060, .195), (s * .092, -.130, .205)], [.042, .038], cloth or 'navy', 10)
        if not cloth: wind(b, k, (s * .070, -.060, .195), (s * .022, -.070, .010), 2, .10)
        c = V((s * .098, -.178, .222)); q = V((s * .094, -.142, .208)); b.ball(c, (.046, .040, .060), foot, 11, 7)
        b.ring(q, .038, .012, 'white', 11, 4, M=Matrix.Translation(q) @ aim((0, 0, 0), (s * .25, -1, .15)) @ Matrix.Translation(-q))
        if paws:        # a lion's paw. The soles face you, so everybody can count the beans
            for x, z, r in ((-.030, .044, .021), (0, .058, .023), (.030, .044, .021)):
                b.ball(c + V((x, -.010, z)), (r, .026, r * 1.05), foot, 6, 4); b.ball(c + V((x, -.034, z + .001)), (r * .55, .007, r * .62), 'pink', 6, 3); b.tube([c + V((x, -.012, z + r * .75)), c + V((x * 1.05, -.026, z + r * 1.55))], [.0065, .0008], 'tooth', 4, cap=False)
            b.ball(c + V((0, -.034, -.006)), (.027, .010, .024), 'pink', 8, 4)
        else: b.ball(c + V((0, -.027, .046)), .014, 'white', 7, 4)
    b.bone = 'body'
    for s in (-1, 1): b.tube([(s * .085, .135, .420), (s * .098, .040, .425), (s * .092, -.075, .360), (s * .060, -.118, .280), (s * .012, -.145, .222)], [(.020, .006)] * 5, 'red', 6, up=Z, sm=2)
    b.box((.062, .026, .050), 'chrome', .010, T((0, -.148, .212), (10, 0, 0)), 1); b.box((.030, .012, .022), 'red', .004, T((0, -.162, .212), (10, 0, 0)), 1)


def pacifier(b, shield, ring):
    b.bone = 'paci'; p = MOUTH; b.ball(p + V((0, -.006, 0)), (.050, .012, .036), shield, 16, 5, k=.8); b.ball(p + V((0, -.022, 0)), (.022, .014, .022), ring, 9, 5)
    b.ring((0, 0, 0), .026, .0065, ring, 14, 5, M=frame(Y, Z, X, p + V((0, -.050, 0)))); b.ball(p + V((0, .015, 0)), (.020, .022, .018), 'cream', 9, 5)
    b.bone = 'cord.1'; b.tube([RIBBON, (.056, -.165, .392), (.030, -.205, .410)], [(.007, .003)] * 3, shield, 4, sm=2)
    b.bone = 'cord.2'; b.tube([(.030, -.205, .410), (.020, -.238, .445), (.012, -.258, .480)], [(.007, .003)] * 3, shield, 4, sm=2)
    b.bone = 'body'; b.ball(RIBBON, (.013, .010, .012), ring, 6, 4)


def shell(b, centre, r, edge, colour, below=False, n=20, rows=4):
    """Half a hollow ball that hugs an eye: an eyelid. edge: how many degrees its rim stands above the middle, seen from the front."""
    with b.on(Matrix.Translation(V(centre)) @ T(r=(-edge, 0, 0)) @ T(r=(180, 0, 0) if below else (0, 0, 0))):
        b.loft([((0, 0, r * sin(t)), X * r * cos(t) * (k < rows), Y * r * cos(t) * (k < rows)) for k, t in ((k, pi / 2 * k / rows) for k in range(rows + 1))], colour, n, cap=False)


def rim_point(centre, r, edge, a):
    """A point on the rim of such an eyelid, a degrees to the side."""
    return V(centre) + T(r=(-edge, 0, 0)) @ V((r * sin(radians(a)), -r * cos(radians(a)), 0))


# ---- Glare's baby

def glare(b):
    body(b, None, 'copper', 'orange', 'bibglare', 'copper')
    # the gallery is its collar, with a railing. The fork that carries the head comes out of it
    b.bone = 'head'; b.lathe([(.050, .405), (.062, .430), (.100, .444), (.102, .452), (.094, .456), (.045, .458), (.040, .500)], ['copper', 'copper', 'orange', 'copper', 'navy', 'teal'], 18, T((0, .020, 0)))
    b.ring((0, .020, .482), .097, .0044, 'navy', 16, 4)
    for k in range(8): a = tau * (k + .5) / 8; b.tube([(.096 * sin(a), .020 - .096 * cos(a), .452), (.096 * sin(a), .020 - .096 * cos(a), .482)], .0038, 'navy', 4, cap=False)
    b.tube([(-.150, .010, .626), (-.150, .010, .570), (-.118, .014, .508), (-.050, .018, .482), (.050, .018, .482), (.118, .014, .508), (.150, .010, .570), (.150, .010, .626)], [(.016, .011)] * 8, 'teal', 7, up=Y, sm=2, ends=True)
    for s in (-1, 1): b.lathe([(.028, -.022), (.029, .012), (.024, .018), (.013, .019), (.010, .029), (0, .031)], ['navy', 'navy', 'copper', 'gold', 'gold'], 11, aim((s * .150, .006, .626), (s, 0, 0)))
    # housing, eyeball and golden rim
    F = frame(X, Z, -Y, EYE); half_ball = lambda r, a0, a1, n: [(r * cos(a), r * sin(a)) for a in (radians(a0 + (a1 - a0) * k / n) for k in range(n + 1))]
    b.lathe([(0, -.146), (.050, -.137), (.092, -.112), (.121, -.066), (.131, -.018), (.128, .030)], 'navy', 22, F); b.lathe(half_ball(EYE_R, 0, 90, 7), 'lotion', 24, F)
    q = EYE + V((0, -.034, 0)); b.ring(q, .1215, .0125, 'gold', 26, 6, M=Matrix.Translation(q) @ T(r=(90, 0, 0)) @ Matrix.Translation(-q))
    shell(b, EYE, EYE_R * 1.030, -41, 'lidteal', True); b.tube([rim_point(EYE, EYE_R * 1.034, -41, a) for a in range(-66, 67, 12)], .0052, 'ink', 4, up=Z)
    # the iris is a loose piece on the ball, so it can look around while the head stands still
    b.bone = 'jaw'; n = 22; rows = [0, .36, .70, 1]; v0, f0 = len(b.v), len(b.f); half = radians(IRIS); r = EYE_R * 1.030
    with b.on(aim(EYE, GAZE)):
        G = [[b.vt((0, 0, r))]] + [[b.vt((r * sin(half * t) * cos(tau * i / n), r * sin(half * t) * sin(tau * i / n), r * cos(half * t) - (.0035 if t == 1 else 0))) for i in range(n)] for t in rows[1:]]
        U = lambda t, i: (.5 + .478 * t * cos(tau * i / n), .5 + .478 * t * sin(tau * i / n))
        for i in range(n):
            b.fc([G[0][0], G[1][i], G[1][(i + 1) % n]], 'amber', [(.5, .5), U(rows[1], i), U(rows[1], i + 1)])
            for k in range(1, 3): b.fc([G[k][i], G[k + 1][i], G[k + 1][(i + 1) % n], G[k][(i + 1) % n]], 'amber', [U(rows[k], i), U(rows[k + 1], i), U(rows[k + 1], i + 1), U(rows[k], i + 1)])
        b.close(v0, f0, b.M.to_3x3() @ Z)
    # upper lid with a crease and its mother's lashes. It has seen through you
    b.bone = 'lids'; e = 25; r = EYE_R * 1.075; shell(b, EYE, r, e, 'lidteal'); b.tube([rim_point(EYE, r * 1.004, e, a) for a in range(-78, 79, 13)], .0070, 'ink', 5, up=Z)
    b.tube([rim_point(EYE, r * 1.002, e + 21, a) for a in range(-54, 55, 18)], .0026, 'teal', 4, up=Z)
    for a in (-66, -40, -14, 14, 40, 66): p = rim_point(EYE, r, e, a); o = (p - EYE).normalized(); side = V((sin(radians(a)), 0, 0)); b.tube([p, p + o * .016 + side * .004 + Z * .004, p + o * .026 + side * .012 + Z * .022], [.0066, .0050, .0006], 'ink', 4, sm=2, cap=False)
    # grandmother's eyebrows, already
    b.bone = 'brows'
    for s in (-1, 1):
        # two feathery wings: long tufts that overlap, the last ones stick out
        for x, z, dx, dz, w in ((.016, .736, .052, .036, .019), (.034, .745, .060, .026, .020), (.060, .746, .062, .008, .019), (.084, .736, .058, -.014, .017), (.022, .727, .070, .004, .015)):
            y = -.104 + 2.6 * x * x; b.tube([(s * x, y, z), (s * (x + dx * .5), y - .010 + 1.2 * x * dx, z + dz * .75), (s * (x + dx), y + .014 + 2.6 * x * dx, z + dz * .72)], [(w, .014), (w * .92, .013), (.0015, .0015)], 'brow', 7, up=Y, sm=2)
    # a copper roof makes a fine beanie
    b.bone = 'head'; b.lathe([(.097, .728), (.099, .738), (.092, .746), (.080, .768), (.054, .790), (.020, .801), (0, .803)], lambda i, j: 'gold' if i < 2 else ('copper', 'orange')[(j // 2) % 2], 16, T((0, .016, 0)))
    b.lathe([(.011, .800), (.013, .808), (.007, .814), (.006, .828)], 'gold', 7, T((0, .016, 0)))
    b.bone = 'spin'
    for s in (0, 180): b.prism([(.004, -.006), (.028, -.017), (.062, -.014), (.070, .002), (.056, .014), (.022, .010), (.004, .006)], .006, 'red' if s else 'yellow', None, .0015, T((0, .016, .829), (0, 0, s)) @ T(r=(18, 0, 0)))
    b.ball((0, .016, .831), .011, 'gold', 7, 4)
    b.bone = 'gun'; b.tube([(0, -.092, .500), (0, -.140, .500), (0, -.205, .505)], [.030, .026, .021], 'lidteal', 9, sm=2); pacifier(b, 'coral', 'gold')


# ---- Gurgle's baby

def gurgle(b):
    body(b, 'violet', None, 'gold', 'bibgurgle', 'gold', paws=True)
    b.bone = 'body'; b.ring((0, .031, .403), (.106, .100), .024, 'ermine', 15, 5)
    # bowl: belly of the potty, with a purple seat for a lower lip
    b.bone = 'jaw'; O = T((0, .010, 0)); E = lambda rows: [((0, .010, z), X * r, Y * r * .94) for r, z in rows]
    b.loft(E([(.052, .412), (.062, .420), (.082, .434), (.090, .438), (.088, .444), (.112, .462), (.128, .484), (.136, .489), (.133, .496), (.134, .508)]), [('gold' if i in (2, 3, 6, 7) else 'porcelain') for i in range(9)], 22)
    lip = lambda z: b.tube([(.128 * cos(a), .010 + .120 * sin(a), z) for a in (tau * i / 22 for i in range(22))], [(.021, .012)] * 22, 'violet', 6, up=Z, closed=True)
    lip(.516); b.disc((0, .010, .518), (0, 0, 1), (.112, .105), 'mouth', 18)
    # throat, cheeks and the corners of the mouth: the lower edge moves with the bowl, the upper one with the lid, so the mouth stays closed at the sides
    tilted = Matrix.Translation(HINGE) @ T(r=(-9, 0, 0)) @ Matrix.Translation(-HINGE); arc = [radians(-104 + 208 * k / 10) for k in range(11)]
    for r, side in ((.106, -1), (.124, 1)):
        k0, f0 = len(b.v), len(b.f); spot = lambda a, z: V((r * sin(a), .010 + r * .94 * cos(a), z)); G = [[b.vt(spot(a, .516), 'jaw') for a in arc], [b.vt(tilted @ spot(a, .548), 'hair') for a in arc]]
        for k in range(10):
            q = [G[0][k], G[0][k + 1], G[1][k + 1], G[1][k]]; c = (b.v[q[0]] + b.v[q[2]]) / 2 - V((0, .010, .53)); c.z = 0; n = (b.v[q[1]] - b.v[q[0]]).cross(b.v[q[2]] - b.v[q[0]])
            b.fc(q if n.dot(c) * side > 0 else q[::-1], 'mouth' if side < 0 else 'violet', [(.5, .06)] * 4 if side < 0 else [(.5, .3), (.5, .3), (.5, .6), (.5, .6)])
    for a in (arc[0], arc[-1]):
        x, y = .117 * sin(a), .010 + .110 * cos(a); low, high = V((x, y, .516)), tilted @ V((x, y, .548)); b.tube([low, low.lerp(high, .5) + Y * .006, high], .0125, 'violet', 7, up=Y, cap=False, ws=['jaw', {'jaw': .5, 'hair': .5}, 'hair'])
    b.bone = 'gun'; b.tube([(0, .010, .520), (0, -.080, .526), (0, -.150, .520), (0, -.205, .507)], [(.034, .012), (.036, .014), (.028, .014), (.018, .014)], 'tongue', 6, up=Z, sm=2, ends=True)
    # lid: the whole upper head, hinged at the back
    b.bone = 'hair'; b.on(Matrix.Translation(HINGE) @ T(r=(-9, 0, 0)) @ Matrix.Translation(-HINGE)); z0 = .548
    b.disc((0, .010, z0 - .003), (0, 0, -1), (.114, .107), 'mouth', 18); lip(z0)
    b.loft(E([(.130, z0 + .010), (.135, z0 + .016), (.128, z0 + .022), (.116, z0 + .040), (.113, z0 + .046), (.105, z0 + .051), (.096, z0 + .074), (.070, z0 + .102), (0, z0 + .118)]), [('gold' if i in (0, 1, 3, 4) else 'porcelain') for i in range(8)], 22)
    # its first tooth is through. Gold, what else
    b.box((.031, .016, .036), 'gold', .007, T((.068, -.080, z0 - .020), (0, 0, 28)), 1)
    lens = [(V((s * .052, -.074, z0 + .072)), s) for s in (-1, 1)]
    for c, s in lens: b.ball(c + V((0, .036, 0)), (.054, .050, .056), 'porcelain', 11, 6); b.eye(c, (.047, .050), (s * .20, -1, .10), look=(-s * .02, -.10), art='eyevio', n=14, flat=.6, rim='plum', z=1.4)
    b.ball((0, -.116, z0 + .040), (.024, .020, .020), 'gold', 8, 5)
    c = lens[1][0]; q = c + V((.004, -.024, 0)); D_ = V((.20, -1, .10)).normalized(); b.ring((0, 0, 0), .056, .0060, 'gold', 18, 4, M=aim(q, D_)); b.tube([q + V((.055, .010, -.012)), (.124, -.026, z0 + .034), (.126, .014, z0 + .026), (.106, .052, z0 + .046)], .0028, 'gold', 4, sm=2)
    # crown on one side, held by nothing but conviction
    with b.on(T((-.010, -.004, z0 + .134), (3, -11, 0))):
        b.lathe([(.050, -.014), (.054, .002), (.054, .017), (.047, .020), (.044, .004)], ['gold', 'gold', 'gold', 'violet'], 14, cap=False); b.ball((0, 0, .006), (.044, .044, .030), 'violet', 12, 4, z0=.5)
        for k in range(5): a = tau * k / 5 - pi / 2; d = V((cos(a), sin(a), 0)); b.tube([d * .050 + Z * .014, d * .057 + Z * .044, d * .064 + Z * .066], [(.024, .006), (.014, .005), (.0015, .0015)], 'gold', 5, up=d, cap=False); b.ball(d * .0645 + Z * .070, .0095, ('coral', 'aqua')[k % 2], 6, 3)
    b.bone = 'lids'
    for (c, s), open_ in zip(lens, (.16, .40)): b.lid(c, (.0485, .0515), (s * .20, -1, .10), (0, 0, 1), 'violet', open_, roll=s * 5, flat=.70, n=12)
    b.bone = 'brows'
    for s, up in ((-1, 0), (1, .020)): b.tube([(s * .016, -.098, z0 + .128 + up * .3), (s * .050, -.092, z0 + .144 + up), (s * .092, -.060, z0 + .128 + up)], [(.007, .008), (.014, .011), (.003, .004)], 'plum', 6, up=Y, sm=2, ends=True)
    b.M = b.stack.pop()
    # a cistern of its own on the back of its head, and a chain with a rubber duck
    b.bone = 'head'; b.tube([(0, .118, .47), (0, .150, .54), (0, .130, .665)], .015, 'gold', 6, sm=2); b.box((.216, .058, .110), 'porcelain', .012, T((0, .128, .712)), 1); b.box((.232, .072, .018), 'gold', .006, T((0, .128, .770)), 1); b.box((.206, .064, .010), 'gold', .004, T((0, .128, .662)), 1)
    v0 = V((0, .0975, .712)); b.prism([(-.082, -.036), (.082, -.036), (.082, .036), (-.082, .036)], .004, 'crest', 'gold', 0, frame(X, Z, -Y, v0), art=('crest', -.082, -.036, .082, .036), back=False)
    for s in (-1, 1): b.ball((s * .100, .128, .786), .011, 'gold', 7, 4)
    b.tube([(.104, .124, .735), (.135, .121, .738), (.160, .113, .744)], [.008, .007, .006], 'gold', 6); b.ball((.162, .112, .744), .011, 'gold', 7, 4)
    b.bone = 'spin'; top = V((.162, .106, .738))
    for k in range(5): b.ring((0, 0, 0), (.0062, .0105), .0027, 'gold', 6, 3, M=T(top - Z * (.009 + .0165 * k)) @ (frame(X, Z, -Y) if k % 2 else frame(Y, Z, X)))
    d = top - Z * .104; b.ball(d, (.019, .028, .017), 'yellow', 9, 5); b.ball(d + V((0, -.014, .022)), .0150, 'yellow', 8, 5); b.tube([d + V((0, -.025, .019)), d + V((0, -.036, .016))], [(.008, .004), (.005, .002)], 'orange', 5); b.tube([d + V((0, .018, .004)), d + V((0, .034, .014))], [.009, .002], 'yellow', 6)
    for s in (-1, 1): b.ball(d + V((s * .010, -.024, .027)), .0032, 'ink', 5, 3)
    pacifier(b, 'gold', 'violet')


BABIES = {'Glare': glare, 'Gurgle': gurgle}


def deep(wide):
    """How much the iris has to bulge when it widens or narrows, so that it keeps hugging the eyeball."""
    return (1 - sqrt(1 - (wide * sin(radians(IRIS))) ** 2)) / (1 - cos(radians(IRIS)))


def baby(name):
    rig = armature('Baby_%s_Rig' % name, BONES); b = B(); BABIES[name](b); mesh = b.make('Baby_' + name, None, rig=rig, sharp=58); potty = name == 'Gurgle'

    def pose(tilt=(0, 0, 0), bob=0, squash=1, head=(0, 0, 0), headlift=0, gun=0, gunsize=1, lids=0, brows=0, browturn=0, spin=0, pull=0, look=(0, 0), wide=1, lid=0, bowl=0, left=0, right=0, paci=(0, 0, 0), paciturn=(0, 0, 0), headsize=1):
        D = {'root': I4}; D['body'] = Matrix.Translation(BODY + Z * bob) @ (E3(*tilt).to_4x4() @ Matrix.Diagonal((1 / squash ** .5, 1 / squash ** .5, squash, 1))) @ Matrix.Translation(-BODY)
        D['head'] = H = D['body'] @ about(NECK, E3(*head), (0, 0, headlift), headsize); D['gun'] = H @ Matrix.Translation(SNOUT + V((0, gun, 0))) @ Matrix.Diagonal((gunsize, 2 - gunsize, gunsize, 1)) @ Matrix.Translation(-SNOUT)
        if potty:       # everything on the lid moves with the lid
            L = D['hair'] = H @ about(HINGE, E3(lid, 0, 0)); D['lids'] = L @ about((0, -.070, .632), E3(lids, 0, 0)); D['brows'] = L @ about((0, -.09, .69), E3(0, browturn, 0), (0, 0, brows)); D['jaw'] = H @ about((0, .125, .505), E3(bowl, 0, 0)); D['spin'] = H @ about((.162, .106, .738), E3(spin, 0, 0), (0, 0, -pull))
        else:           # the iris turns around the middle of the eyeball, the propeller around its axle
            F = aim(EYE, GAZE); D['hair'] = H; D['lids'] = H @ about(EYE, E3(lids, 0, 0)); D['brows'] = H @ about((0, -.08, .75), E3(0, browturn, 0), (0, -.10 * brows, brows)); D['jaw'] = H @ about(EYE, E3(look[1] - 6.6, 0, look[0])) @ F @ Matrix.Translation(Z * EYE_R * 1.03 * (1 - deep(wide))) @ Matrix.Diagonal((wide, wide, deep(wide), 1)) @ F.inverted(); D['spin'] = H @ about((0, .016, .83), E3(0, 0, spin))
        D['foot.L'] = D['body'] @ about((.070, -.05, .195), E3(left, 0, 0)); D['foot.R'] = D['body'] @ about((-.070, -.05, .195), E3(right, 0, 0)); D['paci'] = P = D['gun'] @ Matrix.Translation(V(paci)) @ about(MOUTH, E3(*paciturn))
        S, E, W = RIBBON, V((.030, -.205, .410)), V((.012, -.258, .480)); D['cord.1'], D['cord.2'] = reach(S, E, W, D['body'] @ S, P @ W, (.3, -.6, -1)); return D

    def suck(f):
        # 72 frames, like the others. Glare stares at one thing after the other and never once shuts the eye. Gurgle looks down on all of it, from a potty
        t = f - 1; a = tau * t / 72; s = .5 + .5 * sin(6 * a)
        if potty: return pose((sin(a), 2 * sin(a + 2.7), 0), 0, 1 + .010 * sin(2 * a), (-3 + 2.5 * sin(2 * a), 3 * sin(a + 1), 15 * sin(a)), 0, 0, 1 + .06 * s, 9 + 7 * sin(a + 2) - 4 * s, .004 * s + .006 * max(0, sin(a + 4)), 2 * sin(2 * a), 9 * sin(3 * a), 0, lid=-2.2 * s, bowl=1.5 * s, left=12 * sin(4 * a), right=-12 * sin(4 * a + .5), paci=(0, .010 * s, 0), paciturn=(4 * sin(3 * a), 0, 8 * sin(6 * a)))
        g = gaze(t); h = gaze(max(0, t - 5) if t < 67 else 72)
        w = ease([(0, 0), (6, 0), (9, 1), (22, .2), (25, .2), (28, 1), (41, .2), (44, .2), (47, .7), (58, 0), (72, 0)], t)
        return pose((sin(a), 2 * sin(a + 1), 0), 0, 1 + .010 * sin(2 * a), (2 * sin(2 * a) + .5 * h[1], 3 * sin(a + 1), .75 * h[0]), 0, 0, 1 + .05 * s, -9 * w, .010 * w, 0, 360 * t / 72 * 2, 0, (.62 * g[0], g[1]), 1 - .07 * w, left=14 * sin(4 * a), right=-14 * sin(4 * a + .5), paci=(0, .010 * s, 0), paciturn=(4 * sin(3 * a), 0, 8 * sin(6 * a)))

    def fire(f):
        # hold your breath, pop, shot on frame 6, giggle. All timings are those of the first six
        t = f - 1; up = ease([(0, 0), (3, 1), (4, 1.1), (6, -.7), (10, .2), (14, 0), (18, 0)], t); o = ease([(0, 0), (3.5, 0), (5, 1), (11, .9), (16, 0), (18, 0)], t); sw = sin(t * .9) * o; g = sin(t * 2.6) * smoothstep(7, 9, t) * (1 - smoothstep(14, 18, t)); back = max(0, -up); full = max(0, up)
        common = dict(tilt=(-9.8 * back, 0, 0), bob=.010 * g, squash=1 + .05 * up, head=(6 * up - 10 * back, 0, 0), headlift=.012 * g, gun=.038 * back, gunsize=1 + .22 * full - .10 * back, left=-30 * o + 8 * g, right=-30 * o - 8 * g, paci=(.13 * o + .02 * sw, -.075 * o, -.150 * o + .02 * sw), paciturn=(70 * o, 20 * sw, 30 * o))
        rest_ = 1 - smoothstep(14, 18, t)
        if potty:       # the chain pulls itself, the lid flies open and then claps with laughter
            return pose(**common, headsize=1 + .03 * full, lids=9 + 7 * sin(2) - 26 * full + 34 * back + 10 * g + (9 * o if t > 5 else 0) - 4 * .5, brows=.002 + .018 * back + .012 * full, browturn=4 * g, spin=22 * sin(t * 1.3) * (1 - smoothstep(6, 18, t)) * smoothstep(3, 5, t), pull=.050 * ease([(0, 0), (2, 0), (4, 1), (6, 1), (9, -.1), (12, 0), (18, 0)], t), lid=-1.1 * (t in (0, 18)) - 21 * o * (.72 + .28 * cos(t * 2.6)) if 0 < t < 18 else -1.1, bowl=.75 + 5 * o)
        return pose(**common, headsize=1 + .05 * full, lids=26 * full - 40 * back + 3 * g * rest_, brows=-.012 * full + .034 * back + .004 * g, browturn=0, spin=720 * smoothstep(3, 18, t), look=(0, 3 * g), wide=1 - .30 * full + .24 * back)
    absclip(rig, 'Baby_Fire', 19, fire); absclip(rig, 'Baby_Suck', 73, suck)
    e = empty('Shot_Spot_' + name, None, MOUTH, size=.05); e.parent = rig; return rig


def gaze(t):
    """Where the big eye looks during the loop: degrees sideways and down. Quick jumps, long stares."""
    return ease([(0, 0., 0.), (6, 0., 0.), (9, -20., 2.), (25, -20., 2.), (28, 18., -5.), (44, 18., -5.), (47, 5., 9.), (58, 5., 9.), (62, 0., 0.), (72, 0., 0.)], t)


def shots():
    """Both fly along -Y and are about half a metre long, like the first six."""
    root = empty('Shot_Babies'); made = []
    # a light bulb. Somebody is about to have a bright idea
    b = B(); b.mat = 'glow'; F = frame(X, -Z, Y); b.lathe([(0, -.235), (.070, -.222), (.122, -.180), (.148, -.115), (.145, -.050), (.112, .020), (.076, .075), (.066, .110)], 'glow', 16, F)
    for f, uv in zip(b.f, b.uv): uv[0] = 'filament'; uv[1] = [(.5 + b.v[i].x / .36, min(.98, .5 - (b.v[i].y + .085) / .36)) for i in f]       # the heart shows above and below
    for k in range(8): a = tau * (k + .5) / 8; d = V((cos(a), 0, sin(a))); b.tube([d * .185 + V((0, -.130, 0)), d * .235 + V((0, -.118, 0)), d * .300 + V((0, -.090, 0))], [.019, .021, .003], 'yellow', 5)
    b.mat = 'paint'; b.lathe([(.066, .105), (.076, .118), (.062, .132), (.076, .148), (.062, .164), (.070, .178), (.036, .200), (0, .212)], ['chrome'] * 5 + ['ink', 'gold'], 14, F); made.append(b.make('Shot_Glare', root, sharp=50))
    # a loo roll. It has the crown on every sheet
    b = B(); r, w = .135, .120; b.lathe([(.050, -w), (r, -w), (r, w), (.050, w)], ['paperroll'] * 3, 22, frame(Y, Z, X)); b.lathe([(.050, -w * 1.002), (.050, w * 1.002)], 'card', 14, frame(Y, Z, X), cap=False); b.lathe([(.044, w * 1.002), (.044, -w * 1.002)], 'card', 14, frame(Y, Z, X), cap=False)
    for s in (-1, 1): b.ring((0, 0, 0), .047, .0045, 'card', 14, 5, M=frame(Y, Z, X, (s * w, 0, 0)))
    n = 16; v0, f0 = len(b.v), len(b.f); G = []
    for i in range(n + 1):
        t = i / n; y = .02 + .50 * t; z = r * 1.012 * (1 - .75 * t) + .055 * sin(t * 8.5) * t ** .6; tw = .75 * t * t
        G.append([b.vt((x * w * .97 * cos(tw), y, z + x * w * .97 * sin(tw) + e)) for e in (0, -.006) for x in ((-1, 1) if e == 0 else (1, -1))])
    for i in range(n):
        v, q = i / n, (i + 1) / n
        for j, u in ((0, ((0, 1), (1, 1))), (2, ((1, 1), (0, 1)))): x0, x1 = u[0][0], u[1][0]; b.fc([G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]], 'paper', [(x0, v), (x1, v), (x1, q), (x0, q)])
        for j, k in ((1, 2), (3, 0)): b.fc([G[i][j], G[i][k], G[i + 1][k], G[i + 1][j]], 'paperroll')
    b.fc(G[n][::-1], 'paperroll'); b.close(v0, f0); made.append(b.make('Shot_Gurgle', root, sharp=40))

    def fly(f):
        a = tau * (f - 1) / 12
        for k, o in enumerate(made): s = 1 + .06 * sin(2 * a + k); o.location = (0, 0, 0); o.scale = (s, 2 - s, s); o.rotation_euler = (0, a, 0)
    clip(made, 'Shot_Fly', 13, fly, 1); linear('Shot_Fly'); return root


def build():
    collection('Babies'); rigs = [baby(n) for n in BABIES]; collection('Shots'); return rigs + [shots()]
