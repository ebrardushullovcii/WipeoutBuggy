"""Planet Gouda's clips, 30 fps, in place. A pose is a handful of numbers (P0 below), clips mix them, and pose() turns them into bones.
The ball is squashed around the point where it touches the ground, and everything that sits on it is carried along without being squashed itself."""
from base import *
import gouda as G
from gouda import BONES, C, WRI, WHEEL, BELLY, SIDES, MOUSE, SM, flip
from bpy_extras import anim_utils
tr = my.track; ease = my.ease; bump = my.bump; I4 = Matrix.Identity(4); I3 = Matrix.Identity(3)
def rot(x=0, y=0, z=0): return my.rot(x, y, z)
def spin(p, Q): p = V(p); return T4(p) @ Q.to_4x4() @ T4(-p)
FACE = V((0, -7.0, 7.8))

# fing: how far the big finger is out of her right fist, 0 hides it. The fist grows a little with it, wag tilts it.
# gnd: 1 while she's on the ground, then boots, cheese and tail are lifted out of it.
# name: value at rest. Angles in degrees. Turning about x: positive leans forward or down. aL and aR move the wrists from where they hold the wheel.
P0 = dict(off=(0, 0, 0), rot=(0, 0, 0), k=(1, 1, 1), mid=0, size=1, bel=1, belo=(0, 0, 0), hr=(0, 0, 0), hs=1, ho=(0, 0, 0), jaw=0, jo=(0, 0, 0), ck=(1, 1), cko=(0, 0, 0), eye=(0, 0), eyeR=(0, 0), lid=(0, 0), brow=(0, 0), browR=(0, 0),
          ear=(0, 0), earR=(0, 0), tip=(0, 0), nose=(0, 0, 1), wh=(0, 0), aL=(0, 0, 0), aR=(0, 0, 0), rL=(0, 0, 0), rR=(0, 0, 0), hold=(1, 1), pole=(1, -.35, -.5), fing=0, wag=0, wo=(0, 0, 0), wr=(0, 0, 0), wL=0, leg=(0, 0), legz=(0, 0), foot=(0, 0),
          tx=(0, 0, 0, 0, 0), tz=(0, 0, 0, 0, 0), helm=(0, 0, 0), helo=(0, 0, 0), badge=0, moon=(.001, 0), gnd=1, ton=(0, 0, 0), tos=1, pack=0, crown=0)
def mix(a, b, k):
    if k <= 0: return dict(a)
    if k >= 1: return dict(b)
    out = {}
    for n, d in P0.items():
        x, y = a.get(n, d), b.get(n, d); out[n] = tuple(p * (1 - k) + q * k for p, q in zip(x, y)) if isinstance(d, tuple) else x * (1 - k) + y * k
    return out
def add(a, **q):
    """The pose with some numbers added."""
    o = dict(a)
    for n, v in q.items(): d = o.get(n, P0[n]); o[n] = tuple(x + y for x, y in zip(d, v)) if isinstance(d, tuple) else d + v
    return o
def sq(z): return (z ** -.5, z ** -.5, z)      # flat and wide, or tall and thin


def pose(q):
    p = {n: q.get(n, d) for n, d in P0.items()}; assert not set(q) - set(P0), set(q) - set(P0); L = {}; k = V(p['k']); A = V((0, 0, C.z * p['mid']))
    S = lambda v: V((A.x + (v.x - A.x) * k.x, A.y + (v.y - A.y) * k.y, A.z + (v.z - A.z) * k.z))
    def lean(h, a=.85):
        n = (V(h) - C); n = n.normalized() if n.length > .3 else Z.copy(); m = V((n.x / k.x, n.y / k.y, n.z / k.z)).normalized(); return Quaternion().slerp(n.rotation_difference(m), a).to_matrix()
    def carry(h, Q=I3, off=(0, 0, 0), s=1, a=.85): h = V(h); return T4(S(h) + V(off)) @ (lean(h, a) @ Q).to_4x4() @ Matrix.Scale(s, 4) @ T4(-h)
    H = {n: V(b[0]) for n, b in BONES.items()}; own = lambda n, Q=I3, off=(0, 0, 0), s=1: T4(H[n] + V(off)) @ Q.to_4x4() @ Matrix.Scale(s, 4) @ T4(-H[n])
    L['root'] = T4(C) @ Matrix.Scale(p['size'], 4) @ T4(-C); B = T4(V(p['off'])) @ spin(C, rot(*p['rot'])); L['body'] = B; L['squash'] = T4(A) @ Matrix.Diagonal((*k, 1)) @ T4(-A)
    b = p['bel']; L['belly'] = T4(S(BELLY) + V(p['belo'])) @ Matrix.Diagonal((k.x * b, k.y * b, k.z * b, 1)) @ T4(-BELLY)
    # the face stays a face: carried by its middle
    Q = lean(FACE) @ rot(*p['hr']); L['head'] = T4(S(FACE) + V(p['ho'])) @ Q.to_4x4() @ Matrix.Scale(p['hs'], 4) @ T4(-FACE); L['jaw'] = own('jaw', rot(p['jaw']), p['jo']); L['tongue'] = own('tongue', I3, p['ton'], p['tos']); L['nose'] = own('nose', rot(p['nose'][0], 0, p['nose'][1]), (0, 0, 0), p['nose'][2])
    for i, (s, t) in enumerate(SIDES):
        L['cheek' + t] = own('cheek' + t, I3, (s * p['cko'][0], p['cko'][1], p['cko'][2]), p['ck'][i]); e = p['eye'] if i == 0 else tuple(x + y for x, y in zip(p['eye'], p['eyeR'])); L['eye' + t] = own('eye' + t, rot(e[0], 0, e[1])); L['lid' + t] = own('lid' + t, rot(p['lid'][i])); w = p['brow'] if i == 0 else tuple(x + y for x, y in zip(p['brow'], p['browR'])); L['brow' + t] = own('brow' + t, rot(0, s * w[1], 0), (0, .62 * max(0, w[0]), w[0])); L['whiskers' + t] = own('whiskers' + t, rot(0, -s * p['wh'][1], s * p['wh'][0]))
        w = p['ear'] if i == 0 else tuple(x + y for x, y in zip(p['ear'], p['earR'])); L['ear_1' + t] = carry(H['ear_1' + t], rot(w[0], s * w[1], 0)); L['ear_2' + t] = own('ear_2' + t, rot(p['tip'][0], s * p['tip'][1], 0)); L['leg' + t] = carry(H['leg' + t], rot(p['leg'][i], 0, s * p['legz'][i]), a=.5); L['foot' + t] = own('foot' + t, rot(p['foot'][i]))
    B3 = B.to_3x3().inverted(); up = lambda M, pts: B3 @ V((0, 0, p['gnd'] * max(0, .02 - min((B @ M @ V(q)).z for q in pts))))      # way out of the ground, in the body's space
    for s, t in SIDES:
        sole = [(s * ANKLE.x + x, y, SOLE[4]) for x in (SOLE[0], SOLE[1]) for y in (SOLE[2], SOLE[3])]; M = L['leg' + t] @ L['foot' + t]; L['foot' + t] = L['leg' + t].inverted() @ T4(up(M, sole)) @ M
    L['pack'] = carry(H['pack'], rot(p['pack'])); L['pack'] = T4(up(L['pack'], PACK)) @ L['pack']; n = (H['badge'] - C).normalized(); L['badge'] = carry(H['badge'], Matrix.Rotation(radians(p['badge']), 3, n)); L['helmet'] = own('helmet', rot(*p['helm']), p['helo']); L['moons'] = own('moons', rot(5 * sin(radians(p['moon'][1])), 5, p['moon'][1]), (0, 0, 0), max(.001, p['moon'][0])); L['crown'] = carry(H['crown'], rot(p['crown']))
    L['tail_1'] = carry(H['tail_1'], rot(p['tx'][0], 0, p['tz'][0]))
    for i in range(1, 5): L['tail_%d' % (i + 1)] = own('tail_%d' % (i + 1), rot(p['tx'][i], 0, p['tz'][i]))
    M = B
    for i in range(5):      # the tail lies on the ground, it doesn't grow through it
        n = 'tail_%d' % (i + 1); h = H[n]; seg = [V(q) for q in TAILS[i]]; N = M @ L[n]
        for _ in range(3):
            a = N @ h; q, z = min(((N @ q, (N @ q).z - r) for q, r in zip(seg, TAILR[i])), key=lambda k: k[1]); d = q - a
            if z > -.02 or p['gnd'] <= 0: break
            w = V((d.x, d.y, max(-d.length * .95, min(d.length * .95, d.z - z * p['gnd'] + .02)))); f = sqrt(max(.01, d.length ** 2 - w.z ** 2) / max(1e-6, w.x ** 2 + w.y ** 2)); w = V((w.x * f, w.y * f, w.z)); N = T4(a) @ d.rotation_difference(w).to_matrix().to_4x4() @ T4(-a) @ N
        L[n] = M.inverted() @ N; M = N
    # arms: wrists go to the wheel, or to a place on the body
    Wh = T4(S(WHEEL) + V(p['wo'])) @ rot(*p['wr']).to_4x4() @ T4(-WHEEL); Wh = T4(up(Wh, RIM)) @ Wh; hand = {}
    for i, (s, t) in enumerate(SIDES):
        a, e, c = H['arm_1' + t], H['arm_2' + t], H['paw' + t]; q_ = V(p['aL'] if i == 0 else p['aR']); r_ = p['rL'] if i == 0 else p['rR']; h = p['hold'][i]; free = S(c) + q_; g = free.lerp(Wh @ c + q_, h); R_ = rot(*r_)
        if h > 0: R_ = Quaternion().slerp(rot(*p['wr']).to_quaternion(), h).to_matrix() @ R_
        W1, W2, W3 = bend(a, e, c, S(a), g, V((s * p['pole'][0], p['pole'][1], p['pole'][2]))); L['arm_1' + t] = W1; L['arm_2' + t] = W1.inverted() @ W2; W3 = T4(W3) @ R_.to_4x4() @ Matrix.Scale(1 + .3 * p['fing'] * i, 4) @ T4(-c); hand[t] = W3; L['paw' + t] = W2.inverted() @ W3
    L['finger.R'] = own('finger.R', rot(0, p['wag'], 0), (0, 0, 0), max(.001, p['fing']))
    if p['wL'] > 0:      # the wheel hangs in her left paw
        M = hand['.L']; w = p['wL']; L['cheese'] = T4((Wh @ WHEEL).lerp(M @ WHEEL, w)) @ Wh.to_quaternion().slerp(M.to_quaternion(), w).to_matrix().to_4x4() @ T4(-WHEEL); L['cheese'] = T4(up(L['cheese'], RIM)) @ L['cheese']
    else: L['cheese'] = Wh
    return L


ANKLE = V(G.ANK); SOLE = (-.95, .95, -7.1, -4.45, .02); RIM = [WHEEL + V((2.08 * cos(k * tau / 16), y, 2.08 * sin(k * tau / 16))) for k in range(16) for y in (-.5, .5)]
PACK = [(3.4, 8.2, 2.05), (-2, 9.3, 5), (2, 9.3, 5), (-2, 7.3, 5), (2, 7.3, 5)]
JOINTS = (0, 9, 18, 27, 35, len(G.TAIL) - 1); TAILS = [[G.TAIL[k] for k in range(JOINTS[i] + 1, JOINTS[i + 1] + 1, 2)] + [G.TAIL[JOINTS[i + 1]]] for i in range(5)]; TAILR = [[.55 - .4 * min(1, G.TAIL.index(q) / len(G.TAIL)) for q in T] for T in TAILS]


def bend(a, b, c, A, T, pole):
    """Two bones: A is where the shoulder is now, T where the wrist should go. Gives both bones in the body's space and the wrist's place."""
    d = T - A; l1, l2 = (b - a).length, (c - b).length; L = min(d.length, (l1 + l2) * .998); L = max(L, abs(l1 - l2) + .01); d.normalize(); T = A + d * L; p = pole - d * d.dot(pole); p.normalize(); ca = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L); K = A + d * l1 * ca + p * l1 * sqrt(max(0, 1 - ca * ca)); r0 = (c - a).normalized(); bn = (b - a) - r0 * r0.dot(b - a)
    R1 = my.frame3(K - A, p) @ my.frame3(b - a, bn).transposed(); R2 = my.frame3(T - K, p) @ my.frame3(c - b, bn).transposed(); return T4(A) @ R1.to_4x4() @ T4(-a), T4(K) @ R2.to_4x4() @ T4(-b), T


# ------------------------------------------------------------------ the basic loop
def walk(f, N=40):
    """One soft bounce. Frame 1 is the squash, frame 20 the top, 1.4 m up. Her feet run ten steps in the air."""
    t = tau * f / N; g = f % N; u = (g - 5) / 29; z = 1.4 * 4 * u * (1 - u) if 0 < u < 1 else 0; low = 1 - min(1, z / 1.0)
    kz = 1 - .15 * math.exp(-((min(g, N - g)) / 3.2) ** 2) + .05 * bump(g, 4, 14) + .03 * bump(g, 28, 38); r = tau * f / 8; amp = 40 * (1 - .55 * low)
    lag = sin(t - 1.0); fl = cos(t - .7); bl = max(0, 1 - abs(g - 27) / 3)
    return dict(off=(0, 0, z), rot=(3 * sin(t + .6), 1.6 * sin(t), 0), k=sq(kz), bel=1 + .035 * sin(2 * t - 1), belo=(0, 0, -.16 * fl), hr=(2 * sin(t - .4), 0, 0), jaw=-9 + 9 * sin(2 * t + .5), ck=(1 + .05 * sin(2 * t + 2), 1 + .05 * sin(2 * t + 2.6)), cko=(.04 * sin(2 * t), 0, -.13 * fl), eye=(4 + 4 * sin(t), 5 * sin(t + 1)), lid=(4 + 84 * bl, 4 + 84 * bl), brow=(.12 * sin(t - .5), 0),
                ear=(-9 * fl, 5 * fl), tip=(-13 * cos(t - 1.3), 4 * lag), nose=(6 * sin(2 * t), 5 * sin(3 * t), 1 + .06 * sin(4 * t)), wh=(4 * lag, 8 * fl), wo=(0, 0, -.10 * fl), wr=(0, 4 * sin(t), 0), leg=(-22 + amp * sin(r), -22 - amp * sin(r)), foot=(10 + 24 * sin(r - 1.1), 10 - 24 * sin(r - 1.1)),
                tx=(7 * fl, 4 * cos(t - 1.4), 3 * cos(t - 2), 3 * cos(t - 2.6), 5 * cos(t - 3.2)), tz=(3 * sin(t - .4), 5 * sin(t - 1), 6 * sin(t - 1.7), 7 * sin(t - 2.4), 9 * sin(t - 3)), helm=(5 * sin(t - 1.2), 6 * fl, 0), helo=(0, 0, .12 * max(0, fl)), badge=7 * lag, pack=-3 * fl, crown=6 * lag)
HOME = walk(0)


def from_home(f, last, fn, a=7, b=10):
    q = fn(f); q = mix(HOME, q, ease(f / a)) if a else q; return mix(q, HOME, ease((f - (last - b)) / b)) if b else q
def shake(f, a=1., s=1.): return a * sin(f * 2.4 * s) * .6 + a * sin(f * 3.7 * s + 1) * .4
def run(f, a=34, mean=-22, T=8): r = tau * f / T; return dict(leg=(mean + a * sin(r), mean - a * sin(r)), foot=(8 + 22 * sin(r - 1.1), 8 - 22 * sin(r - 1.1)))


# ---- breathing in. All three poses meet in GULP
def gulp(f):
    a = tau * f / 20; w = sin(a); return dict(off=(0, .1 * sin(2 * a), .35 + .05 * w), rot=(9 + .8 * w, .7 * sin(2 * a), 0), k=(1.05, 1.07, 1.02 + .012 * sin(2 * a)), bel=.97 + .02 * w, hr=(-9, 0, .8 * sin(2 * a)), hs=1.24 + .012 * sin(2 * a), ho=(0, -.35, -.1), belo=(0, .5, -.45), jaw=25 + 2 * sin(2 * a), jo=(0, -.75, -.35), ck=(1.2 + .05 * w, 1.2 - .05 * w), cko=(.35 + .03 * w, .1, .05), eye=(12, 2 * w), eyeR=(0, -4 * w), lid=(30 + 3 * w, 30 - 3 * w), brow=(-.25, -14), ear=(44 + 5 * w, 4), earR=(-3 - 4 * sin(a + 1), 0), tip=(26 + 9 * sin(2 * a), 0), nose=(-12, 0, 1.05), wh=(42 + 7 * sin(2 * a), 5 * w), ton=(0, -.25 + .1 * w, .1), wo=(3.4, .5, .75), wr=(-8, 14 + 3 * w, 22), hold=(1, 0), aR=(.2, -.3, .5), leg=(-32, -32), foot=(8 + 3 * w, 8 - 3 * w), legz=(6, 6), tx=(-12, -5 + 2 * w, -4, -3, 6 * w), tz=(10 * w, 8 * sin(a - .7), 8 * sin(a - 1.4), 8 * sin(a - 2), 10 * sin(a - 2.6)), helm=(20 + 3 * w, 0, 0), badge=9 * sin(2 * a), crown=22 + 4 * w)
GULP = gulp(0)
def inhale_in(f):
    b = dict(rot=(-11, 0, 0), k=sq(1.06), hr=(-6, 0, 0), jaw=-16, ck=(1.12, 1.12), eye=(-14, 0), lid=(-8, -8), brow=(.4, 10), ear=(-16, 8), tip=(-10, 0), wo=(0, 0, .1), leg=(-26, -26), wh=(-10, 8), tx=(8, 6, 4, 4, 6))
    return mix(mix(HOME, b, ease(f / 13)), GULP, my.over(ease((f - 14) / 21), 1.1) if f > 14 else 0)
def swallow(f):
    s = dict(GULP); s.update(jaw=-17, jo=(0, 0, 0), hs=1.02, ho=(0, 0, 0), ck=(1.42, 1.42), cko=(.2, 0, .1), lid=(80, 80), brow=(.1, 0), rot=(4, 0, 0), k=sq(.96), ton=(0, .1, 0)); d = dict(s); g = sin(pi * ease((f - 7) / 8)) if 7 < f < 15 else 0; d.update(ck=(1.05, 1.05), lid=(-6, -6), brow=(.5, 8), bel=1.0 + .16 * g, belo=(0, -.3 * g, -.2 * g), k=sq(.96 - .04 * g), eye=(10, 0))
    return mix(mix(mix(GULP, s, ease(f / 3)), d, ease((f - 6) / 4)), GULP, ease((f - 14) / 6))


# ---- the burp. Cheeks full, one finger up: one moment, please
def burp(f):
    w = ease(f / 7) * (1 - ease((f - 32) / 2)); t = ease((f - 8) / 24); j = shake(f, .35 + .9 * t); fu = dict(off=(.05 * j, 0, 0), rot=(-5 - 4 * t, .8 * j, 0), k=(1.03 + .05 * t, 1.03 + .05 * t, 1.02 + .03 * t), bel=1.02 + .08 * t, hr=(-3 - 4 * t, 0, 0), hs=1.03, jaw=-19, ck=(1.42 + .16 * t + .02 * j, 1.42 + .16 * t - .02 * j), cko=(.3, -.1, .12), eye=(-4, tr(f, (0, 0), (10, 0), (14, -22), (20, -22), (24, 20), (30, 20), (33, 0))), lid=(-12, -12), brow=(.35 + .2 * t, 9), ear=(-10 - 5 * t, 6 + 2 * j), tip=(-8, 0), nose=(-8, 4 * j, 1), wh=(-14, 12 + 5 * j), aR=(-4.4, -.8, 5.7 + .1 * j), rR=(0, 0, 0), hold=(1, 0), fing=1 + .25 * bump(f, 5, 12), wag=tr(f, (0, 0), (11, 0), (15, -13), (19, 13), (23, -13), (27, 13), (31, 0)), wo=(.25, 0, 0), wr=(0, -8, 0), leg=(-20, -20), foot=(-10, -10), legz=(4, 4), tx=(10, 8, 6, 5, 8), tz=(0, 0, 0, 0, 6 * j), badge=5 * j, helm=(0, 3 * j, 0))
    e = max(0, f - 33); a = math.exp(-max(0, e - 9) / 5); j = shake(f, 1.6 * a); bl = dict(off=(0, 1.5 * a * ease(e / 3), .12 * abs(j) * a), rot=(9 * a + .8 * j, .8 * j, 0), k=(1 - .04 * a, 1 + .06 * a, 1 - .04 * a), bel=1 - .06 * a, belo=(0, .7 * a, .15 * j - .5 * a), hr=(-6 * a, 0, 1.4 * j), hs=1 + .30 * a, ho=(0, -.6 * a, .25 * a), jaw=31 * a - 6 * (1 - a), jo=(0, -.8 * a, -.4 * a), ck=(1 - .12 * a + .07 * j, 1 - .12 * a - .07 * j), cko=(.15 * a, .2 * a, .12 * j), ton=(0, -.7 * a, .15 * j * a), tos=1 + .25 * a, eye=(-3, 0), lid=(62 * a, 62 * a), brow=(.3 * a, -8 * a), ear=(-46 * a + 5 * j, 6 * a), tip=(-34 * a + 9 * j, 0), nose=(-16 * a, 0, 1), wh=(-34 * a + 9 * j, 10 * j), wo=(3.2 * a, .5 * a, .6 * a), wr=(-8 * a, 14 * a, 20 * a), aR=(-3.6 * a, .3, 4.6 * a), rR=(-6 * a, -24 * a, 0), hold=(1, 1 - a), fing=a, wag=9 * j, leg=(-34 * a - 10, -34 * a - 10), foot=(-22 * a, -22 * a), legz=(14 * a, 14 * a), tx=(16 * a, 12 * a, 8 * a, 6 * a, 8 * j), tz=(5 * j, 6 * j, 6 * j, 6 * j, 6 * j), badge=18 * j, helm=(-24 * a, 0, 0), helo=(0, 0, .5 * a), crown=-22 * a)
    sorry = dict(rot=(-3, 0, 4), hr=(3, 0, 5), jaw=-16, ck=(1.08, 1.08), eye=(8, -14), lid=(22, 22), brow=(.35, 16), ear=(4, 10), aR=(1.0, -.75, 3.0), rR=(0, -22, 0), hold=(1, 0), k=sq(.985), leg=(-18, -18), tx=(0, 0, 0, 0, 0), wo=(.2, 0, -.1))
    q = mix(GULP, fu, ease(f / 7)); q = mix(q, bl, ease((f - 32.4) / 1.6)); q = mix(q, sorry, ease((f - 47) / 7)); return mix(q, HOME, ease((f - 57) / 9))


# ---- the hop: flat like a pancake, through the air, jelly
def air(f):
    a = tau * f / 30; w = sin(a); q = dict(gnd=0, off=(0, 0, .15 * w), rot=(4 * w, 5 * sin(a + 1), 0), k=sq(1.07 + .025 * sin(2 * a)), mid=1, bel=1 + .03 * sin(2 * a), belo=(0, 0, .15 * w), hr=(-5, 0, 0), hs=1.04, jaw=13 + 5 * sin(2 * a), ck=(1.1, 1.1), cko=(.1, 0, .16 + .06 * sin(2 * a)), eye=(10 + 4 * w, 8 * sin(a)), lid=(-10, -10), brow=(.45, 6), ear=(-20 + 7 * sin(2 * a), 20 + 8 * sin(2 * a - .5)), tip=(-18 + 10 * sin(2 * a - 1), 12), nose=(-5, 0, 1), wh=(-8, 24 + 8 * sin(2 * a)), aL=(4.6, 2.1, 3.0 + .7 * sin(2 * a)), aR=(-4.6, 2.1, 3.0 - .7 * sin(2 * a)), rL=(0, 105 + 12 * sin(2 * a), 0), rR=(0, -105 + 12 * sin(2 * a), 0), hold=(0, 0), wL=1, pole=(.2, -.1, -1), tx=(26 + 4 * w, 10 + 6 * sin(a - .6), 6 * sin(a - 1.2), 6 * sin(a - 1.8), 8 * sin(a - 2.4)), tz=(9 * w, 9 * sin(a - .7), 10 * sin(a - 1.4), 10 * sin(a - 2), 10 * sin(a - 2.6)), helm=(-8, 8, 0), helo=(.1, 0, .45 + .12 * w), badge=9 * w, crown=-12 + 5 * w, pack=5); q.update(run(f, 38, -10, 7.5)); return q
AIR = air(0)
def pancake(f, k=1.): j = shake(f, .5 * k); return dict(k=(1.33, 1.33, .44 + .006 * j), bel=1.02, hr=(-10, 0, 0), hs=.86, ho=(0, -.1, 1.15), jaw=-12, ck=(1.16, 1.16), cko=(.35, 0, .1), eye=(-20, 0), lid=(-9, -9), brow=(-.62, -6), ear=(-14, 34 + 4 * j), tip=(-10, 16), nose=(-10, 0, 1), wh=(0, 14 + 4 * j), aL=(1.4, 1.6, 2.4), aR=(-1.4, 1.6, 2.4), rL=(0, 0, 55), rR=(0, 0, -55), hold=(0, 0), wL=1, pole=(.7, -.2, .6), leg=(-34, -34), foot=(-18, -18), legz=(20, 20), tx=(-6, 0, 0, 0, 4 * j), tz=(0, 0, 0, 0, 9 * j), pack=-6, helm=(0, 0, 0), badge=4 * j, off=(0, 0, 0), rot=(0, 0, 0))
def flat(f):
    q = mix(HOME, dict(k=sq(1.10), rot=(-4, 0, 0), hr=(-8, 0, 0), eye=(-14, 0), lid=(-10, -10), brow=(.4, 0), ear=(-6, -4), wo=(0, 0, .5), jaw=-14, leg=(-20, -20)), ease(f / 7)); q = mix(q, pancake(f, ease((f - 12) / 22)), ease((f - 7) / 8)); return mix(q, dict(AIR, mid=0, k=sq(1.24)), ease((f - 35) / 4)) if f < 39.5 else AIR
def land(f):
    e = max(0, f - 1); a = math.exp(-e / 8.5) * min(1, e / 2.2); w = cos((e - 3) * .78) * a; q = dict(HOME, gnd=1); kz = 1 - .15 * (1 - ease(e / 4)) * 0 - .46 * w - .1 * math.exp(-((e - 30) / 7) ** 2); s = sin((e - 3) * .78 - .9) * a
    q.update(off=(0, 0, 0), k=sq(max(.52, kz)), rot=(3 * s, 4 * s, 0), hr=(4 * w, 0, 0), hs=1 - .1 * a, ho=(0, 0, .75 * max(0, w)), jaw=26 * a - 9, jo=(0, 0, -.2 * a), ck=(1 + .16 * w, 1 + .16 * w), cko=(.35 * max(0, w), 0, -.55 * w), eye=(0, 0), lid=(-8 * a, -8 * a), brow=(.1 - .6 * max(0, w), 0), ear=(26 * w, 30 * w), tip=(30 * s, 10 * s), wh=(0, 30 * w), belo=(0, 0, -.4 * s), leg=(-30 - 14 * a, -30 - 14 * a), foot=(-20 * a, -20 * a), legz=(16 * a, 16 * a), aL=(2.4 * a, 1.0 * a, 1.6 * a + 1.2 * w), aR=(-2.4 * a, 1.0 * a, 1.6 * a + 1.2 * w), rL=(0, 50 * a, 20 * a), rR=(0, -50 * a, -20 * a), hold=(1 - ease(a * 3), 1 - ease(a * 3)), wL=ease(a * 3), wo=(0, 0, .5 * a), tx=(-6 * w, -8 * s, -8 * s, -8 * s, 9 * w), tz=(4 * s, 8 * s, 10 * s, 10 * w, 12 * s), badge=26 * s, helm=(0, 14 * s, 0), helo=(0, 0, .5 * max(0, -w)), pack=-14 * w, crown=24 * s)
    return mix(mix(AIR, dict(AIR, mid=0, k=sq(1.08)), 1) if f <= 1 else q, HOME, ease((f - 25) / 11)) if f > 0 else AIR


# ---- she sits down and holds her belly
ASIDE = dict(wo=(7.0, 2.6, -4.2), wr=(6, 0, 40))      # the wheel leans against her side
def belly(f):
    a = tau * f / 60; h = lambda c: math.exp(-((f - c) % 60) / 4.) * sin(((f - c) % 60) * .9) if (f - c) % 60 < 20 else 0; j = h(14) + .8 * h(43); r = sin(2 * a)
    return dict(ASIDE, off=(0, .3, .42 * max(0, j)), rot=(-21 - 5 * j, 2 * sin(a), 0), k=sq(.94 + .07 * j), bel=1.06 + .07 * j + .015 * r, belo=(0, -.12, .1 * r), hr=(14 - 6 * j, 0, 4 * sin(a)), jaw=-15 + 30 * max(0, j), ck=(1.1 + .14 * j, 1.1 + .14 * j), eye=(16, 5 * sin(a)), lid=(34 - 46 * max(0, j), 34 - 46 * max(0, j)), brow=(-.62 + .16 * j, 17), ear=(14 - 22 * j, 24 + 8 * j), tip=(16 - 20 * j, 10), nose=(0, 0, 1), wh=(-6, -12 + 16 * j), aL=(.15 + .25 * sin(2 * a), .72, .55 + .28 * cos(2 * a)), aR=(-.15 + .25 * sin(2 * a), .72, .55 - .28 * cos(2 * a)), rL=(8, 14, 0), rR=(8, -14, 0), hold=(0, 0), leg=(-2 - 14 * j, -2 - 14 * j), foot=(-26 + 8 * r, -26 - 8 * r), legz=(16, 16), tx=(-16, -4, 0, 0, 5 * r), tz=(4 * sin(a), 6 * sin(a - .6), 7 * sin(a - 1.2), 8 * sin(a - 1.8), 9 * sin(a - 2.4)), helm=(6, 5 - 10 * j, 0), helo=(0, 0, .4 * max(0, j)), badge=12 * j, crown=-8 * j, pack=6 * j)
SIT = belly(0)
def belly_in(f):
    q = mix(HOME, dict(SIT, k=sq(1.02)), ease(f / 14)); d = sin(pi * min(1, f / 14)); q = add(q, wo=(0, -1.2 * d, 1.1 * d)); b = bump(f, 11, 20); q['k'] = tuple(x * y for x, y in zip(q['k'], sq(1 - .13 * b))); q['hold'] = (1 - ease((f - 9) / 5), 1 - ease(f / 5)); return mix(q, SIT, ease((f - 15) / 5))
def belly_out(f):
    q = mix(SIT, HOME, ease((f - 4) / 18)); d = sin(pi * ease((f - 4) / 16)); q = add(q, wo=(0, -1.4 * d, 1.2 * d), lid=(20 * d, 20 * d)); q['hold'] = (ease((f - 2) / 5), ease((f - 14) / 6)); return q


# ---- WHY: no gravity
def floating(f):
    a = tau * f / 90; b = lambda n, p=0: sin(n * a + p); return dict(gnd=0, off=(.3 * b(1), .3 * b(1, 1), .55 * b(1, .5)), rot=(-74 + 7 * b(1), 9 * b(1, 1.5), 7 * b(1, 2.2)), k=sq(1 + .02 * b(2)), mid=1, bel=1.05 + .03 * b(2), belo=(0, -.15, .1 * b(1)), hr=(22 + 5 * b(1, 1), 0, 7 * b(1)), jaw=-2 + 7 * b(2), ck=(1.08, 1.08), cko=(.1, 0, .12 * b(1)), eye=(24, 14 * b(1)), lid=(-8, -8), brow=(.4, 14), ear=(-12 + 8 * b(1, 2), 18 + 8 * b(1, 1)), tip=(-10 + 10 * b(1, 1), 8 * b(1)), wh=(10 * b(1), 10 * b(2)), aL=(3.8 + .4 * b(1), 2.0, 2.4 + 1.0 * b(1, .7)), aR=(-3.8 + .4 * b(1), 2.0, 2.4 - 1.0 * b(1, .7)), rL=(0, 100 + 16 * b(1), 0), rR=(0, -100 + 16 * b(1), 0), hold=(0, 0), pole=(.2, -.1, -1), wo=(1.4 + .7 * b(1), -4.2 + .5 * b(1, 1), 1.0 + .7 * b(1, 2)), wr=(30 * b(1), 24 * b(1, 1), 25 * b(1, .5)), leg=(-6 + 30 * b(3), -34 + 5 * b(1)), foot=(16 + 22 * b(3, -.9), -14 + 8 * b(1)), legz=(8, 14), tx=(18, 14 + 7 * b(1, -.5), 12 * b(1, -1), 12 * b(1, -1.6), 14 * b(1, -2.2)), tz=(9 * b(1), 12 * b(1, -.7), 13 * b(1, -1.4), 13 * b(1, -2.1), 14 * b(1, -2.8)), helm=(12 * b(1), 14 * b(1, 1), 20 * b(1)), helo=(.5, .2, 1.1 + .4 * b(1, .5)), badge=16 * b(1), crown=9 * b(1), pack=4 * b(1))


# ---- first a lick, then a bite
def attack(f):
    li = bump(f, 5, 24) ** .6 if 5 < f < 24 else 0; u = (f - 5) / 19; lick = dict(rot=(9, 0, 0), off=(0, -.9, 0), hr=(tr(f, (5, 12), (22, -16)), 0, 7), jaw=14, jo=(0, 0, -.2), ton=(.3, -2.7, tr(f, (5, -.5), (22, 1.3))), tos=1.55, ck=(1.12, 1.05), eye=(6, 0), lid=(tr(f, (12, 10), (20, 46)),) * 2, brow=(.35, 8), ear=(8, 10), wh=(12, 10), wo=(2.6, .4, .7), wr=(-6, 10, 18), hold=(1, .0), aR=(.3, -.2, .6), leg=(-30, -30), k=sq(1.02), tz=(0, 6 * sin(f * .5), 8 * sin(f * .5 - .6), 9 * sin(f * .5 - 1.2), 12 * sin(f * .5 - 1.8)))
    back = dict(rot=(-17, 0, 0), off=(0, 1.3, .1), k=sq(1.07), hr=(-12, 0, 0), hs=1.24, jaw=29, jo=(0, -.8, -.4), belo=(0, .6, -.4), ck=(1.05, 1.05), eye=(16, 0), eyeR=(0, 0), lid=(-14, -14), brow=(.3, -14), ear=(-26, 12), tip=(-20, 0), wh=(-20, 14), aL=(3.2, .7, .5), aR=(-2.2, .4, 1.6), rL=(0, 40, 0), rR=(0, -60, 0), hold=(0, 0), wL=1, leg=(-34, -34), foot=(-14, -14), legz=(8, 8), tx=(14, 8, 6, 6, 8), helm=(-12, 0, 0))
    e = max(0, f - 37); d = math.exp(-e / 5) * sin(e * 1.1 + 1.57); chomp = dict(back, rot=(21 + 2 * d, 0, 0), off=(0, -3.1, .9), k=(1.06, 1.0, .95 - .06 * d), hr=(8, 0, 4 * d), hs=1.08, jaw=-19, jo=(0, 0, 0), ck=(1.25 + .1 * d, 1.25 - .1 * d), cko=(.15, 0, -.2 * d), lid=(66, 66), brow=(-.15, -12), ear=(36 * (1 - ease(e / 6)) + 6, 6), tip=(26 * d, 0), wh=(26 * d, 12 * d), leg=(12, 12), foot=(10, 10), tx=(-16, -10, -8, -6, 8 * d), helm=(18 * d, 0, 0), badge=20 * d)
    c = f * .95; chew = dict(rot=(2, 2 * sin(c), 0), jaw=-10 + 9 * sin(c), ck=(1.22 + .12 * sin(c), 1.22 - .12 * sin(c)), jo=(.12 * sin(c * .5), 0, 0), eye=(0, 0), lid=(26, 26), brow=(.3, 8), ear=(0, 6), k=sq(1 + .015 * sin(c)), leg=(-20, -20), wo=(0, 0, -.1))
    q = mix(HOME, lick, ease(f / 6)); q = mix(q, back, ease((f - 21) / 9)); q = mix(q, chomp, ease((f - 33.5) / 3.5) if f < 37 else 1); q = mix(q, chew, ease((f - 41) / 6)); return mix(q, HOME, ease((f - 51) / 9))


def stunned(f):
    a = tau * f / 60; b = lambda n, p=0: sin(n * a + p); return dict(off=(0, 0, 0), rot=(-4 + 5 * b(1, 1.57), 7 * b(1), 0), k=sq(.97 + .015 * b(2)), bel=1.02, hr=(7, 3 * b(1, 1), 7 * b(1)), jaw=6 + 3 * b(2), ton=(.35, -1.35, .02), tos=1.15, ck=(1.03, 1.03), cko=(0, 0, -.12), eye=(16 * b(2), 16 * b(2, 1.57)), eyeR=(-32 * b(2), 0), lid=(24 + 5 * b(1), 34 - 5 * b(1)), brow=(.2, 18), browR=(.15, 0), ear=(14 + 4 * b(1), 26 + 6 * b(1, .8)), earR=(0, -8), tip=(20 + 6 * b(1, 2), 14), wh=(-8, -16 + 4 * b(2)), wo=(0, 0, -.35), wr=(0, 9 * b(1), 0), leg=(-20 + 5 * b(1), -20 - 5 * b(1)), foot=(8, 8), legz=(10, 10), tx=(-3, 0, 0, 0, 0), tz=(5 * b(1), 7 * b(1, -.6), 8 * b(1, -1.2), 9 * b(1, -1.8), 10 * b(1, -2.4)), helm=(5 * b(1), 9 * b(1), 0), badge=9 * b(1), moon=(1, 360 * f / 60), crown=7 * b(1))


# ---- the end: one hiccup, a deep breath, and off she goes like a balloon. The game flies her in loops meanwhile
def wipeout(f):
    h = math.exp(-max(0, f - 19) / 4) * sin((f - 19) * .85) if f >= 19 else 0; s = ease((f - 27) / 32); j = shake(f, 1.3 * s)
    up = ease((f - 33) / 8)      # one moment, please, for the last time
    if f < 63:
        q = dict(rot=(-3 - 5 * h - 6 * s + .7 * j, .8 * j, 0), off=(.06 * j, 0, .8 * max(0, h)), k=tuple(1 + .34 * s + x for x in (-.04 * h, -.04 * h, .09 * h)), bel=1 + .12 * s + .08 * h, hr=(-3 + 3 * s, 0, 0), hs=1 + .06 * s, jaw=-17 + 28 * max(0, h), ck=(1.06 + .42 * s + .02 * j, 1.06 + .42 * s - .02 * j), cko=(.3 * s, -.1 * s, .1), eye=(5, -12 * s), eyeR=(0, 24 * s), lid=(-9 - 4 * s, -9 - 4 * s), brow=(.35 + .25 * s, 14), ear=(-6 - 14 * h, 6 + 26 * s + 3 * j), tip=(-12 * h, 8 * s), wh=(-8, 20 * s + 7 * j), aL=(2.2 * s, .4 * s, 1.4 * s), aR=(-2.2 * s - 1.6 * up, .4 * s - .8 * up, 1.4 * s + 3.6 * up), rL=(0, 60 * s, 0), rR=(0, -60 * s * (1 - up), 0), fing=up * (1 + .25 * bump(f, 37, 45)), wag=tr(f, (0, 0), (44, 0), (48, -13), (52, 13), (56, -13), (60, 0)), hold=(1 - ease(4 * s), 1 - ease(4 * s)), wL=ease(4 * s), leg=(-20 - 14 * s, -20 - 14 * s), foot=(8 - 20 * s, 8 - 20 * s), legz=(16 * s, 16 * s), tx=(14 * s, 8 * s, 6 * s, 5 * s, 6 * s), tz=(0, 0, 3 * j, 4 * j, 6 * j), helo=(0, 0, .3 * s + .5 * max(0, h)), badge=10 * h + 6 * j, crown=9 * h)
        return mix(HOME, q, ease(f / 8))
    e = f - 63; j = shake(f, 1.); z = max(.004, (1 - e / 87) ** 1.15); q = dict(gnd=0, rot=(-8 - 5.2 * e ** 1.22, 34 * sin(e * .21), 40 * sin(e * .13)), k=tuple((1 + .30 * max(0, 1 - e / 6)) * x for x in (1.0 + .05 * sin(e * 1.3), 1.16 - .05 * sin(e * 1.3), 1.0 + .05 * sin(e * 1.3 + 2))), mid=1, size=z, bel=1 + .05 * j, hr=(-8, 0, 3 * j), hs=1.3, ho=(0, -.4, 0), jaw=30 + 3 * j, jo=(0, -.8, -.4), belo=(0, .5, -.4), ton=(.2 * j, -1.0, .3 * j), tos=1.25, ck=(.92 + .1 * j, .92 - .1 * j), cko=(.1, .1, .2 * j), eye=(0, -10), eyeR=(0, 20), lid=(-14, -14), brow=(.12, 14), ear=(-52 + 9 * j, 10), tip=(-36 + 14 * j, 0), wh=(-36 + 9 * j, 9 * j), aL=(3.4, 1.8, 2.6 + .9 * j), aR=(-3.4, 1.8, 2.6 - .9 * j), rL=(0, 105, 0), rR=(0, -105, 0), fing=max(0, 1 - e / 5), hold=(0, 0), wL=1, pole=(.2, -.1, -1), legz=(14, 14), tx=(30 + 5 * j, 14 + 7 * j, 9 * j, 9 * j, 11 * j), tz=(9 * j, 11 * j, 12 * j, 12 * j, 12 * j), helm=(-30, 0, 0), helo=(0, 0, .8), badge=30 * j, crown=-20); q.update(run(f, 44, -14, 6)); return q


# ---- a new moon rises behind the hill
def entrance(f):
    z = tr(f, (0, -18.5), (58, .5, 'out'), (68, 0)); up = my.over(ease((f - 72) / 8), 2.2) if f > 72 else 0; op = ease((f - 66) / 3); t = f * .12
    moon = dict(gnd=0, off=(0, 0, z), rot=(-6 * (1 - op), 3 * sin(t), 0), hr=(0, 0, 0), jaw=-17, ck=(.94, .94), lid=(88 - 98 * op, 88 - 98 * op), eye=(0, tr(f, (66, 0), (74, -20), (82, 18), (87, 0))), brow=(.0 + .5 * op, 6 * op), ear=(-104 * (1 - up), 12 * (1 - up)), tip=(-20 * (1 - up), 0), wh=(-40 * (1 - up), 0), wo=(0, .3, 0), leg=(-20, -20), tx=(0, 0, 0, 0, 0), k=sq(1 - .05 * bump(f, 58, 70) + .05 * bump(f, 71, 80)), helo=(0, 0, .5 * bump(f, 73, 84)), crown=-70 * (1 - up))
    b = burp(min(66, 20 + (f - 82) * .85 + 0)) if f > 82 else moon; q = mix(moon, b, ease((f - 82) / 6)); return mix(q, HOME, ease((f - 111) / 9))


# ---- at the merged towers
def souvenir(f):
    a = tau * f / 120; b = lambda n, p=0: sin(n * a + p); r = b(3); sh = shake(f, 1) * (bump(f, 58, 84)); return dict(rot=(-3, 4 * r + 1.6 * sh, 0), off=(0, 0, .16 * abs(b(6))), k=sq(1 + .02 * b(6)), bel=1 + .02 * b(6), hr=(5, 0, 6 * r + 5 * sh), hs=1.1, jaw=15 + 2.5 * b(6), jo=(0, 0, -.3), ck=(1.24 + .13 * r, 1.24 - .13 * r), cko=(.25, 0, .05 * b(6)), eye=(26, -13), eyeR=(0, 26), lid=(-8, -8), brow=(.42 + .08 * b(6), 12), ear=(6 + 8 * b(3, -.6), 8 + 6 * b(6)), tip=(8 * b(3, -1.2) + 8 * sh, 0), nose=(0, 6 * r, 1), wh=(8, 8 + 10 * b(6)), ton=(0, .3, -.25), wo=(0, .1, -.55), wr=(0, 6 * r, 0), leg=(-22 + 13 * b(6), -22 - 13 * b(6)), foot=(8, 8), tz=(4 * r, 6 * b(3, -.6), 7 * b(3, -1.2), 8 * b(3, -1.8), 9 * b(3, -2.4)), badge=8 * r, helm=(0, 7 * b(3, -.5), 0), crown=6 * r)
def wash(f):
    a = tau * f / 64; b = lambda n, p=0: sin(n * a + p); turn_ = 360 * (f / 64 - .10 * sin(a)); q = dict(rot=(4 * b(2), 5 * b(2, 1.5), turn_), off=(0, 0, .22 * abs(b(4))), k=sq(1.02 + .03 * b(4)), bel=1 + .03 * b(4), hr=(-6, 0, 0), jaw=8 + 8 * b(4), ck=(1.12, 1.12), eye=(-5, 0), lid=(70, 70), brow=(.35, 12), ear=(12 * b(4), 12 + 9 * b(4, 1)), tip=(16 * b(4, -1), 0), wh=(9 * b(4), 12), aL=(1.6, .5, 5.0 + .5 * b(8)), aR=(-1.6 + .5 * b(8, 1), .5, 5.0 + .5 * b(8)), rL=(0, 70, 0), rR=(0, -70, 0), hold=(0, 0), pole=(1, -.2, .1), wo=(0, .6, -.5), wr=(0, 0, 0), tx=(-4, 0, 0, 0, 0), tz=(-16, -20, -20, -18, -16), badge=12 * b(4), helm=(0, 9 * b(4), 0), crown=10 * b(4)); q.update(run(f, 26, -20, 8)); return q
def wash_(f): return dict(from_home(f, 64, wash, 6, 7), rot=mixrot(f)) if 0 < f < 64 else dict(HOME, rot=(HOME['rot'][0], HOME['rot'][1], 360. if f else 0.))
def mixrot(f): w = min(ease(f / 6), ease((64 - f) / 7)); r = wash(f)['rot']; return (HOME['rot'][0] * (1 - w) + r[0] * w, HOME['rot'][1] * (1 - w) + r[1] * w, r[2])
def refuse(f):
    grab = dict(rot=(8, 4, -8), off=(0, -.5, 0), hr=(4, 0, -7), jaw=4, eye=(16, -14), lid=(-10, -10), brow=(.5, 8), ear=(16, 6), aR=(-1.3, -2.2, .2), rR=(0, 0, -50), hold=(1, 0), pole=(1, .4, .2), leg=(-18, -18), wo=(.3, 0, 0), k=sq(1.02), ton=(0, -.6, .1), wh=(10, 10))
    toss = dict(grab, rot=(-9, 0, 2), off=(0, .2, 0), hr=(-10, 0, 0), hs=1.2, jaw=28, jo=(0, -.75, -.35), belo=(0, .5, -.4), eye=(-16, 0), aR=(1.4, -1.0, 4.2), rR=(-20, -70, 0), ear=(-14, 10))
    glp = dict(rot=(-3, 0, 0), jaw=-17, ck=(1.5, 1.5), cko=(.2, 0, .1), lid=(72, 72), brow=(.3, 10), ear=(4, 14), hold=(1, 1), k=sq(.98), leg=(-20, -20), bel=1.02, eye=(0, 0))
    j = shake(f, 1.4) * bump(f, 40, 80); cold = dict(off=(.07 * j, 0, 0), rot=(-4, 1.2 * j, .8 * j), k=(.955, .955, 1.045), hr=(-4, 0, 2.0 * j), hs=.97, jaw=-7 + 5 * j, ck=(.93 + .04 * j, .93 - .04 * j), eye=(-6, -15), eyeR=(0, 30), lid=(-15, -15), brow=(.75, 20), ear=(-6, -10 + 5 * j), tip=(5 * j, -8), wh=(5 * j, 28 + 8 * j), aL=(.9, 1.0, 5.8 + .1 * j), aR=(-.9, 1.0, 5.8 - .1 * j), rL=(-10, 65, 0), rR=(-10, -65, 0), hold=(0, 0), pole=(1, -.2, .2), wo=(0, .5, -.6), leg=(-24 + 5 * j, -24 - 5 * j), foot=(-14, -14), legz=(-4, -4), tx=(14, 12, 10, 9, 8), tz=(j, 2 * j, 3 * j, 3 * j, 4 * j), badge=9 * j, helm=(0, 5 * j, 0), helo=(0, 0, .12 * abs(j)), crown=7 * j)
    s = sin((f - 72) * 1.15); shake_off = dict(rot=(0, 3 * s, 9 * s), hr=(0, 0, 8 * s), jaw=-8, ck=(1.1 + .1 * s, 1.1 - .1 * s), lid=(60, 60), ear=(0, 16 * s), tip=(0, 20 * s), wh=(16 * s, 8), wo=(0, 0, -.2), leg=(-20, -20), badge=16 * s, tz=(6 * s, 7 * s, 8 * s, 8 * s, 8 * s))
    q = mix(HOME, grab, ease(f / 10)); q = mix(q, toss, ease((f - 13) / 8)); q = mix(q, glp, ease((f - 23) / 3)); g = bump(f, 28, 38); q = add(q, bel=.14 * g, belo=(0, -.25 * g, -.2 * g), ck=(-.35 * ease((f - 28) / 5) * (f < 44), -.35 * ease((f - 28) / 5) * (f < 44))); q = mix(q, cold, ease((f - 38) / 5)); q = mix(q, shake_off, ease((f - 68) / 5)); return mix(q, HOME, ease((f - 80) / 9))
def wrestled(f):
    a = tau * (f - 17) / 90; b = lambda n, p=0: sin(n * a + p); push = bump(f, 114, 128); dent = ease((f - 9) / 8) * (1 - ease((f - 112) / 3)); d = math.exp(-max(0, f - 115) / 6) * sin((f - 115) * .9) if f > 115 else 0
    q = dict(rot=(4 + 1.5 * b(2), 2.5 * b(1), 3 * b(1)), off=(.12 * b(2), -.75 * dent + .12 * b(3) * dent - .9 * push, 0), k=(1.03 + .012 * b(3), .97, 1.0 - .012 * b(3)), bel=1.0 + .13 * dent + .10 * d, belo=(0, (.85 + .2 * b(3)) * dent - .9 * d, .12 * b(2)), hr=(14 - 4 * dent, 0, 7 * b(1)), jaw=-8 + 8 * b(9), ck=(1.12 + .06 * b(9), 1.12 - .06 * b(9)), eye=(24, 9 * b(1)), lid=(6, 6), brow=(-.1 + .08 * b(3), 6 + 8 * b(1)), browR=(.15, -6), ear=(12 + 5 * b(3), 6), tip=(9 * b(3, -.8), 0), wh=(8, 6 * b(9)), nose=(5 * b(9), 0, 1), aL=(3.0, 1.5, 3.4 + .25 * b(3)), rL=(0, 70, 0), aR=(-2.4, 1.1, 3.0 + .3 * b(6)), rR=(0, -70 + 10 * b(6), 0), hold=(0, 0), wL=1, pole=(.8, -.2, .2), leg=(-24 + 22 * b(9), -24 - 22 * b(9)), foot=(4, 4), legz=(14, 14), tx=(2, 0, 0, 0, 0), tz=(5 * b(3), 7 * b(3, -.6), 8 * b(3, -1.2), 9 * b(3, -1.8), 10 * b(3, -2.4)), helm=(0, 6 * b(3), 0), badge=7 * b(3), crown=6 * b(3)); return q


# ------------------------------------------------------------------ step 3: the small mouse in the big suit
def tiny(f, look=(0, 0, 0), up=0., nib=0., paws=0., blink=0., tail=0., sq_=1., heap=1., flop=0., spin_=0., drop=0., puff=0.):
    """World matrices for the bones that step 3 uses. up lifts her out of the collar, heap is the height of the suit."""
    W = {}; at = lambda x, y, z: SM(x, y, z); lift = T4(V((0, 0, up + drop))); L = {}
    L['squash'] = T4(V((0, 0, drop))) @ Matrix.Diagonal((1 + .25 * (1 - heap) + puff, 1 + .25 * (1 - heap) + puff, heap + puff, 1)); body = lift @ spin(at(0, 0, .4), rot(3 * sin(f * .1), 0, spin_)) @ T4(MOUSE) @ Matrix.Diagonal((1, 1, 1, 1)) @ T4(-MOUSE); W['body'] = body; neck = at(0, 0, .82); hd = body @ spin(neck, rot(*look)) @ T4(neck) @ Matrix.Scale(sq_, 4) @ T4(-neck); W['head'] = hd; W['nose'] = hd @ spin(at(0, -.40, 1.08), rot(9 * nib, 0, 5 * nib))
    for s, t in SIDES:
        W['eye' + t] = hd; W['lid' + t] = hd @ spin(at(s * .12, -.285, 1.2), rot(88 * blink)); W['brow' + t] = hd @ T4(V((0, 0, .025 * abs(nib)))); W['ear_1' + t] = hd @ spin(at(s * .2, .03, 1.28), rot(flop, s * (flop * .4 + 4 * nib), 0)); sh = at(s * .24, -.08, .72); A = body @ T4(V((0, -.02, .05)) * paws) @ spin(sh, rot(-26 * paws - 7 * nib, 0, 0)); W['arm_1' + t] = W['arm_2' + t] = W['paw' + t] = A
    W['cheese'] = W['paw.R'] @ T4(V((0, 0, 0))); W['tail_1'] = T4(V((0, 0, drop))) @ spin(V((3.0, -2.7, .35)), rot(0, 0, tail)); return L, W
def tiny_pose(L, W, extra=None):
    """World moves to local ones, parents first."""
    E = dict(W); E.update(extra or {}); E['moons'] = spin(BONES['moons'][0], I3) @ T4(V(BONES['moons'][0])) @ Matrix.Scale(.001, 4) @ T4(-V(BONES['moons'][0])); out = {}; world = {}
    for n, (h, _, par) in BONES.items():
        P = world[par] if par else I4
        if n == 'squash': out[n] = P.inverted() @ L['squash']; world[n] = L['squash']; continue
        M = E.get(n)
        if M is None: M = L['squash'] if n in ('badge',) else I4
        out[n] = P.inverted() @ M; world[n] = M
    return out
def tiny_loop(f):
    a = tau * f / 60; n = sin(a * 7) * (1 - my.bump(f, 34, 52)); bl = max(0, 1 - abs(f - 40) / 2.5); L, W = tiny(0, look=(4 - 6 * my.bump(f, 32, 54), 0, 20 * my.bump(f, 30, 56) * sin((f - 30) / 26 * tau)), nib=n, paws=.55, blink=bl, tail=16 * sin(2 * a), sq_=1 + .012 * n, heap=1 + .012 * sin(2 * a), flop=6 * sin(2 * a)); return tiny_pose(L, W)
def tiny_land(f):
    d = tr(f, (0, 9.), (13, 0, 'in')); h = tr(f, (0, 1.12), (12, 1.15), (15, .42, 'out'), (22, 1.16), (28, .94), (34, 1.0)); u = tr(f, (0, -.62), (24, -.62), (30, .22, 'o'), (36, 0)); sp = tr(f, (0, 200), (13, 0), (14, 0)); look = (tr(f, (28, 0), (33, -12), (40, -8), (44, 14), (52, 4)), 0, tr(f, (30, 0), (34, 34), (40, -34), (45, 0))); p = tr(f, (30, 0), (44, 0), (50, 1.0), (60, .55))
    L, W = tiny(0, look=look, up=u, drop=d, heap=h, spin_=0, paws=p, blink=1 - ease((f - 27) / 3) + max(0, 1 - abs(f - 42) / 2), tail=30 * sin(f * .5) * math.exp(-max(0, f - 14) / 14), sq_=1 + .1 * my.bump(f, 28, 34), flop=tr(f, (0, -60), (26, -60), (33, 16, 'o'), (40, 0))); E = {}
    for n, x, y, z0, t0, turn_ in (('helmet', 1.75, -1.95, 13, 20, 260), ('foot.L', 2.7, 1.2, 11, 17, -200), ('foot.R', -2.75, .75, 14, 22, 300), ('pack', -1.3, 2.35, 12, 15, 160)):
        k = f / t0; z = z0 * (1 - k * k) if k < 1 else .7 * my.bump(f, t0, t0 + 8) + .15 * my.bump(f, t0 + 8, t0 + 13); r = turn_ * (1 - min(1, k)) + 14 * my.bump(f, t0, t0 + 8); E[n] = T4(V((0, 0, z))) @ spin((x, y, .7), rot(r, r * .5, 0))
    q = tiny_loop(0); return tiny_pose(L, W, E) if f < 60 else q
def settle(f): A, B, k = tiny_land(f), tiny_loop(0), ease((f - 50) / 10); return A if k <= 0 else B if k >= 1 else {n: blend4(A[n], B[n], k) for n in B}
def blend4(a, b, k):
    p, q, s = a.decompose(); P, Q, S = b.decompose(); return T4(p.lerp(P, k)) @ q.slerp(Q, k).to_matrix().to_4x4() @ Matrix.Diagonal((*s.lerp(S, k), 1))


# ------------------------------------------------------------------ keys
#        name: frames, loop, function, important frames counted from 1, damage step to look at
CLIPS = {
    'Bounce_Walk': (40, True, walk, {1: 'SQUASH', 20: 'TOP'}), 'Entrance': (120, False, entrance, {67: 'EYES', 99: 'BURP'}), 'Inhale_In': (36, False, inhale_in, {}), 'Inhale_Loop': (20, True, gulp, {}), 'Swallow': (20, False, swallow, {4: 'SHUT'}), 'Burp': (66, False, burp, {35: 'BLAST'}),
    'Flat': (40, False, flat, {40: 'LIFT_OFF'}), 'Air': (30, True, air, {}), 'Land': (36, False, land, {2: 'TOUCH'}), 'Belly_In': (20, False, belly_in, {}), 'Belly_Loop': (60, True, belly, {}), 'Belly_Out': (24, False, belly_out, {}), 'Float': (90, True, floating, {}),
    'Attack': (60, False, attack, {38: 'HIT'}), 'Stunned': (60, True, stunned, {}), 'Wipeout': (150, False, wipeout, {20: 'HICCUP', 64: 'LEAVE'}), 'Tiny_Land': (60, False, settle, {14: 'THUD'}), 'Tiny_Loop': (60, True, tiny_loop, {}),
    'Souvenir': (120, True, lambda f: from_home(f, 120, souvenir, 8, 10), {}), 'Wash': (64, True, wash_, {}), 'Refuse': (89, False, refuse, {}), 'Wrestled': (149, False, lambda f: from_home(f, 149, wrestled, 12, 16), {18: 'GRIP', 108: 'GRIP_END', 116: 'PUSH'})}


def bake_clip(arm, name):
    n, loop, fn, marks = CLIPS[name][:4]; act = bpy.data.actions.new(name); act.use_fake_user = True; arm.animation_data_create(); slot = act.slots.new('OBJECT', arm.name); bag = anim_utils.action_ensure_channelbag_for_slot(act, slot); K = {b: [] for b in BONES}; last = {}
    for f in range(n + 1):
        q = fn(f % n if loop and name not in ('Souvenir', 'Wash') else f); L = q if 'root' in q else pose(q)
        for b in BONES:
            h = T4(V(BONES[b][0])); p, r, s = (h.inverted() @ L.get(b, I4) @ h).decompose()      # bones point to +Y, so their axes are the world's
            if b in last and last[b].dot(r) < 0: r.negate()
            last[b] = r; K[b].append((*p, *r, *s))
    fr = np.arange(1, n + 2, dtype=F)
    for b, rows in K.items():
        A = np.array(rows, F)
        for path, a, w in (('location', 0, 3), ('rotation_quaternion', 3, 4), ('scale', 7, 3)):
            for i in range(w):
                c = bag.fcurves.new('pose.bones["%s"].%s' % (b, path), index=i, group_name=b); c.keyframe_points.add(n + 1); c.keyframe_points.foreach_set('co', np.stack([fr, A[:, a + i]], 1).ravel()); c.keyframe_points.foreach_set('interpolation', [1] * (n + 1)); c.update()
    act.use_cyclic = loop; act.frame_range = (1, n + 1); act.use_frame_range = True
    for f, m in marks.items(): act.pose_markers.new(m).frame = f
    t = arm.animation_data.nla_tracks.new(); t.name = name; q = t.strips.new(name, 1, act); q.name = name; q.action_slot = slot; t.mute = True; print('CLIP', name, n, 'loop' if loop else '', flush=True)


def clips(arm, only=None):
    for b in arm.pose.bones: b.rotation_mode = 'QUATERNION'
    for n in only or CLIPS: bake_clip(arm, n)
    arm.animation_data.action = None
