"""Who comes out with the water: fish in climbing helmets, on their way to the fish ladder, and the guard, asleep since 1974."""


def disc_eye(b, p, d, r, iris, look=(0, 0), lid=None, shut=.0, up=Z):
    """A round eye that looks along d, with iris, pupil and two glints. shut 0 to 1 closes the upper lid."""
    d = V(d).normalized(); x = V(up).cross(d).normalized(); y = d.cross(x); b.mat = 'Burst paint'; b.ball(p, r, 'fffdf4', 12, 8)
    aim_ = (d + x * look[0] + y * look[1]).normalized()
    def cap(size, lift, colour):
        u = Z.cross(aim_).normalized() if abs(aim_.z) < .95 else X; w = aim_.cross(u); n = 16; q = []
        for t in (0, .5, 1.):
            a = size * t; q.append([p + (aim_ * cos(a) + (u * cos(tau * j / n) + w * sin(tau * j / n)) * sin(a)) * r * lift for j in range(n)])
        pts = [q[0][0]] + q[1] + q[2]; f = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)] + [(1 + j, 1 + n + j, 1 + n + (j + 1) % n, 1 + (j + 1) % n) for j in range(n)]
        b.add(pts, f, colour, True, None, False)
    cap(.72, 1.012, shade(iris, .55)); cap(.64, 1.022, iris); cap(.36, 1.034, '14202a')
    g = (aim_ + x * -.30 + y * .34).normalized(); b.ball(p + g * r * 1.0, r * .15, 'ffffff', 8, 5); g = (aim_ + x * .26 + y * -.24).normalized(); b.ball(p + g * r * 1.01, r * .07, 'ffffff', 6, 4)
    if lid:                                     # half a shell that turns down over the eye
        n = 10; m = 5; q = []
        for i in range(m + 1):
            a = -.35 + (1.75 + 1.05 * shut) * i / m      # from behind the eye over the top to the front
            back = (y * sin(pi - a) + d * cos(pi - a)); q.append([p + (x * cos(pi * j / n) + back * sin(pi * j / n)) * r * 1.09 for j in range(n + 1)])
        inner = [[p + (c - p) * .93 for c in row] for row in q]; rows = [a + c[::-1] for a, c in zip(q, inner)]; b.grid(rows, lid, True, True, True)


def fish(b, M, body, tail, colours, seed=1):
    """3.4 m long, nose at -Y. body and tail are bones."""
    old = b.M; b.M = old @ M; top, side, belly, fin = colours; b.bone = body; b.mat = 'Burst paint'; n = 18
    prof = [(-1.36, .40, .36, .02), (-1.28, .56, .52, .02), (-1.05, .78, .76, .03), (-.6, .98, 1.02, .05), (-.1, 1.02, 1.10, .06), (.45, .86, .94, .06), (.95, .56, .64, .06), (1.35, .28, .36, .06), (1.6, .15, .24, .06)]
    rows = [[V((w * sin(tau * j / n), y, z - h * cos(tau * j / n) * (1. if cos(tau * j / n) > 0 else 1.04))) for j in range(n)] for y, w, h, z in prof]
    def paint(i, j):
        a = abs((j + .5) / n - .5) * 2              # 0 on the back, 1 on the belly
        return belly if a > .64 else (mix(top, side, .35 + .5 * a) if i % 2 or i < 3 or a > .52 else mix(side, 'fff1d8', .72) if i in (4, 6) else top)
    share = [{body: 1.} if p[0] < .5 else {body: max(0, 1 - (p[0] - .3) / 1.3), tail: min(1, (p[0] - .3) / 1.3)} for p in prof]
    b.grid(rows, paint, True, True, True, [s for s in share for _ in range(n)])
    # a big round shout, with lips and two proud teeth
    b.ball((0, -1.30, -.02), (.40, .16, .40), '4a1420', 12, 4); b.tube([(.45 * cos(tau * k / 16), -1.40 + .05 * cos(2 * tau * k / 16), -.02 + .43 * sin(tau * k / 16)) for k in range(17)], .115, mix(side, 'ff6b57', .75), 6)
    b.ball((0, -1.36, -.24), (.24, .10, .13), 'ff7d86', 10, 5)
    for k in (-1, 1): b.box((k * .125, -1.44, .27), (.22, .09, .27), 'fffdf0', None, .04)
    for k in (-1, 1):
        disc_eye(b, V((k * .62, -.86, .62)), (k * .42, -.88, .22), .40, '18a99a', (-.12 * k, .05), top, .0); b.mat = 'Burst paint'
        b.tube([(k * .36, -1.02, 1.10), (k * .50, -1.08, 1.19), (k * .68, -1.08, 1.21), (k * .86, -1.00, 1.15), (k * .98, -.88, 1.04)], [.05, .075, .085, .075, .05], '1f3442', 7, round_ends=True)
        # side fins like hands thrown up
        q = [(0, .28), (.55, .55), (1.05, .62), (.92, .30), (1.12, .05), (.84, -.10), (.88, -.40), (.45, -.30), (0, -.26)]; o = V((k * .90, -.15, -.12)); e = V((k * .80, .18, .55)); w = V((0, .95, -.2)); a = [o + e * x + w * y * .8 for x, y in q]; t = e.cross(w).normalized() * .05
        m = len(a); c = o + e * .5; b.add([p + t for p in a] + [p - t for p in a] + [c + t * 2.2, c - t * 2.2], [(2 * m, i, (i + 1) % m) for i in range(m)] + [(2 * m + 1, m + (i + 1) % m, m + i) for i in range(m)] + [(i, m + i, m + (i + 1) % m, (i + 1) % m) for i in range(m)], [fin if i % 2 else shade(fin, .82) for i in range(2 * m)] + [shade(fin, .7)] * m)
    def flat(line, axis, t, bone, c):
        m = len(line); mid = sum((V(p) for p in line), V((0, 0, 0))) / m; t = V(axis) * t; b.add([V(p) + t * .5 for p in line] + [V(p) - t * .5 for p in line] + [mid + t * 1.5, mid - t * 1.5], [(2 * m, i, (i + 1) % m) for i in range(m)] + [(2 * m + 1, m + (i + 1) % m, m + i) for i in range(m)] + [(i, m + i, m + (i + 1) % m, (i + 1) % m) for i in range(m)], [c if i % 2 else shade(c, .82) for i in range(2 * m)] + [shade(c, .7)] * m, False, bone)
    flat([(0, .15, .98), (0, .42, 1.55), (0, .78, 1.42), (0, .92, 1.62), (0, 1.2, 1.25), (0, 1.3, .45), (0, .7, .7)], X, .11, body, fin)
    flat([(0, 1.45, .2), (0, 1.95, .95), (0, 2.45, 1.32), (0, 2.38, .72), (0, 2.12, .12), (0, 2.42, -.52), (0, 2.42, -1.12), (0, 1.92, -.72), (0, 1.45, -.12)], X, .13, tail, fin)
    # the helmet from the fish ladder: shell, ribs, lamp, strap
    H = Matrix.Translation((0, -.32, .86)) @ Matrix.Rotation(radians(-10), 4, 'X'); keep = b.M; b.M = keep @ H; m = 4; k = 20; R = lambda t, a: V((.80 * cos(t) * sin(a), .92 * cos(t) * cos(a), .62 * sin(t)))
    out = [[R(pi / 2 * i / m * .985, tau * j / k) for j in range(k)] for i in range(m + 1)]; b.grid([[p * .9 for p in out[0]]] + out, lambda i, j: 'fff1d8' if j in (0, 1, 9, 10, 11, 19) and i else 'ff7a2f', True, True, True); b.tube([R(.02, tau * j / k) * 1.04 for j in range(k + 1)], .075, 'c9501b', 6)
    for a in (-.62, 0, .62): b.tube([R(t, pi + a) * 1.05 for t in (.45, .8, 1.15, 1.45)], [.03, .055, .055, .03], 'c9501b' if a else '31566b', 5)
    b.box((0, -.93, .30), (.36, .16, .30), '24404f', None, .05); b.ball((0, -1.02, .30), (.15, .09, .15), 'fff4b0', 10, 6); b.M = keep
    b.tube([V((1.065 * cos(a), -.25, .06 - 1.13 * sin(a))) for a in [radians(-34 + 24.8 * q) for q in range(11)]], .05, '24404f', 5); b.M = old; b.bone = 'root'


FISH = [('1f8f97', '35bfae', 'fff1d8', 'ff9a3d'), ('e8622d', 'ff9a4a', 'fff1d8', 'ffc93a'), ('3f6fc4', '6aa4ee', 'fff1d8', 'ff7a8a')]


def guard(b, bones):
    """In his bed, 5.6 m long, head at +Y, feet at -Y. bones: bed, head, bubble, arm. The origin is where the bed floats."""
    bed, head, bubble, arm = bones; b.bone = bed; b.mat = 'Burst paint'; wood, dark = 'b9713a', '8a4c26'
    b.box((0, 0, .42), (3.0, 5.4, .42), wood, None, .08)
    for k in (-1, 1):
        for y in (-2.62, 2.62):
            t = 2.55 if y > 0 else 1.55; b.box((k * 1.45, y, t / 2 - .1), (.34, .34, t), dark, None, .07); b.ball((k * 1.45, y, t + .08), .25, 'ffc93a', 10, 6)
    arch = lambda x: 2.15 + .42 * (1 - (x / 1.4) ** 2)
    for i in range(7): x = -1.2 + .4 * i; b.box((x, 2.62, (arch(x) + .3) / 2), (.37, .20, arch(x) - .3), wood if i % 2 else 'cc8447', None, .04)
    b.tube([(x / 10 * 1.4, 2.62, arch(x / 10 * 1.4)) for x in range(-10, 11, 2)], .14, dark, 8)
    for i in range(7): x = -1.2 + .4 * i; b.box((x, -2.62, .82), (.37, .20, 1.1), wood if i % 2 else 'cc8447', None, .04)
    b.box((0, -2.62, 1.42), (2.75, .27, .24), dark, None, .06); b.text('GUARD', lambda u, w, d: V((u, -2.735 - d, .84 + w)), .62, 'fff6e0', .03, 1.1)
    b.box((0, 0, .90), (2.72, 5.0, .62), 'fff6e0', None, .20)                                    # mattress
    for y in (1.5, 2.0):
        for k in (-1, 1): b.box((k * 1.365, y, .9), (.03, .24, .5), '6fa9c9', None, .01)
    b.ball((0, 2.02, 1.52), (1.22, .70, .44), 'dff3f6', 16, 8, Matrix.Rotation(radians(24), 3, 'X'))                                   # pillow
    b.ball((0, 1.08, 1.48), (.90, .62, .44), 'fff1d8', 14, 8); b.tube([(-.34, 1.38, 1.93), (0, 1.24, 2.02), (.34, 1.38, 1.93)], .11, 'ff7a2f', 7, round_ends=True)          # his pyjamas
    # blanket: a hill over him, orange and cream like his guard house, with a wavy hem
    nx, ny = 16, 15; rows = []
    def cloth(x, y):                             # x across -1..1, y along 0..1 from the feet
        body = 1.02 * exp(-(x / .50) ** 2) * (.70 + .30 * cos((y - .72) * 4.2)) * (1 - .30 * smooth(.80, 1, y)); feet = .38 * exp(-((y - .07) / .10) ** 2) * (exp(-((x - .22) / .15) ** 2) + exp(-((x + .22) / .15) ** 2)); knee = .30 * exp(-((y - .40) / .12) ** 2) * exp(-((x - .16) / .22) ** 2)
        z = 1.24 + body + feet + knee + .03 * sin(9 * y + 6 * x); w = 1.50 + .03 * sin(y * 19)
        if abs(x) > .78: z = 1.24 - ((abs(x) - .78) / .22) ** 1.3 * (.62 + .10 * sin(y * 21 + (x > 0) * 2))
        return V((max(-w, min(w, x * w * 1.12)), -2.42 + 3.08 * y, z))
    top = [[cloth(-1 + 2 * i / nx, j / ny) for i in range(nx + 1)] for j in range(ny + 1)]; low = [[p - V((p.x * .035, 0, .09)) for p in r] for r in top]
    b.grid([a + c[::-1] for a, c in zip(top, low)], lambda j, i: ('ff7a2f', 'fff1d8')[(j // 2) % 2] if i < nx else 'c9501b', True, True, True)
    b.tube([top[ny][i] + V((0, .02, .02)) for i in range(nx + 1)], .13, 'fff6e0', 8)
    for k in (-1, 1):                            # his feet, one sock has a hole
        with_hole = k > 0; p = V((k * .36, -2.55, 1.66)); b.ball(p, (.27, .30, .44), '2f8f8a', 12, 8); b.ball(p + V((0, .06, .30)), (.265, .27, .16), 'ffc93a', 12, 5)
        if with_hole: b.ball(p + V((.03, -.23, .31)), (.17, .15, .17), 'e9a27c', 10, 6)
    skin, blush = 'eba982', 'f07f68'; b.bone = head; H = V((0, 1.62, 2.02)); keep = b.M
    b.M = keep @ Matrix.Translation(H) @ Matrix.Rotation(radians(-38), 4, 'X') @ Matrix.Rotation(radians(7), 4, 'Y')          # he lies on his back; the face looks up and to his feet
    b.ball((0, .02, 0), (.80, .74, .82), skin, 20, 13); b.ball((0, -.18, -.40), (.60, .55, .42), skin, 16, 8)
    for k in (-1, 1):
        b.ball((k * .80, .08, -.02), (.15, .20, .26), skin, 10, 7); b.ball((k * .89, .01, -.02), (.09, .11, .15), blush, 8, 5); b.ball((k * .44, -.56, -.22), (.20, .10, .14), blush, 10, 5)
        # closed eyes: a full lid, a dark line of lashes along its lower edge, a brow far up
        b.ball((k * .31, -.60, .13), (.225, .16, .19), shade(skin, .93), 14, 8); e = [V((k * .31 + .215 * cos(a), -.755 + .10 * cos(a) ** 2, .13 + .115 * sin(a))) for a in [pi + pi * q / 8 for q in range(9)]]; b.tube(e, [.018, .032, .036, .036, .036, .036, .036, .032, .018], '2a2230', 6)
        for q in (1, 4, 7): d = (e[q] - V((k * .31, -.62, .16))).normalized(); b.tube([e[q], e[q] + d * .10 + V((0, -.03, -.03))], [.024, .008], '2a2230', 5)
        b.tube([(k * .12, -.745, .36), (k * .31, -.745, .42), (k * .50, -.63, .36)], [.045, .068, .045], '6b4a34', 7, round_ends=True)
    b.ball((0, -.86, -.06), (.17, .20, .16), shade(skin, 1.0), 12, 8)
    for k in (-1, 1): b.ball((k * .12, -.80, -.10), (.09, .11, .08), skin, 8, 5)
    b.ball((.05, -.715, -.43), (.165, .10, .125), '4a1420', 14, 8); b.tube([V((.05 + .175 * cos(tau * q / 14), -.775 + .03 * cos(tau * q / 14) ** 2, -.43 + .135 * sin(tau * q / 14))) for q in range(15)], .035, 'c9674f', 7); b.ball((.05, -.755, -.51), (.10, .05, .045), 'ff8f8f', 8, 4)
    # the cap of his uniform has slipped to one side
    b.M = b.M @ Matrix.Translation((.05, .14, .58)) @ Matrix.Rotation(radians(13), 4, 'Y') @ Matrix.Rotation(radians(7), 4, 'X'); n = 20; c = lambda r, z, s=1.: [V((r * cos(tau * j / n), r * s * sin(tau * j / n), z + .16 * (r / .9) * -sin(tau * j / n) * (z > .3))) for j in range(n)]
    b.grid([c(.76, .02), c(.80, .06), c(.80, .30), c(.98, .46), c(.96, .58), c(.70, .66), c(.05, .68)], lambda i, j: ('24404f', 'ffc93a' if i == 1 else '31566b')[i > 0] if i < 2 else ('31566b' if i != 3 else '3d6a82'), True, True, True)
    b.add([V((.74 * sin(a) * f, -.72 * cos(a) * f - (f - 1) * .25, .08 - (f - 1) * .16 + t)) for t in (0, .05) for f in (1., 1.42) for a in [-1.05 + 2.1 * q / 10 for q in range(11)]], [(q, q + 1, q + 12, q + 11) for q in range(10)] + [(22 + q, 33 + q, 34 + q, 23 + q) for q in range(10)] + [(11 + q, 12 + q, 34 + q, 33 + q) for q in range(10)] + [(q, 22 + q, 23 + q, q + 1) for q in range(10)] + [(0, 11, 33, 22), (10, 32, 43, 21)], '182b36', True)
    b.ball((0, -.96, .44), (.19, .07, .21), 'ffc93a', 12, 7); b.ball((0, -1.0, .44), (.09, .06, .11), 'ff7a2f', 8, 5); b.M = keep
    # the bubble of a deep sleeper
    b.bone = bubble; p = bubble_at(); b.mat = 'Burst water'; b.ball(p, .42, 'a9e8ea', 16, 10); b.ball(p + V((-.14, -.31, .20)), (.09, .06, .09), 'ffffff', 8, 5)
    # one arm hangs over the side with his rubber duck
    b.bone = arm; b.mat = 'Burst paint'; a = [V((-.85, 1.05, 2.02)), V((-1.38, .72, 1.92)), V((-1.80, .42, 1.55)), V((-1.95, .28, 1.12))]; b.tube(a, [.25, .25, .20, .165], ('fff1d8'), 10, round_ends=True); b.tube([a[2] + (a[3] - a[2]) * .30, a[2] + (a[3] - a[2]) * .55], .225, 'ff7a2f', 10); q = a[3]
    b.ball(q + V((-.02, -.03, -.20)), (.19, .21, .24), skin, 12, 8)
    for i in range(4): x = -.13 + .10 * i; b.tube([q + V((-.10, x, -.30)), q + V((-.15, x - .01, -.48)), q + V((-.06, x - .02, -.60))], [.062, .060, .052], skin, 7, round_ends=True)
    b.tube([q + V((.10, -.14, -.16)), q + V((.12, -.30, -.30)), q + V((.03, -.33, -.42))], [.065, .062, .05], skin, 7, round_ends=True)
    b.bone = bed; keep = b.M; b.M = keep @ Matrix.Translation((.78, -1.95, 1.62)) @ Matrix.Rotation(radians(24), 4, 'Z') @ Matrix.Scale(.95, 4)      # a rubber duck keeps watch at the foot end
    b.ball((0, .10, .10), (.42, .52, .34), 'ffd02e', 14, 8); b.tube([(0, .50, .20), (0, .72, .42)], [.20, .05], 'ffd02e', 8); b.ball((0, -.22, .58), .31, 'ffd02e', 14, 9); b.ball((0, -.54, .54), (.17, .17, .07), 'ff7a2f', 10, 6)
    for k in (-1, 1): b.ball((k * .13, -.46, .68), .075, 'fffdf4', 8, 6); b.ball((k * .135, -.515, .69), .042, '14202a', 7, 5); b.ball((k * .40, .14, .16), (.09, .30, .19), 'f2b41c', 9, 6)
    b.M = keep; b.bone = 'root'


def bubble_at(): return V((.86, .22, 3.06))
