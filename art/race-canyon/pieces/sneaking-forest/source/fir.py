"""The sneaking firs: the dam's own two firs, with legs, board shorts, eyes with lids, and two branches for arms. One skeleton and one set of clips for all three."""
from base import *

GONE = .001
BARK, BARK2, LEAF, LEAF2, DEEP = '5a3626', '7a4a30', '4fae73', '8fcf94', '1f6b52'
CORAL, SUN, SEA = 'e4513a', 'ffbc31', '1f9fb0'


def crown(b, which):
    """The finished fir from art/plants-dam. Its trunk goes on a bone of its own, because it is only there when the fir stands still."""
    with bpy.data.libraries.load(os.path.join(ART, 'plants-dam', 'Fir.blend')) as (x, y): y.meshes = [n for n in x.meshes if n == which]
    m = y.meshes[0]; P = np.array([v.co[:] for v in m.vertices]); D = np.empty(len(m.vertices) * 4, 'f'); m.color_attributes['Dye'].data.foreach_get('color', D); D = np.clip(D.reshape(-1, 4)[:, :3], 0, 1) ** (1 / 2.2)
    F = [tuple(p.vertices) for p in m.polygons]; low = [np.hypot(*P[list(f), :2].T).max() < 1.1 and P[list(f), 2].max() < 2.6 for f in F]
    for trunk in (True, False):
        G = [f for f, l in zip(F, low) if l == trunk]; use = sorted({i for f in G for i in f}); to = {q: i for i, q in enumerate(use)}; Q = [V(P[i]) + Z * (0 if trunk else LIFT) for i in use]; b.bone = 'trunk' if trunk else sway; b.m = 3; k = len(b.f)
        b.add(Q, [[to[i] for i in f] for f in G], LEAF, False, None, 0); b.c[k:] = [[D[i] for i in f] for f in G]
        if not trunk: b.lit[k:] = [True] * (len(b.f) - k)
    bpy.data.meshes.remove(m)
def sway(p):
    """The higher, the softer."""
    a, c = ease((p.z - 6.0) / 3.4), ease((p.z - 9.0) / 3.0); return {k: v for k, v in (('hips', 1 - a), ('mid', a * (1 - c)), ('tip', a * c)) if v > .002}


def leaf(b, M, long, wide, a, c):
    """One of the fir's leaves: a thick pointed plate with a fold."""
    P = [(0, 0, 0)] + [(k * wide * w, 0 - .02, -long * t) for t, w in ((.25, .8), (.6, 1.), (.85, .55)) for k in (-1, 1)] + [(0, .02, -long), (0, .13 * wide, -long * .3), (0, .16 * wide, -long * .65)]
    front = [[0, 1, 8], [0, 8, 2], [1, 3, 9, 8], [8, 9, 4, 2], [3, 5, 9], [9, 6, 4], [5, 7, 9], [9, 7, 6]]; col = lambda p: mix(a, c, clamp(-(M.inverted() @ p).z / long)); b.add(P, front, col, False, M, .01); b.add([(x, y + .05, z) for x, y, z in P], [f[::-1] for f in front], lambda p: mix(DEEP, a, .4), False, M, .01)


def legs(b, look):
    for k, s in ((1, 'L'), (-1, 'R')):
        x = k * WIDE; hip, knee, foot = V((x, 0, HIP)), V((x, 0, HIP - THIGH)), V((x, 0, ANKLE)); b.m = PAINT; bark = lambda p: mix(BARK, BARK2, .5 + .5 * sin(atan2(p.x - x, p.y) * 5 + p.z * 2))
        b.bone = lambda p: (lambda t: {'thigh.' + s: t, 'shin.' + s: 1 - t} if 0 < t < 1 else {'thigh.' + s if t >= 1 else 'shin.' + s: 1.})(ease((p.z - knee.z + .3) / .6))
        b.tube([hip, hip.lerp(knee, .5), knee + Z * .15, knee, knee - Z * .15, knee.lerp(foot, .5), foot + Z * .05], [.34, .33, .31, .33, .30, .26, .30], 10, bark)
        b.bone = 'foot.' + s; b.ball((x, -.10, .20), (.36, .48, .22), BARK2, 12, 7)
        for j, q in ((-1, .50), (0, .62), (1, .52)): b.tube([(x + j * .10, -.2, .24), (x + j * .23, -.2 - q * .6, .20), (x + j * .29, -.25 - q, .10)], [.17, .15, .10], 8, BARK if j else BARK2)
        if look == 'stripes': b.m = RUBBER; b.box and b.lathe([(.50, -.02), (.53, .03), (.50, .07)], 14, SUN, at(x, -.28, 0) @ scale(.92, 1.55, 1)); b.tube([(x - .34, .1, .10), (x - .10, -.45, .42), (x + .02, -.78, .12)], .07, 6, CORAL); b.tube([(x + .34, .1, .10), (x + .10, -.45, .42), (x - .02, -.78, .12)], .07, 6, CORAL); b.m = PAINT
        b.bone = 'thigh.' + s; cloth(b, look, [(.46, HIP - 1.36), (.70, HIP - 1.44), (.74, HIP - 1.36), (.68, HIP - .75), (.63, HIP - .15), (.42, HIP + .15)], 18, at(x, 0, 0))
        if look != 'stripes': blossoms(b, at(x, 0, 0), .71, HIP - .95, look, 3)
    b.bone = 'shorts'; cloth(b, look, [(.35, HIP - .62), (1.0, HIP - .55), (1.24, HIP - .2), (1.28, HIP + .25), (1.26, HIP + .5), (.9, HIP + .55)], 24, scale(1, .80, 1)); b.lathe([(1.29, HIP + .27), (1.33, HIP + .32), (1.33, HIP + .47), (1.28, HIP + .51)], 24, CREAM, scale(1, .80, 1))
    if look != 'stripes': blossoms(b, scale(1, .80, 1), 1.28, HIP - .02, look, 6)
    b.m = RUBBER; b.tube([(0, -1.07, HIP + .4), (-.18, -1.17, HIP + .15), (-.12, -1.19, HIP - .2)], .055, 6, WHITE); b.tube([(0, -1.07, HIP + .4), (.2, -1.17, HIP + .2), (.26, -1.19, HIP - .1)], .055, 6, WHITE); b.m = PAINT
def cloth(b, look, prof, n, M):
    """Shorts. The stripes need rings of their own, or they run into each other."""
    if look != 'stripes': b.lathe(prof, n, {'flowers': CORAL, 'kid': SUN}[look], M); return
    Q, C = [], []
    for (r, z), (q, h) in zip(prof, prof[1:]):
        k = max(1, round(abs(h - z) / .24))
        for i in range(k): Q.append((r + (q - r) * i / k, z + (h - z) * i / k)); C.append(CREAM if len(C) % 2 else SEA)
    b.lathe(Q + [prof[-1]], n, C, M)
def blossoms(b, M, r, z, look, n):
    a_ = tau / n
    for i in range(n):
        a = a_ * i + .5 * (n > 3) - pi / 2; h = z + (.16 if i % 2 else -.10); K = M @ Matrix.Translation((r * cos(a), r * sin(a), h)) @ rot('Z', degrees(a)) @ rot('Y', 90)
        if look == 'kid': b.ball((0, 0, 0), (.15, .15, .03), WHITE if i % 2 else CORAL, 9, 4, K); continue
        for j in range(5): c, s = cos(tau * j / 5), sin(tau * j / 5); b.ball((.13 * c, .13 * s, 0), (.10, .10, .035), CREAM, 7, 4, K)
        b.ball((0, 0, .02), (.06, .06, .04), SUN, 6, 4, K)


def arms(b):
    for k, s in ((1, 'L'), (-1, 'R')):
        o = V((k * SHOULDER.x, SHOULDER.y, SHOULDER.z)); e = o + V((k * UPPER, 0, 0)); b.m = PAINT; b.bone = lambda p: (lambda t: {'arm.' + s: 1 - t, 'hand.' + s: t} if 0 < t < 1 else {'arm.' + s if t <= 0 else 'hand.' + s: 1.})(ease((abs(p.x) - abs(e.x) + .25) / .5))
        b.tube([o - V((k * .8, 0, 0)), o, o.lerp(e, .5), e, e + V((k * .5, 0, 0))], [.17, .17, .15, .14, .10], 8, BARK2); r = brush.Random(5)
        for j in range(4):                              # needles for sleeves, then a hand with three fingers and a thumb
            x = -.25 + j * .42; b.bone = 'arm.' + s if x < UPPER - .1 else 'hand.' + s
            for i in range(5): leaf(b, Matrix.Translation(o + V((k * x, 0, 0))) @ rot('Y', -k * 62) @ rot('Z', 72 * i + 30 * j) @ rot('X', 20), .85 - .07 * j, .26, LEAF, LEAF2)
        b.bone = 'hand.' + s; h = e + V((k * .35, 0, 0))
        for a, g, w in ((-32, .95, .21), (0, 1.12, .24), (32, .95, .21)): leaf(b, Matrix.Translation(h) @ rot('Z', 0) @ rot('Y', -k * 90 + a) @ rot('Z', 0), g, w, '5fbb7c', 'a8dca0')
        leaf(b, Matrix.Translation(h - V((k * .1, 0, 0))) @ rot('Z', -k * 58) @ rot('Y', -k * 90), .7, .2, '5fbb7c', 'a8dca0')


def face(b):
    for k, s in ((1, 'L'), (-1, 'R')):
        p = V((k * EYE.x, EYE.y, EYE.z)); b.even = True; b.m = RUBBER; b.d = 0; b.bone = 'eye.' + s; b.eye(p, EYE_R, V((-k * .10, -1, -.02)), 'e08a2c', 18)
        # the lid is half a ball that lies in front of the eye when it is shut. The bone turns it up and out of the way
        b.bone = 'lid.' + s; b.m = PAINT; n, m, R = 18, 5, EYE_R * 1.17; K = Matrix.Translation(p) @ rot('X', 90); P = [(0, 0, R)] + [(R * sin(pi / 2 * j / m) * cos(tau * i / n), R * sin(pi / 2 * j / m) * sin(tau * i / n), R * cos(pi / 2 * j / m)) for j in range(1, m + 1) for i in range(n)] + [(R * .93 * cos(tau * i / n), R * .93 * sin(tau * i / n), 0) for i in range(n)]
        F = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)] + [[1 + j * n + i, 1 + (j + 1) * n + i, 1 + (j + 1) * n + (i + 1) % n, 1 + j * n + (i + 1) % n] for j in range(m) for i in range(n)]; b.add(P, F, lambda q: mix(LEAF, DEEP, clamp((q.z - p.z) / R * .5 + .35)), True, K, .01)
        b.even = False; b.bone = 'brow.' + s; t = [p + V((k * x, -.42 - .02 * abs(x), .74 + z)) for x, z in ((-.42, -.05), (0, .10), (.48, .02))]; b.tube(t, [.10, .15, .07], 8, DEEP)
    b.bone = 'mouth'; b.m = RUBBER; c = MOUTH; b.ball(c, (.42, .20, .32), '3a1420', 16, 8); b.ball(c + V((0, -.05, -.10)), (.25, .15, .14), 'e4607a', 10, 6); b.ball(c + V((0, -.12, .19)), (.21, .09, .08), WHITE, 8, 5)
    b.m = PAINT; b.bone = 'hips'; b.ball(NOSE, (.22, .34, .21), BARK2, 12, 7)         # the nose is a fat cone


def ring(b):
    """A swim ring as high as it would go, in case there's water behind the hill."""
    b.bone = 'mid'; b.m = RUBBER; K = at(0, 0, LIFT + 5.55) @ rot('X', 9) @ rot('Y', -5); b.torus(2.02, .46, lambda a, q: CORAL if int(a / 45) % 2 else WHITE, K, 40, 10)
    f = K @ at(0, -2.35, .34) @ scale(1.5); b.ball(f @ V((0, 0, .12)), (.26, .26, .30), SUN, 12, 8); b.ball(f @ V((0, -.05, .52)), .27, SUN, 12, 8); b.ball(f @ V((0, -.32, .47)), (.16, .15, .08), ORANGE, 10, 5)
    for k in (-1, 1): b.ball(f @ V((k * .13, -.25, .62)), .065, INK, 8, 5)


def build(b, look):
    """b.level 1 to 3 are the lighter versions. Their crowns are the finished fir's own lighter versions."""
    b.d = -1 if b.level else 0; crown(b, ('Fir_01_LOD%d' if look == 'stripes' else 'Fir_00_LOD%d') % b.level); b.d = 0; b.bone = 'hips'; b.m = PAINT; b.lathe([(.4, HIP + .1), (2.1, HIP + .2), (2.5, HIP + .55), (1.0, HIP + 1.9)], 16, DEEP); legs(b, look); arms(b); face(b); look == 'kid' and ring(b); b.d = 0; b.soften(.45, .8)


_p = lambda v, k: V((k * v.x, v.y, v.z))
BONES = {'root': ((0, 0, 0), None), 'trunk': ((0, 0, 0), 'root'), 'hips': ((0, 0, HIP), 'root'), 'mid': ((0, 0, 7.8), 'hips'), 'tip': ((0, 0, 10.4), 'mid'), 'mouth': (MOUTH, 'hips'), 'shorts': ((0, 0, HIP + .4), 'hips')}
for k_, s_ in ((1, 'L'), (-1, 'R')):
    BONES.update({'thigh.' + s_: ((k_ * WIDE, 0, HIP), 'hips'), 'shin.' + s_: ((k_ * WIDE, 0, HIP - THIGH), 'thigh.' + s_), 'foot.' + s_: ((k_ * WIDE, 0, ANKLE), 'shin.' + s_), 'arm.' + s_: (_p(SHOULDER, k_), 'hips'), 'hand.' + s_: (_p(SHOULDER, k_) + V((k_ * UPPER, 0, 0)), 'arm.' + s_),
                  'eye.' + s_: (_p(EYE, k_), 'hips'), 'lid.' + s_: (_p(EYE, k_), 'hips'), 'brow.' + s_: (_p(EYE, k_) + V((0, -.42, .74)), 'hips')})


# ---- posing
def body(rig, down=0., side=0., fwd=0., lean=0., roll=0., turn=0., mid=0., tip=0., mid_r=0., tip_r=0.):
    """Puts the hips down, sideways and forward, and bends the crown. lean: forward. Returns where the hips are."""
    move(rig, 'trunk', size=GONE); move(rig, 'hips', turn=(('Y', roll), ('X', lean), ('Z', turn)), shift=(side, -fwd, -down)); move(rig, 'mid', turn=(('X', mid), ('Y', mid_r))); move(rig, 'tip', turn=(('X', tip), ('Y', tip_r)))
    return Matrix.Translation((side, -fwd, HIP - down)) @ rot('Z', turn) @ rot('X', lean) @ rot('Y', roll) @ Matrix.Translation((0, 0, -HIP))
def leg(rig, H, s, y, z, pitch=0., out=0., size=1.):
    """Stands the foot on a place: y in front is negative, z above the ground, pitch lifts the heel."""
    k = 1 if s == 'L' else -1; heel = radians(pitch); ankle = V((k * (WIDE + out), y + .62 * (1 - cos(heel)) * -1, z + ANKLE + .62 * sin(heel))); q = H.inverted() @ ankle - V((k * WIDE, 0, HIP)); d = min(q.length, (THIGH + SHIN) * .999); a = degrees(atan2(-q.y, -q.z)); c = degrees(acos(clamp((THIGH ** 2 + d * d - SHIN ** 2) / (2 * THIGH * d), -1, 1))); e = degrees(acos(clamp((THIGH ** 2 + SHIN ** 2 - d * d) / (2 * THIGH * SHIN), -1, 1))); side = degrees(atan2(q.x, -q.z)) * .8
    t = -(a + c); u = 180 - e; lean = degrees(H.to_euler('XYZ').x); move(rig, 'thigh.' + s, turn=(('X', t), ('Y', -side)), size=size); move(rig, 'shin.' + s, turn=(('X', u),)); move(rig, 'foot.' + s, turn=(('X', -(t + u) - lean + pitch), ('Y', side)))
    return q.length <= THIGH + SHIN
def arm(rig, s, up=0., fwd=0., hand=0., hand_fwd=0., twist=0.):
    """up: degrees above level, fwd: degrees to the front, and the same for the hand."""
    k = 1 if s == 'L' else -1; move(rig, 'arm.' + s, turn=(('X', twist), ('Y', -k * up), ('Z', -k * fwd))); move(rig, 'hand.' + s, turn=(('Y', -k * hand), ('Z', -k * hand_fwd)))
def look(rig, lids=1., x=0., z=0., brow=0., brow_up=0., mouth=None, one=None):
    """lids: 0 shut, 1 wide open. x, z: where the eyes look, in degrees. one: the left lid on its own."""
    for k, s in ((1, 'L'), (-1, 'R')): o = one if one is not None and s == 'L' else lids; move(rig, 'eye.' + s, turn=(('X', -z), ('Z', x))); move(rig, 'lid.' + s, turn=(('X', -118 * o),)); move(rig, 'brow.' + s, turn=(('Y', k * brow),), shift=(0, 0, brow_up))
    move(rig, 'mouth', size=mouth or (.6, 1, .25))
