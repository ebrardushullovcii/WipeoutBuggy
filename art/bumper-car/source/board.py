"""The bumper car's surfboard: a square piece of fairground floor, bolts and all, with somebody's chewing gum underneath.
Uses the board tools in art/car-boards/source, which are only read: the same panels, bones and clips as every other car's board.
board.py          writes ../bumper-car-board.blend, ../bumper-car-board-lods.blend and ../bumper-car-board.json
board.py check    stands the finished car on it and tries every frame"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE); BOARDS = os.path.join(os.path.dirname(HOME), 'car-boards', 'source'); sys.dont_write_bytecode = True
sys.path[:] = [BOARDS] + [p for p in sys.path if os.path.abspath(p or '.') != HERE]
MY = HOME
import package as P
from boards import *
HOME = MY          # the tools bring a HOME of their own

W, HALF, END = 2.30, 1.42, .88            # half width, where nose and tail fold, their length: 4.6 x 4.6 m
CREAM, INK, WOOD, EDGE = 'f3e2bd', '20222c', 'b0713a', '7c4a24'
TORN = {-1: .80, -.86: .97, -.70: .78, -.52: 1, -.34: .84, -.16: .95, 0: .76, .18: .98, .36: .82, .55: .93, .72: .74, .88: .99, 1: .86}          # it was ripped out of the floor here


def floor_board(b):
    ks = sorted(TORN); torn = lambda u: float(np.interp(u, ks, [TORN[k] for k in ks])); one = lambda v: 1.
    B = Board(W, .98, -HALF, HALF, END, END, one, one, torn, None, thick=.26, rise=.42, kick=.16, grid=('nose', 'tail'), cols={'nose': tuple(k for k in ks if abs(k) < 1)})
    B.round = lambda u, v=0.: min(1., (abs(u) ** 26 + max(0., v) ** 26) ** (1 / 26))          # square corners
    def paint(part, side, x, y, e):
        if side == 'core': return WOOD
        if side == 'bottom': return WOOD if int((x + 9) / .46) % 2 else 'a5672f'          # bare planks
        return EDGE if e > .985 else CREAM
    panels(b, B, paint, b.level)
    q = 2 * W / 8; m = .045
    for i in range(8):
        for j in range(8):
            if (i + j) % 2: continue
            x0, x1 = max(-W + i * q, -W + m), min(-W + (i + 1) * q, W - m); y0, y1 = -HALF - END + j * q, min(-HALF - END + (j + 1) * q, HALF + END - m); fine = b.level < 2 and (i in (0, 7) or j in (0, 7))          # near the rim the floor bends, so the paint there comes in small pieces
            cut = [u * W for u in {*ks, *RIM, *(-r for r in RIM)}] if fine else [k * W for k in ks] if not j else []; X = sorted({x0, x1, *(x for x in cut if x0 + .01 < x < x1 - .01)})
            for l, r in zip(X, X[1:]):
                front = [(x, -HALF - END * torn(x / W) + m) for x in (l, r)] if not j else [(l, y0), (r, y0)]; decal(b, B, front + [(r, y1), (l, y1)], INK, .009 if fine else .006, step=(.11 if fine and j in (0, 7) else .40, .3 if fine else .60, 2)[b.level])
    c = (-1.72, 1.72); decal(b, B, disc(*c, .50, 32), 'ffb021', .012); decal(b, B, disc(*c, .44, 32), CREAM, .016); decal(b, B, disc(*c, .385, 32), '1a2c4a', .019); decal(b, B, disc(*c, .355, 32), CREAM, .022); words(b, B, '7', c[1], .52, 'd1172f', edge='6a0a2c', fit=(.5, .52), x=c[0])
    s = [(-.92, 1.60), (1.30, 1.60), (1.30, 2.20), (-.92, 2.20)]; decal(b, B, s, 'd1172f', .012); decal(b, B, [(x + (.045 if x < 0 else -.045), y + (.045 if y < 1.9 else -.045)) for x, y in s], 'ffb021', .016); words(b, B, 'NO BUMPING', 1.90, .36, '20222c', fit=(1.96, .34), x=.19)
    if not b.level:          # the big bolts that used to hold it down
        for x, y in ((-2.02, -1.98), (.02, -1.86), (2.02, -1.98), (2.02, 2.08), (-2.08, 1.08)):
            b.bone = B.panel(x, y); M = at(x, y, B.deck(x, y)); b.lathe([(0, .05), (.150, .05), (.150, .012), (.165, -.01)][::-1], 18, 'aeb9c0', M); b.torus(.092, .034, 'dfe7ea', M @ at(0, 0, .055), 18, 8); b.lathe([(.062, .03), (.062, .10), (.045, .115), (0, .115)], 6, '8894a0', M)
        for s_ in (-1, 1):
            for y in (-.32, .32): hinge(b, B, s_ * B.hinge, y, 'x', 'ffb021')
            for f in (.24, .70): hinge(b, B, s_ * f * W, B.front, 'y', 'ffb021')
        for f in (-.30, .24, .70): hinge(b, B, f * W, B.back, 'y', 'ffb021')
        for s_ in (-1, 1):
            for y in (-.76, .76):
                for way in (-1, 1): chock(b, B, s_ * .56, y + way * .29, .10, way, '22303c', 'ffb021')
    for x in (-1.2, 1.2): fin(b, B, x, 1.72, .62, 'd1172f', .1 * copysign(1, -x), 'ffb021')
    words(b, B, 'THIS SIDE\nDOWN', 0, .5, 'fff0d2', 'under', fit=(2.4, 1.5), depth=.02)
    if b.level < 2:
        r = brush.Random(7); z = lambda x, y: B.deck(x, y, False)          # who does that?
        for x, y, k, c in ((-1.45, -.7, .13, 'ff8fb4'), (1.62, .5, .16, 'f56b9c'), (1.35, -.95, .10, '9be8c4'), (-1.8, .75, .12, 'ff8fb4'), (-.55, -1.9, .13, 'f56b9c'), (.75, -1.75, .10, 'e8e0d0'), (.35, 1.9, .12, 'ff8fb4'), (-1.62, 1.85, .11, '9be8c4'), (1.9, -.1, .09, 'e8e0d0')):
            b.bone = B.panel(x, y); h = z(x, y); b.ball((x, y, h), (k, k * .85, k * .42), c, *((10, 6) if not b.level else (8, 5)))
            for i in range(0 if b.level else 2): a = r.uniform(0, tau); b.ball((x + cos(a) * k * .7, y + sin(a) * k * .6, h), (k * .5, k * .45, k * .26), c, 7, 4)
        x, y = 1.62, .5; b.bone = B.panel(x, y); b.tube([(x, y, z(x, y) - .04), (x + .02, y + .02, z(x, y) - .20), (x + .05, y + .01, z(x, y) - .34)], .018, 6, 'f56b9c')          # still warm
    return B


NAME = 'Bumper Car'
if __name__ == '__main__' and 'check' not in sys.argv:
    P.CARS = {NAME: dict(make=floor_board, belly=.28)}; P.HOME = HOME; a = P.build((0,), 'bumper-car-board.blend'); b = P.build((1, 2), 'bumper-car-board-lods.blend'); t, u = a[NAME]['triangles'], b[NAME]['triangles']
    a[NAME]['triangles'] = {'board': [t[0][0], u[1][0], u[2][0]], 'wake': [t[0][1], u[1][1], u[2][1]]}; json.dump({'note': 'Metres. Origin where the car stands: its wheels touch height 0 of the board. Put the wheels this far above the water while surfing.', 'boards': a}, open(HOME + '/bumper-car-board.json', 'w'), indent=1); print('RESULT', a)
if __name__ == '__main__' and 'check' in sys.argv:
    # the test of all the other boards, on this one
    import cars; cars.FILES = {NAME: 'bumper-car/bumper-car.blend'}; t = open(BOARDS + '/check.py', encoding='utf8').read(); old = t
    t = t.replace("os.path.join(HOME, 'car-boards.blend')", "HOME + '/bumper-car-board.blend'").replace("('car-boards', 'car-boards-lods')", "('bumper-car-board', 'bumper-car-board-lods')").replace("if file == 'car-boards'", "if file == 'bumper-car-board'").replace('from common import HOME\n', 'HOME = %r\n' % MY); assert t != old
    sys.argv = ['check.py']; exec(compile(t, 'check.py', 'exec'), {'__file__': BOARDS + '/check.py', '__name__': '__main__', 'HOME': HOME})
