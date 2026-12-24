"""How Big Brenda moves. A pose is a handful of numbers, and this turns them into bones. The head lives in the world, not on the body: that's the whole joke."""
from base import *
import brenda as B
B.bones(); BN = B.BONES
head = lambda n: V(BN[n][0]); tail = lambda n: V(BN[n][1])
rx = lambda a: Matrix.Rotation(radians(a), 3, 'X'); ry = lambda a: Matrix.Rotation(radians(a), 3, 'Y'); rz = lambda a: Matrix.Rotation(radians(a), 3, 'Z')
TINY = .001; SMALL = ('keith', 'egg', 'egg_top', 'drop', 'chicks', 'umbrella')
PUFF = SMALL + ('body',) + tuple(n for n, b in BN.items() if b[2] == 'body')      # when she fluffs up, everything on the body has to know
REST = dict(bx=0, by=0, bz=0, pitch=0, roll=0, yaw=0, puff=1,                   # body, degrees, pitch + is nose down
            hx=0, hy=0, hz=0, hp=0, hr=0, hyaw=0, stick=0,                      # head, away from its place at rest. stick 1: it rides on the body instead
            lx=0, ly=0, lz=0, lp=0, lt=0, rx=0, ry=0, rz=0, rp=0, rt=0,         # feet: place, toes down, toes outwards
            wl=0, wr=0, fl=0, fr=0, fwd=0, el=0, wo=0,                          # wings: open left and right, lift left and right, turned to the front, forearm, folded wings lifted off
            tp=0, tr=0, ex=0, ez=0, cross=0, lidl=0, lidr=0, beak=0, cp=0, cr=0, wp=0, wr_=0, sp=0, sr=0, ro=0, ros=(0, 0, 0), rosr=0, rosw=0,
            kx=0, ky=0, kz=0, kp=0, kr=0, kyaw=0, khp=0, khr=0, khy=0, kb=0, kw=0, kwu=0, kt=0, ks=1, kworld=None,
            egg=TINY, eggp=(0, 0, 0), eggr=0, eggy=0, top=0, drop=TINY, dropz=0, chicks=TINY, chickr=0, umb=TINY)


def frame(d, f):
    d = V(d).normalized(); f = V(f); f = (f - d * f.dot(d)).normalized(); return Matrix((d, f, d.cross(f))).transposed()


def _wing():
    p = B.wing_pts(1); O = frame(X, (0, .6, -.8)); out = []
    for i, f in enumerate(((0, 0, 1), (0, .7, -.72), (0, .7, -.72))): out.append((O @ frame(p[i + 1] - p[i], f).transposed()).to_quaternion())
    return p, out


WP, WQ = _wing(); MX = Matrix.Diagonal((-1, 1, 1))
def limb(hip, ankle, l1, l2, back):
    """Hock of a bird leg: it bends backwards."""
    d = ankle - hip; L = min(max(d.length, abs(l1 - l2) + .05), l1 + l2 - .01); u = d.normalized(); b = (back - u * back.dot(u)).normalized(); a = (l1 * l1 + L * L - l2 * l2) / (2 * L); return hip + u * a + b * sqrt(max(0, l1 * l1 - a * a))


def turn(a0, b0, a1, b1, side0, side1): return frame(b1 - a1, side1) @ frame(b0 - a0, side0).transposed()


def bez(P, T, Q, U, t): a, b, c, d = 2 * t ** 3 - 3 * t * t + 1, t ** 3 - 2 * t * t + t, -2 * t ** 3 + 3 * t * t, t ** 3 - t * t; return P * a + T * b + Q * c + U * d
def dbez(P, T, Q, U, t): return P * (6 * t * t - 6 * t) + T * (3 * t * t - 4 * t + 1) + Q * (6 * t - 6 * t * t) + U * (3 * t * t - 2 * t)


NB, NH = head('neck_1'), head('head'); ARCS = [0]
for a, b in zip(['neck_1', 'neck_2', 'neck_3', 'neck_4'], ['neck_2', 'neck_3', 'neck_4', 'head']): ARCS.append(ARCS[-1] + (head(b) - head(a)).length)
NT = [a / ARCS[-1] for a in ARCS]; NL = ARCS[-1]; T0, T1 = V((0, -.62, .78)).normalized() * NL, V((0, -.12, 1)).normalized() * NL


def world(S):
    """Numbers -> where every bone goes, as a 4x4 change from the rest pose."""
    s = dict(REST); s.update(S); W = {'root': Matrix()}; Pb = head('body'); Rb = rz(s['yaw']) @ rx(s['pitch']) @ ry(s['roll'])
    MB = about(Pb, Rb, (s['bx'], s['by'], s['bz'])); W['body'] = about(Pb, Rb, (s['bx'], s['by'], s['bz']), s['puff'])
    # head: free in the world, or riding along
    off = V((s['hx'], s['hy'], s['hz'])); nod = rx(s['hp']) @ ry(s['hr']); k = s['stick']; pos = (NH + off).lerp(MB @ (NH + off), k); q = nod.to_quaternion().slerp((Rb @ nod).to_quaternion(), min(1, max(0, k))) if k else nod.to_quaternion(); up = q.to_matrix() @ Z
    MH = Matrix.Translation(pos) @ (q.to_matrix() @ rz(s['hyaw'])).to_4x4() @ Matrix.Translation(-NH); W['head'] = MH
    a = MB @ NB; ln = (pos - a).length; g = max(.6, ln / (NH - NB).length); A0, A1 = Rb @ T0 * g, q.to_matrix() @ T1 * g; qb = Rb.to_quaternion()
    for i in range(4):
        t = NT[i]; n = 'neck_%d' % (i + 1); p0 = head(n); tan0 = dbez(NB, T0, NH, T1, t).normalized(); p1 = bez(a, A0, pos, A1, t) + (Rb @ (p0 - bez(NB, T0, NH, T1, t))) * (1 - t); tan1 = dbez(a, A0, pos, A1, t).normalized()
        Q = qb.slerp(q, t); R = (Q @ tan0).rotation_difference(tan1).to_matrix() @ Q.to_matrix(); R = Matrix.Rotation(radians(s['hyaw'] * t), 3, tan1) @ R; W[n] = Matrix.Translation(p1) @ R.to_4x4() @ Matrix.Translation(-p0)
    def on(par, n, R=None, off=(0, 0, 0), sc=1): W[n] = W[par] @ about(head(n), R, off, sc)
    on('head', 'beak', rx(s['beak'])); on('head', 'comb', rx(s['cp']) @ ry(s['cr'])); on('beak', 'wattles', rx(s['wp'] - s['beak']) @ ry(s['wr_']))
    for sd, t, l in ((1, '_L', s['lidl']), (-1, '_R', s['lidr'])):
        ax = V((cos(radians(B.EA)), sd * sin(radians(B.EA)), 0)); on('head', 'eye' + t, rz(s['ex'] - sd * s['cross']) @ Matrix.Rotation(radians(-s['ez']), 3, ax)); on('head', 'lid' + t, Matrix.Rotation(radians(l * (62 if l > 0 else 40)), 3, ax))
    # wings: worked out on her left, mirrored for the right
    for sd, t, o, f in ((1, '_L', s['wl'], s['fl']), (-1, '_R', s['wr'], s['fr'])):
        I = Quaternion(); lift = ry(-f) if f else Matrix.Identity(3); fw = rz(-s['fwd']); pos_ = WP[0].copy(); lo = s['wo']
        for i in range(3):
            R = fw @ lift @ (ry(-s['el'] * i) if s['el'] else Matrix.Identity(3)) @ I.slerp(WQ[i], min(1, max(0, o))).to_matrix()
            if lo: R = R @ Matrix.Rotation(radians(-lo), 3, Y)
            M = Matrix.Translation(pos_) @ R.to_4x4() @ Matrix.Translation(-WP[i]); pos_ = M @ WP[i + 1]; m4 = MX.to_4x4(); W['wing_%d' % (i + 1) + t] = W['body'] @ (M if sd > 0 else m4 @ M @ m4)
    # legs
    for sd, t, c in ((1, '_L', 'l'), (-1, '_R', 'r')):
        h0, k0, a0 = B.leg_pts(sd); h1 = MB @ h0; a1 = a0 + V((s[c + 'x'], s[c + 'y'], s[c + 'z'])); Rf = rz(sd * s[c + 't']) @ rx(s[c + 'p']); sink = a1.z + min((Rf @ V((0, y, -a0.z))).z for y in (.92, -2.24)); a1.z -= min(0, sink) if s[c + 'z'] > -1 else 0; back = Rb @ Y; k1 = limb(h1, a1, (k0 - h0).length, (a0 - k0).length, back)
        W['leg' + t] = Matrix.Translation(h1) @ turn(h0, k0, h1, k1, X, Rb @ X).to_4x4() @ Matrix.Translation(-h0); W['shin' + t] = Matrix.Translation(k1) @ turn(k0, a0, k1, a1, X, Rb @ X).to_4x4() @ Matrix.Translation(-k0); W['foot' + t] = Matrix.Translation(a1) @ Rf.to_4x4() @ Matrix.Translation(-a0)
    on('body', 'tail_1', rx(-s['tp'] * .5) @ ry(s['tr'] * .5)); on('tail_1', 'tail_2', rx(-s['tp'] * .5) @ ry(s['tr'] * .5)); on('body', 'sash_end', rx(s['sp']) @ ry(s['sr']))
    on('body', 'rosette', ry(s['ro'])); r = V(s['ros'])
    if s['rosw']: h = head('rosette'); M = about(h, ry(s['rosr']), r - h); W['rosette'] = W['rosette'].lerp(M, s['rosw'])
    # Keith
    Rk = rz(s['kyaw']) @ rx(s['kp']) @ ry(s['kr']); kh = head('keith')
    if s['kworld'] is not None: W['keith'] = about(kh, Rk, V(s['kworld']) - kh, s['ks'])
    else: on('body', 'keith', Rk, (s['kx'], s['ky'], s['kz']), s['ks'])
    on('keith', 'k_head', rz(s['khy']) @ rx(s['khp']) @ ry(s['khr'])); on('k_head', 'k_beak', rx(s['kb'])); on('keith', 'k_tail', rx(-s['kt']))
    for sd, t in ((1, '_L'), (-1, '_R')): on('keith', 'k_wing' + t, ry(-sd * s['kw']) @ rx(-s['kwu']))
    e = head('egg'); W['egg'] = about(e, rz(s['eggy']) @ rx(s['eggr']), s['eggp'], s['egg']); on('egg', 'egg_top', rx(-s['top'] * 95), V((0, .9, .75)) * s['top'] + Z * .9 * s['top'] * (1 - s['top']))
    on('head', 'drop', None, (0, 0, s['dropz']), s['drop']); on('head', 'chicks', rz(s['chickr']), (0, 0, 0), s['chicks']); on('keith', 'umbrella', None, (0, 0, 0), s['umb'])
    return W


def mix(a, b, k):
    """Pose a turning into pose b."""
    A = dict(REST); A.update(a); C = dict(REST); C.update(b); out = {}
    for n in REST:
        p, q = A[n], C[n]
        if n == 'kworld': out[n] = q if q is not None else p
        elif isinstance(p, tuple): out[n] = tuple(x * (1 - k) + y * k for x, y in zip(p, q))
        elif n in ('egg', 'drop', 'chicks', 'umb', 'ks'): out[n] = max(TINY, p * (1 - k) + q * k)
        else: out[n] = p * (1 - k) + q * k
    return out
