"""The Wheel of Misfortune: a fairground wheel that enjoys cheating you. The car parks on the turntable in front of it.
Twelve fields, a blessing and a curse in turns. The game turns `Wheel`, everything else is in the moves."""
from base import *
C = V((0, 4.4, 5.3)); R = 3.65; N = 12
FIELDS = ['double-jump', 'square-wheels', 'magnet', 'banana', 'lucky', 'hiccups', 'armor', 'ten-tons', 'repair', 'mirrored', 'boost', 'gulls']      # even: blessing, odd: curse. The first one is at the top
FAR = (.80, (0, 12 - .80 * 4.4, -.28))      # from the driver's seat, 12 m away, the whole wheel and the glove fit into the windshield
P = V((0, 3.62, 10.05))      # where the glove's wrist rests


def wheel():
    f = Find('Wheel'); m = kit.Mesh()
    m.lathe((0, 0, 0), Z, [(-.6, 6.5), (-.02, 6.45), (.27, 4.65), (.30, 4.5), (.30, 4.3)], M('navy'), 56, cap=False); m.lathe((0, 0, 0), Z, [(-.02, 6.35), (.045, 6.2), (.06, 6.05), (.04, 6.0)], M('gold'), 56, cap=False); m.sheet([[(x, y, .05) for x in (-1.7, 0, 1.7)] for y in (11.4, 9, 6.2)], M('red'), .5); f.add('Base', m)
    m = kit.Mesh(); m.lathe((0, 0, .24), Z, [(0, 4.5), (.06, 4.5), (.075, 4.42)], M('gold'), 56)
    for i in range(16): a, b = tau * i / 16, tau * (i + 1) / 16; m.sheet([[V((q * cos(t), q * sin(t), .335)) for t in np.linspace(a, b, 5)] for q in (4.3, 2.9, 1.2)][::-1], M(('cream', 'red')[i % 2]), .02)
    m.lathe((0, 0, .31), Z, [(0, 1.25), (.03, 1.22)], M('yellow'), 32); f.add('Turntable', m, (0, 0, .24), 'Base')
    for k in (0, 1): m = kit.Mesh(); bulbs(m, [(5.55 * cos(a), 5.55 * sin(a), .155) for i, a in enumerate(np.arange(40) * tau / 40) if i % 2 == k and not (pi * .30 < a < pi * .70)] + [(s * 1.9, y, .10) for i, y in enumerate(np.arange(7, 11.2, .7)) for s in (1, -1) if (i + (s > 0)) % 2 == k], .11); f.add('Bulbs_' + 'AB'[k], m, (0, 0, 0), 'Base')
    m = kit.Mesh(); m.box((0, 5.5, .62), (3.3, .95, .68), M('teal'), .12); m.box((0, 4.53, .72), (2.9, .04, .42), label('name', 'cream', (0, 4.50, .72), X, Z, 5.7, .80), .05); m.box((0, 5.5, 1.33), (3.45, 1.1, .08), M('red'), .05)
    for s in (1, -1):
        m.tube([(s * 2.5, 5.6, 1.2), (s * .45, 5.2, 5.3)], (.26, .26), M('yellow'), 12); m.tube(curve([(s * 3.75, 5.6, -.4), (s * 3.95, 5.55, 2.6), (s * 4.13, 5.35, 5.3)], 4), .20, M('red'), 12); m.ball((s * 3.75, 5.6, .18), .40, M('gold'), 14, 8); m.lathe((s * 3.95, 5.55, 2.5), Z, [(-.12, .25), (0, .30), (.12, .25)], M('gold'), 14)
    m.lathe((0, 4.8, 5.3), Y, [(-.2, .55), (.75, .55), (.85, .42)], M('navy'), 24); m.tube([(4.13 * sin(t), 5.28, 5.3 + 4.13 * cos(t)) for t in np.linspace(-pi * .56, pi * .56, 31)], (.21, .28), M('red'), 12)
    m.box((0, 5.25, 9.55), (.62, .34, .30), M('navy'), .08); m.tube([(0, 5.25, 9.8), (0, 5.05, 11.6)], .16, M('gold'), 12); m.ball((0, 5.05, 11.65), .30, M('gold'), 14, 8); f.add('Stand', m)
    for k in (0, 1): m = kit.Mesh(); bulbs(m, [(4.13 * sin(t), 4.95, 5.3 + 4.13 * cos(t)) for i, t in enumerate(np.linspace(-pi * .56, pi * .56, 26)) if i % 2 == k], .13); f.add('Arch_' + 'AB'[k], m, (0, 0, 0), 'Stand')
    m = kit.Mesh(); m.lathe(C, Y, [(.0, R + .02), (.26, R + .02), (.30, R - .2)], M('navy'), 60); m.lathe(C, Y, [(-.14, R + .02), (-.14, R + .24), (.26, R + .24), (.26, R + .02)], M('gold'), 60, closed=True)
    for i in range(N):
        a, b = tau * (i - .5) / N, tau * (i + .5) / N; good = i % 2 == 0; k = ('teal', 'green', 'yellow')[i // 2 % 3] if good else ('red', 'ink', 'orange')[i // 2 % 3]
        m.sheet([[C + V((q * sin(t), -.04, q * cos(t))) for t in np.linspace(a, b, 6)] for q in (.9, 2.2, R)], M(k), .04); m.tube([C + V((q * sin(b), -.09, q * cos(b))) for q in (1.0, R)], .035, M('gold'), 6)
        p = C + V(((R + .02) * sin(b), -.14, (R + .02) * cos(b))); m.lathe(p + Y * .1, -Y, [(0, .085), (.36, .065)], M('chrome'), 10); m.ball(p - Y * .28, .115, M('chrome'), 10, 6)
        d = V((sin(tau * i / N), 0, cos(tau * i / N))); c = C + d * 2.62 - Y * .08; r_ = V((cos(tau * i / N), 0, -sin(tau * i / N))); m.lathe(c, -Y, [(0, .66), (.05, .64)], label('field-' + FIELDS[i], 'cream', c - Y * .05, r_, d, 1.2, 1.2), 28)
    f.add('Wheel', m, C, 'Stand')
    # the face in the middle does not turn with it
    c = C - Y * .15; skin = 'skin'; face = solid('fa', [('+', ell(c + V((0, 0, .10)), (1.06, .48, 1.0)), 0), ('+', ell(c + V((0, -.50, -.06)), (.25, .30, .22)), .05), ('+', ell(c + V((.60, -.28, -.16)), (.28, .22, .25)), .08), ('+', ell(c + V((-.60, -.28, -.16)), (.28, .22, .25)), .08), ('-', ell(c + V((0, -.50, -.62)), (.66, .55, .30)), .04)], 5200, M(skin), .045); m = kit.Mesh()
    for s in (1, -1):
        m.tube(curve([c + V(q) for q in ((0, -.74, -.24), (s * .32, -.72, -.22), (s * .68, -.58, -.18), (s * .98, -.46, .06), (s * 1.02, -.46, .30), (s * .84, -.50, .34))], 4), [k * .001 for k in (80, 105, 122, 134, 140, 138, 130, 120, 108, 96, 84, 72, 61, 50, 41, 32, 24, 17, 12, 8, 4)], M('ink'), 10); eye(m, c + V((s * .36, -.33, .36)), .25, (s * .08, -1, -.08), 'green', .60); m.ball(c + V((s * .62, -.46, -.10)), (.14, .05, .10), M('pink'), 12, 6, rz(s * 24))
    m.ball(c + V((0, -.14, -.48)), (.70, .16, .34), M('velvetd'), 16, 8); m.sheet([[c + V((.60 * x, -.50 + .16 * x * x, z + .08 * x * x)) for x in np.linspace(-1, 1, 13)] for z in (-.33, -.46)], M('white'), .06); m.box(c + V((.26, -.515, -.40)), (.045, .035, .066), M('gold'), .01); f.add('Face', [face, m], C, 'Stand')
    m = kit.Mesh(); jaw = solid('j', [('+', ell(c + V((0, -.20, -.62)), (.72, .36, .40)), 0), ('+', ell(c + V((0, -.42, -.84)), (.26, .20, .18)), .08), ('-', ell(c + V((0, -.24, -.42)), (.60, .32, .30)), .03)], 1600, M(skin), .04); m.ball(c + V((0, -.34, -.60)), (.32, .20, .06), M('pink'), 14, 6); f.add('Jaw', [jaw, m], c + V((0, .05, -.38)), 'Face')
    for s, n in ((1, 'L'), (-1, 'R')): m = kit.Mesh(); lid(m, c + V((s * .36, -.33, .36)), .25, M(skin), .52, s * 14); f.add('Lid_' + n, m, c + V((s * .36, -.33, .36)), 'Face'); m = kit.Mesh(); m.tube(curve([c + V((s * .10, -.60, .62)), c + V((s * .36, -.62, .74)), c + V((s * .66, -.46, .82)), c + V((s * .78, -.36, .76))], 3), [.05, .07, .082, .088, .085, .078, .066, .05, .034, .012], M('ink'), 9, Z); f.add('Brow_' + n, m, c + V((s * .38, -.55, .72)), 'Face')
    m = kit.Mesh(); p = c + V((0, -.05, .98)); m.lathe((0, 0, 0), Z, [(0, .95), (.02, 1.0), (.07, 1.0), (.10, .92)], M('ink'), 32); m.lathe((0, 0, .08), Z, [(0, .58), (.80, .68), (.85, .64)], M('ink'), 32); m.lathe((0, 0, .10), Z, [(0, .60), (.20, .625)], M('red'), 32, cap=False); m.box((.30, -.62, .20), (.20, .02, .13), M('cream'), .02, rz(26)); o = m.build('hat'); o.data.transform(Matrix.Translation(p) @ ry(9).to_4x4()); f.add('Hat', o, p, 'Face')
    # the pointer is his own white glove, on an arm that comes over the top. As big as a car door, so nobody can miss what it does
    m = kit.Mesh(); m.tube(curve([(0, 5.05, 11.6), (0, 4.6, 12.3), (0, 3.9, 12.2), (0, 3.62, 11.4)], 4), [.26, .27, .28, .29, .30, .31, .32, .33, .34, .35, .36, .37, .38], M('ink'), 14); f.add('Sleeve', m, (0, 5.05, 11.6), 'Stand')
    m = kit.Mesh(); m.lathe(P + Z * .30, Z, [(0, .36), (.0, .44), (.16, .46), (.18, .36)], M('white'), 20); m.lathe(P + Z * .46, Z, [(0, .34), (.60, .34), (1.2, .33)], M('ink'), 16); m.lathe(P + Z * .44, Z, [(0, .37), (.12, .38)], M('gold'), 18); m.ball(P, (.56, .32, .46), M('white'), 18, 11); [m.tube([P + V((x, -.29, .20)), P + V((x * 1.1, -.335, -.10))], (.028, .02), M('grey'), 6) for x in (-.2, 0, .2)]
    m.ball(P + V((.18, -.02, -.34)), .165, M('white'), 12, 8); m.tube(curve([P + V((.40, -.05, .20)), P + V((.66, -.12, .06)), P + V((.74, -.16, -.20))], 3), [.17, .18, .18, .17, .16, .15, .13], M('white'), 11); m.ball(P + V((.745, -.165, -.23)), .13, M('white'), 10, 7)
    [m.tube(curve([P + V((x, -.10, -.26)), P + V((x * 1.02, -.34, -.44)), P + V((x, -.46, -.20)), P + V((x * .98, -.36, .0))], 3), [.155, .16, .16, .16, .16, .155, .15, .145, .13, .11], M('white'), 11) for x in (-.33, -.05)]; f.add('Glove', m, P + Z * 1.35, 'Sleeve')
    m = kit.Mesh(); m.tube([P + V((.19, -.02, -.36)), P + V((.17, -.03, -.62))], [.16, .15], M('white'), 11); m.ball(P + V((.17, -.03, -.62)), .152, M('white'), 11, 7); m.tube([P + V((.17, -.03, -.62)), P + V((.10, -.03, -.98))], [.148, .125], M('white'), 11); m.ball(P + V((.10, -.03, -.98)), .127, M('white'), 11, 7); f.add('Finger', m, P + V((.18, -.02, -.34)), 'Glove')
    f.shift('Stand', FAR[0], FAR[1]); return f


STEP_ = 360 / N
def look(x, y): return dict(rot=(-y, 0, x))
def idle(t): b = blink(t, 1.6, 4.1); return dict(Face=(1.5 * S(t, 3), 2 * S(t, 6), K(t % 6, (.5, 0), (1, 14), (2.6, 14), (3.4, -14), (5, -14), (5.6, 0))), Lid_L=(b, 0, 0), Lid_R=(b, 0, 0), Glove=(2 * S(t, 3), 3 * S(t, 6), 0), Finger=(0, 5 * S(t, 1.5), 0), Hat=(1.5 * S(t, 3, .2), 0, 0), Brow_L=dict(move=(0, 0, .03 * max(0, S(t, 6)))), Jaw=(0, 0, 0))
def blink(t, *at): return max([0] + [max(0, 1 - abs(t - a) / .10) for a in at]) * 55
def invite(t):      # come closer
    w = S(t, .8); return dict(Face=(4 * S(t, 1.6), 5 * w, 0), Jaw=(9 + 5 * w, 0, 0), Lid_L=(-14, 0, 0), Lid_R=(-14, 0, 0), Brow_L=dict(move=(0, 0, .10 + .03 * w)), Brow_R=dict(move=(0, 0, .10 - .03 * w)), Hat=dict(rot=(0, 0, 0), move=(0, 0, .22 * abs(w))), Glove=(-26 + 8 * w, 0, 0), Finger=(-42 + 40 * w, 0, 0), Turntable=(0, 0, 0))
def spin(t):      # while the wheel turns. The finger rattles over the pegs
    r = abs(sin(t / 1 * tau * 6)); return dict(Finger=(0, 26 * r, 0), Glove=(0, 4 * r, 0), Face=(0, 3 * S(t, .5), 0), Jaw=(5, 0, 0), Lid_L=(-20, 0, 0), Lid_R=(-20, 0, 0), Brow_L=dict(move=(0, 0, .07)), Brow_R=dict(move=(0, 0, .07)))
def cheat(t):      # 3 s. The wheel has stopped. He looks at the sky and whistles, and the glove shoves it one field further
    away = K(t, (.35, 0), (.7, 1), (2.45, 1), (2.8, 0)); reach = K(t, (.5, 0), (.95, 1), (1.12, 1), (1.62, 1), (2.0, 0)); push = K(t, (1.12, 0), (1.55, 1), (3, 1)); hand = K(t, (.5, 0), (.95, -17), (1.12, -20), (1.55, 24), (1.75, 28), (2.2, 0)); peek = K(t, (0, 0), (.15, 1), (.3, 0))
    return dict(Wheel=(0, -STEP_ * push, 0), Face=(-16 * away, 12 * away, 34 * away - 16 * peek), Jaw=(4 * away, 0, 0), Lid_L=(-10 * away, 0, 0), Lid_R=(-10 * away, 0, 0), Brow_L=dict(move=(0, 0, .13 * away)), Brow_R=dict(move=(0, 0, .13 * away)), Hat=(0, 5 * S(t, .6) * away, 0), Sleeve=(5 * reach, hand * .55, 0), Glove=dict(rot=(8 * reach, hand * .75, 0), move=(0, 0, -.30 * reach), size=1.18 + .45 * reach), Finger=dict(rot=(K(t, (.5, 0), (.9, -24), (1.1, 12), (1.6, 12), (2, 0)), 0, 0), size=1.18 + .45 * reach))
def curse(t):      # he laughs, and the hat hops
    q = abs(S(t, .34)); a = K(t, (0, 0), (.15, 1), (2.6, 1), (3.0, 0)); return dict(Face=(-12 * a - 5 * q * a, 4 * S(t, .68) * a, 0), Jaw=(a * (16 + 14 * q), 0, 0), Lid_L=(30 * a, 0, 0), Lid_R=(30 * a, 0, 0), Brow_L=dict(move=(0, 0, .12 * a)), Brow_R=dict(move=(0, 0, .12 * a)), Hat=dict(rot=(6 * S(t, .68) * a, 0, 0), move=(0, 0, .34 * q * a)), Glove=(-30 * a, 10 * S(t, .34) * a, 0), Finger=(-16 * a, 0, 0))
def blessing(t):      # he hates it when you win
    a = K(t, (0, 0), (.3, 1), (2.6, 1), (3.0, 0)); return dict(Face=(14 * a, 0, K(t, (.9, 0), (1.3, -22), (2.4, -22), (2.8, 0))), Jaw=(K(t, (0, 0), (.12, 22), (.7, 20), (1.0, 0)), 0, 0), Lid_L=(18 * a, 0, 0), Lid_R=(18 * a, 0, 0), Brow_L=dict(rot=(0, -22 * a, 0), move=(0, 0, -.10 * a)), Brow_R=dict(rot=(0, 22 * a, 0), move=(0, 0, -.10 * a)), Hat=dict(rot=(K(t, (.2, 0), (.6, 17), (2.6, 17), (3, 0)), 0, 0)), Glove=(0, 7 * shake(t, .2, 3, 1.4), 0), Finger=(0, 0, 0))
CLIPS = {'Wheel': dict(Idle=Clip(6, idle, True, 'Waits for a victim'), Invite=Clip(1.6, invite, True, 'A car is within 40 m: come closer'), Spin=Clip(1, spin, True, 'While the game turns Wheel. The finger rattles over the pegs'), Cheat=Clip(3, cheat, False, 'The wheel has stopped. He whistles, and the glove shoves it one field further, from 1.12 to 1.55 s'), Curse=Clip(3, curse, False, 'He laughs, the hat hops'), Blessing=Clip(3, blessing, False, 'He sulks'))}
FINDS = dict(Wheel=wheel)
