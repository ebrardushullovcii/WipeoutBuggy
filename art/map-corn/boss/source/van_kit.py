"""What Party Wave wears in the corn field: a straw hat, cow spots, corn on the exhausts, and a hay wagon full of surfers who paid for a ride.

Parts hang on the van's own bones, so all of his moves stay as they are. The wagon runs on two surfboards, because no bone of his could turn its wheels.
kit(step) gives the parts for one of his four damage steps, 0 healthy to 3 beaten: {bone: Piece}. One unit is one metre, the front is -Y.
"""
import sys
sys.path[:0] = ['pieces/source']
from rig import *

HAY, HAY2, TWINE = 'e2b84a', 'c9962f', 'c0392b'


def bale(b, x, y, z, turn=0., size=(1.7, .95, .85), r=None):
    M = at(x, y, z) @ rot('Z', turn); w, d, h = size; b.box((0, 0, h / 2), size, HAY, M, .09)
    for k in (-1, 1): b.box((k * w * .27, 0, h / 2), (.07, d + .04, h + .04), TWINE, M, .02)
    for k in range(6): q = (k * 2.399) % 1; b.tube([(w * (q - .5) * .9, d * (.5 - ((k * .77) % 1)), h - .03), (w * (q - .5) * 1.0, d * (.5 - ((k * .77) % 1)) - .12, h + .2)], [.045, .01], 4, HAY2, M)


def rider(b, x, y, z, turn, skin, shirt, shorts, hair, up=0, dizzy=False):
    """Somebody with a ticket. up: how many arms are in the air."""
    M = at(x, y, z) @ rot('Z', turn) @ Matrix.Scale(1.3, 4)
    b.lathe([(.3, 0), (.36, .3), (.33, .7), (.16, .88)], 10, shirt, M, True); b.lathe([(.36, -.02), (.38, .2)], 10, shorts, M, False)
    for s in (-1, 1):
        b.tube([(s * .17, -.1, .12), (s * .2, -.62, .14), (s * .2, -.7, -.3)], [.17, .15, .11], 7, [shorts, skin], M); b.ball((s * .2, -.8, -.36), .14, skin, 7, 5, .7, M)
        a = [(s * .3, 0, .74), (s * .62, -.08, 1.05), (s * .56, -.12, 1.5)] if (up > 1 or (up == 1 and s > 0)) else [(s * .3, 0, .72), (s * .5, -.2, .42), (s * .26, -.5, .3)]
        b.tube(a, [.11, .1, .09], 6, [shirt, skin], M); b.ball(a[-1], .13, skin, 7, 5, 1., M)
    H = M @ at(0, -.02, 1.2); b.ball((0, 0, 0), .36, skin, 12, 8, 1.05, H)
    b.lathe([(.38, .0), (.4, .16), (.3, .36), (.05, .44)], 10, hair, H @ rot('X', -14), True)
    for s in (-1, 1): b.ball((s * .14, -.31, .02), .1, 'ffffff', 8, 5, 1.1, H); b.ball((s * .13 + (.03 * s if dizzy else 0), -.4, .0 + (.05 * s if dizzy else 0)), .05, INK, 6, 4, 1., H)
    b.ball((0, -.38, -.07), .055, skin, 6, 4, 1., H); b.lathe([(.13, 0), (.001, .015)], 8, '7a2430', H @ at(0, -.345, -.2) @ rot('X', 78) @ Matrix.Diagonal((1, .55, 1, 1)), False)


def wagon(b, step):
    y0, y1 = 9.3, 16.7; ym = (y0 + y1) / 2
    # Two old surfboards for runners, a frame, planks, rails
    for s in (-1, 1):
        c = 'e8655a' if s > 0 else '4fb8b0'; n = 9; P = [(t, .30 * sin(pi * min(1, max(0.02, (t + .03) / 1.06))) ** .55 * 1.7, .22 + 1.1 * max(0, .16 - t) ** 1.2 * 6 + .5 * max(0, t - .93) * 4) for t in np.linspace(0, 1, n)]
        v = []
        for t, w, z in P: y = y0 - 1.1 + t * 9.4; v += [(s * 2.0 - w, y, z), (s * 2.0 + w, y, z), (s * 2.0 + w * .8, y, z + .2), (s * 2.0 - w * .8, y, z + .2)]
        b.add(v, [[4 * k + j, 4 * k + (j + 1) % 4, 4 * k + 4 + (j + 1) % 4, 4 * k + 4 + j] for k in range(n - 1) for j in range(4)] + [[3, 2, 1, 0], [4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1]], c, True)
        for y in (10.4, 12.9, 15.5): b.beam((s * 2.0, y, .4), (s * 1.75, y, 1.3), .26, WOOD)
    for y in (10.4, 12.9, 15.5): b.beam((-2.4, y, 1.3), (2.4, y, 1.3), .24, WOOD)
    for k in range(8): b.box((-2.36 + k * .675, ym, 1.5), (.62, y1 - y0, .16), ['c98a4a', 'b97a3c', 'd39a58'][k % 3], None, .03)
    b.beam((0, 10.4, 1.25), (0, 6.3, 1.15), .24, STEEL); b.beam((-1.6, 10.4, 1.25), (0, 7.2, 1.18), .18, STEEL); b.beam((1.6, 10.4, 1.25), (0, 7.2, 1.18), .18, STEEL)
    for s in (-1, 1):
        for y in (y0 + .15, ym, y1 - .15): b.box((s * 2.6, y, 2.2), (.2, .2, 1.5), RED, None, .03)
        for z in (2.1, 2.75): b.box((s * 2.6, ym, z), (.12, y1 - y0, .24), CREAM if z < 2.5 else RED, None, .03)
    # The board at the back
    b.box((0, y1 + .05, 2.35), (4.6, .16, 1.35), GOLD, None, .06); b.box((0, y1 + .12, 2.35), (4.3, .12, 1.1), CREAM, None, .05)
    T = rot('Z', 180); b.write('HAY RIDE', .62, RED, T @ at(0, -y1 - .2, 2.55), 0, wide=3.9); b.write('NO REFUNDS, NO BRAKES', .3, INK, T @ at(0, -y1 - .2, 2.03), 0, wide=3.9)
    # Bales, and whoever sits on them. The worse he gets, the fewer are left.
    rows = [(-1.55, 10.4, 90), (1.55, 10.4, 90), (-1.55, 12.3, 90), (1.55, 12.3, 90), (-1.55, 14.2, 90), (1.55, 14.2, 90), (0, 15.9, 0), (-1.75, 15.8, 0), (1.75, 15.8, 0)]
    gone = {0: (), 1: (), 2: (3, 4), 3: (0, 1, 3, 4, 5, 7)}[step]
    for i, (x, y, t) in enumerate(rows):
        if i not in gone: bale(b, x, y, 1.58, t + (0, 4, -5, 3, 6, -4, 0, 3, -6)[i])
    b.lathe([(1.1, 0), (1.0, .7), (.6, 1.25), (.05, 1.5)], 11, [HAY2, HAY, HAY], at(0, 13., 1.55) @ Matrix.Diagonal((.85, 2.4, 1, 1)), False)
    for k in range(26): t = k * 2.399; q = (k + .5) / 26; x, y = .8 * q * cos(t), 13 + 2.3 * q * sin(t); b.tube([(x, y, 1.5 + 1.45 * (1 - q)), (x * 1.35, 13 + (y - 13) * 1.12, 2.0 + 1.5 * (1 - q))], [.06, .012], 4, [HAY, 'f3d880'][k % 2])
    for k in range(18): x = -2.3 + 4.6 * ((k * .618) % 1); y = y0 + .4 + (y1 - y0 - .8) * ((k * .37) % 1); s = 1 if x > 0 else -1; b.tube([(s * 2.45, y, 1.55), (s * 2.95, y + .1, 1.35 - .2 * (k % 3))], [.07, .015], 4, HAY)
    who = [(-1.5, 10.5, 60, 'c98a5e', '4fb8b0', 'e8655a', '3a2a20', 2), (1.5, 10.6, -55, 'f0c39a', 'f2c53d', '4a6fc4', 'd98a2b', 1), (-1.5, 12.4, 75, '8a5a3c', 'e87fb0', '3f9a4c', '241a18', 0), (1.5, 12.2, -80, 'e0a878', '7a5ab8', 'f2c53d', '8a4a2a', 2), (-1.5, 14.1, 95, 'f3cba5', 'e8655a', '2f6f8a', 'f0d070', 1), (1.5, 14.3, -100, 'a8704a', 'f6efe0', 'e0672f', '3a2418', 0), (0, 15.9, 0, 'dba070', '58b06a', 'b0344a', '5a3a28', 2)]
    for i, w in enumerate(who):
        if i in gone: continue
        rider(b, w[0], w[1], 2.45, *w[2:7], up=w[7] if step < 2 else 0, dizzy=step > 1)
    if step > 1:                                                                     # the others fell in
        for x, y, c in ((-.4, 12.6, '4fb8b0'), (.5, 13.3, 'e8655a')) if step == 2 else ((-.5, 12.4, '4fb8b0'), (.5, 13.2, 'e8655a'), (-1.3, 13.6, 'f2c53d')):
            for s in (-1, 1): b.tube([(x + s * .2, y, 2.0), (x + s * .3, y, 2.8), (x + s * .42, y - .1, 3.4)], [.2, .17, .13], 7, [c, 'dba070']); b.ball((x + s * .45, y - .24, 3.46), .17, 'dba070', 7, 5, .7)


def hat(b, step):
    """A straw hat for the roof, over the angry eyes."""
    M = at(0, -2.5, 7.75) @ Matrix.Scale(1.2, 4) @ (rot('X', 6) if step < 2 else rot('Y', 10) @ rot('X', -6)); n = 20
    rim = lambda r, z: [(r * cos(t) * 1.0, r * sin(t) * .78, z + .22 * (abs(cos(t)) ** 2) * r / 2.6) for t in np.arange(n) * tau / n]
    R = [rim(1.35, .12), rim(2.0, .02), rim(2.75, .1), rim(2.72, .22), rim(1.35, .26)]; b.add([p for q in R for p in q], [[k * n + j, k * n + (j + 1) % n, (k + 1) * n + (j + 1) % n, (k + 1) * n + j] for k in range(4) for j in range(n)], HAY, True, M)
    b.lathe([(1.42, .1), (1.36, .55), (1.25, 1.1), (.95, 1.35), (.05, 1.25)], n, [RED, HAY, HAY, HAY2], M @ Matrix.Diagonal((1, .8, 1, 1)), True)
    if step < 2: b.tube([(1.1, -.6, .5), (1.5, -.7, 1.1), (1.55, -.6, 1.7)], .05, 5, '5a8a3a', M); b.ball((1.55, -.6, 1.8), .3, GOLD, 9, 6, .5, M); b.ball((1.55, -.6, 1.9), .15, '6a3a1a', 7, 5, .6, M)
    else: b.box((-.5, -.9, .75), (.7, .1, .28), 'f0c9a0', M @ rot('Z', 14), .05); b.box((-.5, -.9, .75), (.28, .12, .7), 'f0c9a0', M @ rot('Z', 14), .05)


def spots(b):
    """Cow spots, painted on over the weekend."""
    for s in (-1, 1):
        for y, z, w in ((-3.2, 5.6, .52), (3.0, 5.4, .72), (4.0, 6.35, .45), (2.4, 6.6, .33)):
            n = 11; p = [(s * (2.86 - .10 * max(0, z - 5.8)), y + w * (1 + .3 * sin(3 * t + y)) * cos(t), z + .72 * w * (1 + .25 * cos(2 * t + z)) * sin(t)) for t in np.arange(n) * tau / n]
            p = [(x - s * .22 * max(0, zz - 6.0) ** 1.3, yy, zz) for x, yy, zz in p]; b.add([(x + s * .10, yy, zz) for x, yy, zz in p] + [(x - s * .12, yy, zz) for x, yy, zz in p], [list(range(n)) if s > 0 else list(range(n))[::-1]] + [[j, (j + 1) % n, n + (j + 1) % n, n + j] for j in range(n)], '3a2f3f', False)


def corn(b, x, y, z):
    """A cob in the exhaust. It pops."""
    b.lathe([(.18, -.3), (.42, .1), (.46, .55), (.36, 1.1), (.05, 1.5)], 11, [GOLD, 'ffd75a', GOLD, 'ffd75a'], at(x, y, z), False)
    for k in range(4): t = k * tau / 4 + .4; b.add([(x + .3 * cos(t) - .22 * sin(t), y + .3 * sin(t) + .22 * cos(t), z - .2), (x + .3 * cos(t) + .22 * sin(t), y + .3 * sin(t) - .22 * cos(t), z - .2), (x + .85 * cos(t), y + .85 * sin(t), z + .75)], [[0, 1, 2], [2, 1, 0]], '6fae3f', False)


def kit(step):
    out = {n: Piece(i * 7 + 5) for i, n in enumerate(('root', 'chassis', 'stack_L', 'stack_R'))}
    wagon(out['root'], step); hat(out['chassis'], step); spots(out['chassis']); corn(out['stack_L'], 3.05, 5.75, 8.75); corn(out['stack_R'], -2.95, 5.75, 8.75)
    return out
