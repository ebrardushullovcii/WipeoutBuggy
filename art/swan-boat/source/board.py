"""The swan's surfboard: a lily pad, with the frog who lives on it. He wasn't asked. Panels, bones, clips and wake are the ones of ../../car-boards.
python3 board.py          -> ../swan-boat-board.blend, ../swan-boat-board-lods.blend and ../swan-boat-board.json
python3 board.py check    stands the swan on it and runs every check of car-boards"""
import os, sys, json
import bpy                                              # before numpy and mathutils
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); BOARDS = os.path.join(os.path.dirname(ROOT), 'car-boards', 'source'); sys.path.insert(0, BOARDS)
from shape import *
from boards import furniture, lanes, under
import rig as R, wake

PAD, VEIN, RIM_, BELLY = '2f8f55', '86cf6a', 'f2607f', 'b83a62'
SKIN, PALE, DARK = 'c3e53c', 'fff3c4', '8fbf2a'
NOTCH = -.40                                            # where the cut in the leaf is, across. The tow rope lies on the other half
GRIP = V((NOTCH * 1.72 * .97, 2.62, .02))               # the frog's nose end: between the two halves of the leaf


def notch(u): d = abs(u - NOTCH) / .235; return 1. if d >= 1 else .36 + .64 * d ** .8


def frog(b):
    """He lies on his back in the wake and holds on with both hands."""
    L = b.level; n = (18, 12, 8)[L]; at_ = lambda x, y, z: GRIP + V((x, y, z)); M = Matrix.Translation(GRIP); b.bone = 'frog'; b.m = RUBBER
    b.sculpt([((0, .37, .02), (.33, .25, .20)), ((0, .50, .00), (.30, .20, .18)), ((0, .84, -.01), (.27, .32, .19)), ((-.18, .24, .13), .115), ((.18, .24, .13), .115)] + [((s * .21, .62, .02), (s * .45, .44, .09), .080, .062) for s in (-1, 1)] + [((s * .45, .44, .09), (s * .37, .06, .10), .062, .055) for s in (-1, 1)], SKIN, .035, 5, (2600, 1100, 420)[L], M)
    b.ball(at_(0, .82, .045), (.225, .285, .165), PALE, n, n // 2); b.ball(at_(0, .485, .065), (.235, .165, .135), '6d1424', n, n // 2)
    b.torus(1, .15, SKIN, Matrix.Translation(at_(0, .485, .155)) @ Matrix.Diagonal((.215, .145, .24, 1)), (30, 18, 10)[L], (8, 6, 4)[L])
    b.ball(at_(.02, .55, .135), (.12, .10, .075), 'ff7d86', n, n // 2)
    for s in (-1, 1):
        b.eye(at_(s * .185, .225, .19), .125, (s * .16, .50, .86), iris='ff8f2e', n=(20, 14, 10)[L])
        b.ball(at_(s * .37, .02, .085), (.075, .06, .05), SKIN, n, n // 2)
        for k in (-1, 0, 1): b.tube([at_(s * .37 + k * .045, .01, .10), at_(s * .37 + k * .085, -.10, .115), at_(s * .37 + k * .10, -.17, .070)], [.028, .024, .026], (8, 6, 4)[L], SKIN); b.ball(at_(s * .37 + k * .10, -.175, .062), (.042, .042, .034), 'ff8f2e', (10, 8, 6)[L], (6, 5, 4)[L])
        b.bone = 'frog.L' if s > 0 else 'frog.R'
        b.sculpt([((s * .15, 1.08, .0), (s * .47, 1.20, .10), .105, .080), ((s * .47, 1.20, .10), (s * .27, 1.50, .06), .078, .052), ((s * .27, 1.50, .06), (s * .42, 1.70, .10), .050, .045)], SKIN, .032, 5, (900, 420, 160)[L], M)
        for k in (-1, 0, 1): d = V((s * .42 + k * .17, 1.98 - .05 * abs(k), .15)); b.tube([at_(s * .42, 1.68, .10), at_(*((V((s * .42, 1.68, .10)) + d) / 2)), at_(*d)], [.034, .027, .030], (8, 6, 4)[L], SKIN); b.ball(at_(*d), (.045, .045, .036), 'ff8f2e', (10, 8, 6)[L], (6, 5, 4)[L])
        P = [at_(s * .42 + x, y, z) for x, y, z in ((0, 1.70, .10), (.155, 1.91, .137), (.075, 1.90, .128), (0, 1.96, .143), (-.075, 1.90, .128), (-.155, 1.91, .137))]; F = [[0, i, i + 1] for i in range(1, 5)]; b.add(P, F, DARK, False); b.add([p - Z * .004 for p in P], [f[::-1] for f in F], DARK, False)
        b.bone = 'frog'
        for x, y, r in ((.13, .47, .03), (.22, .70, .036)): b.ball(at_(s * x * 1.2, y - .12, .185 if y < .6 else .07), (r, r, r * .5), DARK, 8, 4) if L == 0 and y > .6 else None


def lotus(b, x, y, z, k=1.):
    """A flower, a little too big for this place."""
    b.bone = 'nose'; m = (8, 6, 4)[b.level]; b.m = PAINT
    for ring, (c, r, a0, up, l) in enumerate(((8, .10, 0, 12, .40), (8, .08, 22, 38, .36), (6, .05, 10, 62, .30))):
        for i in range(c):
            a = tau * i / c + radians(a0); d = V((cos(a), sin(a), 0)); e = (d * cos(radians(up)) + Z * sin(radians(up))) * l * k; p = V((x, y, z)) + d * r * k; side = d.cross(Z)
            pts = [p, p + e * .35 + side * .10 * k, p + e * .75 + side * .085 * k + Z * .02, p + e + Z * .05 * k, p + e * .75 - side * .085 * k + Z * .02, p + e * .35 - side * .10 * k]; mid = p + e * .45 - Z * .035 * k + d * .02
            F = [[6, j, (j + 1) % 6] for j in range(6)]; col = ('ff9dbb', 'ffb9cd', 'ffd6e0')[ring]; b.add(pts + [mid], F, col, True, None, .01); b.add([q - (Z * .006 + d * .004) for q in pts + [mid]], [f[::-1] for f in F], 'f2467f', True, None, .01)
    b.ball((x, y, z + .10 * k), (.085 * k, .085 * k, .11 * k), 'ffc93a', m + 4, m)


def swan(b):
    B = Board(1.72, .62, -1.62, 1.66, 1.75, 1.72, lambda v: max(.05, (1 - v ** 2.3) ** .52), lambda v: max(.06, (1 - v ** 3.0) ** .50), None, notch, thick=.30, rise=.62, kick=.02, cols={'tail': (-.80, -.62, -.52, -.40, -.28, -.18)}, bands=(.90, .945), split=0.)
    def paint(part, side, x, y, e):
        if side == 'core': return 'bfe3a0'
        if e > .945: return RIM_
        if side == 'bottom': return BELLY
        if e > .90: return VEIN
        return PAD if (int((atan2(y - .4, x + .1) + pi) / tau * 18) % 2) else '37995c'
    panels(b, B, paint, b.level); c = V((-.12, .55, 0))          # the veins meet where the stalk would be
    if b.level < 2:
        for i in range(19):
            a = tau * i / 19 + .1; d = V((cos(a), sin(a), 0)); pts = []; w = .034
            for k in np.linspace(.18, 6, 60):
                p = c + d * k; hw = B.w * (B.wide['nose'](min(1, (B.front - p.y) / B.nose)) if p.y < B.front else B.wide['tail'](min(1, max(0, (p.y - B.back) / B.tail))) if p.y > B.back else 1)
                if B.near_edge(p.x, p.y) > .86 or abs(p.x) > hw * .9 or p.y > B.back + B.tail * .80 or p.y < B.front - B.nose * .9: break
                if p.y > B.back and abs(p.x / B.w - NOTCH) < .27 and p.y > B.back + B.tail * .26: break
                pts.append((p.x, p.y))
            if len(pts) > 5: decal(b, B, strip(pts[::4] + [pts[-1]] if (len(pts) - 1) % 4 else pts[::4], w), VEIN, .007)
    lanes(b, B, [(.72, -1.62, 1.62, .17)], '1f6b45', VEIN)
    words(b, B, 'SWAN\nLAKE', -2.80, .5, 'fff6e0', edge='14503a', fit=(1.45, .74))
    lotus(b, 1.02, -2.02, B.deck(1.02, -2.02) + .03, 1.05); furniture(b, B, [(.72, -1.32, .26, .11), (.72, 1.32, .26, .11)], seams=(.62,), brass='e0a02c', rubber='1c5a3a', lit='ffc93a', fins=[(.35, 2.5, .8, 'f2467f', 'ffd6e0'), (1.05, 2.15, .65, 'f2467f', 'ffd6e0'), (-1.15, 2.1, .65, 'f2467f', 'ffd6e0')])
    under(b, B); frog(b); return B


SPEC = {'Swan Boat': dict(make=swan, belly=.30)}
_bones, _pose = R.bones, R.pose
def bones(B): q = _bones(B); q.update({'frog': (tuple(GRIP), 'tail'), 'frog.L': (tuple(GRIP + V((.15, 1.05, 0))), 'frog'), 'frog.R': (tuple(GRIP + V((-.15, 1.05, 0))), 'frog')}); return q
def pose(rig, **k):
    """The frog swings on his arms, kicks, and is thrown up when the board jumps."""
    if k.get('nose', 0) < 0 and abs(13 * k['nose'] - 15 * k.get('tail', 0)) < 1e-6: k['tail'] = 0          # the rope lies on the tail, so it doesn't whip up when landing
    _pose(rig, **k); a = tau * k.get('sway', 0); f = max(.01, k.get('fins', 1)); up = -.5 * k.get('nose', 0) if abs(k.get('nose', 0)) < 40 else 0; j = 60 * k.get('low', 0) if -.3 < k.get('low', 0) < .1 else 0
    move(rig, 'frog', turn=[('Z', 9 * sin(a)), ('X', 5 * sin(2 * a + .6) + up - j * .5 + 4), ('Y', 7 * sin(a + .9))], size=min(1.1, f)); [move(rig, 'frog.' + n, turn=[('X', 16 * sin(4 * a + p) + up), ('Z', 7 * sin(4 * a + p + 1))]) for n, p in (('L', 0), ('R', pi))]
R.bones, R.pose = bones, pose


def main():
    import package as P
    assert os.path.dirname(os.path.abspath(P.__file__)) == BOARDS; P.CARS = SPEC; P.HOME = ROOT
    a = P.build((0,), 'swan-boat-board.blend'); b = P.build((1, 2), 'swan-boat-board-lods.blend')
    for n in a: a[n]['triangles'] = {'board': [a[n]['triangles'][0][0], b[n]['triangles'][1][0], b[n]['triangles'][2][0]], 'wake': [a[n]['triangles'][0][1], b[n]['triangles'][1][1], b[n]['triangles'][2][1]]}
    json.dump({'note': 'Metres. Origin where the car stands: its wheels touch height 0 of the board. Put the wheels this far above the water while surfing. The same numbers as in car-boards.json. This board has three more bones: frog, frog.L and frog.R.', 'boards': a}, open(os.path.join(ROOT, 'swan-boat-board.json'), 'w'), indent=1)


def check():
    t = open(os.path.join(BOARDS, 'check.py'), encoding='utf8').read()
    for a, b in (("from common import HOME\n", "HOME = %r\n" % ROOT), ("import cars\n", "import cars; cars.FILES = {'Swan Boat': 'swan-boat/swan-boat.blend'}\n"), ("'car-boards.blend'", "'swan-boat-board.blend'"), ("('car-boards', 'car-boards-lods')", "('swan-boat-board', 'swan-boat-board-lods')"), ("if file == 'car-boards'", "if file == 'swan-boat-board'")): assert t.count(a) == 1, (a, t.count(a)); t = t.replace(a, b)
    sys.argv = ['check.py']; exec(compile(t, 'check.py', 'exec'), {'__name__': '__main__', '__file__': os.path.join(BOARDS, 'check.py')})


if __name__ == '__main__': check() if 'check' in sys.argv else main()
