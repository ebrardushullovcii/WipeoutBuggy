"""Stands the finished tower in any mix and any moment of a move, from parts.json and moves.json alone. This is all the game has to do too."""
import json
import os

from mathutils import Matrix, Quaternion, Vector as V

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = json.load(open(HOME + '/parts.json'))
M = json.load(open(HOME + '/moves.json'))['moves']


def key(keys, t):
    """A value between two keys. Turns go the short way."""
    if t <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            f = (t - a[0]) / (b[0] - a[0])
            return list(Quaternion(a[1:]).slerp(Quaternion(b[1:]), f)) if len(a) == 5 else [x + (y - x) * f for x, y in zip(a[1:], b[1:])]
    return keys[-1][1:]


def shown(scenic, rush, move=None):
    out = list(J['visible']['%d,%d' % (scenic, rush)])
    if move in ('Explain', 'Hail'): out.append('NB_Mouth_Talk')
    if move and move.startswith('KnockedOut'): out.append('NB_KO_Sign')
    return out


def matrices(scenic=0, rush=0, move=None, t=0., big=None, parts=None):
    """{part: matrix} for everything that shows. big: where the big arrow points, in degrees from +X."""
    P, k, done = parts or J['parts'], M[move]['parts'] if move else {}, {}

    def world(n):
        if n not in done:
            p, q = P[n], k.get(n, {})
            at, turn = V(key(q['position'], t) if 'position' in q else p['position']), Quaternion(key(q['rotation_wxyz'], t) if 'rotation_wxyz' in q else p['rotation_wxyz'])
            size = V(key(q['scale'], t) if 'scale' in q else (1, 1, 1))
            if n in J['lift']['parts'] and rush == 6: at.z += J['lift']['metres']
            if n == 'NB_Big' and big is not None: turn = Quaternion((0, 0, 1), big * 3.14159265 / 180) @ turn
            m = Matrix.LocRotScale(at, turn, size)
            done[n] = world(p['parent']) @ m if p['parent'] else m
        return done[n]
    return {n: world(n) for n in shown(scenic, rush, move)} if parts is None else {n: world(n) for n in P}
