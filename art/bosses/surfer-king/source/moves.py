"""King Kelvin's clips, 30 fps, in place. Poses say where hands, feet, board and water are, the limbs are bent to reach."""
from base import *
import king as KK
from king import BONES, D, K, Q, SHO, ELB, WRI, grip
tr = my.track; ease = my.ease; bump = my.bump; T4 = Matrix.Translation
SIDES = ((1, '.L'), (-1, '.R')); I4 = Matrix.Identity(4)
def r3(x=0, y=0, z=0): return my.rot(x, y, z)
def about(p, R): p = V(p); return T4(p) @ R.to_4x4() @ T4(-p)
REST_L, REST_R = K(*WRI), K(-WRI[0], WRI[1], WRI[2])


def pose(wave=(0, 0, 0), woff=(0, 0, 0), wsc=1, crest=0, horn=((0, 0), (0, 0)), curl=(0, 0), side=(0, 0), front=0, plug=(0, 0, 0), board=(0, 0, 0), boff=(0, 0, 0), bworld=None,
         hips=(0, 0, 0), hoff=(0, 0, 0), hworld=None, spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), jaw=0, brow=(0, 0), lid=0, eyes=(0, 0), dizzy=0, belly=0, shrug=(0, 0),
         hands=(None, None), turn=((0, 0, 0), (0, 0, 0)), open_=(0, 0), elbow=((1, .6, -.4), (-1, .6, -.4)), feet=((0, 0, 0), (0, 0, 0)), toes=(0, 0), legs=None, free=False,
         staff=(0, 0, 0), staff_w=None, wig=(0, 0, 0), wig_s=(0, 0), wig_w=None, crown=(0, 0, 0), coff=(0, 0, 0), crown_w=None, cape=(0, 0), cape_s=(0, 0), ring=(0, 0, 0), horse=(0, 0)):
    """Angles in degrees, positive x leans forward. hands: goals in rest coordinates that ride along with the board, or with the world when free."""
    p = my.Pose(BONES); p.set('wave', *wave, off=woff, sc=wsc); p.set('crest', crest); p.set('front', off=(0, -.25 * front, front)); p.set('plug', off=plug)
    for i, (s, t) in enumerate(SIDES): p.set('horn_1' + t, horn[i][0], s * horn[i][1], 0); p.set('horn_2' + t, 0, s * curl[i], 0); p.set('side' + t, off=(0, 0, side[i]))
    if bworld is not None: p.place('board', bworld); p.scale['board'] = 1 / wsc      # the wave may shrink, he never does
    else: p.set('board', *board, off=boff)
    B = p.world('board'); B = T4(B.to_translation()) @ B.to_quaternion().to_matrix().to_4x4()
    if hworld is not None: p.place('pelvis', hworld)
    else: p.set('pelvis', *hips, off=hoff)
    p.set('spine', *spine); p.set('belly', off=(0, 0, belly)); p.set('chest', *chest); p.set('neck', *neck); p.set('head', *head); p.set('jaw', jaw); p.set('dizzy', off=(0, -.6 * dizzy, 0)); W = I4 if free else B
    for i, (s, t) in enumerate(SIDES):
        p.set('brow' + t, 0, s * brow[0], 0, off=(0, -.02, brow[1])); p.set('lid' + t, lid); p.set('eye' + t, eyes[0], 0, eyes[1]); p.set('clavicle' + t, 0, -s * shrug[i], 0)
        if legs: p.set('thigh' + t, *legs[i][0]); p.set('calf' + t, *legs[i][1]); p.set('foot' + t, *legs[i][2])
        else: p.reach('thigh' + t, 'calf' + t, 'foot' + t, W @ (K(s * 1.45, .1, .5) + V(feet[i])), W.to_3x3() @ V((s * .5, -1, .1)), W.to_3x3() @ r3(toes[i], 0, 0))
        g = hands[i]
        if g is not None: p.reach('upperarm' + t, 'forearm' + t, 'hand' + t, W @ V(g), p.world('chest').to_3x3() @ V(elbow[i]), (W.to_3x3() if free else p.world('chest').to_quaternion().to_matrix()) @ r3(*turn[i]))
        else: p.set('hand' + t, *turn[i])
        p.set('fingers' + t, -open_[i], 0, 0); p.set('thumb' + t, -open_[i] * .5, 0, 0); p.set('cape_side' + t, cape_s[0], s * cape_s[1], 0); p.set('wig' + t, wig_s[0], wig_s[1], 0)
    p.set('scepter', *staff)
    if staff_w is not None: p.place('scepter', staff_w)
    p.set('wig', *wig)
    if wig_w is not None: p.place('wig', wig_w)
    p.set('crown', *crown, off=coff)
    if crown_w is not None: p.place('crown', crown_w)
    p.set('cape_1', cape[0]); p.set('cape_2', cape[1]); p.set('ring', *ring); p.set('horse', *horse, 0); return p


def mixed(a, b, k):
    """Halfway between two poses, bone by bone."""
    if k <= 0: return a
    if k >= 1: return b
    p = my.Pose(BONES)
    for n in BONES:
        A, B, h = a.L.get(n, I4), b.L.get(n, I4), V(BONES[n][0]); s = a.scale.get(n, 1) * (1 - k) + b.scale.get(n, 1) * k; p.L[n] = T4((A @ h).lerp(B @ h, k)) @ A.to_quaternion().slerp(B.to_quaternion(), k).to_matrix().to_4x4() @ Matrix.Scale(s, 4) @ T4(-h); p.scale[n] = s
    return p


def water(t, k=1, big=0):
    """The wave never rests. t in radians, k strength."""
    return dict(crest=(4 * sin(t) + 2 * sin(2 * t + 1)) * k - 6 * big, horn=((3.5 * sin(t - .4) * k - 5 * big, 3 * sin(t + .8) * k + 5 * big), (3.5 * sin(t - 1.3) * k - 5 * big, 3 * sin(t + 2) * k + 5 * big)), curl=(9 * sin(t - 1.1) * k + 10 * big, 9 * sin(t + .2) * k + 10 * big), side=(.32 * sin(t - .6) * k, .32 * sin(t + 1.8) * k), front=.3 * sin(t + 2.6) * k)


WAVING = V((3.35, -1.35, 7.35)) + V(Q)      # the royal wave, from the wrist
STAFF = V((-3.55, -1.35, 4.35)) + V(Q)
def ride(f, N=48, **k):
    t = tau * f / N; s, c = sin(t), cos(t); w = 24 * sin(2 * t); q = dict(water(t), wave=(1.5 * sin(t + .5), 2 * s, 1.5 * c), woff=(.25 * s, 0, .18 * sin(2 * t)), board=(9 + 3 * sin(t + .4), 4 * s, 3 * c), boff=(.2 * s, 0, .12 * sin(2 * t + .5)),
             hips=(-4 - 2 * sin(t + .4), -3.5 * s, -2 * c), hoff=(-.12 * s, .12, -.16 + .09 * sin(2 * t)), spine=(-2, -2 * s, 3 * c), chest=(-3 + sin(2 * t), -2 * s, 4 * c), head=(-7 + 2 * sin(2 * t - .6), 3 * sin(t - .5), 11 * sin(t - .8)), brow=(-4, .05 + .03 * sin(2 * t)), lid=16, eyes=(9, 7 * sin(t - .8)), belly=.07 * sin(4 * t - .8),
             hands=(WAVING + V((.12 * s, 0, .1 * sin(2 * t))), STAFF), turn=((-148, 18, w), (0, 0, 0)), open_=(34, 0), elbow=((1, .4, -.8), (-1, .6, -.4)), staff=(-4 + 2 * s, 3 * c, 0), feet=((.25, -.55, 0), (-.25, .55, 0)),
             wig=(2 * sin(2 * t - 1), 2 * sin(t - .8), 0), wig_s=(5 * sin(2 * t - 1.2), 4 * sin(t - 1)), cape=(9 + 7 * sin(2 * t - 1), 8 + 10 * sin(2 * t - 2)), cape_s=(4 * sin(2 * t - 1), -5 - 5 * sin(2 * t - 1.5)), ring=(2 * sin(2 * t - .7), 2 * s, 0), horse=(8 * sin(2 * t - 1.2), 0)); q.update(k); return pose(**q)


def clips(arm):
    N = my.clip
    def go(name, frames, loop, fn, marks=None):
        try: N(arm, name, frames, loop, fn, marks, floor=False)
        except Exception:
            if not os.getenv('LOOSE'): raise
            import traceback; traceback.print_exc(); print('CLIP FAILED', name, flush=True)
    go('Ride', 48, True, ride)

    def blend(f, frames, fn, a=7, b=10):
        """Leaves and returns to the ride, so clips can follow each other."""
        return mixed(ride(f), fn(f), min(ease(f / a), ease((frames - f) / b)))

    # ---- arrival: a crown circles like a shark fin, then the wave stands up under him
    def entrance(f):
        z = tr(f, (0, -17.6), (10, -16.2), (48, -16.2), (56, -17.4), (78, 1.6, 'out'), (88, -.5), (98, 0)); x = 6.5 * sin(f * .115) * (1 - ease((f - 40) / 14)); y = 4.2 * cos(f * .115) * (1 - ease((f - 40) / 14)); a = tr(f, (0, 0), (48, 0), (56, -60), (80, 300, 'out'), (96, 360)); sp = bump(f, 58, 84); arms = my.track(f, (0, 0), (74, 0), (86, 1, 'o'), (112, 1), (120, 0)); t = tau * f / 48; wm = water(t, 1 + sp, sp)
        return pose(**wm, wave=(0, 0, a), woff=(x, y, z), board=(9 - 14 * sp, 0, 0), hips=(-4 - 5 * arms, 0, 0), hoff=(0, .12, -.16 - .5 * bump(f, 80, 94)), chest=(-4 - 9 * arms, 0, 0), head=(-6 - 12 * arms, 0, 8 * sin(f * .2) * arms), jaw=16 * arms * (.6 + .4 * sin(f * .9)), brow=(-6 - 6 * arms, .1 * arms), lid=12, eyes=(6, 0), hands=(WAVING.lerp(V((4.6, -1.0, 6.6)) + V(Q), arms), STAFF.lerp(V((-4.6, -1.0, 6.3)) + V(Q), arms)), turn=((-140, 24 * arms, 0), (-10 * arms, -14 * arms, 0)), open_=(50 * arms + 20, 0), staff=(-5, -16 * arms, 0), feet=((.25, -.55, 0), (-.25, .55, 0)), cape=(10 + 26 * sp, 8 + 30 * sp), cape_s=(0, -8 - 18 * sp), wig=(-5 * sp, 0, 0), wig_s=(-14 * sp, 0), belly=.1 * sin(f * 1.1) * arms, horse=(8 * sp, 0))
    go('Entrance', 120, False, lambda f: mixed(ride(f), entrance(f), ease((122 - f) / 12) if f > 108 else 1), {56: 'ERUPT', 78: 'LAND'})

    # ---- sends surfers off his shoulders like staff
    def drop(f):
        t = tau * f / 48; up = tr(f, (0, 0), (14, -.5), (21, 1.35, 'o'), (30, -.25), (38, .1), (45, 0)); fl = tr(f, (0, 0), (15, -1), (21, 1.2, 'in'), (26, .9), (45, 0)); w = water(t); w.update(side=(w['side'][0] + up, w['side'][1] + up), front=w['front'] + up * .8, horn=((8 * up, 0), (8 * up, 0)))
        return pose(**w, board=(9, 0, 0), hips=(-5, 0, 0), hoff=(0, .12, -.16 + .1 * up), chest=(-5, 0, -10 * fl), head=(-15, -6, -16), jaw=5, brow=(-9, .13), lid=34, eyes=(12, -14), hands=(V((3.0 + .9 * fl, -2.1 - .5 * fl, 6.6 - .3 * fl)) + V(Q), STAFF), turn=((-95 - 45 * fl, 10, 30 * fl), (0, 0, 0)), open_=(40 + 30 * fl, 0), elbow=((1, .5, -.6), (-1, .6, -.4)), staff=(-4, 0, 0), feet=((.25, -.55, 0), (-.25, .55, 0)), cape=(10, 8), wig_s=(-5 * fl, 0), belly=.08 * up)
    go('Drop', 45, False, lambda f: blend(f, 45, drop), {21: 'JUMP'})

    # ---- plunges three times, the third one makes the big wave
    def big(f):
        t = tau * f / 48; d = tr(f, (0, 0), (14, 0), (20, 1, 'in'), (27, -.25, 'out'), (33, 1, 'in'), (40, -.35, 'out'), (54, -.95), (60, 1.35, 'in'), (72, 1.2), (84, 0)); grow = tr(f, (18, 0), (22, .35), (34, .4), (36, .7), (58, 1), (62, 1.6, 'out'), (74, .4), (86, 0)); flip = tr(f, (2, 0), (13, 178), (74, 178), (88, 0)); rage = tr(f, (38, 0), (50, 1), (62, 1), (76, 0)); w = water(t, 1, .55 * grow); w['front'] += -.5 * d * (f < 58) + 2.6 * bump(f, 57, 72)
        h = V((-3.0, -2.5, 6.0 - 1.6 * d)) + V(Q); return pose(**w, wave=(-3 * rage + 4 * bump(f, 57, 74), 0, 0), woff=(0, .8 * rage - 1.1 * bump(f, 57, 76), -.2 * max(0, d) + .55 * bump(f, 57, 74)), board=(9 + 3 * bump(f, 57, 74) - 5 * rage * (f < 57), 3, 0), hips=(2 + 5 * d, 5, 8), hoff=(-.3, -.1, -.35 - .55 * max(0, d)), spine=(2 + 4 * d, 3, 6), chest=(1 + 4 * d, 4, 9), head=(-12 - 4 * d, -4, -6 - 6 * rage), jaw=4 + 20 * rage, brow=(4 + 17 * rage, .02 - .05 * rage), lid=10 - 18 * rage, eyes=(4, 0),
                    hands=(V((3.9, .2, 5.6 + .9 * d)) + V(Q), h), turn=((-60, 0, -30 * d), (0, 0, 0)), open_=(45, 0), elbow=((1, .5, -.2), (-1, .3, .3)), staff_w=None, staff=(0, 0, 0), feet=((.45, -.7, 0), (-.35, .6, 0)), cape=(10 + 12 * abs(d), 10 + 16 * abs(d)), wig=(-4 * d, 0, 0), wig_s=(-9 * d, 4 * d), crown=(3 * d, 0, 0), belly=.14 * d, ring=(-4 * d, 0, 0), horse=(12 * d, 0)), flip, h
    def big_(f):
        p, flip, h = big(f); g = grip(-1); H = p.world('hand.R') @ g; p.place('scepter', T4(H) @ r3(flip, 0, -4).to_4x4() @ T4(-g)); return p
    go('Big_Wave', 96, False, lambda f: blend(f, 96, big_, 6, 12), {60: 'RELEASE'})

    # ---- swats whatever is in front of him with the plunger
    def swat(f):
        t = tau * f / 48; a = tr(f, (0, 0), (15, -42, 'out'), (20, -48), (26, 124, 'in'), (31, 114), (35, 121), (48, 60), (54, 0)); k = tr(f, (0, 0), (20, -.4), (26, 1, 'in'), (36, .95), (54, 0)); h = V(tr(f, (0, tuple(V(STAFF) - V(Q))), (18, (-3.3, .6, 8.2), 'out'), (26, (-1.7, -3.4, 4.9), 'in'), (36, (-1.7, -3.4, 4.8)), (54, tuple(V(STAFF) - V(Q))))) + V(Q); w = water(t, 1, .3 * max(0, k)); w['front'] += .8 * max(0, k); sh = .12 * math.exp(-(f - 26) / 4) * sin(f * 2.6) if f > 26 else 0
        p = pose(**w, wave=(5 * k, 0, 0), woff=(0, -1.8 * k, sh + .6 * max(0, k)), board=(9 + 3 * k, 0, 0), hips=(-4 + 9 * k, 0, 9 * k), hoff=(0, -.25 * k, -.16 - .55 * max(0, k)), spine=(6 * k, 0, 7 * k), chest=(7 * k, 0, 9 * k), head=(-9 - 13 * k, 0, -6 * k), jaw=22 * bump(f, 12, 34), brow=(14, -.04), lid=0, eyes=(4, 0), hands=(V((3.8, .5 + 1.2 * k, 5.6 + 1.2 * k)) + V(Q), h), turn=((-50, 0, 0), (0, 0, 0)), open_=(50, 0), elbow=((1, .5, -.2), (-1, .3, .1)), feet=((.35, -.75, 0), (-.35, .65, 0)), cape=(10 + 25 * max(0, k), 10 + 25 * max(0, k)), wig=(-7 * k, 0, 0), wig_s=(-14 * k, 0), crown=(5 * k, 0, 0), belly=.12 * k, horse=(14 * k, 0)); g = grip(-1); p.place('scepter', T4(p.world('hand.R') @ g) @ p.world('chest').to_quaternion().to_matrix().to_4x4() @ r3(a - 30 * max(0, k), 0, 0).to_4x4() @ T4(-g)); return p
    go('Attack', 54, False, lambda f: blend(f, 54, swat, 6, 10), {26: 'HIT'})

    def hit(f):
        k = math.exp(-f / 4.5) * (f > 0); q = k * sin(f * 1.3); return ride(f, wave=(-7 * k, 5 * q, 0), hips=(-12 * k, 5 * q, 0), chest=(-13 * k, 6 * q, 8 * k), head=(-20 * k, 12 * q, -14 * k), jaw=22 * k, brow=(-20 * k, .16 * k), lid=-16 * k, crown=(0, 14 * q, 0), coff=(0, 0, .75 * bump(f, 1, 10)), wig=(-10 * k, 12 * q, 0), wig_s=(-26 * k, 16 * q), belly=.3 * q, cape=(22 * k, 26 * k), horse=(24 * q, 12 * q), curl=(-22 * k, -22 * k), crest=9 * k)
    go('Hit', 18, False, lambda f: mixed(ride(f), hit(f), min(ease(f / 2), 1 - ease((f - 10) / 8))))

    # ---- plays whenever something falls off him: he stamps his feet until it is over
    def tantrum(f):
        t = tau * f / 48; k = my.bump(f, 4, 58) ** .5 if 4 < f < 58 else 0; a = sin(f * 1.25); up = max(0, a), max(0, -a); w = water(t * 2, 1.4, .4 * k); fist = V((3.1, -1.7, 5.9 + 1.3 * a)) + V(Q)
        return pose(**w, wave=(0, 3 * a, 0), woff=(0, 0, .25 * abs(a)), board=(9, 5 * a, 0), hips=(-2, 5 * a, 9 * a), hoff=(0, .1, -.25 + .15 * abs(a)), spine=(4, 0, 0), chest=(6 * a, 0, 11 * a), head=(-16 + 12 * sin(f * .63), 13 * a, 15 * sin(f * .8)), jaw=24 + 6 * a, brow=(20, -.04), lid=26, eyes=(0, 0), hands=(fist, V((-3.4, -1.7, 5.6 - 1.2 * a)) + V(Q)), turn=((-70, 0, 0), (0, 0, 0)), open_=(0, 0), staff=(9 * a, -13 * a, 0), feet=((.2, -.5, .75 * up[0]), (-.2, .4, .75 * up[1])), crown=(0, 9 * a, 0), coff=(0, 0, .22 * abs(a)), wig=(0, 8 * a, 0), wig_s=(10 * a, 15 * a), cape=(14 + 12 * a, 14 - 14 * a), belly=.22 * a, horse=(18 * a, 10 * a), ring=(6 * a, 5 * a, 0))
    go('Tantrum', 60, False, lambda f: blend(f, 60, tantrum, 6, 12), {8: 'SWITCH_STEP'})

    # ---- the end of the ultimate wave
    G = V((0, -1.0, 0))                     # where he ends up
    SIT = lambda a=0, dz=0: T4(G + V((0, 0, 1.35 + dz))) @ r3(-6 + a, 0, 0).to_4x4() @ T4(-V(BONES['pelvis'][0]))
    def spin_down(f): u = ease((f - 46) / 46); return u, tr(f, (44, 0), (92, -760, 'in'))
    def wipe(f, end=True):
        g = grip(-1); t = tau * f / 48
        if f < 46:      # plunges in a fury, once too often. Then: a very quiet moment
            d = tr(f, (0, 0), (6, 1, 'in'), (10, -.3), (14, 1, 'in'), (18, -.3), (23, 1.5, 'in'), (27, .2, 'o')); pop = max(0, f - 25); look = tr(f, (26, 0), (34, 1)); fr = 1 - look; w = water(t, fr, .4 * max(0, d) * fr); w['crest'] = w['crest'] * fr + 6 * look; w['curl'] = tuple(c - 20 * look for c in w['curl'])
            fly = (0, 0, 0) if pop <= 0 else (.16 * pop, .2 * pop, .95 * pop - .0265 * pop * pop); h = V((-3.0, -2.4, 5.9 - 1.5 * d)) + V(Q)
            p = pose(**w, woff=(0, 0, -.25 * max(0, d) * fr), plug=fly, board=(9 * fr, 0, 0), hips=(4 + 8 * d * fr, 4 * fr, 7 * fr - 14 * look), hoff=(-.2 * fr, 0, -.3 - .3 * max(0, d) * fr), spine=(9 * d * fr, 0, -14 * look), chest=(9 * d * fr, 0, -18 * look), head=(-10 * fr + 4 * look, 0, -52 * look), jaw=16 * fr + 7 * look, brow=(18 * fr - 22 * look, .2 * look), lid=-22 * look, eyes=(6 * look, -20 * look), hands=(V((3.8, .1 - .8 * look, 5.6 + .8 * d * fr)) + V(Q), h), turn=((-60, 0, 0), (0, 0, 0)), open_=(40 + 20 * look, 0), elbow=((1, .5, -.2), (-1, .3, .3)), feet=((.35, -.6, 0), (-.3, .5, 0)), wig_s=(-9 * d * fr, 0), belly=.12 * d * fr, horse=(12 * d * fr + 8 * look, 0), crown=(4 * d * fr, 0, 0)); p.place('scepter', T4(p.world('hand.R') @ g) @ r3(178 * ease(f / 5), 0, -4).to_4x4() @ T4(-g)); return p
        ang = spin_down(min(f, 92))[1]; u = spin_down(f)[0]
        away = min(f - 25, 39.4); fly = (.16 * away, .2 * away, .95 * away - .0265 * away ** 2)      # the plug lands behind him and stays there
        if f < 94:      # round and round, like bath water
            r = 3.2 * bump(f, 46, 98); a = radians(ang); c = V((sin(a) * r, .3 - cos(a) * r + .0, 0)); z = lerp_(0, -4.75, u); BW = T4(V((c.x, c.y, z))) @ about((0, 0, D), r3(-14 * u + 5, 16 * u * sin(f * .5), ang)); fl = sin(f * .95); q = dict(horn=((22 * u, -10 * u), (22 * u, -10 * u)), curl=(-40 * u, -40 * u), crest=16 * u, front=-.5 * u, side=(-.6 * u, -.6 * u))
            hp = V((0, .25 * u, -.6 * u)); p = pose(**q, wave=(0, 0, ang), woff=(0, 0, -7.4 * u ** 1.6), wsc=1 - .5 * u, plug=(0, 0, 0), bworld=BW, hips=(0, 10 * fl * u, 0), hoff=tuple(hp), spine=(4, 8 * fl * u, 0), chest=(4, 10 * fl * u, 0), head=(-12, -10 * fl, 14 * sin(f * .6)), jaw=28, brow=(-22, .2), lid=-22, hands=(V((4.3, -.4 + .8 * fl, 7.4 + 1.1 * fl)) + V(Q), V((-4.3, -.4 - .8 * fl, 7.4 - 1.1 * fl)) + V(Q)), turn=((-150, 0, 0), (-150, 0, 0)), open_=(70, 70), elbow=((1, .5, .1), (-1, .5, .1)), feet=((.5, -.6, 0), (-.5, .6, 0)), wig_s=(20 * fl, 26 * u), cape=(30, 30), belly=.2 * fl, horse=(20 * fl, 14 * fl), crown=(0, 12 * fl, 0), coff=(0, 0, .3 * abs(fl) * u))
            j = min(1, (f - 46) / 26); s0 = V((-3.0, -2.2, 9.6)); s1 = V((5.6, -3.2, 5.55)); p.place('scepter', T4(s0.lerp(s1, j) + Z * 26 * j * (1 - j)) @ r3(178 + 720 * j, 0, 0).to_4x4() @ T4(-g)); p.place('plug', T4(V(BONES['plug'][0]) + V(fly)) @ r3(-35 * away, 0, 0).to_4x4() @ T4(-V(BONES['plug'][0]))); p.scale['plug'] = 1 / (1 - .5 * u); return p
        # ---- in the puddle. He is sure it is deep
        wob = 5 * math.exp(-(f - 94) / 9) * sin(f * 1.7); paddle = tr(f, (94, 0), (102, 1), (146, 1), (152, 0)); sit = my.ease((f - 160) / 12); st_ = f * .62; roll = 7 * sin(st_ * .5) * paddle; air = tr(f, (94, 1.6), (101, 0, 'in'), (105, .35, 'out'), (109, 0, 'in'))
        lie = T4(G + V((0, 1.3, 2.95 + air))) @ r3(82 + 5 * sin(st_) * paddle, roll, 0).to_4x4() @ T4(-V(BONES['pelvis'][0]) - V((0, 0, .9))); hw = lie if sit <= 0 else SIT(8 * (1 - ease((f - 172) / 10)), .5 * bump(f, 160, 174)); a_, b_ = sin(st_), sin(st_ + pi)
        if 0 < sit < 1: hw = T4(lie.to_translation().lerp(SIT().to_translation(), sit)) @ lie.to_quaternion().slerp(SIT().to_quaternion(), sit).to_matrix().to_4x4()
        arm_ = lambda q: V((0, 0, 0)); q = tau * f * .62 / tau; shy = tr(f, (186, 0), (196, 1)); up = tr(f, (199, 0), (206, 1, 'o')) if end else 0; wv = shy * (1 - up); down = bump(f, 148, 164); drip = tr(f, (170, 0), (178, 1))
        LP = [((-70 + 46 * a_ * paddle, 0, 0), (34 + 22 * b_ * paddle, 0, 0), (40, 0, 0)), ((-70 + 46 * b_ * paddle, 0, 0), (34 + 22 * a_ * paddle, 0, 0), (40, 0, 0))]; LS = [((-84, 0, 13), (12, 0, 0), (-4 + 9 * sin(f * .3), 0, 0)), ((-84, 0, -13), (12, 0, 0), (-4 - 9 * sin(f * .3), 0, 0))]; LG = [tuple(tuple(my.lerp(x, y, sit) for x, y in zip(m, n)) for m, n in zip(A, B)) for A, B in zip(LP, LS)]
        p = pose(woff=(0, 0, -20), bworld=T4(V((-6.3, 2.2, -4.55))) @ about((0, 0, D), r3(178, 6, 58)), hworld=hw, spine=(-14 * (1 - sit), 0, 0), chest=(-16 * (1 - sit) + 4 * sit, 0, 0), neck=(-12 * (1 - sit), 0, 0), head=((-26 + 6 * a_ * paddle) * (1 - sit) + 46 * down + sit * (4 + 7 * shy - 34 * up), 16 * a_ * paddle * (1 - sit) + 12 * shy, 12 * sin(st_ * .5) * paddle + 14 * shy - 10 * up + (22 * sin((f - 148) * .4) * down)), jaw=26 * paddle + 6 * sit - 5 * shy + 15 * up, brow=(-20 + 8 * shy - 8 * up, .18 + .06 * up), lid=-16 * (1 - shy) + 16 * shy - 34 * up, eyes=(-14 * down - 14 * drip * (1 - shy) - 16 * up, 0), legs=LG, belly=.18 * a_ * paddle, wig_s=(0, 0), horse=(16 * a_ * paddle, 0), ring=(0, 0, 0))
        for i, (s, t_) in enumerate(SIDES):      # front crawl in thin air, later one small embarrassed wave
            u_ = st_ + (0 if s > 0 else pi); p.set('upperarm' + t_, *[my.lerp(x, y, sit) for x, y in zip((-150 + 75 * sin(u_) * paddle, -s * 38, 0), ((-52, -s * 34, 0) if not (s > 0) else (-52 - 58 * shy, -s * (34 + 8 * shy), 0)))]); p.set('forearm' + t_, *[my.lerp(x, y, sit) for x, y in zip((-26 + 26 * cos(u_) * paddle, 0, 0), (-30 - (62 * shy if s > 0 else 0), 0, 0))]); p.set('fingers' + t_, -62 + (30 * sin(f * .7) * wv if s > 0 else 0), 0, 0); p.set('hand' + t_, 0, 0, 16 * sin(f * .35) * wv if s > 0 else 0)
        ck = V(BONES['crown'][0]); hd = p.world('head')
        if f < 172: h = tr(f, (94, 9), (120, 26, 'out'), (158, 26), (172, 0, 'in')); top = hd @ (ck + V((0, 0, -.9))); m = T4(V((top.x, top.y, 0)) + V((0, 0, max(top.z, 0) + h))) @ r3(f * 13, f * 5, 0).to_4x4() @ T4(-ck); p.place('crown', m if h > 1.5 else T4(top + V((0, 0, h))) @ r3(4, -8, 0).to_4x4() @ T4(-ck))
        else: b_o = .5 * math.exp(-(f - 172) / 4) * abs(sin((f - 172) * .9)); p.set('crown', 9, -9 + wob, 0, off=(0, -.12, -.95 + b_o))
        g0 = V((5.6, -3.2, 5.55)); p.place('scepter', about((5.6, -3.2, 0), r3(wob, wob * .7, 0)) @ T4(g0) @ r3(180, 0, 0).to_4x4() @ T4(-g)); wk = V(BONES['wig'][0]); peek = tr(f, (94, 0), (176, 0), (182, 1.15, 'o'), (185, 1)); p.set('wig.L', 0, 9 * sin(f * .3) * peek * (1 - up), -8 * shy - 18 * up, off=(0, 0, -1.25 * (1 - peek))); j = min(1, (f - 94) / 9); fl2 = sin(f * .13); p.place('wig', T4(V((-1.0, -1.6, 5.6)).lerp(V((-4.6, -3.7, .5 + .04 * fl2)), ease(j)) + Z * 5 * j * (1 - j)) @ r3(3 * fl2, 4 * fl2, tr(f, (94, 150), (128, 14, 'out')) + 4 * fl2).to_4x4() @ T4(-wk)); pk = V(BONES['plug'][0]); p.place('plug', T4(pk + V(fly)) @ r3(-35 * away, 0, 0).to_4x4() @ T4(-pk)); return p
    go('Wipeout', 210, False, lambda f: mixed(ride(f), wipe(f), ease(f / 4)), {25: 'PLUG_POPS', 92: 'SWITCH_TO_STEP_3', 101: 'SPLASH', 172: 'CROWN'})

    # ---- after the end: he stays in his puddle and waves whenever somebody comes by
    go('Puddle_Wave', 72, True, lambda f: mixed(wipe(330 + f, False), wipe(258 + f, False), f / 72))

    def floating(f):      # adrift in his swim ring, z = 0 is the water
        t = tau * f / 60; b_ = .16 * sin(t); p = pose(woff=(0, 0, -30), hworld=T4(V((.12 * sin(t), 0, -1.3 + b_))) @ r3(-13 + 3 * sin(t - .8), 4 * sin(t + .6), 0).to_4x4() @ T4(-V(BONES['pelvis'][0])), spine=(4, 0, 0), chest=(5 + 2 * sin(t), 0, 0), head=(4 + 3 * sin(t - 1.2), 6 * sin(t), 16 * sin(t - .5)), jaw=5, brow=(-14, .15), lid=14, eyes=(0, 9 * sin(t - .5)), belly=.05 * sin(2 * t), horse=(7 * sin(t - 1), 4 * sin(t)), ring=(3 * sin(t + .5), 0, 0),
                 legs=[((-78 + 7 * sin(t + i * pi), 0, s * 14), (16 + 9 * sin(t + i * pi - .7), 0, 0), (-6, 0, 0)) for i, (s, _) in enumerate(SIDES)]); p.set('puddle', off=(0, 0, -30))
        p.set('upperarm.L', -116, -44, 0); p.set('forearm.L', -34, 0, 20 * sin(2 * t)); p.set('hand.L', 0, 0, 15 * sin(2 * t - .6)); p.set('upperarm.R', -46 + 5 * sin(t), 40, 0); p.set('forearm.R', -34, 0, 0); p.set('crown', 9, -9, 0, off=(0, -.12, -.95))
        for n in ('scepter', 'wig', 'plug'): p.place(n, T4((0, 0, -30)))
        return p
    go('Float', 60, True, floating)

    def cheer(f):      # if he ever wins
        t = tau * f / 48; u = abs(sin(2 * t)); q = V((0, 0, .5 * u)); return ride(f, hips=(-6, 0, 5 * sin(2 * t)), hoff=(0, .12, -.42 + .42 * u), chest=(-12, 0, 7 * sin(2 * t)), head=(-16 + 5 * sin(4 * t), 6 * sin(2 * t), 0), jaw=20 + 8 * u, brow=(-14, .14), lid=-6, eyes=(6, 0), hands=(V((4.3, -.7, 8.2)) + V(Q) + q, V((-4.2, -.7, 7.7)) + V(Q) + q), turn=((-160, 20, 0), (-14, -12, 0)), open_=(0, 0), staff=(-6, -14 + 6 * sin(2 * t), 0), coff=(0, 0, .16 * u), belly=.16 * sin(4 * t), side=(.8 * u, .8 * u), front=.6 * u)
    go('Cheer', 48, True, cheer)


def lerp_(a, b, t): return a + (b - a) * t
