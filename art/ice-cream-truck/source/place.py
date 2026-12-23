"""Where every part goes, and how it moves. The same rules the game needs."""
from van import *

T, RT = Matrix.Translation, Matrix.Rotation


def put(name, M, data): q = bpy.data.objects.new(name, data); bpy.context.scene.collection.objects.link(q); q.matrix_world = M; return q


def turned(me, name):
    k = bpy.data.meshes.get(name)
    if not k: k = me.copy(); k.name = name; k.transform(RT(pi, 4, 'Z'))
    return k


def cone_top(i, s):
    """Mouth of a cone: origin where the scoop sits, local Z the way it jumps."""
    p, d, L, r = pipe_line(i, s); z = d; x = Y.cross(z).normalized(); return T(p + d * (L - .02)) @ Matrix((x, z.cross(x), z)).transposed().to_4x4()


def place(A, R):
    """Copies the parts to their places. Returns name -> object. FL and RL are at -X, exactly like the buggy's files."""
    O = {}
    for k in ('Body', 'Cockpit'): O[k] = A[k]
    for k, p in (('Banana', BANANA), ('Tomorrow', TOMORROW)): A[k].data.transform(T(-p)); A[k].location = p; O[k] = A[k]
    for e in 'FR':
        ay, wx, wr, ww, _ = END[e]; O['Axle_' + e] = put('Axle_' + e, T((0, ay, wr)), R['Axle_' + e].data)
        for side, xs in (('L', -1), ('R', 1)):
            n = e + side
            for k in ('Wheel', 'Caliper'): me = R['%s_%s' % (k, e)].data; O['%s_%s' % (k, n)] = put('%s_%s' % (k, n), T((xs * wx, ay, wr)), me if xs > 0 else turned(me, '%s_%s_turned' % (k, e)))
            for k in ('Spring', 'ShockTop', 'ShockRod', 'Link'): O['%s_%s' % (k, n)] = put('%s_%s' % (k, n), Matrix(), R[k].data)
    O['Shaft_R'] = put('Shaft_R', Matrix(), R['Shaft'].data); O['Drum'] = put('Drum', T(DRUM), R['Drum'].data)
    for i, p in enumerate(REEL): O['Reel_%d' % (i + 1)] = put('Reel_%d' % (i + 1), T(p), R['Reel'].data)
    for k, (i, s) in enumerate(NOTE_PIPE): O['Scoop_%d' % (k + 1)] = put('Scoop_%d' % (k + 1), cone_top(i, s), R['Scoop%d' % (i + 1)].data)
    for k in R: bpy.data.objects.remove(R[k])
    for n, o in O.items(): o.name = n
    pose(O); return O


def pose(O, lift=(0, 0, 0, 0), steer=0, spin=0, banana=0, hop=(0,) * 8, drum=0, number=0, flap=0):
    """lift: how far each wheel moved up from normal ride height, metres, order FL FR RL RR. Angles in degrees. hop: height of each scoop above its cone, low note first."""
    lift = dict(zip(('FL', 'FR', 'RL', 'RR'), lift))
    for e, st in (('F', steer), ('R', 0)):
        ay, wx, wr, ww, _ = END[e]; l, r = lift[e + 'L'], lift[e + 'R']; AX = T((0, ay, wr + (l + r) / 2)) @ RT(math.atan2(l - r, 2 * wx), 4, 'Y'); O['Axle_' + e].matrix_world = AX

        def stretch(name, a, b, L0=None): d = (V(a) - V(b)).length; O[name].matrix_world = T(V(a)) @ aim(a, b) @ Matrix.Diagonal((1, 1, d / L0 if L0 else 1, 1))
        if e == 'R': stretch('Shaft_R', SHAFT_A, AX @ SHAFT_B, SHAFT)
        for side, xs in (('L', -1), ('R', 1)):
            n = e + side; m = lambda p: V((xs * p.x, p.y, p.z)); W = T((xs * wx, ay, wr + lift[n])) @ RT(radians(st), 4, 'Z'); O['Caliper_' + n].matrix_world = W; O['Wheel_' + n].matrix_world = W @ RT(radians(spin), 4, 'X')
            a, b = m(SPRING_T[e]), AX @ m(SPRING_B[e]); stretch('Spring_' + n, a, b, COIL); stretch('ShockTop_' + n, a, b); O['ShockRod_' + n].matrix_world = T(b) @ aim(a, b); stretch('Link_' + n, m(LINK_A[e]), AX @ m(LINK_B[e]), LINK)
    O['Banana'].rotation_euler.x = radians(banana); O['Tomorrow'].rotation_euler.x = radians(flap); O['Drum'].rotation_euler.x = radians(drum)
    for i, k in enumerate((100, 10, 1)): O['Reel_%d' % (i + 1)].rotation_euler.x = radians(36 * (number // k % 10))
    for k, (i, s) in enumerate(NOTE_PIPE): M = cone_top(i, s); O['Scoop_%d' % (k + 1)].matrix_world = T(M.col[2].to_3d() * min(hop[k], .05) + Z * max(0, hop[k] - .05)) @ M          # out of the cone, then straight up
    bpy.context.view_layer.update()


def music(t):
    """hop heights and drum angle at a moment of the tune, t in seconds. Every note throws its scoop up, which lands again after .42 s and wobbles."""
    st = .1667; total = STEPS * st; h = [0] * 8
    for at, k in TUNE:
        u = (t - at * st) % total
        if u < .42: h[k] = max(h[k], .30 * 4 * (u / .42) * (1 - u / .42))
        elif u < .60: h[k] = max(h[k], .045 * 4 * ((u - .42) / .18) * (1 - (u - .42) / .18))
    return h, -360 * t / total
