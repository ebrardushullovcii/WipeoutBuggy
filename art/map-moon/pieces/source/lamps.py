"""The three lamps on the rim of the moon's gravity lever: LOW is asleep, HIGH is wide awake and WHY panics. Four meshes in the hub's space, like Lever arm: x to the right, z up, the front is -Y.

Lever lamps holds all three with the light off. Lever lit low, high and why are the same lamps switched on, a little bigger, so that they simply cover the dark ones. Made with the tools of map-moon/look/pieces.py."""
import sys
from math import *
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'look'))
import pieces as P
from pieces import Piece, Shape, V, ball, box, copies, lathe, loft, mix, move, rgb, rod, smooth, tube, turn
from paint import INK, RED, TEAL, WHITE
GOLD, NIGHT, STEEL, DARK = 'ffc93a', P.NIGHT, P.STEEL, P.STEEL_DARK
TURN = dict(low=-71, high=-10, why=61)          # as Settings in MoonTrick.cpp
SIZE = dict(low=1.7, high=1.9, why=2.5)         # how wide the glass is, from its middle
RIM, BACK = 10.4, 2.25                         # where the dial's rim ends, and how far behind the arm its middle is
COLD = dict(low=('1c6f78', '2f9aa0'), high=('8a5a1c', 'b98432'), why=('7a1f24', 'a83236'))
WARM = dict(low=('27cdbd', 'a9fff0'), high=('ffb01f', 'fff0a0'), why=('ff3326', 'ff9a78'))


def dome(r, high, n, dark, light, grow=1.):
    """The glass, from its flat foot to its round top, lighter where it's thick."""
    k = np.linspace(0, 1, 9); out = [(r * .86 * grow, 0.)] + [(r * grow * (1 if a < .45 else sqrt(max(0, 1 - ((a - .45) / .55) ** 2))), a * high * grow) for a in k[1:-1]] + [(.08, high * grow)]
    s = lathe([(a, z, WHITE) for a, z in out], n); t = np.clip(s.v[:, 2] / high, 0, 1); s.c = mix(dark, light, t ** 1.4); return s


def eye(x, z, y, r, look=(0, 0), lid=0., white=WHITE):
    """An eye that sits on the front of the glass. lid: how far it's closed, 1 is asleep."""
    s = Shape()
    if lid >= 1: s.add(tube(smooth([(x - r, y, z + .08 * r), (x - .5 * r, y - .12, z - .32 * r), (x + .5 * r, y - .12, z - .32 * r), (x + r, y, z + .08 * r)], 4), .13 * r + .05, 6).paint(INK)); return s
    s.add(ball((x, y, z), (r, r * .55, r * 1.12), 3).paint(white)); s.add(ball((x + look[0] * r, y - .42 * r, z + look[1] * r), (r * .42, r * .25, r * .5), 2).paint(INK)); s.add(ball((x + look[0] * r - .16 * r, y - .66 * r, z + look[1] * r + .2 * r), r * .13, 1).paint(WHITE))
    return s


def lamp(kind, lit):
    """Stands on z = 0 and looks to the front."""
    r = SIZE[kind]; high = r * dict(low=1.6, high=1.75, why=1.6)[kind]; dark, light = (WARM if lit else COLD)[kind]; g = 1.045 if lit else 1.; foot = .5
    s = Shape()
    if not lit:
        s.add(lathe([(r * .8, -1.1, NIGHT), (r * 1.1, -.12, NIGHT), (r * 1.16, 0, GOLD), (r * 1.2, .3, GOLD), (r * 1.02, foot, GOLD), (r * .9, foot + .02, NIGHT)], 20)); s.add(copies(ball((r * 1.1, 0, .34), .13, 1).paint(DARK), 8))
    s.add(move(dome(r, high, 20, dark, light, g), 0, 0, foot)); y = -r * .93 * g; e = foot + high * .5
    if kind == 'low':                               # sleeps, also when it's its turn: then one eye opens a little
        for q in (-1, 1): s.add(eye(q * r * .56, e, y * .86, r * .33, (0, -.25), 1 if not lit or q < 0 else .4))
        if lit: s.add(turn(ball((r * .56, y * .86 - .02, e + r * .2), (r * .37, r * .25, r * .24), 2).paint('1aa595'), 'Y', 8, (r * .56, 0, e)))
        s.add(ball((0, y * .98, e - r * .5), (r * .13, r * .1, r * .16), 2).paint('0d4e55'))
    if kind == 'high':
        for q in (-1, 1): s.add(eye(q * r * .56, e + .1, y * .86, r * .4, (.12 if lit else 0, .18), 0 if lit else 1)); lit and s.add(turn(box((q * r * .56, y * .98, e + r * .78), (r * .56, .16, r * .15), '7a3d10', .05), 'Y', q * -14, (q * r * .56, 0, e + r * .7)))
    if kind == 'why':
        for q in (-1, 1): s.add(eye(q * r * .5, e + .12, y * .84, r * (.46 if q > 0 else .38), (-.12 * q, .1 * q), 0 if lit else 1))
        if lit: s.add(ball((0, y * .97, e - r * .66), (r * .42, r * .13, r * .22), 3).paint('6d0f1c')); s.add(*[box((k * r * .14, y * 1.02 - .04, e - r * .56), (r * .12, .12, r * .13), WHITE, .03) for k in (-2, -1, 0, 1, 2)])
        else: s.add(tube(smooth([(-r * .4, y * .98, e - r * .6), (-r * .13, y * 1.02, e - r * .7), (r * .13, y * 1.02, e - r * .55), (r * .4, y * .98, e - r * .66)], 4), .07, 6).paint('4a0f16'))
    if not lit:                                     # what's outside the glass: the cage, and on WHY the damage
        ring = lambda z, k, w=.09: tube([(cos(tau * i / 24) * k, sin(tau * i / 24) * k, z) for i in range(25)], w, 6).paint(STEEL)
        if kind == 'low':                           # a nightcap
            s.add(tube(smooth([(0, 0, foot + high * .93), (.15 * r, 0, foot + high * 1.14), (.55 * r, -.1, foot + high * 1.3), (1.05 * r, -.15, foot + high * 1.16)], 5), [r * a for a in np.linspace(.74, .1, len(smooth([(0, 0, 0), (0, 0, 1), (0, 0, 2), (0, 0, 3)], 5)))], 14).paint('4a63c8')); s.add(ball((1.12 * r, -.17, foot + high * 1.12), r * .2, 2).paint(WHITE)); s.add(ring(foot + high * .9, r * .74, r * .14).paint(WHITE))
        if kind == 'high':
            for a in (35, 145, 215, 325): s.add(turn(tube(smooth([(r * 1.12, 0, foot - .1), (r * 1.14, 0, foot + high * .55), (r * .82, 0, foot + high * .98), (0, 0, foot + high * 1.08)], 4), .085, 6).paint(STEEL), 'Z', a))
            s.add(ball((0, 0, foot + high * 1.1), .2, 2).paint(GOLD))
        if kind == 'why':
            for a, d in ((28, 0), (152, .35), (208, 0), (270 - 180, 0), (332, 0)):
                s.add(turn(tube(smooth([(r * 1.13, 0, foot - .1), (r * (1.16 + d), 0, foot + high * .5), (r * (.8 + d * .3), 0, foot + high * .98), (0, 0, foot + high * 1.08)], 4), .11, 6).paint(STEEL), 'Z', a))
            s.add(ring(foot + high * .97, r * .8, .1)); t = foot + high * 1.05
            s.add(rod((0, 0, t), (.12, 0, t + .55), .09, STEEL, 6), ball((.13, 0, t + .7), .24, 2).paint(GOLD))
            strip = lambda deg: turn(box((r * .3, -r * .72, foot + high * .84), (r * .74, .12, r * .22), 'f3c9a0', .05), 'Y', deg, (r * .3, 0, foot + high * .84)); s.add(*[turn(k, 'X', -38, (0, -r * .72, foot + high * .84)) for k in (strip(40), strip(-40))])
    return s


def place(s, kind): return turn(move(s, 0, BACK + max(0, SIZE[kind] - 1.7) * .8, RIM), 'Y', TURN[kind])


def meshes(glow):
    """name: mesh. What shines has a paint of its own."""
    all_ = Piece('Lever lamps')
    for k in TURN: all_.add(place(P.dirt(lamp(k, False), .8, '1a1030', .4), k))
    out = {'Lever lamps': all_.mesh()}
    for k in TURN: p = Piece('Lever lit ' + k); p.add(place(lamp(k, True), k), mat=glow()); out[p.name] = p.mesh()
    return out


def twin():
    """The dial again for the back of the post, cut out of the lever: everything that lies in front of the post. And its arm. Both in the hub's space, so MoonTrick.cpp turns them round together with the lamps."""
    import bmesh, bpy
    me = P.lever().copy(); me.name = 'Lever back dial'; b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); seen, out = set(), []
    for v in b.verts:
        if v in seen: continue
        part, todo = [], [v]; seen.add(v)
        while todo:
            a = todo.pop(); part.append(a)
            for e in a.link_edges:
                o = e.other_vert(a)
                if o not in seen: seen.add(o); todo.append(o)
        if max(q.co.y for q in part) > -1.1 or min(q.co.z for q in part) < 5: out += part
    bmesh.ops.delete(b, geom=out, context='VERTS'); bmesh.ops.translate(b, vec=-V(P.HUB), verts=b.verts); b.to_mesh(me); b.free()
    arm = P.lever_arm().copy(); arm.name = 'Lever back arm'; return {'Lever back dial': me, 'Lever back arm': arm}
