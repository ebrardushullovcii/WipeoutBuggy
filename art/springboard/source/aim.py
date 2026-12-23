"""The aim marks: a pool's lane rope. It hangs in the air as the dotted arc and lies on the ground as the ring. Run by package.py.

One float each, which the game repeats along the arc and round the ring, so every ring keeps the same thickness.
"""


def float_(name, colour, root, x):
    """A lane float: a chunky spool with dark ends. It lies along Y, so -Y points along the rope."""
    out = []
    for detail, n in enumerate((14, 8, 5)):
        b = B()
        b.mat = 'glow'
        r, h = .165, .155
        if detail == 0: prof, sw = [(.055, -h), (r - .045, -h), (r, -h + .05), (r, h - .05), (r - .045, h), (.055, h)], ['aimink', colour, colour, colour, 'aimink']
        elif detail == 1: prof, sw = [(.0, -h), (r - .03, -h), (r, -h + .05), (r, h - .05), (r - .03, h), (0, h)], ['aimink', colour, colour, colour, 'aimink']
        else: prof, sw = [(0, -h), (r, -h + .02), (r, h - .02), (0, h)], ['aimink', colour, 'aimink']
        b.lathe(prof, sw, n, rot('X', 90))
        o = b.make(name + ('' if detail == 0 else '_LOD%d' % detail), root, sharp=50)
        o.location = (x, 0, 0)
        out.append(o)
    return out


def mark(name, art, root, x):
    """What lies in the middle of the ring. Slightly domed, so uneven ground doesn't swallow it."""
    out = []
    for detail, n in enumerate((32, 18, 10)):
        b = B()
        b.mat = 'glow'
        b.disc((0, 0, .05), Z, 1.2, art, n, up=Y, bulge=.05)
        b.lathe([(1.2, .05), (1.24, -.10)], 'aimink', n, cap=False)
        o = b.make(name + ('' if detail == 0 else '_LOD%d' % detail), root, sharp=50)
        o.location = (x, 0, 0)
        out.append(o)
    return out


def column(root, x):
    """The column of light, 6 m high. Its picture fades out towards the top."""
    out = []
    for detail, n in enumerate((20, 12, 8)):
        b = B()
        b.mat = 'water'
        v0, f0 = len(b.v), len(b.f)
        ring_ = [[b.vt((r * cos(tau * i / n), r * sin(tau * i / n), z)) for i in range(n)] for r, z in ((.50, 0), (.62, 6.))]
        for i in range(n):
            j = (i + 1) % n
            b.fc([ring_[0][i], ring_[0][j], ring_[1][j], ring_[1][i]], 'WATER', [(i / n, .004), ((i + 1) / n, .004), ((i + 1) / n, .996), (i / n, .996)])
        b.close(v0, f0)
        o = b.make('Aim_Column' + ('' if detail == 0 else '_LOD%d' % detail), root)
        o.location = (x, 0, 0)
        out.append(o)
    return out


def aim_marks():
    root = empty('Aim')
    kinds = [float_('Aim_Float', 'aim', root, 0), float_('Aim_Float_White', 'aimwhite', root, .6), float_('Aim_Float_No', 'aimno', root, 1.2), mark('Aim_Mark', 'mark', root, 3.2), mark('Aim_Mark_No', 'markno', root, 6.0), column(root, 8.4)]
    return {detail: [k[detail] for k in kinds] for detail in range(3)}
