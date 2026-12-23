"""Gnorman, one metre tall. He fishes in a bucket and does nothing, until a boss walks past."""
from base import *
HAND = V((-.285, -.20, .50)); SEG = 8


def gnome():
    f = Find('Gnorman'); m = kit.Mesh(); base = solid('g', [('+', ell((0, .02, -.02), (.42, .36, .11)), 0), ('+', ell((.22, .16, .02), (.13, .12, .10)), .05), ('+', ell((-.26, .17, .0), (.12, .10, .08)), .05)], 700, M('stone'), .025); moss = solid('mo', [('+', ell((.02, .10, .055), (.26, .20, .035)), 0), ('+', ell((.23, .17, .10), (.09, .08, .03)), .04)], 300, M('moss'), .02)
    for x, y in ((.3, -.16), (.36, .02), (-.36, .1)):      # little toadstools
        m.lathe((x, y, .02), Z, [(0, .022), (.07, .018)], M('cream'), 7); m.lathe((x, y, .08), Z, [(0, .05), (.02, .048), (.045, .02), (.05, 0)], M('red'), 9)
    f.add('Base', [base, moss, m])
    m = kit.Mesh()
    for s in (1, -1): m.tube([(s * .10, .01, .10), (s * .105, .01, .26)], .075, M('navy'), 10); m.ball((s * .115, -.035, .125), (.085, .135, .062), M('woodd'), 12, 6, None, .85); m.lathe((s * .105, .01, .17), Z, [(0, .082), (.05, .088)], M('woodd'), 12)
    body = solid('b', [('+', ell((0, .01, .385), (.225, .20, .19)), 0), ('+', cone((0, .01, .45), (0, .01, .56), .19, .13), .05)], 1300, M('teal'), .018); m.lathe((0, .01, .325), Z, [(0, .212), (.05, .222)], M('woodd'), 24); m.box((0, -.215, .35), (.045, .02, .035), M('gold'), .012); f.add('Body', [body, m], (0, .01, .22))
    beard = solid('d', [('+', cone((0, -.12, .60), (.015, -.215, .36), .13, .035, (Y, .62)), 0)] + [('+', cone((x, -.13, .60), (x * 1.55, -.20, .42 + abs(x) * .5), .065, .02), .025) for x in (-.11, -.055, .055, .11)], 1100, M('beard'), .014)
    head = solid('h', [('+', ell((0, -.01, .675), (.150, .145, .135)), 0), ('+', ell((.15, .0, .665), (.03, .035, .045)), .02), ('+', ell((-.15, .0, .665), (.03, .035, .045)), .02)], 900, M('skin'), .014); m = kit.Mesh(); m.ball((0, -.185, .655), (.062, .062, .055), M('nose'), 14, 9)
    for s in (1, -1):
        m.ball((s * .095, -.135, .635), (.04, .02, .03), M('pink'), 10, 6); m.tube(curve([(0, -.178, .605), (s * .06, -.185, .60), (s * .125, -.155, .615), (s * .155, -.13, .645)], 3), [.03 * k for k in (1, 1.1, 1.15, 1.15, 1.1, 1, .85, .65, .4, .12)], M('beard'), 8)      # moustache
        eye(m, (s * .062, -.128, .715), .042, (s * .05, -1, -.05), big=.66)
    f.add('Head', [head, beard, m], (0, 0, .58), 'Body')
    for s, n in ((1, 'L'), (-1, 'R')): m = kit.Mesh(); lid(m, (s * .062, -.128, .715), .042, M('skin'), .40, -s * 4, 12); f.add('Lid_' + n, m, (s * .062, -.128, .715), 'Head'); m = kit.Mesh(); m.tube([(s * .025, -.172, .772), (s * .065, -.170, .785), (s * .115, -.135, .772)], [.013, .02, .009], M('beard'), 8, Z); f.add('Brow_' + n, m, (s * .065, -.16, .78), 'Head')
    hat = solid('t', [('+', cone((0, 0, .79), (0, .02, .93), .165, .115), 0), ('+', cone((0, .02, .93), (.02, .06, 1.05), .115, .055), .03), ('+', cone((.02, .06, 1.05), (.05, .13, 1.10), .055, .02), .02), ('-', rbox((0, 0, .66), (.4, .4, .10), .01), 0)], 1000, M('red'), .014); m = kit.Mesh(); m.lathe((0, 0, .752), Z, [(0, .172), (.012, .182), (.045, .178), (.055, .165)], M('cream'), 24); f.add('Hat', [hat, m], (0, 0, .76), 'Head')
    # right arm with the rod, left arm in his pocket
    def arm(s, e, h): m = kit.Mesh(); a = V((s * .165, 0, .535)); m.tube(curve([a, e, h], 4), [.062, .062, .06, .058, .056, .055, .055, .056, .06], M('teal'), 10); d = (V(h) - V(e)).normalized(); m.lathe(V(h) - d * .01, d, [(0, .064), (.035, .064)], M('cream'), 12); m.ball(V(h) + d * .065, .05, M('skin'), 12, 8); return m, a
    m, a = arm(-1, (-.30, -.02, .43), (-.30, -.135, .47)); f.add('Arm_R', m, a, 'Body'); m, a = arm(1, (.30, .02, .42), (.225, -.09, .36)); f.add('Arm_L', m, a, 'Body')
    # telescope rod: eight pieces inside each other, so one metre can become fourteen
    up = V((-.10, -.62, .78)).normalized(); p0 = HAND - up * .12; par = 'Arm_R'
    m = kit.Mesh(); m.tube([p0, p0 + up * .17], .02, M('wood'), 8); m.lathe(p0 + up * .17, up, [(0, .024), (.02, .024)], M('gold'), 8); m.lathe(HAND + up * .10 + V((0, .035, -.02)), X, [(-.028, .034), (.028, .034)], M('chrome'), 12); m.tube([HAND + up * .10 + V((-.028, .035, -.02)), HAND + up * .10 + V((-.062, .035, -.02)), HAND + up * .10 + V((-.062, .06, .005))], .007, M('ink'), 6); f.add('Rod_0', m, HAND, par); par = 'Rod_0'
    for i in range(SEG): q = p0 + up * (.17 + .055 * i); m = kit.Mesh(); r = .017 - .0017 * i; m.tube([q, q + up * .065], r, M(('green', 'cream')[i % 2]), 7); m.lathe(q + up * .055, up, [(0, r + .004), (.01, r + .004)], M('gold'), 7); f.add('Rod_%d' % (i + 1), m, q, par); par = 'Rod_%d' % (i + 1)
    tip = p0 + up * (.17 + .055 * SEG + .01); f.tip = tip; m = kit.Mesh(); m.tube([tip, (tip.x, tip.y, .17)], .0045, M('white'), 4); f.add('Line', m, tip, par); m = kit.Mesh(); c = V((tip.x, tip.y, .185)); m.ball(c, .03, M('red'), 12, 7); m.lathe(c, Z, [(-.034, .0), (-.02, .025), (0, .0305)], M('white'), 12); f.add('Bobber', m, c, 'Line')
    m = kit.Mesh(); c = V((tip.x, tip.y, 0)); m.lathe(c, Z, [(-.05, .105), (0, .108), (.17, .135), (.185, .143), (.19, .128), (.15, .124)], M('chrome'), 20, cap=False); m.lathe(c, Z, [(.10, .118), (.16, .124)], M('water'), 20); m.tube([c + V((.138 * cos(t), -.02 - .05 * sin(t), .18 - .10 * sin(t))) for t in np.linspace(0, pi, 9)], .007, M('ink'), 6); f.add('Bucket', m, c)
    # what he pulls out from behind his back
    m = kit.Mesh(); m.tube([(.36, .10, .02), (.36, .10, .66)], .018, M('wood'), 7); m.box((.36, .085, .60), (.20, .014, .105), M('cream'), .008, ry(-5)); m.box((.36, .099, .60), (.21, .010, .115), M('woodd'), .008, ry(-5)); f.add('Sign', m, (.36, .10, .02))
    return f
