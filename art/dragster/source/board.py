"""The dragster's surfboard: one huge water ski, with a rubber foot strap that fits nobody. Made with the tools of art/car-boards, which are only read. Same bones, clips and test as the other boards.
board.py            writes ../dragster-board.blend (board, wake, rig, clips), ../dragster-board-lods.blend and ../dragster-board.json
board.py check      runs the test of car-boards on it, with ../dragster.blend (or board.py check work/draft.blend)"""
import json, os, sys
SRC = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(SRC); ART = os.path.dirname(ROOT); CB = os.path.join(ART, 'car-boards', 'source'); sys.path.insert(0, CB); sys.dont_write_bytecode = True
from boards import *
import boards, cars
PINK, HOT, INK, CREAM, YEL = 'ff2583', 'b3125e', '1d1a24', 'fff0d2', 'ffc21c'


def dragster(b):
    B = Board(1.52, .56, -3.16, 2.98, 2.75, 1.35, lambda v: max(.03, (1 - v ** 2.1) ** .75), lambda v: (1 - .10 * v ** 2) * max(.05, (1 - v ** 12) ** .5), thick=.36, rise=1.25, kick=.12, bands=(.70, .80, .90, .945))
    def paint(part, side, x, y, e):
        if side == 'core': return CREAM
        if e > .945: return CREAM
        if side == 'bottom': return YEL
        return INK if .80 < e <= .90 else PINK
    panels(b, B, paint, b.level)
    # the groove every water ski has, and black speed stripes on the nose
    decal(b, B, strip([(0, y) for y in np.linspace(-5.35, 2.9, 20)], [.02] + [.085] * 19), CREAM, .007)
    for x in (.24, -.24): decal(b, B, strip([(x, y) for y in np.linspace(-5.0, 2.9, 18)], [.01] + [.035] * 17), INK, .008)
    lanes(b, B, [(.80, -3.02, -2.08, .20), (1.0, .55, 2.55, .40)], '3a3444', INK)
    words(b, B, 'FITS\nNOBODY', 3.62, .5, CREAM, edge=HOT, fit=(2.05, .92))
    furniture(b, B, [(.80, -2.55, .38, .10), (1.0, 1.55, .85, .33)], seams=(.62,), brass='b9c4cc', rubber=INK, lit=YEL, fins=[(0, 3.7, .95, INK, PINK), (1.05, 3.5, .7, INK, PINK), (-1.05, 3.5, .7, INK, PINK)])
    strap(b, B); under(b, B, col=HOT); return B


def strap(b, B):
    """The rubber binding: a toe strap as wide as a door, a heel cup, and a label. On the nose, so the driver looks at it all the time."""
    b.bone = 'nose'; b.m = RUBBER; n = (18, 10, 6)[b.level]; y0 = -4.22; W_, H_ = .60, .46
    def arch(y, w, h, lean, r): return [V((w * copysign(abs(cos(pi * i / n)) ** .7, cos(pi * i / n)), y + lean * sin(pi * i / n), B.top(w * cos(pi * i / n) * .96, y) + r * .3 + h * sin(pi * i / n) ** .8)) for i in range(n + 1)]
    ys = (-.36, -.22, 0, .22, .36); P, F, C = [], [], []; hs = (.80, .93, 1.0, .93, .80); k = n + 1
    for t in (.045, 0):                                 # outer skin, then the inner one
        for dy, h in zip(ys, hs): P += [p + V((0, 0, 0)) for p in arch(y0 + dy, W_ + t - .02 * abs(dy), H_ * h + t, .10, .02)]
    m = len(ys)
    for s_, o in ((0, 0), (1, m * k)):
        for j in range(m - 1):
            for i in range(n): f = [o + j * k + i, o + j * k + i + 1, o + (j + 1) * k + i + 1, o + (j + 1) * k + i]; F.append(f if s_ else f[::-1]); C.append(INK)
    for j, fl in ((0, True), (m - 1, False)):
        for i in range(n): f = [j * k + i, j * k + i + 1, m * k + j * k + i + 1, m * k + j * k + i]; F.append(f if fl else f[::-1]); C.append(PINK)
    b.add(P, F, C, True, None, .004)
    for s in (-1, 1):                                   # plates and screws that hold it
        for dy in (-.2, .2): x = s * (W_ + .10); b.box((x, y0 + dy, B.top(x, y0 + dy) + .02), (.17, .16, .03), 'b9c4cc', None, .01); b.ball((x, y0 + dy, B.top(x, y0 + dy) + .04), (.03, .03, .018), YEL, 8, 5)
    # heel cup: a low wall, open to the front
    k0 = 9 if b.level < 2 else 5; q = [V((.34 * cos(a), -3.72 + .26 * sin(a), 0)) for a in np.linspace(-.25, pi + .25, k0)]; P, F = [], []
    for p, h in zip(q, [.05 + .20 * sin(pi * i / (k0 - 1)) for i in range(k0)]):
        d = V((p.x, p.y + 3.72, 0)).normalized(); z = B.top(p.x, p.y) - .02
        P += [p + d * .035 + V((0, 0, z)), p + d * .045 + V((0, 0, z + h)), p - d * .01 + V((0, 0, z + h)), p - d * .02 + V((0, 0, z))]
    for i in range(k0 - 1):
        for j in range(3): a = i * 4 + j; F.append([a, a + 4, a + 5, a + 1])
    F += [[0, 1, 2, 3], [4 * k0 - 1, 4 * k0 - 2, 4 * k0 - 3, 4 * k0 - 4]]; b.add(P, F, HOT, True, None, .004); b.m = PAINT
    if b.level < 2:
        b.box((0, y0 + .40, B.top(0, y0) + H_ * .62), (.44, .012, .17), CREAM, rot('X', 0), .008)
        def place(p, q, z): return V((-p * -1, y0 + .408 + z, B.top(0, y0) + H_ * .62 + q))
        old = b.d; b.d = -1; b.letters('SIZE 94', .12, HOT, lambda p, q, z: V((-p, y0 + .412 + z, B.top(0, y0) + H_ * .62 + q)), .012, res=1, cuts=[], fit=(.38, .11), line=1); b.d = old


boards.CARS.clear(); boards.CARS['Dragster'] = dict(make=dragster, belly=.30); cars.FILES.clear(); cars.FILES["Dragster"] = "dragster/" + (sys.argv[2] if len(sys.argv) > 2 else "dragster.blend")
if __name__ == '__main__':
    if 'check' in sys.argv:
        t = open(os.path.join(CB, 'check.py'), encoding='utf8').read()
        for a, c in (("FILE = os.path.join(HOME, 'car-boards.blend'); WORK", "HOME = %r; FILE = os.path.join(HOME, 'dragster-board.blend'); WORK" % ROOT), ("('car-boards', 'car-boards-lods')", "('dragster-board', 'dragster-board-lods')"), ("file == 'car-boards'", "file == 'dragster-board'"), ("not in name: continue", "not in name or 'Rack' in name: continue")): assert a in t, a; t = t.replace(a, c)
        sys.argv = ['check.py']; exec(compile(t, 'check.py', 'exec'), {'__name__': '__main__', '__file__': os.path.join(CB, 'check.py')})
    else:
        import package; package.HOME = ROOT; a = package.build((0,), 'dragster-board.blend'); c = package.build((1, 2), 'dragster-board-lods.blend')['Dragster']; q = a['Dragster']; q['triangles'] = {'board': [q['triangles'][0][0], c['triangles'][1][0], c['triangles'][2][0]], 'wake': [q['triangles'][0][1], c['triangles'][1][1], c['triangles'][2][1]]}
        json.dump({'note': 'Metres. Same as car-boards.json. Origin where the car stands: its wheels touch height 0 of the board. Put the wheels this far above the water while surfing.', 'boards': a}, open(os.path.join(ROOT, 'dragster-board.json'), 'w'), indent=1)
