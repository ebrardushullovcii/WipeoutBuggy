"""PRINCESS and JOANIE's clips, 30 fps, all in place. blender -b -P shark_anim.py -- raw|final
She swims SINK metres deep in the sand. In every clip the ground stays at z = 0."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tools import *
from anim import Track, rot, ease, bump, use, over
from shark import BONES, SEAT, E
SINK = -.4; ex = math.exp; JAW = 7


def fk(P):
    """P: bone -> (rotation, offset, scale) on top of its parent."""
    w = {}
    for n, (h, t, par) in BONES.items(): q = P.get(n, ()); w[n] = (w[par] if par else Matrix()) @ about(h, q[0] if len(q) > 0 else None, q[1] if len(q) > 1 else (0, 0, 0), q[2] if len(q) > 2 else 1)
    return w


def base(t, amp=1., v=1.):
    """The shark's own swimming: t is the phase, amp how hard she works."""
    s = lambda k, p: amp * k * sin(t + p); P = {}
    P['body'] = (rot(s(4.5, 0), s(3, 1.2), s(4, .3)), V((s(.12, .4), 0, SINK + s(.32, -.9)))); P['neck'] = (rot(s(3, -.9), 0, s(-3, 0)),); P['head'] = (rot(s(4, -1.5), s(2, .6), s(-4, -.4)),); P['jaw'] = (rot(JAW + 3 * sin(t * 1 - .6)),)
    P['tail1'] = (rot(s(3, -1), 0, s(11, -.6)),); P['tail2'] = (rot(s(4, -1.6), 0, s(17, -1.5)),); P['tail3'] = (rot(s(5, -2.2), 0, s(22, -2.4)),); P['ponytail'] = (rot(s(13, -2.6), 0, s(26, -3.2)),)
    for n, k in (('L', 1), ('R', -1)):
        P['pect_' + n] = (rot(0, -k * s(17, -.4), -k * s(15, 1.0)),); P['sock_' + n] = (rot(0, -k * s(20, -1.4), 0),); P['ear_' + n] = (rot(s(9, -1.9) - 4, k * s(8, -2.2), 0),); P['lid_' + n] = (rot(-30),); P['brow_' + n] = (rot(0, k * 9, 0), V((0, 0, -.06))); P['eye_' + n] = (rot(6, 0, 0),)
    P['mane1'] = (rot(s(9, -2), s(5, 0), 0),); P['mane2'] = (rot(s(11, -1.4), s(6, .5), 0),); P['dizzy'] = (None, (0, 0, 0), .001); P['loose'] = (None, (0, 0, -30), .001); return P


def rider(P, t, amp=1., wave=0.):
    """Joanie rides it out like a rodeo champion: her seat leaves the saddle, one arm high, hat a beat behind."""
    s = lambda k, p: amp * k * sin(t + p); up = max(0, sin(t - 1.2)) * amp; P['r_hips'] = (rot(s(-9, 0), s(5, 1), 0), V((0, 0, .2 * up))); P['r_chest'] = (rot(s(11, -.5) + 3, s(-8, 1), 0),); P['r_head'] = (rot(s(-9, -.9) - 3, s(6, .4), 5 * wave),); P['r_hat'] = (rot(s(6, -1.8), 0, 0), V((0, 0, .13 * max(0, sin(t - 2)) * amp)))
    P['r_arm_L'] = (rot(0, s(16, -.6) - 14 * wave, 0),); P['r_fore_L'] = (rot(0, s(26, -1.4) + 6, 0),); P['r_arm_R'] = (rot(s(9, -.3), 0, 0),); P['r_fore_R'] = (rot(s(12, -.8), 0, 0),)
    for n, k in (('L', 1), ('R', -1)): P['r_leg_' + n] = (rot(0, -k * (s(12, -1.4) + 9 * up), 0),); P['r_shin_' + n] = (rot(0, -k * (s(20, -2.2) + 8), 0),); P['r_puff_' + n] = (rot(0, -k * s(14, -1.9), 0), V((0, 0, s(.05, -1.9))))
    return P


def add(P, n, R=None, off=(0, 0, 0), sc=None):
    q = P.get(n, ()); R0 = q[0] if len(q) > 0 and q[0] is not None else rot(); o0 = V(q[1]) if len(q) > 1 else V(); P[n] = ((R if R is not None else rot()) @ R0, o0 + V(off), sc if sc is not None else (q[2] if len(q) > 2 else 1)); return P


def both(P, n, fn):
    for t, k in (('L', 1), ('R', -1)): add(P, n + '_' + t, *fn(k))


def swim(f): t = tau * f / 40; return rider(base(t), t)


def dive(f):
    k = Track(pit=[(0, 0), (9, -20, 'out'), (15, 0, 'in'), (24, 52), (36, 64)], z=[(0, 0), (9, 1.5, 'out'), (16, .4, 'in'), (36, -15, 'in')], y=[(9, 0), (22, -2.6), (36, -3.4)], tl=[(6, 0), (14, 14), (24, -34, 'out'), (31, 22), (36, 10)], jaw=[(0, 0), (8, 22), (15, -5, 'in')], lid=[(8, 0), (14, 46)], pec=[(0, 0), (9, 34), (17, -46, 'in'), (36, -60)], hat=[(3, 0), (11, 1)], lean=[(0, 0), (9, 14), (17, -30), (36, -36)])
    a = 1 - ease(f / 14); P = rider(base(tau * f / 40, a), tau * f / 40, a); add(P, 'body', rot(k('pit', f)), (0, k('y', f), k('z', f))); add(P, 'neck', rot(k('pit', f - 2) * .12)); add(P, 'head', rot(k('pit', f - 1) * .12)); add(P, 'jaw', rot(k('jaw', f)))
    for i, n in enumerate(('tail1', 'tail2', 'tail3', 'ponytail')): add(P, n, rot(k('tl', f - 1.5 * i) * (.7, .9, 1.1, 1.4)[i]))
    both(P, 'lid', lambda s: (rot(k('lid', f)),)); both(P, 'pect', lambda s: (rot(0, -s * k('pec', f), 0),)); add(P, 'r_chest', rot(k('lean', f))); add(P, 'r_head', rot(-k('lean', f) * .5))
    h = k('hat', f); add(P, 'r_arm_L', rot(0, -34 * h, 0)); add(P, 'r_fore_L', rot(0, -78 * h, 0)); both(P, 'r_leg', lambda s: (rot(0, -s * 26 * bump(f, 12, 34), 0),)); return P       # hand on the hat, like any lady


def out_of_the_sand(f, k, full=False):
    """Shared by the entrance and the attack from below: k gives pitch, height, jaw and so on."""
    a = k('a', f); t = tau * f / 40; P = rider(base(t, a), t, a); add(P, 'body', rot(k('pit', f), 0, k('roll', f)), (0, k('y', f), k('z', f))); add(P, 'neck', rot(k('nk', f))); add(P, 'head', rot(k('nk', f - 1) * 1.1)); add(P, 'jaw', rot(k('jaw', f)))
    for i, n in enumerate(('tail1', 'tail2', 'tail3', 'ponytail')): add(P, n, rot(k('tl', f - 2 * i) * (.7, .9, 1.1, 1.5)[i]))
    both(P, 'pect', lambda s: (rot(0, -s * k('pec', f), s * k('paw', f) * sin(f * .75 + (0 if s > 0 else pi))),)); both(P, 'sock', lambda s: (rot(0, -s * k('pec', f - 3) * .4, 0),)); both(P, 'lid', lambda s: (rot(k('lid', f)),)); both(P, 'brow', lambda s: (rot(0, s * k('brow', f), 0), (0, 0, k('bz', f)))); both(P, 'ear', lambda s: (rot(-k('fl', f)),)); add(P, 'mane1', rot(-k('fl', f))); add(P, 'mane2', rot(-k('fl', f - 1)))
    fly = k('fly', f); add(P, 'r_hips', rot(k('rp', f)), (0, 0, fly)); add(P, 'r_chest', rot(k('rc', f))); add(P, 'r_hat', rot(), (0, 0, .5 * k('fly', f - 3))); both(P, 'r_leg', lambda s: (rot(0, -s * 22 * min(1, fly), 0),)); both(P, 'r_shin', lambda s: (rot(0, -s * 38 * min(1, fly), 0),)); add(P, 'r_arm_L', rot(0, -26 * min(1, fly) - k('cheer', f) * (16 + 14 * sin(f * .8)), 0)); add(P, 'r_fore_L', rot(0, -k('cheer', f) * 18 * sin(f * .8 - .8), 0)); return P


POP = Track(a=[(56, 0), (72, 1)], pit=[(0, -84), (40, -84), (47, -70), (55, 9, 'in'), (59, -5, 'out'), (66, 0)], z=[(0, -17), (30, -14, 'l'), (38, 4.4, 'out'), (45, 4.8), (55, .05, 'in'), (58, .55, 'out'), (63, -.12), (70, 0)], y=[(0, 0), (45, 0), (56, -1.2), (72, 0)], roll=[(30, -26), (44, 16), (56, 0)], nk=[(30, -10), (38, 7), (46, -8), (55, 9, 'in'), (62, 0)], jaw=[(29, 6), (34, 48, 'out'), (37, 48), (39, -6, 'in'), (44, 4), (52, 30), (56, -5, 'in'), (62, 0)], tl=[(30, 0), (40, 16), (50, -20), (57, 26, 'in'), (64, -7), (72, 0)],
            pec=[(30, -55), (39, 48, 'out'), (50, 30), (56, -20, 'in'), (62, 10), (70, 0)], paw=[(34, 0), (40, 24), (48, 24), (54, 0)], lid=[(30, 30), (33, -16), (52, -10), (56, 40, 'in'), (60, 0)], brow=[(30, 16), (56, 16), (66, 0)], bz=[(0, 0)], fl=[(30, 55), (39, -10), (47, 20), (53, 45), (58, -30, 'in'), (66, 8), (72, 0)], fly=[(36, 0), (43, 1.5, 'out'), (52, 1.9), (59, 0, 'in')], rp=[(30, 20), (40, -16), (52, 34), (60, 0)], rc=[(30, 30), (40, -14), (52, -20), (60, 22, 'in'), (66, 0)], cheer=[(60, 0), (64, 1), (72, 0)])
def pop(f): return out_of_the_sand(f, POP)


ENT = Track(a=[(100, 0), (110, 1)], pit=[(0, -80), (20, -80), (34, -38), (46, 34, 'in'), (51, -8, 'out'), (58, 0), (66, -44, 'out'), (86, -42), (94, 5, 'in'), (100, 0)], z=[(0, -17), (12, -15, 'l'), (28, 9.5, 'out'), (34, 9.2), (47, -.6, 'in'), (52, .4, 'out'), (58, -.1), (66, 1.9, 'out'), (86, 2.0), (94, -.25, 'in'), (100, 0)], y=[(20, 2.5), (46, -1.5), (60, 0)], roll=[(12, 60), (34, -18), (47, 0)], nk=[(20, 0), (34, 12), (47, -8, 'in'), (66, 16), (86, 15), (95, -4), (102, 0)], jaw=[(12, 10), (20, 34), (40, 20), (47, -5, 'in'), (60, 0), (68, 40, 'out'), (84, 36), (92, -5, 'in'), (98, 0)], tl=[(14, -20), (28, 18), (40, -30), (49, 24, 'in'), (60, 0), (70, -10), (94, 6), (102, 0)],
            pec=[(14, -50), (28, 45), (47, -25, 'in'), (56, 0), (66, 34), (86, 34), (94, -20, 'in'), (102, 0)], paw=[(60, 0), (67, 42), (86, 42), (93, 0)], lid=[(12, 0), (44, -14), (48, 44, 'in'), (55, 0), (66, -18), (88, -16), (95, 0)], brow=[(0, 8), (60, 8), (68, 20), (90, 14), (102, 0)], bz=[(0, 0)], fl=[(12, 60), (28, -25), (44, 50), (50, -30, 'in'), (58, 0), (68, 22), (94, -20), (102, 0)], fly=[(26, 0), (36, 1.6, 'out'), (44, 2.2), (53, 0, 'in')], rp=[(12, 20), (28, -20), (44, 40), (54, 0), (66, 34), (86, 34), (95, 0)], rc=[(12, 20), (30, -20), (46, -20), (55, 20, 'in'), (62, 0)], cheer=[(58, 0), (66, 1), (88, 1), (98, 0)])
def entrance(f): return out_of_the_sand(f, ENT)


BITE = Track(a=[(0, 1), (6, .15), (54, .15), (66, 1)], pit=[(0, 0), (20, -33, 'out'), (26, -36), (31, 13, 'in'), (36, 6), (46, 4), (60, 0)], z=[(0, 0), (20, 1.7, 'out'), (26, 1.9), (31, -.1, 'in'), (36, .2), (60, 0)], y=[(0, 0), (22, 1.6), (26, 1.7), (31, -3.2, 'in'), (46, -2.6), (62, 0)], roll=[(0, 0)], nk=[(0, 0), (22, -13), (27, -15), (31, 11, 'in'), (48, 4), (60, 0)], jaw=[(0, 0), (12, 22), (24, 47), (28, 50), (31, -7, 'in'), (48, -6), (54, 6), (62, 0)], tl=[(0, 0), (22, 12), (32, -22, 'in'), (42, 10), (58, 0)],
             pec=[(0, 0), (22, 44), (27, 46), (31, -30, 'in'), (42, -10), (60, 0)], paw=[(8, 0), (16, 20), (26, 20), (30, 0)], lid=[(0, 0), (22, -18), (30, 0), (32, 46, 'in'), (47, 40), (52, 0)], brow=[(0, 0), (14, 20), (46, 20), (60, 0)], bz=[(0, 0)], fl=[(0, 0), (22, 26), (32, -40, 'in'), (42, 12), (56, 0)], fly=[(28, 0), (34, .9, 'out'), (40, 0, 'in')], rp=[(0, 0), (22, 28), (32, -24, 'in'), (44, 0)], rc=[(0, 0), (22, 6), (32, 24), (44, 0)], cheer=[(8, 0), (14, 1), (28, 1), (34, 0), (48, 0), (54, .8), (64, 0)])
def bite(f):
    P = out_of_the_sand(f, BITE); q = bump(f, 32, 48); sh = 15 * sin((f - 32) * 1.15) * q; add(P, 'neck', rot(0, 0, sh * .5)); add(P, 'head', rot(0, sh * .6, sh)); add(P, 'r_hips', rot(0, -sh * .8, 0)); add(P, 'r_head', rot(0, sh * .8, 0)); return P       # she worries it like a dog with a slipper


def stunned(f):
    t = tau * f / 60; P = rider(base(t, .35), t, .3); s = sin(t); c = cos(t); add(P, 'body', rot(-6, 5 * s, 0), (0, 0, .35)); add(P, 'neck', rot(-3, 6 * c, 6 * s)); add(P, 'head', rot(-1 + 3 * sin(2 * t), 9 * c, 10 * s)); add(P, 'jaw', rot(19 + 5 * sin(2 * t - 1)))
    both(P, 'lid', lambda k: (rot(-14 + 10 * sin(2 * t + k)),)); both(P, 'brow', lambda k: (rot(0, -k * 26, 0), (0, 0, .22))); both(P, 'ear', lambda k: (rot(-24 + 8 * sin(2 * t), k * 22, 0),)); both(P, 'pect', lambda k: (rot(0, k * 12, 0),)); P['dizzy'] = (rot(), (0, 0, 0), 1); P['dizzy'] = (rot(), (0, 0, 0), 1)
    kick = lambda k: max(0, sin(4 * t + (0 if k > 0 else pi))); both(P, 'r_leg', lambda k: (rot(0, -k * 24 * kick(k), 0),)); add(P, 'r_hips', rot(-12), (0, 0, 0)); add(P, 'r_arm_R', rot(-18 * abs(sin(2 * t)) - 6)); add(P, 'r_chest', rot(-10 * abs(sin(2 * t)) - 5)); add(P, 'r_head', rot(16, 0, 12 * s)); add(P, 'r_arm_L', rot(0, 58, 0)); return P


SW = 40         # the damage step changes here, when she hits the sand
def wipeout(f):
    k = Track(a=[(0, 1), (8, .4), (30, .2), (44, 0)], pit=[(0, 0), (13, -52, 'out'), (22, -58), (30, -46), (40, 7, 'in'), (45, -3, 'out'), (51, 2, 'in'), (56, 1)], z=[(0, 0), (13, 3.2, 'out'), (22, 3.7), (30, 3.2), (40, .95, 'in'), (45, 1.35, 'out'), (51, .8, 'in')], roll=[(8, 0), (15, -14), (22, 16), (30, -10), (40, 0)], wob=[(8, 0), (15, 13), (22, -14), (30, 10), (40, 0)], nk=[(0, 0), (13, -16), (30, 8), (40, -8, 'in'), (47, 6), (54, 3)], jaw=[(0, 0), (10, 38), (30, 26), (40, 6, 'in'), (45, 20, 'out'), (52, 11)], tl=[(0, 0), (13, 16), (30, -16), (39, -24), (47, 28, 'out'), (57, -2, 'in'), (61, 5, 'out'), (66, -3, 'in')],
              pec=[(0, 0), (13, 46), (30, 30), (40, 40), (43, -12, 'in'), (52, 0)], paw=[(6, 0), (12, 34), (30, 34), (38, 0)], fly=[(28, 0), (40, 2.0, 'out'), (47, 3.6, 'out'), (60, 0, 'in')], rp=[(0, 0), (13, 30), (30, 30), (44, -10), (60, 0)], settle=[(60, 0), (62, -.12, 'out'), (68, 0)])
    t = tau * f / 40; a = k('a', f); P = rider(base(t, a), t, a); add(P, 'body', rot(k('pit', f), k('wob', f), k('roll', f)), (0, 0, k('z', f))); add(P, 'neck', rot(k('nk', f))); add(P, 'head', rot(k('nk', f - 1), k('wob', f - 3) * .8 + 7 * ease((f - 40) / 8), 0)); add(P, 'jaw', rot(k('jaw', f)))
    for i, n in enumerate(('tail1', 'tail2', 'tail3', 'ponytail')): add(P, n, rot(k('tl', f - 2.2 * i) * (.6, .9, 1.1, 1.5)[i]))
    both(P, 'pect', lambda s: (rot(0, -s * k('pec', f), s * k('paw', f) * sin(f * .8 + (0 if s > 0 else pi))),)); both(P, 'brow', lambda s: (rot(0, -s * 24 * ease(f / 8), 0), (0, 0, .2 * ease(f / 8)))); both(P, 'lid', lambda s: (rot(-16 * ease(f / 8) - (4 if s > 0 else -14) * ease((f - 40) / 6)),)); fl = -30 * bump(f, 38, 48); add(P, 'mane2', rot(fl)); 
    if f < SW: P['dizzy'] = (rot(), (0, 0, 0), 1) if f > 12 else (None, (0, 0, 0), .001)
    # Joanie: thrown up, lands, catches the ears, thinks, understands, faints
    j = Track(look=[(64, 0), (74, 1), (88, 1), (94, 0)], shark=[(88, 0), (95, 1), (106, 1), (110, 0)], again=[(106, 0), (111, 1), (118, 1), (121, 0)], shock=[(119, 0), (122, 1, 'out'), (134, 1), (140, 0)], faint=[(132, 0), (139, .12), (149, 1, 'in'), (152, .93, 'out'), (155, 1, 'in')], arm=[(36, 0), (46, 1), (57, 1), (63, .0), (74, .6), (118, .6), (122, 0)])
    lk, sh, ag, sk, fa = [j(n, f) for n in ('look', 'shark', 'again', 'shock', 'faint')]; arms = j('arm', f); air = bump(f, 30, 60)
    if f > 30:
        e = ease((f - 30) / 10); tr = 3.2 * sin(f * 2.7) * sk
        P['r_hips'] = (rot(k('rp', f) * (1 - ease((f - 56) / 6)) + 9 * fa, 0, 0), V((0, .25 * fa, k('fly', f) + k('settle', f) + .55 * bump(f, 120, 130)))); P['r_chest'] = (rot(8 * lk - 14 * sk + 0 * tr - 74 * fa, tr, 0),); P['r_head'] = (rot(17 * lk + 12 * sh - 10 * sk + 17 * ag - 12 * fa, 12 * sh * sin((f - 88) * .35), -16 * sh + 0 * ag + tr),)
        back = ease((f - 56) / 6); P['r_hat'] = (rot(-7 * air - 30 * back, 0, 40 * bump(f, 120, 136)), V((0, .3 * back, .9 * bump(f, 32, 62) + 1.5 * bump(f, 120, 136) - .12 * back)))
        both_arm = 60 * air
        P['r_arm_L'] = (rot(-34 * lk - 26 * sh - 34 * ag, -both_arm * .5 + 52 * max(lk, sh, ag) - 50 * sk + 40 * fa, 0),); P['r_fore_L'] = (rot(-20 * max(lk, sh, ag), -20 * sk + 76 * max(lk, sh, ag) + 10 * fa, 0),); P['r_arm_R'] = (rot(-14 * lk - 4 * sh - 18 * ag + 26 * fa, both_arm * 1.1 + 50 * sk - 10 * fa, 0),); P['r_fore_R'] = (rot(-22 * lk - 22 * ag, 0, 18 * sk),)
        for n, s in (('L', 1), ('R', -1)): P['r_leg_' + n] = (rot(0, -s * (40 * air + 34 * sk + 50 * bump(f, 140, 156) + 16 * fa), 0),); P['r_shin_' + n] = (rot(0, -s * (46 * air * abs(sin(f * .5)) + 24 * sk + 40 * fa), 0),); P['r_puff_' + n] = (rot(0, -s * (30 * air + 44 * sk), 0), V((s * .1 * sk, 0, .12 * sk)))
    w = fk(P)
    # the ears: off at the landing, up in a high arc, down into her hands
    if f >= SW:
        h = V(BONES['loose'][0]); start = Matrix.Translation(V((0, -.3, 1.2))) @ about(h, rot(0)); hold = lambda: w['r_fore_R'] @ (V(BONES['r_fore_R'][1]) + V((.42, -.3, -.34))); u = min(1, (f - SW) / 32); q = V((0, -3.4, 5.6)).lerp(hold(), u) + Z * 4 * 4.6 * u * (1 - u); R = rot(-360 * 2 * ease(u), 40 * sin(u * 7) * (1 - u), 0) if u < 1 else rot(-24 - 20 * ag, 0, 6 * sin(f * .2)); sc = 1 - .62 * ease(u * 1.4)
        if fa > .3: R = R @ rot(-60 * (fa - .3)); 
        w['loose'] = Matrix.Translation(q) @ R.to_4x4() @ Matrix.Scale(sc, 4) @ Matrix.Translation(-h)
    if fa > .05 and f > 134:        # the hat comes down last, right on her face
        u = min(1, (f - 136) / 26); u = max(0, u); face = w['r_head'] @ (SEAT + V((0, -.62, 1.98))); src = w['r_hat'].copy(); h = V(BONES['r_hat'][0]); q = (src @ h).lerp(face, ease(u)) + Z * 2.4 * 4 * u * (1 - u) * .8; Rf = (w['r_head'].to_3x3() @ rot(90)); R = rot(0, 0, 200 * u).to_quaternion().slerp(Rf.to_quaternion(), ease(u)).to_matrix() if u < 1 else Rf
        w['r_hat'] = Matrix.Translation(q) @ R.to_4x4() @ Matrix.Translation(-h)
    return w


CLIPS = (('Entrance', 110, False, entrance), ('Swim', 40, True, swim), ('Dive', 36, False, dive), ('Pop', 72, False, pop), ('Bite', 66, False, bite), ('Stunned', 60, True, stunned), ('Wipeout', 170, False, wipeout))
SCALED = ('dizzy', 'loose')
def clips(arm, only=()):
    for n, N, loop, fn in CLIPS:
        if only and n not in only: continue
        world_clip(arm, BONES, n, N, loop, (lambda f, fn=fn: (lambda r: r if isinstance(next(iter(r.values())), Matrix) else fk(r))(fn(f))), SCALED)


if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=WORK + '/shark-raw.blend'); quick_clear(); S = bpy.context.scene; S.render.fps = 30; obs = [o for o in D.objects if o.name.startswith('SR_S')]; arm = rig('SR_Rig', BONES, obs); clips(arm); bpy.ops.wm.save_as_mainfile(filepath=WORK + '/shark-test.blend')
