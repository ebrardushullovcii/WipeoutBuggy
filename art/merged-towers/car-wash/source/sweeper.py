"""The brush that sweeps the road: the one from the middle of the tower, bigger, on a cart of its own. Needs rig.py to be loaded first.

It drives towards -Y. The origin is on the ground under the middle of the brush.
"""
WIDE, HIGH = 4.65, 2.15                         # half its width and the height of its axle
SWEEP_BONES = {'cart': ('root', 'SW_Cart'), 'brush': ('cart', 'SW_Brush'), 'wave': ('root', 'SW_Foam'), 'beacon': ('cart', 'SW_Beacon'), 'wheels': ('cart', 'SW_Wheels'), 'puff_1': ('cart', 'SW_Puff_1'), 'puff_2': ('cart', 'SW_Puff_2')}
SWEEP_LENGTH = 30


def sweeper():
    axle = V((0, 0, HIGH))
    brush(axle - X * WIDE, axle + X * WIDE, .46, 2.18, 17, 22, [cloth_yellow, cloth_pink, cloth_white, cloth_aqua], 33, white, 1.6)
    part('SW_Brush', 'brush', axle)
    for s in (-1, 1):                                                   # arms from the axle back to the cart
        e = axle + X * (WIDE + .30) * s
        lat(e - X * .34 * s, X * s, [(0, .40), (.10, .62), (.44, .62), (.54, .46)], yellow, 22)
        ring(e + X * .12 * s, X, .60, .07, navy, 22, 6)
        for a in range(6): bolt(e + X * .20 * s + V((0, .40 * cos(a * pi / 3), .40 * sin(a * pi / 3))), X * s, .07, navy)
        beam(e + V((0, .2, 0)), e + V((0, 3.15, .10)), (.34, .46), pink, .06)
        box(e + V((.02 * s, 3.2, .1)), (.5, .6, .74), navy, .06)
    c = V((0, 3.2, HIGH + .1))
    box(c, (2 * WIDE + .3, .44, .50), T['check'], .04)
    box(c + V((0, .55, -.10)), (5.2, 1.5, 1.5), aqua, .22, radius=.35)      # the motor
    box(c + V((0, .55, .68)), (4.6, 1.1, .16), cream, .05)
    for x in (-1.9, 1.9): rod(c + V((x, .55, .6)), c + V((x, .55, 1.45)), .16, chrome, 12); ring(c + V((x, .55, 1.45)), Z, .17, .05, gold, 14, 6)
    box(c + V((0, 1.36, -.06)), (4.3, .14, 1.62), cream, .04)
    picture(c + V((0, 1.435, -.06)), -X, Z, 4.1, 1.45, scrub)
    for s in (-1, 1): beam(c + V((3.3 * s, .1, -.2)), V((3.3 * s, 3.75, .74)), (.24, .24), navy, .03)
    # a rubber lip wipes up what is left
    box((0, 2.9, .34), (2 * WIDE - .5, .12, .62), T['hazard'], .02)
    for x in (-3.9, 0, 3.9): beam((x, 2.9, .55), (x, 3.15, 1.95), (.12, .12), steel)
    part('SW_Cart', 'cart', (0, 3.2, .74))
    for s in (-1, 1):
        w = V((3.3 * s, 3.75, .74))
        lat(w - X * .27, X, [(0, .58), (.06, .72), (.48, .72), (.54, .58)], rub, 24)
        for k in (-1, 1): lat(w + X * .27 * k, X * k, [(0, .44), (.05, .40), (.08, .14)], yellow, 16)
        for a in range(4): beam(w + X * .33 * 1, w + X * .33 + V((0, .36 * cos(a * pi / 2), .36 * sin(a * pi / 2))), (.10, .06), pink, .01)
    part('SW_Wheels', 'wheels', (0, 3.75, .74))
    p = c + V((0, .55, .78))
    lat(p, Z, [(0, .34), (.12, .34), (.16, .28)], navy, 16)
    shell(p + Z * .14, (.26, .26, .46), bulb, 0, 88, 14, 5)
    box(p + V((0, -.27, .30)), (.34, .03, .30), orange, .01)
    part('SW_Beacon', 'beacon', p)
    # the wave of foam it pushes
    r = random.Random(17)
    blobs = []
    for i in range(15):                                                  # big round lumps, higher in the middle
        x = -5.0 + 10.0 * i / 14
        k = (1 - .40 * abs(x / 5) ** 2.5) * r.uniform(.85, 1.12)
        y = -2.55 + .10 * x * x / 5
        blobs += [((x, y, .55 * k), .92 * k), ((x + r.uniform(-.25, .25), y - .55, .30), .62 * k)]
        if i % 2: blobs.append(((x + r.uniform(-.3, .3), y + .05, 1.42 * k), .66 * k))
        else: blobs.append(((x + r.uniform(-.3, .3), y - 1.05, .10), .44))
    for s in (-1, 1):
        for t in range(6): blobs.append(((s * (5.1 + .06 * t), -1.4 + .8 * t, .10), .62 - .06 * t))
    soft(blobs, foam, .17, 1, colors=lambda p_, n_: shade if n_.z < .05 else foam)
    thinner(5200)
    part('SW_Foam', 'wave', (0, -2.3, 0), 80)
    top = c + V((0, .55, 1.6))
    bubbles('SW_Puff_1', 'puff_1', top + X * -1.9, [(-1.9, top.y, top.z + .3, .30), (-1.6, top.y + .4, top.z + .85, .20)])
    bubbles('SW_Puff_2', 'puff_2', top + X * 1.9, [(1.9, top.y, top.z + .3, .27), (2.2, top.y + .5, top.z + .8, .22)])


def sweep_pose(rig, frame):
    t = (frame - 1) / SWEEP_LENGTH
    q = moves.turn
    for name, v in dict(
            brush=((0, 0, 0), q(360 * t), (1, 1, 1)), cart=((0, 0, .05 * sin(tau * t * 2)), q(1.0 * sin(tau * t * 2 + 1)), (1, 1, 1)), beacon=((0, 0, 0), q(0, 0, 360 * t), (1, 1, 1)), wheels=((0, 0, 0), q(360 * 3 * t), (1, 1, 1)),
            wave=((0, .10 * sin(tau * t), 0), q(0, 0, .8 * sin(tau * t)), (1, 1 + .06 * sin(tau * t * 2), 1 + .13 * sin(tau * t * 2 + 1))),
            **{'puff_%d' % i: ((.1 * sin(tau * u), .8 * u, 1.7 * u), q(), (max(.001, min(1, u * 4) * (1 if u < .9 else max(0, 1 - (u - .9) / .08))),) * 3) for i, u in ((1, t % 1), (2, (t + .5) % 1))}).items():
        p = rig.pose.bones[name]
        p.location, p.rotation_quaternion, p.scale = v


def assemble_sweeper():
    """Sweeper and Sweeper_Mesh, built in PARTS of their own."""
    PARTS.clear()
    sweeper()
    rig = skeleton('Sweeper', SWEEP_BONES)
    return rig
