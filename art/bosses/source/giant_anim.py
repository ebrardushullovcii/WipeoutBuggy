"""TINY's clips. Poses say where the body, feet, hands and board are. Limbs are solved to reach them."""
from anim import *
import giant as G
from giant import BC

I3 = Matrix.Identity(3)
GRIP = V((0, .72, 1.2))                          # bar position inside a fist, in hand axes
BARS = {'L': V((0, .84, .65)), 'R': V((0, .84, -1.4))}   # bars on the back of the board, from its centre


SOLE = [(x, y, -.85) for x in (-.95, .95) for y in (-2.45, 1.05)]    # sandal corners from the ankle, so feet never sink


def frame(d, p):
    d = V(d).normalized(); p = V(p); p = (p - d * d.dot(p)).normalized(); return Matrix((d, p, d.cross(p))).transposed()


class Solver:
    def __init__(s): s.h = {n: b[0] for n, b in G.BONES.items()}; s.stretch = 0; s.bad = {}; s.f = 0

    def limb(s, out, par, up, lo, end, target, pole, Rend):
        """Two bone reach. Rend is the wanted world rotation of the end bone."""
        a, b, c = s.h[up], s.h[lo], s.h[end]; Gp = out[par]; A = Gp @ a; l1, l2 = (b - a).length, (c - b).length
        T = V(target); d = T - A; L = d.length; mx = (l1 + l2) * .995
        if L > mx: s.bad.setdefault(end, {})[s.f] = round(L - mx, 2); s.stretch = max(s.stretch, L - mx); d *= mx / L; T = A + d; L = mx
        L = max(L, abs(l1 - l2) + .3); dn = d.normalized(); ca = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L); p = V(pole); p = (p - dn * dn.dot(p)).normalized()
        K = A + dn * l1 * ca + p * l1 * sqrt(max(0, 1 - ca * ca))
        r0 = c - a; bend = (b - a) - r0.normalized() * r0.normalized().dot(b - a)   # rest bend direction
        R1 = frame(K - A, p) @ frame(b - a, bend).transposed(); R2 = frame(T - K, p) @ frame(c - b, bend).transposed()
        out[up] = Matrix.Translation(A) @ R1.to_4x4() @ Matrix.Translation(-a); out[lo] = Matrix.Translation(K) @ R2.to_4x4() @ Matrix.Translation(-b)
        E = out[lo] @ c; out[end] = Matrix.Translation(E) @ Rend.to_4x4() @ Matrix.Translation(-c)

    def solve(s, p):
        """p: pose dictionary. Returns world matrices per bone as deltas from rest."""
        out = {'root': Matrix.Identity(4)}
        def fk(n, R=I3, off=V()): par = G.BONES[n][2]; h = s.h[n]; out[n] = out[par] @ Matrix.Translation(h + off) @ R.to_4x4() @ Matrix.Translation(-h)
        g = lambda k, d=0: p.get(k, d)
        fk('pelvis', rot(*g('pelvis_r', (0, 0, 0))), V(g('pelvis', (0, 0, 0)))); fk('spine', rot(*g('spine', (0, 0, 0)))); fk('chest', rot(*g('chest', (0, 0, 0))))
        fk('neck', rot(*[a * .35 for a in g('head', (0, 0, 0))])); fk('head', rot(*[a * .65 for a in g('head', (0, 0, 0))])); fk('jaw', rot(g('jaw'), 0, 0))
        Rb = rot(*g('board_r', (0, 0, 0))); cb = V(g('board', BC)); fk('board', Rb, cb - s.h['board'])
        fk('board_top', rot(*g('top_r', (0, 0, 0))), V(g('top', (0, 0, 0))))
        for t, sg in (('L', 1), ('R', -1)):
            fk('clavicle_' + t, rot(0, sg * -g('shrug_' + t, g('shrug', 0)), 0)); H = hand = G.hand_frame(sg)
            k = min(1, max(0, g('grip_' + t, 0))); Hr = G.hand_frame(sg)
            wf = V(g('hand_' + t, (sg * 5.0, -.75, 5.0))); Rf = rot(*g('hand_r' + t, (0, 0, 0)))
            if k > 0:
                bar = cb + Rb @ V(g('bar_' + t, BARS[t])); w = V(g('grip_w' + t, (0, -.75, -.65))); u = Rb @ X; w = (w - u * u.dot(w)).normalized(); v = u.cross(w) * (1 if (Hr.col[0].cross(Hr.col[2])).dot(Hr.col[1]) > 0 else -1)
                Rg = Matrix((u, v, w)).transposed() @ Hr.transposed(); wg = bar - Rg @ (Hr @ GRIP)
                q = Rf.to_quaternion().slerp(Rg.to_quaternion(), k).to_matrix(); tgt = wf.lerp(wg, k)
            else: q, tgt = Rf, wf
            pole = V(g('elbow_' + t, (sg * 1.0, .75, -.45))); s.limb(out, 'clavicle_' + t, 'upperarm_' + t, 'forearm_' + t, 'hand_' + t, tgt, pole, q)
            fk('fingers_' + t, rot(-g('open_' + t, 0), 0, 0)); fk('thumb_' + t, rot(-g('open_' + t, 0) * .4, 0, sg * g('open_' + t, 0) * .3))
            fo = V(g('foot_' + t, (0, 0, 0))); Rk = rot(*g('foot_r' + t, (0, 0, 0))); fo.z = max(fo.z, -.85 - min((Rk @ V(q)).z for q in SOLE)); base = s.h['foot_' + t]
            kp = out['pelvis'].to_3x3() @ V((sg * .28, -1, 0)) if 'knee' not in p else V(p['knee']); s.limb(out, 'pelvis', 'thigh_' + t, 'calf_' + t, 'foot_' + t, base + fo, kp, Rk)
            ey = g('eyes', (0, 0)); fk('eye_' + t, rot(ey[1], 0, ey[0])); fk('lid_' + t, rot(g('lid', 0) + g('lid_' + t, 0), 0, 0))
            b = g('brow', (0, 0)); fk('brow_' + t, rot(0, -sg * b[0], 0), V((0, 0, b[1])))
        fk('dizzy', I3, V((0, -.86 * g('dizzy'), 0)))
        if 'gull' in p: h = s.h['gull']; q = V(p['gull']); m = out['head'] @ h; k = min(1, max(0, g('gull_k', 0))); pos = m.lerp(q, k); R = out['head'].to_quaternion().slerp(rot(*g('gull_r', (0, 0, 0))).to_quaternion(), k).to_matrix(); out['gull'] = Matrix.Translation(pos) @ R.to_4x4() @ Matrix.Translation(-h)
        else: fk('gull', rot(0, 0, g('gull_look', 0)))
        for t, sg in (('L', 1), ('R', -1)): fk('gullwing_' + t, rot(0, -sg * g('flap', 0), -sg * (g('flap_out', 0))))
        return out


def write(arm, name, frames, loop, pose):
    S = Solver()
    def setter(f):
        S.f = f; w = S.solve(pose(f)); r = {}
        for n, (h, t, par) in G.BONES.items():
            L = (w[par].inverted() if par else Matrix.Identity(4)) @ w[n]     # delta relative to the parent, about the rest head
            r[n] = (L @ h - h, L.to_3x3().normalized(), 1)
        return r
    clip(arm, name, frames, loop, setter)
    if S.stretch > .02: print('REACH', name, 'short by %.2f m' % S.stretch, {k: (min(v), max(v), max(v.items(), key=lambda q: q[1])) for k, v in S.bad.items()}, flush=True)


def clips(arm):
    s_, c_ = sin, cos
    CARRY = dict(board=(1.35, -4.25, 5.5), grip_L=1, lid=0, brow=(8, 0))

    def walk(f):
        t = tau * f / 48; p = dict(CARRY); ST = 1.35
        for k, ph in (('L', 0), ('R', pi)):
            u = ((t + ph) / tau) % 1
            if u < .56: q = u / .56; y = -ST + 2 * ST * q; z = 0; r = -14 * max(0, 1 - q / .16) + 26 * max(0, (q - .82) / .18); z = .42 * max(0, (q - .82) / .18) ** 1.3 + .0
            else: q = (u - .56) / .44; y = ST - 2 * ST * ease(q); z = .42 * (1 - q) ** 2 + 1.05 * s_(pi * q); r = 26 * (1 - q) ** 1.5 + 0 * q - 14 * q ** 2
            if r > 0: a_ = radians(r); y -= 2.45 * (1 - c_(a_)) + .85 * s_(a_) * (1 if u < .56 else (1 - (u - .56) / .44))   # roll over the toes
            p['foot_' + k] = (0, y, z); p['foot_r' + k] = (r, 0, 0)
        side = s_(t + .35); hit = (.5 + .5 * c_(2 * t - .5)) ** 3
        p['pelvis'] = (.34 * side, -.05, -.32 - .2 * hit); p['pelvis_r'] = (5, -4.5 * side, 7 * c_(t)); p['spine'] = (4, 3 * side, -5 * c_(t)); p['chest'] = (6 + 2 * hit, 4 * side, -7 * c_(t)); p['head'] = (-12 - 3 * hit, -5 * side, 4 * c_(t))
        p['board'] = (1.35 + .1 * side, -4.25, 5.5 - .1 * hit + .06 * s_(2 * t)); p['board_r'] = (4 + 1.5 * s_(2 * t), 3 + 2.2 * side, 0)
        sw = c_(t); p['hand_R'] = (-3.95 + .25 * side, -.3 + 2.0 * sw, 4.35 + .45 * abs(sw)); p['hand_rR'] = (-22 * sw + 6, 0, 0); p['shrug'] = 5 * hit
        p['jaw'] = 3 * hit; p['eyes'] = (6 * s_(t), -4); p['gull_look'] = 22 * s_(t); p['flap'] = 16 * hit; return p
    write(arm, 'Walk', 48, True, walk)

    def shield(k, hit=0, ph=0):
        """k = 0 carry, 1 dug in behind the board"""
        L = lambda a, b: V(a).lerp(V(b), k)
        return dict(board=L((1.35, -4.25, 5.5), (.1, -4.35 + .42 * hit, 4.95)), board_r=L((4, 3, 0), (-3 * hit, 0, 0)), pelvis=L((0, -.05, -.32), (0, .3 + .3 * hit, -1.25)), pelvis_r=L((5, 0, 0), (13, 0, 0)), spine=L((4, 0, 0), (8, 0, 0)), chest=L((6, 0, 0), (7 - 4 * hit, 0, 0)),
                    head=L((-12, 0, 0), (-31 + 5 * hit, 0, 5 * s_(ph))), foot_L=L((0, 0, 0), (.45, -.85, 0)), foot_R=L((0, 0, 0), (-.5, 1.15, 0)), foot_rR=L((0, 0, 0), (0, 0, -14)), foot_rL=L((0, 0, 0), (0, 0, 10)), grip_L=1, grip_R=k, hand_R=(-3.95, -.3, 4.35), shrug=9 * k + 5 * hit,
                    lid=-6 * k + 55 * max(0, hit - .3), brow=(8 + 9 * k, -.06 * k), jaw=2 + 6 * hit, eyes=(7 * s_(ph), -6 * k), flap=60 * hit, grip_wR=L((0, -.75, -.65), (0, -.8, -.6)), gull_look=20 * s_(ph))
    def block(f):
        k = over(f / 16, 1.1); hit = sum(math.exp(-(f - a) / 5) * min(1, (f - a) / 2) for a in (22, 38, 54) if f > a); return shield(k, hit * .9)
    write(arm, 'Block', 72, False, block)
    write(arm, 'Block_Loop', 48, True, lambda f: shield(1, sum(math.exp(-((f - a) % 48) / 4) * min(1, ((f - a) % 48) / 2) for a in (6, 22, 36)) * .8, tau * f / 48))

    def smash(f):
        k = Track(board=[(0, (1.35, -4.25, 5.5)), (12, (.3, -5.0, 7.6)), (30, (0, -3.1, 12.9), 'out'), (40, (0, -2.8, 13.0)), (47, (0, -8.8, 4.6), 'in'), (51, (0, -8.8, 5.2)), (55, (0, -8.8, 4.7)), (68, (0, -8.6, 4.8)), (90, (1.35, -4.25, 5.5))],
                  br=[(0, (4, 3, 0)), (12, (6, 0, 0)), (30, (-13, 0, 0), 'out'), (40, (-18, 0, 0)), (47, (90, 0, 0), 'in'), (51, (84, 0, 0)), (55, (89, 0, 0)), (68, (85, 0, 0)), (90, (4, 3, 0))],
                  tail=[(4, 0), (22, 1), (70, 1), (86, 0)],
                  pv=[(0, (0, -.05, -.32)), (14, (0, .3, -.9)), (32, (0, .0, -.12), 'out'), (40, (0, .15, -.12)), (47, (0, -.95, -1.35), 'in'), (55, (0, -.9, -1.15)), (68, (0, -.85, -1.2)), (90, (0, -.05, -.32))],
                  pr=[(0, 5), (14, 12), (32, -9, 'out'), (40, -13), (47, 27, 'in'), (68, 24), (90, 5)], sp=[(0, 4), (14, 9), (32, -9, 'out'), (40, -12), (47, 17, 'in'), (68, 15), (90, 4)], hd=[(0, -12), (14, -18), (32, 6), (40, 9), (47, -40, 'in'), (55, -30), (68, -34), (90, -12)],
                  gr=[(0, 0), (11, 1), (72, 1), (84, 0)], jaw=[(20, 2), (34, 20), (46, 26), (56, 6), (90, 2)], br_=[(0, 8), (30, 24), (50, 24), (62, -8), (76, 8)], fl=[(0, 0), (30, 0), (47, 85, 'in'), (60, 30), (72, 0)], ft=[(0, 0), (14, 1), (74, 1), (90, 0)], li=[(40, -10), (47, 62, 'in'), (54, -14), (90, 0)])
        g = k('ft', f); q = k('tail', f); sh = .12 * math.exp(-(f - 47) / 5) * s_(f * 2.4) if f > 47 else 0
        return dict(bar_L=BARS['L'].lerp(V((0, .45, -2.7)), q), bar_R=BARS['R'].lerp(V((0, .45, -4.0)), q), board=k('board', f) + Z * sh, board_r=k('br', f), pelvis=k('pv', f) + Z * sh, pelvis_r=(k('pr', f), 0, 0), spine=(k('sp', f), 0, 0), chest=(k('sp', f), 0, 0), head=(k('hd', f), 0, 0), grip_L=1, grip_R=k('gr', f), hand_R=(-3.95, -.3, 4.35), jaw=k('jaw', f), brow=(k('br_', f), 0), lid=k('li', f),
                    foot_L=(.45 * g, -1.5 * g, 0), foot_R=(-.45 * g, 1.2 * g, 0), foot_rL=(0, 0, 8 * g), foot_rR=(0, 0, -12 * g), shrug=16 * bump(f, 12, 50), flap=k('fl', f) * (1 if f % 4 < 2 else .4), grip_wL=(0, -.75 - .25 * bump(f, 14, 47), -.65 + .95 * bump(f, 14, 47)), grip_wR=(0, -.75 - .25 * bump(f, 14, 47), -.65 + .95 * bump(f, 14, 47)),
                    elbow_L=(1, .5, -.3), elbow_R=(-1, .5, -.3))
    write(arm, 'Smash', 90, False, smash)

    def stun(f):
        t = tau * f / 60; a, b = s_(t), c_(t)
        return dict(board=(3.55 + .3 * a, -2.35, 4.8), board_r=(-5 - 1.5 * a, 6 + 2 * a, -48), pelvis=(.42 * a, .15 + .28 * b, -.75 - .1 * s_(2 * t)), pelvis_r=(4 + 5 * b, 5 * a, 0), spine=(4 + 5 * b, 5 * a, 0), chest=(8 + 4 * b, 5 * a, 0), head=(4 + 13 * c_(t - .7), 17 * s_(t - .7), 0), grip_L=1, grip_wL=(-.3, -.8, -.4),
                    hand_R=(-3.6 + .55 * s_(t - .3), -1.0 + .5 * c_(t - .6), 3.75), hand_rR=(10, 14 * s_(t - .9), 0), open_R=62, foot_L=(.55, -.5, 0), foot_R=(-.55, .35, 0), foot_rL=(0, 0, 14), foot_rR=(0, 0, -14), jaw=15 + 3 * s_(2 * t), dizzy=1, brow=(-17, .14), lid=-25, gull_look=38 * s_(2 * t), flap=20 + 20 * s_(6 * t))
    write(arm, 'Stunned', 60, True, stun)

    def wipe(f):
        k = Track(pv=[(0, (0, -.05, -.32)), (12, (0, -.2, -.7)), (22, (.3, -1.4, .6), 'out'), (32, (0, -3.2, 2.7), 'out'), (40, (0, -4.4, 1.7), 'in'), (46, (0, -5.0, -2.62), 'in'), (52, (0, -5.4, -2.0), 'out'), (58, (0, -5.6, -2.62), 'in'), (120, (0, -5.6, -2.62))],
                  pr=[(0, 5), (12, -8), (22, -22), (34, 40, 'in'), (45, 88, 'l'), (52, 94), (58, 88), (120, 88)], ph=[(0, 0), (12, -6), (24, 9), (45, 0)],
                  hd=[(0, -12), (22, 14), (36, -30), (46, -62, 'in'), (52, -40), (60, -58), (120, -56)], sp=[(0, 4), (22, -8), (36, 5), (46, -7), (52, 3), (58, -6)], ja=[(0, 4), (12, 22), (44, 27), (46, 4, 'in'), (54, 16), (120, 9)],
                  bd=[(0, (1.35, -4.25, 5.5)), (12, (.3, -2.6, .9), 'in'), (24, (.2, -7.6, .75), 'in'), (36, (2.4, -13.5, 3.4), 'out'), (47, (4.6, -14.6, .75), 'in'), (120, (4.6, -14.6, .75))], br=[(0, (4, 3, 0)), (12, (94, 0, 4), 'in'), (24, (88, 0, -4)), (36, (190, 40, -20), 'l'), (47, (270, 0, -38), 'l'), (120, (270, 0, -38))],
                  tp=[(0, (0, 0, 0)), (24, (0, 0, 0)), (40, (-3.6, -5.0, 3.5), 'l'), (52, (-6.4, .35, 1.2), 'l'), (120, (-6.4, .35, 1.2))], tr=[(24, (0, 0, 0)), (52, (0, 70, 180), 'l')],
                  fL=[(0, (0, 0, 0)), (12, (0, -1.4, .9)), (22, (0, -3.0, 2.4)), (34, (.2, -1.0, 4.0)), (46, (.5, -1.4, 1.5), 'in'), (52, (.5, -1.9, 2.9), 'out'), (60, (.5, -1.95, .75), 'in')], fR=[(0, (0, 0, 0)), (14, (0, -1.1, .9)), (24, (0, -2.2, 1.2)), (34, (-.3, -.7, 4.6)), (46, (-.5, -1.3, 2.0), 'in'), (53, (-.5, -2.0, 3.6), 'out'), (63, (-.5, -1.95, .75), 'in')],
                  fr=[(0, 0), (22, -24), (40, 60), (46, 100), (60, 100)], gL=[(0, 1), (7, 0)], hL=[(0, (3.6, -2.5, 5.5)), (10, (5.6, -.6, 9.6), 'out'), (24, (6.0, -1.6, 10.6)), (36, (5.2, -8.0, 9)), (46, (5.3, -9.6, 1.4), 'in'), (120, (5.3, -9.7, 1.25))], hR=[(0, (-3.95, -.3, 4.35)), (10, (-5.6, -.6, 9.6), 'out'), (24, (-6.0, -1.0, 10.4)), (36, (-5.2, -8.2, 9)), (46, (-4.7, -10.6, 1.4), 'in'), (120, (-4.7, -10.7, 1.25))],
                  hr=[(0, 0), (12, -110), (36, -90), (46, -62), (120, -62)], dz=[(45, 0), (47, 1, 'l')], gu=[(0, (0, .35, 14.4)), (30, (0, -2, 17.5), 'out'), (60, (.8, -5.2, 13)), (92, (0, -7.2, 5.15), 'in')], gk=[(22, 0), (30, 1)], fo=[(24, 0), (30, 62), (90, 62), (96, 0)])
        fl = f * 1.15; wob = s_(f * .9) * bump(f, 6, 30); arms = 1.1 * s_(f * 1.25) * bump(f, 6, 40); fr = k('fr', f)
        return dict(board=k('bd', f), board_r=k('br', f), top=k('tp', f), top_r=k('tr', f), pelvis=k('pv', f), pelvis_r=(k('pr', f), 7 * wob, 0), spine=(k('sp', f), 9 * wob, 0), chest=(k('sp', f), 5 * wob, 0), head=(k('hd', f), -8 * wob, 0), jaw=k('ja', f), foot_L=k('fL', f), foot_R=k('fR', f), foot_rL=(fr, 0, 4), foot_rR=(fr, 0, -4),
                    grip_L=k('gL', f), hand_L=k('hL', f) + V((0, 0, arms)), hand_R=k('hR', f) - V((0, 0, arms)), hand_rL=(k('hr', f), 0, 0), hand_rR=(k('hr', f), 0, 0), open_L=60 * ease(f / 10), open_R=60 * ease(f / 10), dizzy=k('dz', f), brow=(-20, .16), lid=-28, gull=k('gu', f), gull_k=k('gk', f), gull_r=(0, 0, 0), flap=(45 * s_(fl) if 26 < f < 92 else 0), flap_out=k('fo', f),
                    elbow_L=(1, .5, .2), elbow_R=(-1, .5, .2))
    write(arm, 'Wipeout', 120, False, wipe)

    def entrance(f):
        k = Track(bd=[(0, (1.35, -4.25, 5.5)), (12, (1.9, -4.3, 7.4), 'out'), (18, (2.7, -3.6, 4.9), 'in'), (72, (2.7, -3.6, 4.9)), (90, (1.35, -4.25, 5.5))], ch=[(0, 6), (12, -4), (18, 12, 'in'), (32, -10), (62, -12), (90, 6)], hd=[(0, -12), (18, -20), (32, 10, 'out'), (62, 12), (80, -12)], ja=[(20, 2), (32, 30, 'out'), (60, 28), (72, 2)], b=[(0, 8), (32, 25), (62, 25), (90, 8)],
                  hR=[(0, (-3.95, -.3, 4.35)), (24, (-4.9, -1.2, 8.6)), (30, (-5.0, -1.4, 10.6), 'out'), (62, (-5.0, -1.4, 10.6)), (84, (-3.95, -.3, 4.35))], hr=[(0, 0), (28, -165), (62, -165), (84, 0)])
        sh = .5 * s_(f * 1.5) * bump(f, 30, 62); hit = math.exp(-(f - 18) / 5) if f >= 18 else 0
        return dict(board=k('bd', f), board_r=(3, 0, 0), pelvis=(0, -.05, -.32 - .5 * hit), pelvis_r=(3, 0, 0), chest=(k('ch', f), sh * 3, 0), spine=(k('ch', f) * .4, 0, 0), head=(k('hd', f), sh * 8, 0), jaw=k('ja', f), brow=(k('b', f), 0), grip_L=1, hand_R=k('hR', f) + V((sh * .5, 0, 0)), hand_rR=(k('hr', f), 0, 0), foot_L=(.4, -.3, 0), foot_R=(-.4, .3, 0), shrug=8 * hit, flap=70 * bump(f, 28, 64) * (f % 4 < 2), lid=-14)
    write(arm, 'Entrance', 90, False, entrance)
