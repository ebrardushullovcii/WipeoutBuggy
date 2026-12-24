"""One skeleton for all three cases, and every clip. Poses are lists of numbers at key frames, frames count from 1."""
from base import *
import big as B_, middle as M_, small as S_
LR = (('_L', 1), ('_R', -1)); side = lambda p, s: V((p[0] * s, p[1], p[2]))


def bones():
    b = {}; add = lambda n, p, q, par: b.__setitem__(n, (V(p), V(q), par)); add('root', (0, 0, 0), (0, 0, 1), None)
    add('big_body', (0, 0, .1), (0, 0, 5), 'root'); add('big_lid', B_.HINGE, B_.HINGE + V((0, -2, .7)), 'big_body'); add('big_jaw', (0, -1.6, 6.3), (0, -2.9, 5.8), 'big_body'); add('big_flap', B_.FLAP, B_.FLAP + Z * 3, 'big_body'); add('big_handle', B_.GRIP, B_.GRIP + Z, 'big_lid'); add('big_tag', B_.TAG, B_.TAG - Z, 'big_lid')
    for t, s in LR:
        e = side(B_.EYE, s); add('big_eye' + t, e, e - Y, 'big_body'); add('big_lid' + t, e, e + V((0, -1, .7)), 'big_body'); J = [side(p, s) for p in (B_.S0, B_.S1, B_.S2, B_.S3)]
        for i, par in enumerate(('big_body', 'big_arm1' + t, 'big_arm2' + t)): add('big_arm%d%s' % (i + 1, t), J[i], J[i + 1], par)
    add('mid_body', (0, 0, .95), (0, 0, 3.4), 'root'); add('mid_lid', M_.HINGE, M_.HINGE + V((0, -1.4, .5)), 'mid_body'); add('mid_jaw', (0, -1, 3.8), (0, -2, 3.4), 'mid_body'); add('mid_lids', (0, -1.2, 6.2), (0, -2.2, 6.5), 'mid_body'); add('mid_handle1', M_.GRIP, M_.GRIP2, 'mid_lid'); add('mid_handle2', M_.GRIP2, M_.GRIP2 + Z, 'mid_handle1')
    for t, s in LR: e = M_.EYES[t][0]; add('mid_eye' + t, e, e - Y * .8, 'mid_body')
    for n, p in M_.WHEELS.items(): add('mid_wheel_' + n, p, p - Z * .6, 'mid_body')
    add('small_body', (0, 0, .8), (0, 0, 1.6), 'root'); add('small_lid', S_.HINGE, S_.HINGE + V((0, -.6, .2)), 'small_body'); add('small_jaw', (0, -.45, 1.15), (0, -.95, 1.0), 'small_body'); add('small_lids', (0, S_.EYE.y, S_.EYE.z), (0, S_.EYE.y - .5, S_.EYE.z + .2), 'small_body')
    for t, s in LR: e = side(S_.EYE, s); add('small_eye' + t, e, e - Y * .4, 'small_body')
    for n, h in S_.HIP.items(): add('small_leg1_' + n, h, S_.knee(n), 'small_body'); add('small_leg2_' + n, S_.knee(n), S_.foot(n), 'small_leg1_' + n)
    add('tail', S_.TAIL, S_.TAIL + V((0, .4, .3)), 'root'); add('tongue', M_.TIE, M_.TIE - Z, 'root'); return b


BONES = bones(); assert len(BONES) <= 45, len(BONES)
H0 = lambda n: BONES[n][0]
SCALED = ('tail', 'small_leg1_FL', 'small_leg1_FR', 'small_leg1_BL', 'small_leg1_BR', 'big_body', 'mid_body', 'small_body')
CASE = V((0, -1.75, 11.95)); SOCKS = ('small_leg1_FL', 'small_leg1_FR', 'small_leg1_BL', 'small_leg1_BR'); tiny_ = lambda p: about(p, None, (0, 0, 0), .001)


def lerp(a, b, t): return V(a).lerp(V(b), t) if isinstance(a, (tuple, V)) else a + (b - a) * t
EASE = {'s': ease, 'l': lambda t: t, 'in': lambda t: t * t, 'in3': lambda t: t ** 3, 'out': lambda t: 1 - (1 - t) ** 2, 'o': over}


class Keys:
    """keys: (frame, {name: value}, easing). A name that a key leaves out glides on to the next key that has it. 'home' in a key brings everything back."""
    def __init__(s, home, keys, zero):
        s.zero = zero; keys = sorted(keys, key=lambda k: k[0]); names = set(home) | {n for k in keys for n in k[1]}; s.tr = {}
        for n in names:
            d = home.get(n, zero.get(n, 0)); q = [(1, d, 's')]
            for k in keys:
                f, v = k[0], k[1]; e = k[2] if len(k) > 2 else 's'
                if n in v: q.append((f, v[n], e))
                elif 'home' in v: q.append((f, d, e))
            if len(q) > 1 and q[1][0] == 1: q = q[1:]
            s.tr[n] = q
    def __call__(s, f):
        out = {}
        for n, q in s.tr.items():
            if f <= q[0][0]: out[n] = q[0][1]; continue
            out[n] = q[-1][1]
            for a, b in zip(q, q[1:]):
                if f <= b[0]: out[n] = lerp(a[1], b[1], EASE[b[2]]((f - a[0]) / max(1e-6, b[0] - a[0]))); break
        return out


def limb(a, l1, l2, h, pole):
    """Where the joint between two parts goes, and the end if it can be reached."""
    d = h - a; L = min(max(d.length, abs(l1 - l2) + .02), (l1 + l2) * .995); d = d.normalized() if d.length > 1e-5 else V((0, 0, -1)); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); y = sqrt(max(0, l1 * l1 - x * x)); p = pole - d * pole.dot(d); p = p.normalized() if p.length > 1e-4 else V((1, 0, 0)); return a + d * x + p * y, a + d * L


def aim(p0, d0, p1, d1, hint0, hint1):
    """Moves a bone from its rest place and direction to a new one without twisting it."""
    return Matrix.Translation(p1) @ (B_.arm_frame(d1, hint1) @ B_.arm_frame(d0, hint0).transposed()).to_4x4() @ Matrix.Translation(-V(p0))


def eye_turn(look, dizzy, k=1):
    """look: (sideways, up) in degrees. dizzy 0 to 1 turns the spiral to the front, k spins it."""
    return rot(0, k * dizzy, 0) @ rot(-look[1], 0, look[0]) @ rot(0, 0, 180 * (1 if dizzy else 0))


# ------------------------------------------------------------------ the big one
HANDS = {'hL': tuple(B_.S2), 'hR': tuple(side(B_.S2, -1))}
BIG0 = dict(pos=(0, 0, 0), yaw=0, back=0, front=0, left=0, right=0, lid=0, lidroll=0, jaw=0, blinkL=0, blinkR=0, look=(0, 0), brow=0, flap=0, grip=0, tag=0, tagr=0, tagz=0, tagp=(0, 0, 0), eye=0, dizzy=0, size=1, gL=0, gR=0, wL=(5, -2, 0), wR=(-5, -2, 0), aL=(0, -.25, -1), aR=(0, -.25, -1), pL=(1, .1, .1), pR=(-1, .1, .1), case=0, cpos=(0, 0, 0), crot=(0, 0, 0), sock=0, **HANDS)
def big(p):
    p = {**BIG0, **p}; w = {'root': Matrix()}
    b = Matrix.Translation(V(p['pos'])) @ rot(0, 0, p['yaw']).to_4x4() @ about((0, -2.2, 0), rot(p['front'])) @ about((0, 2.2, 0), rot(-p['back'])) @ about((4.5, 0, 0), rot(0, p['left'])) @ about((-4.5, 0, 0), rot(0, -p['right'])) @ about((0, 0, 0), None, (0, 0, 0), p['size']); R = b.to_3x3().normalized(); w['big_body'] = b
    w['big_lid'] = b @ about(B_.HINGE, rot(-p['lid'], p['lidroll'])); w['big_jaw'] = b @ about(H0('big_jaw'), rot(p['jaw'] * 9), (0, 0, -.62 * p['jaw'])); w['big_flap'] = b @ about(B_.FLAP, rot(-p['flap'])); w['big_handle'] = w['big_lid'] @ about(B_.GRIP, rot(p['grip'])); w['big_tag'] = w['big_lid'] @ about(B_.TAG, rot(p['tag'], p['tagr'], p['tagz']), p['tagp'])
    for t, s in LR:
        e = H0('big_eye' + t); dn = V((0, .5, -1.5)) * p['eye']; w['big_eye' + t] = b @ about(e, eye_turn(p['look'], p['dizzy'], s), dn); w['big_lid' + t] = b @ about(e, rot(62 * p['blink' + t[1]], s * p['brow'] * -1), dn)
        S0, S1, S2, S3 = [side(q, s) for q in (B_.S0, B_.S1, B_.S2, B_.S3)]; a = b @ S0; h = (b @ V(p['h' + t[1]])).lerp(V(p['w' + t[1]]), p['g' + t[1]]); k, h = limb(a, (S1 - S0).length * p['size'], (S2 - S1).length * p['size'], h, R @ V(p['p' + t[1]])); hint = V((0, -1, .7)); hw = R @ hint; dr = [(S1 - S0), (S2 - S1), (S3 - S2)]; own = R @ V(p['a' + t[1]]).normalized()
        w['big_arm1' + t] = aim(S0, dr[0], a, k - a, hint, hw); w['big_arm2' + t] = aim(S1, dr[1], k, h - k, hint, hw); w['big_arm3' + t] = aim(S2, dr[2], h, ((h - k).normalized() * .5 + own).normalized(), hint, hw)
    w['tail'] = b @ about(CASE, rot(*p['crot']), p['cpos'], max(.001, p['case'])) if p['case'] > .002 else b @ tiny_(CASE)
    for i, n in enumerate(SOCKS): w[n] = w.get(n, tiny_(H0(n)))
    return w


V0 = 3.6 / 48      # metres per frame at normal speed, so the corner on the ground never slides
def walk(f):
    """Like a wardrobe that two people are moving."""
    t = ((f - 1) / 24) % 2; k = t % 1; s = 1 if t < 1 else -1; q = ease(k); lift = sin(pi * k) ** 1.0; planted, free = -.9 + 1.8 * k, .9 - 1.8 * q; yaw = degrees(math.atan2((free - planted) * s, 9.0)); ctr = (planted + free) / 2; r = 8.5 * lift; tau_ = pi * t
    late = sin(tau_ - .5); land = math.exp(-k * 5) * sin(k * 16); swing = lambda a: sin(tau_ + a)
    return dict(pos=(.28 * -s * lift, ctr, 0), yaw=yaw, **({'right': r, 'left': 0} if s > 0 else {'left': r, 'right': 0}), front=1.5 * lift, lid=3 + 4.5 * abs(land) + 2 * lift, lidroll=2.2 * late, jaw=.12 + .3 * max(0, land) + .1 * lift, look=(-yaw * .9, -3 + 4 * lift), blinkL=.1 * lift, blinkR=.1 * lift, brow=2 * lift, grip=7 * land, tag=-6 * land, tagr=11 * swing(-.9),
                hL=(6.3 + .3 * lift + .35 * swing(0), -.9 - .9 * swing(-.4), 3.9 + .8 * lift + .3 * swing(0)), hR=(-6.3 - .3 * lift + .35 * swing(0), -.9 + .9 * swing(-.4), 3.9 + .8 * lift - .3 * swing(0)))
degrees = math.degrees
HOME = {**BIG0, **walk(1)}


# ------------------------------------------------------------------ the middle one
MID0 = dict(pos=(0, 0, 0), yaw=0, pitch=0, roll=0, lid=0, lidroll=0, jaw=0, blink=0, look=(0, 0), brow=0, h1=0, h1r=0, h2=0, h2r=0, tel=0, tie=0, tier=0, tiez=0, dizzy=0, size=1, wh=(0, 0, 0), wh4=0, wdrop=0, case=0, cpos=(0, 0, 0), crot=(0, 0, 0))
MCASE = V((0, -1.1, 7.7))
def mid(p):
    p = {**MID0, **p}; w = {'root': Matrix()}; b = Matrix.Translation(V(p['pos'])) @ rot(0, 0, p['yaw']).to_4x4() @ about((0, 0, .9), rot(p['pitch'], p['roll']), (0, 0, 0), p['size']); w['mid_body'] = b
    w['mid_lid'] = b @ about(M_.HINGE, rot(-p['lid'], p['lidroll'])); w['mid_jaw'] = b @ about(H0('mid_jaw'), rot(8 * p['jaw']), (0, 0, -.38 * p['jaw'])); w['mid_lids'] = b @ about(H0('mid_lids'), rot(62 * p['blink'], p['brow'])); w['mid_handle1'] = w['mid_lid'] @ about(M_.GRIP, rot(p['h1'], p['h1r'])); w['mid_handle2'] = w['mid_handle1'] @ about(M_.GRIP2, rot(p['h2'], p['h2r']), (0, 0, p['tel']))
    for t, s in LR: w['mid_eye' + t] = b @ about(H0('mid_eye' + t), eye_turn((p['look'][0] * (1 if s > 0 else .8), p['look'][1]), p['dizzy'], s))
    for n, a in zip(('FL', 'FR', 'BL', 'BR'), (*p['wh'], p['wh4'])): w['mid_wheel_' + n] = b @ about(H0('mid_wheel_' + n), rot(0, 0, a), (0, 0, -p['wdrop']))
    w['tongue'] = b @ about((0, 0, -.38 * p['jaw'])) @ about(M_.TIE, rot(p['tie'], p['tier'], p['tiez'])) if 0 else b @ Matrix.Translation((0, 0, -.2 * p['jaw'])) @ about(M_.TIE, rot(p['tie'], p['tier'], p['tiez']))
    w['tail'] = b @ about(CASE, rot(*p['crot']), MCASE - CASE + V(p['cpos']), max(.001, p['case'])) if p['case'] > .002 else b @ tiny_(CASE); return w


def roll(f):
    t = tau * (f - 1) / 24; return dict(pos=(.12 * sin(t), .0, .035 * abs(sin(3 * t))), yaw=5 * sin(t + .6), pitch=2 + 1.6 * sin(2 * t), roll=2.6 * sin(t - .4), lid=3 + 3 * sin(2 * t + .8), lidroll=2 * sin(t), jaw=.25 + .2 * sin(2 * t), look=(-6 * sin(t + .6), 2 * sin(2 * t)), blink=-.08, brow=3 * sin(t), h1=-9 + 5 * sin(2 * t - .8), h1r=6 * sin(t - .9), h2=-7 + 9 * sin(2 * t - 1.6), h2r=8 * sin(t - 1.6), tie=-9 + 7 * sin(2 * t - .6), tier=9 * sin(t - .8), wh=(62 * sin(t), -70 * sin(2 * t + 1), 80 * sin(t + 2)), wh4=-66 * sin(2 * t + 2.6))
MHOME = {**MID0, **roll(1)}


# ------------------------------------------------------------------ the small one
FEET = {n: tuple(S_.foot(n)) for n in S_.HIP}
SML0 = dict(pos=(0, 0, 0), yaw=0, pitch=0, roll=0, lid=0, lidroll=0, jaw=0, blink=0, look=(0, 0), brow=0, tail=0, tailr=0, tongue=0, tongr=0, dizzy=0, size=1, stick=1, **{'f' + n: p for n, p in FEET.items()})
def small(p):
    """Feet are given on the ground, before the whole case is moved and turned. stick 0 lets them follow the body."""
    p = {**SML0, **p}; w = {'root': Matrix()}; g = Matrix.Translation(V((p['pos'][0], p['pos'][1], 0))) @ rot(0, 0, p['yaw']).to_4x4(); b = g @ about((0, 0, 1.2), rot(p['pitch'], p['roll']), (0, 0, p['pos'][2]), p['size']); R = b.to_3x3().normalized(); w['small_body'] = b
    w['small_lid'] = b @ about(S_.HINGE, rot(-p['lid'], p['lidroll'])); w['small_jaw'] = b @ about(H0('small_jaw'), rot(10 * p['jaw']), (0, 0, -.09 * p['jaw'])); w['small_lids'] = b @ about(H0('small_lids'), rot(62 * p['blink'], p['brow'])); w['tail'] = b @ about(S_.TAIL, rot(p['tailr'], 0, p['tail'])); w['tongue'] = b @ Matrix.Translation((0, 0, -.05 * p['jaw'])) @ about(S_.TONGUE, rot(p['tongue'], p['tongr']))
    for t, s in LR: w['small_eye' + t] = b @ about(H0('small_eye' + t), eye_turn(p['look'], p['dizzy'], s))
    for n, h in S_.HIP.items():
        k0, f0 = S_.knee(n), S_.foot(n); a = b @ h; f = (g @ V(p['f' + n])).lerp(b @ V(p['f' + n]), 1 - p['stick']); k, f = limb(a, (k0 - h).length * p['size'], (f0 - k0).length * p['size'], f, R @ V((.25 * (1 if n[1] == 'L' else -1), -1 if n[0] == 'F' else 1, 0))); hint = V((1, 0, 0)); hw = R @ hint
        w['small_leg1_' + n] = aim(h, k0 - h, a, k - a, hint, hw); w['small_leg2_' + n] = aim(k0, f0 - k0, k, f - k, hint, hw)
    return w


def run(f, amp=1.):
    """A chihuahua at full speed: fourteen frames for a whole stride."""
    t = tau * (f - 1) / 14; p = dict(pos=(0, 0, .13 + .15 * sin(t + .5)), pitch=9 * sin(t - .6), roll=3 * sin(t), lid=13 + 13 * sin(t + 1.6), lidroll=3 * sin(t), jaw=.55 + .45 * sin(t + 1.2), look=(4 * sin(t), 3), blink=.02, brow=0, tail=16 * sin(2 * t), tailr=10 * sin(t), tongue=-20 + 16 * sin(t), tongr=8 * sin(t))
    for n, x0 in FEET.items(): a = t + {'FL': 0, 'FR': .7, 'BL': 3.0, 'BR': 3.7}[n]; p['f' + n] = (x0[0] * .92, x0[1] - .52 * sin(a) * amp, x0[2] + .34 * max(0, cos(a)))
    return p
SHOME = {**SML0, **run(1)}


def keyed(fn, home, keys, zero, fx=None, shift=None):
    K = Keys(home, keys, zero)
    def pose(i):
        f = i + 1; p = K(f); p = fx(f, p) or p if fx else p; w = fn(p); return shift(f, w) or w if shift else w
    return pose
kb = lambda keys, fx=None, shift=None, home=None: keyed(big, HOME if home is None else home, keys, BIG0, fx, shift)
km = lambda keys, fx=None, shift=None, home=None: keyed(mid, MHOME if home is None else home, keys, MID0, fx, shift)
ks = lambda keys, fx=None, shift=None, home=None: keyed(small, SHOME if home is None else home, keys, SML0, fx, shift)
def shake(p, f, a, n=0, key='pos'): j = a * (1 if f % 2 else -1); p[key] = tuple(V(p[key]) + V((j, 0, 0))) if key == 'pos' else p[key] + j
def add(p, **k):
    for n, v in k.items(): p[n] = tuple(V(p[n]) + V(v)) if isinstance(v, tuple) else p[n] + v
wob = lambda f, f0, d, w: math.exp(-(f - f0) / d) * sin((f - f0) * w) if f > f0 else 0      # rings out after a bang


CLIPS = {}      # name: (frames, loops, who, pose)
def C(name, n, loop, who, pose): CLIPS[name] = (n, loop, who, pose)
exec(open(os.path.join(HERE, 'clips.py')).read())


def build(arm):
    for n, (k, loop, who, pose) in CLIPS.items(): world_clip(arm, BONES, n, k, loop, pose, SCALED)
