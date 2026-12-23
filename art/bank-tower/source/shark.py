"""Mr. Please, the loan shark: a gray shark in a pinstripe suit, 4.7 m tall. The same meshes are used three times: in the window, in his office, and walking around.
His own space: feet at 0, 0, 0, he looks at -Y."""
HIP, NECK, SHOULDERS, SARM = V((0, 0, 1.55)), V((0, .02, 3.42)), {s: V((s * .98, .04, 3.02)) for s in (-1, 1)}, .98
SHARK = {}


def shark_meshes():
    # body: suit, shirt, tie, fin on his back, tail
    start(); loft([(V((0, 0, 1.40)), .58, .46, .8), (V((0, 0, 1.62)), .72, .56, .8), (V((0, -.03, 2.05)), .80, .62, .8), (V((0, -.02, 2.55)), .90, .60, .8), (V((0, 0, 3.00)), 1.00, .54, .8), (V((0, .02, 3.25)), .84, .46, .9), (V((0, .02, 3.42)), .46, .36)], 'pinstripe', 24)
    slab(V((0, -.575, 2.72)), X, V((0, -.10, 1)).normalized(), V((0, -1, -.10)).normalized(), [(0, -.62), (.40, .55), (-.40, .55)], .10, 'glove', .01)
    slab(V((0, -.655, 2.66)), X, V((0, -.08, 1)).normalized(), V((0, -1, -.08)).normalized(), [(0, -.55), (.13, -.36), (.07, .38), (.12, .56), (-.12, .56), (-.07, .38), (-.13, -.36)], .07, 'red', .01)
    for s in (-1, 1):
        q = V((0, .13, 1)).normalized(); n = q.cross(X) * -1 if q.cross(X).y > 0 else q.cross(X); at = V((s * .30, -.625, 2.66))
        for poly, h in ((((-.26, -.62), (.21, .22), (.10, .30), (-.12, .30)), .15), (((-.12, .22), (.18, .27), (.25, .40), (.08, .66), (-.10, .66)), .13)): slab(at, X * s, q, n, poly[::s], h, 'navy', .02)
        slab(V((s * .16, -.42, 3.36)), X, V((0, .4, 1)).normalized(), V((0, -1, .4)).normalized(), [(s * a, b) for a, b in ((-.14, -.16), (.16, -.20), (.24, .10), (-.02, .14))][::s], .07, 'glove', .01)
    box(V((.58, -.60, 2.90)), (.26, .06, .10), 'orange', .01); [ball(V((-.02, -.66, 1.72 + .24 * k)), .045, 'gold', 7, 4) for k in range(2)]
    slab(V((0, .74, 2.72)), Y, Z, X, [(-.42, -.62), (-.10, -.58), (.10, -.30), (.52, .62), (.16, .52), (-.22, .20)], .15, 'shark', .05)
    pipe(smooth_line([V((0, .30, 1.62)), V((0, .85, 1.35)), V((0, 1.25, 1.00)), V((0, 1.62, .98))]), [.40, .38, .34, .30, .26, .22, .19, .16, .14, .12, .11, .10, .09], 'shark', 10); slab(V((0, 1.72, 1.02)), Y, Z, X, [(-.20, -.08), (.35, -.62), (.16, 0), (.52, .82), (-.18, .12)], .12, 'shark', .04)
    G.vs = [V(p) - HIP for p in G.vs]; SHARK['Body'] = finish('Shark_Body', MATS)
    # head: the upper part
    start(); two = lambda i, j: 'belly' if 13 <= i <= 22 else 'shark'
    loft([(V((0, .80, .24)), .15, .16), (V((0, .70, .27)), .30, .32), (V((0, .40, .42)), .60, .56), (V((0, 0, .54)), .76, .64), (V((0, -.45, .62)), .78, .56), (V((0, -.90, .66)), .68, .45), (V((0, -1.32, .70)), .52, .34), (V((0, -1.70, .74)), .32, .22), (V((0, -1.92, .77)), .12, .10)], 'shark', 24, two)
    lathe(V((0, .02, -.02)), Z, [(-.05, .40), (.10, .44), (.32, .52)], 'shark', 16)
    grid(lambda u, v: V((.56 * (2 * u - 1) * sqrt(max(.02, 1 - (max(0, v - .25) / .76) ** 2)), .10 - 1.20 * v, .235 + .07 * v - .03 * (2 * u - 1) ** 2)), 6, 6, 'mouth', flip=True)
    for i in range(11):                                                         # teeth along the upper jaw, one of them gold
        t = i / 10 * 2 - 1; a = t * 1.35; c = V((.56 * sin(a) * 1.02, -.18 - .98 * cos(a), .30)); d = V((sin(a), -cos(a), 0)); u = Z.cross(d); g = 'gold' if i == 7 else 'ivory'
        slab(c, u, Z, d, [(-.075, .06), (0, -.24), (.075, .06)], .07, g, .012)
    for s in (-1, 1):
        ball(V((s * .57, -.74, 1.00)), .225, 'ivory', 12, 8); w = V((s * .50, -.86, .02)).normalized(); c = V((s * .57, -.74, 1.00)); lathe(c + w * .185, w, [(0, .135), (.035, .10), (.045, .01)], 'sharkeye', 14, False); lathe(c + w * .222, w, [(0, .062), (.012, .05), (.016, .01)], 'rub', 10, False)
        ball(V((s * .12, -1.78, .86)), .035, 'rub', 6, 4)
        for k in range(3): a = V((s * (.755, .715, .635)[k], .02 + .17 * k, .55)); pipe([a + V((-s * .05, .03, .20)), a, a + V((-s * .05, .03, -.20))], [.012, .028, .012], 'iron', 5)
    SHARK['Head'] = finish('Shark_Head', MATS)
    start(); loft([(V((0, .05, .10)), .54, .12), (V((0, -.30, .07)), .57, .14), (V((0, -.70, .09)), .50, .12), (V((0, -1.02, .13)), .34, .09), (V((0, -1.16, .16)), .15, .05)], 'belly', 16)
    grid(lambda u, v: V((.46 * (2 * u - 1) * (1 - .4 * v), 0 - 1.02 * v, .222 - .03 * v)), 4, 4, 'gum')
    for i in range(9): t = i / 8 * 2 - 1; a = t * 1.25; d = V((sin(a), -cos(a), 0)); slab(V((.44 * sin(a), -.18 - .82 * cos(a), .20)), Z.cross(d), Z, d, [(-.06, -.05), (.06, -.05), (0, .17)], .06, 'ivory', .01)
    SHARK['Jaw'] = finish('Shark_Jaw', MATS)
    start(); f = lambda u, v: (lambda a, e: V((.245 * cos(e) * cos(a), .245 * cos(e) * sin(a), .245 * sin(e))))(pi * (1 + u), pi / 2 * v * .97)
    grid(f, 14, 5, 'shark'); grid(lambda u, v: f(u, v) * .93, 14, 3, 'shark', flip=True); pipe([f(u / 10, 0) * 1.03 for u in range(11)], .03, 'iron', 5); SHARK['Lid'] = finish('Shark_Lid', MATS)
    # arms, hands, legs
    start(); ball(O, .30, 'pinstripe', 12, 7); lathe(O, -Z, [(.05, .27), (.5, .25), (SARM, .22)], 'pinstripe', 12, False); ball(-Z * SARM, .22, 'pinstripe', 10, 6); SHARK['Arm'] = finish('Shark_Arm', MATS)
    start(); lathe(O, -Z, [(0, .22), (.5, .215), (.80, .23), (.82, .17)], 'pinstripe', 12); lathe(-Z * .78, -Z, [(0, .19), (.14, .20), (.15, .12)], 'glove', 12); ball(-Z * .86 + V((0, -.20, 0)), .045, 'gold', 6, 4); SHARK['Fore'] = finish('Shark_Fore', MATS)
    for s in (-1, 1):
        start(); ball(-Z * .24, (.21, .13, .30), 'shark', 12, 7)
        for i in range(3): x = (i - 1) * .13; pipe([V((x, 0, -.40)), V((x, -.06, -.60)), V((x, -.22, -.66)), V((x, -.28, -.56))], [.075, .08, .07, .03], 'shark', 6)
        pipe([V((s * .15, -.02, -.16)), V((s * .28, -.12, -.30)), V((s * .22, -.24, -.46))], [.075, .08, .04], 'shark', 6); ring(V((-s * .13, -.05, -.56)), V((0, -.4, -1)), .085, .03, 'gold', 10, 5)
        SHARK['Hand%d' % s] = finish('Shark_Hand', MATS)
    start(); ball(O, .33, 'pinstripe', 12, 7); lathe(O, -Z, [(.05, .32), (.4, .29), (.78, .24)], 'pinstripe', 12, False); ball(-Z * .78, .24, 'pinstripe', 10, 6); SHARK['Thigh'] = finish('Shark_Thigh', MATS)
    start(); lathe(O, -Z, [(0, .24), (.5, .235), (.60, .26), (.61, .15)], 'pinstripe', 12); ball(V((0, -.16, -.66)), (.19, .40, .15), 'black', 12, 7); box(V((0, -.16, -.76)), (.34, .74, .06), 'rub', .02); SHARK['Shin'] = finish('Shark_Shin', MATS)
    # the briefcase: two halves with teeth, hinged at the bottom. Its origin is the handle
    for k, name in ((1, 'Case'), (-1, 'CaseFront')):
        start(); z = -.62; c = V((0, k * .125, z)); box(c, (1.50, .25, 1.0), 'wood', .04)
        for sx in (-1, 1):
            for sz in (-1, 1): box(c + V((sx * .70, k * .01, sz * .45)), (.16, .28, .16), 'gold', .02)
        if k > 0: pipe([V((-.24, .10, -.12)), V((-.22, .10, .06)), V((.22, .10, .06)), V((.24, .10, -.12))], .055, 'gold', 7)
        else: [box(c + V((sx * .45, -.13, .34)), (.18, .05, .20), 'gold', .01) for sx in (-1, 1)]; sticker(c + V((0, -.131, -.08)), F, 1.05, .52, 'please')
        q = here()
        inner_ = c - Y * k * .13; box(inner_, (1.36, .02, .86), 'mouth', 0)
        for i in range(7): slab(V(((i - 3) * .20, k * .02, z + .43)), X, V((0, -k, 0)), Z, [(-.09, -.02), (.09, -.02), (0, .20)], .05, 'ivory', .008)
        G.vs = [V(p) - V((0, 0, -1.12)) if k < 0 else V(p) for p in G.vs]; moved(0, scale(.80)); SHARK[name] = finish('Shark_' + name, MATS)


shark_meshes()


def limb(S, W, pole, la, lb, d0=V((0, 0, -1)), n0=None):
    'matrices of two parts that point down their own -Z, from S to W'
    d = W - S; l = max(abs(la - lb) + .02, min(d.length, la + lb - .005)); w = d.normalized(); q = V(pole) - w * V(pole).dot(w); t = (la * la - lb * lb + l * l) / (2 * l)
    e = S + w * t + q.normalized() * sqrt(max(0, la * la - t * t)); u = (e - S).normalized(); w = (S + w * l - e).normalized(); n = V(pole) * -1 if n0 is None else n0
    A = move(S) @ d0.rotation_difference(u).to_matrix().to_4x4() @ aim(V((0, 0, 0)), d0, n); return A, move(e) @ u.rotation_difference(w).to_matrix().to_4x4() @ A.to_3x3().to_4x4()          # the short way, so nothing flips


def shark_pose(lean=0, twist=0, head=(0, 0, 0), jaw=6, lids=28, hands=None, case=0, feet=None, hip=(0, 0, 0), swing=0):
    """where every part of him is, in his own space. lean and twist of the body, head = (nod, turn, tilt), hands and feet: {side: (place, elbow or knee, fingers, palm)}
    case: how far the briefcase is open. swing: how it hangs in his hand"""
    M = {}; H = move(HIP + V(hip)); M['Body'] = H @ turn(twist, 'Z') @ turn(lean, 'X'); B = M['Body'] @ move(-HIP)
    M['Head'] = B @ move(NECK) @ turn(head[1], 'Z') @ turn(head[0] - lean * .8, 'X') @ turn(head[2], 'Y'); M['Jaw'] = M['Head'] @ move((0, .02, .06)) @ turn(jaw, 'X') @ move((0, 0, -.04))
    for s, n in ((-1, 'L'), (1, 'R')):
        M['Lid_' + n] = M['Head'] @ move((s * .57, -.74, 1.00)) @ turn(s * 30, 'Z') @ turn(-40 + lids, 'X') @ turn(s * 6, 'Y')
        W, pole, fingers, palm = (hands or {}).get(s, (V((s * 1.22, -.30, 1.78)), V((s * .6, 1, 0)), V((0, -.1, -1)), V((-s, 0, 0))))
        a, f = limb(B @ SHOULDERS[s], V(W), pole, SARM, .90, V((s * .8, 0, -.6)), V((0, 1, 0))); M['Arm_' + n] = a; M['Fore_' + n] = f; w = f @ V((0, 0, -.90)); M['Hand_' + n] = aim(w, V(fingers), V(palm))
        foot, knee = (feet or {}).get(s, (V((s * .36, 0, .20)), V((0, -1, 0)))); a, f = limb(B @ (HIP + V((s * .36, 0, -.05))), V(foot), knee, .78, .60); M['Thigh_' + n] = a; M['Shin_' + n] = f
    grip = M['Hand_R'] @ V((0, -.16, -.62)); M['Case'] = move(grip) @ turn(swing, 'X'); M['CaseFront'] = M['Case'] @ move((0, 0, -1.12 * .80)) @ turn(case or 0, 'X'); return M


SHARK_PARTS = [('Body', None), ('Head', 'Body'), ('Jaw', 'Head'), ('Lid_L', 'Head'), ('Lid_R', 'Head'), ('Arm_L', 'Body'), ('Arm_R', 'Body'), ('Fore_L', 'Arm_L'), ('Fore_R', 'Arm_R'), ('Hand_L', 'Fore_L'), ('Hand_R', 'Fore_R'), ('Case', 'Hand_R'), ('CaseFront', 'Case'),
               ('Thigh_L', None), ('Thigh_R', None), ('Shin_L', 'Thigh_L'), ('Shin_R', 'Thigh_R')]
MESH_OF = lambda n: SHARK['Hand1' if n == 'Hand_R' else 'Hand-1' if n == 'Hand_L' else n.split('_')[0]]


def shark(pre, parent, M, pose, legs=True):
    'puts him together. pre: L3, L6 or X. M: where his feet are'
    empty(pre + '_Shark', parent, M)
    for n, up in SHARK_PARTS:
        if not legs and n.split('_')[0] in ('Thigh', 'Shin'): continue
        link(f'{pre}_Shark_{n}', MESH_OF(n), f'{pre}_Shark_{up}' if up else pre + '_Shark', M @ pose[n])
