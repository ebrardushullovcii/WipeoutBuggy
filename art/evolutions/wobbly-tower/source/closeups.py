# What stands where in the pictures on a plain background. Run by tools/gulls-crabs/studio.py wobbly-tower
WT = 'evolutions/wobbly-tower/wobbly-tower.blend'; OLD = 'more-weapons/crab-crew.blend'


def tower(clip, frame, M=T()): piece(WT, ('WobblyTower_Mesh',), clip, frame, M)


def side_by_side():
    for i, (x, y, f) in enumerate(((-5.4, .6, 1), (-4.5, -.3, 3), (-3.7, .9, 5), (-5.2, -1.2, 7), (-3.5, -.9, 2), (-4.4, 1.7, 4), (-6.2, -.2, 6), (-2.7, .3, 8))): piece(OLD, ('Crab_Mesh',), 'Crab_Run', f, T((x, y, 0), (0, 0, 20 * sin(i * 2.)), 1.25))
    piece(OLD, ('King_Mesh',), 'King_Cheer', 4, T((-4.35, -2.2, 0), (0, 0, 8))); tower('Tower_Wobble', 1, T((0, 0, 0)))


SHOTS = {
    'close-up-tower': (lambda: tower('Tower_Wobble', 1), dict(az=12, el=4, floor=0, aspect=.62)),
    'level-5-and-evolved': (side_by_side, dict(az=8, el=8, floor=0, aspect=1.35)),
    'close-up-bottom': (lambda: tower('Tower_Wobble', 1), dict(az=8, el=3, floor=0, target=(-.25, -.3, 1.15), view=2.75)),
    'close-up-top': (lambda: tower('Tower_Wobble', 1), dict(az=10, el=2, floor=0, target=(-.45, -.2, 3.95), view=3.0)),
    'close-up-back': (lambda: tower('Tower_Wobble', 25), dict(az=196, el=9, floor=0, aspect=.62)),
    'close-up-fall': (lambda: tower('Tower_Fall', 17), dict(az=8, el=8, floor=0, aspect=1.4)),
    'close-up-landed': (lambda: tower('Tower_Fall', 21), dict(az=6, el=26, floor=0, aspect=1.9)),
}
