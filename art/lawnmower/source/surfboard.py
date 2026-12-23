"""The mower's own surfboard: a strip of lawn, rolled out. Uses the shape, bones, clips and foam of art/car-boards, which are only read.

python surfboard.py            lawnmower-board.blend, lawnmower-board-lods.blend and lawnmower-board.json
python surfboard.py check      the same measurements the other six boards passed
python surfboard.py look [percent] [samples] [back]      a picture in work/board"""
import json, os, runpy, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE); BOARDS = os.path.join(os.path.dirname(HOME), 'car-boards', 'source'); TMP = os.path.join(HOME, 'work', 'board'); sys.path.insert(0, BOARDS)
import common
from boards import *
HERE = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(HERE)       # the star above brings others along
SOIL, SOIL2, CREAM, LIGHT, DARK = '6d452b', '543320', 'fff1d8', '86bb3e', '4f9430'


def lawn(b):
    B = Board(1.24, .52, -1.62, 1.62, 2.15, 1.55, lambda v: max(.03, (1 - v ** 2.0) ** .68), lambda v: (1 - .22 * v ** 2) * max(.05, (1 - v ** 9) ** .5), thick=.36, rise=.78, kick=.24, bands=(.80, .93),
              cols={'nose': [i / 9 for i in range(-8, 9)], 'tail': [i / 9 for i in range(-8, 9)]})
    lane = lambda x: LIGHT if int(floor((x + 10 * .31) / .31)) % 2 else DARK
    def paint(part, side, x, y, e):
        if side == 'core': return SOIL
        if side == 'bottom': return SOIL if (int(x * 5 + 40) + int(y * 3 + 40)) % 3 else SOIL2
        return SOIL if e > .93 else CREAM if e > .80 else '6aa838'
    panels(b, B, paint, b.level); W = lambda y: B.w * (B.wide['nose'](min(1, (B.front - y) / B.nose)) if y < B.front else B.wide['tail'](max(0, (y - B.back) / B.tail)) if y > B.back else 1)
    lo, hi = B.front - B.nose * .93, B.back + B.tail * .90                                                                 # neat stripes, mown nose to tail
    for i in range(-4, 4):
        a, c = i * .31, (i + 1) * .31; far = max(abs(a), abs(c)); ys = [y for y in np.linspace(lo, hi, 90) if W(y) * .775 > far]
        if len(ys) > 4: decal(b, B, [(a, min(ys)), (c, min(ys)), (c, max(ys)), (a, max(ys))], lane(a + .01), .006)
    r = brush.Random(12)
    def tuft(x, y, n, l, bone=None, z=None, col=(DARK, LIGHT, '6aa838')):
        b.bone = bone or B.panel(x, y); z = B.top(x, y) if z is None else z; b.d = 1
        for i in range(n):
            a = r.uniform(0, tau); p = V((x + r.uniform(-.05, .05), y + r.uniform(-.05, .05), z - .01)); d = V((cos(a), sin(a), 0)); q = d.cross(V((0, 0, 1))) * .017; h = l * r.uniform(.7, 1.2); m = p + d * h * .18 + V((0, 0, h * .6)); t = p + d * h * .5 + V((0, 0, h)); e = d * .010
            b.add([p - q, p + q, p + e, m - q * .8, m + q * .8, m + e, t], [[0, 1, 4, 3], [1, 2, 5, 4], [2, 0, 3, 5], [3, 4, 6], [4, 5, 6], [5, 3, 6]], r.choice(col), True, None, .02)
        b.d = 0
    if b.level < 2:                                                                                                         # an unshaven rim, where the mower doesn't reach
        for s in (-1, 1):
            for y in np.linspace(-3.3, 2.9, (44, 20)[b.level]): tuft(s * W(y) * .955, y + r.uniform(-.03, .03), (3, 2)[b.level], .15)
    # one daisy that was spared
    x0, y0 = .30, -2.86; b.bone = 'nose'; z = B.top(x0, y0); top = V((x0 + .05, y0 - .06, z + .40)); tilt = Matrix.Translation(top) @ rot('X', 38) @ rot('Y', 10); b.tube([(x0, y0, z - .02), (x0 + .03, y0, z + .2), tuple(top)], .020, 6, DARK); n = (13, 9, 7)[b.level]
    for i in range(n): b.ball((0, 0, 0), 1, 'fffaf0', (8, 6, 5)[b.level], (5, 4, 3)[b.level], tilt @ rot('Z', 360 * i / n) @ Matrix.Translation((.165, 0, .01 * (i % 2))) @ Matrix.Diagonal((.115, .052, .018, 1)))
    b.ball((0, 0, .012), (.082, .082, .040), 'ffc93a', 12, 7, tilt); decal(b, B, disc(x0, y0, .22, 16), LIGHT, .014)
    if b.level < 2: tuft(x0 - .06, y0 + .04, 7, .17); tuft(x0 + .08, y0 + .02, 6, .14)
    # the end of the strip is still rolled up
    y1 = B.back + B.tail * .80; z1 = B.top(0, y1); half = W(y1) * .90; b.bone = 'tail'; n = (30, 18, 10)[b.level]; turns = 2.35
    P, F, C = [], [], []; m = int(n * turns)
    for i in range(m + 1):
        t = i / m; a = -pi / 2 + tau * turns * t; R = .20 - .155 * t
        for k, x in ((0, -half), (0, half), (1, -half), (1, half)): q = R - .047 * k * (1 - .4 * t); P.append(V((x, y1 + q * cos(a), z1 + .20 + q * sin(a))))
    for i in range(m):
        a, c = i * 4, i * 4 + 4; F += [[a, a + 1, c + 1, c], [a + 3, a + 2, c + 2, c + 3], [a + 2, a, c, c + 2], [a + 1, a + 3, c + 3, c + 1]]; C += [SOIL, '6aa838', SOIL2, SOIL2]
    F += [[0, 2, 3, 1], [m * 4, m * 4 + 1, m * 4 + 3, m * 4 + 2]]; C += [SOIL] * 2; b.add(P, F, C, True, None, .02)
    for s in (-1, 1):                                                                                                       # tied with string
        b.torus(.211, .014, CREAM, at(s * half * .55, y1, z1 + .20) @ rot('Y', 90), (28, 16, 10)[b.level], (6, 5, 3)[b.level])
    lanes(b, B, [(.62, -1.36, -.52, .155), (.72, .20, 1.46, .20)], 'b98a56', '8a5a34')                                       # worn down to the soil where he stands
    words(b, B, 'WIPE YOUR FEET', 1.94, .4, CREAM, edge='2f5a1c', fit=(1.72, .27))
    furniture(b, B, [(.62, -.95, .30, .13), (.72, .85, .48, .18)], seams=(.62,), fins=[(0, 2.45, .8, 'e8584a', CREAM), (.72, 2.1, .62, 'e8584a', CREAM), (-.72, 2.1, .62, 'e8584a', CREAM)], brass='b9c4cc')
    under(b, B, 'GREENER ON THE\nOTHER SIDE', CREAM); return B


import cars
cars.FILES = {'Lawnmower': 'lawnmower/lawnmower.blend'}
if __name__ == '__main__':
    ask = sys.argv[1:] or ['build']
    if ask[0] == 'build':
        import package, wake
        package.HOME = HOME; package.CARS = {'Lawnmower': dict(make=lawn, belly=.24)}; a = package.build((0,), 'lawnmower-board.blend'); c = package.build((1, 2), 'lawnmower-board-lods.blend'); q = a['Lawnmower']; l = c['Lawnmower']['triangles']
        q['triangles'] = {'board': [q['triangles'][0][0], l[1][0], l[2][0]], 'wake': [q['triangles'][0][1], l[1][1], l[2][1]]}
        json.dump({'note': 'Metres. Origin where the mower stands: its wheels touch height 0 of the board. Put the wheels this far above the water while surfing.', 'boards': a}, open(os.path.join(HOME, 'lawnmower-board.json'), 'w'), indent=1); print('RESULT', a)
    else:
        os.makedirs(TMP, exist_ok=True); [shutil.copy(os.path.join(HOME, 'lawnmower-board' + e), os.path.join(TMP, 'car-boards' + e)) for e in ('.blend', '-lods.blend', '.json')]; common.HOME = TMP
        sys.argv = ['check.py'] if ask[0] == 'check' else ['shots.py', 'car', 'Lawnmower', *ask[1:]]; runpy.run_path(os.path.join(BOARDS, sys.argv[0]), run_name='__main__')
