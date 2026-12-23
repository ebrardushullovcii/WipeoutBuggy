"""Where every part goes, and how it moves. The same rules the game needs."""
from truck import *


def moved(o, name, M, data=None):
    q = bpy.data.objects.new(name, data or o.data); bpy.context.scene.collection.objects.link(q); q.matrix_world = M; return q


def turned(me, name):
    k = bpy.data.meshes.get(name) or me.copy(); k.name = name
    if not k.get('t'): k.transform(Matrix.Rotation(pi, 4, 'Z')); k['t'] = 1
    return k


def place(A, R):
    """Copies the parts to their places. Returns name -> object. FL and RL are at -X, exactly like the buggy's files."""
    T = Matrix.Translation; O = {}
    for k in ('Body', 'Cockpit'): O[k] = A[k]
    for k, p in (('Jaw', JAW), ('TenTon', TEN)): A[k].data.transform(T(-p)); A[k].location = p; O[k] = A[k]
    f = A['Flap']; f.data.transform(T(-FLAP)); f.location = FLAP; f.name = 'Flap_L'; O['Flap_L'] = f
    g = f.data.copy(); g.transform(Matrix.Diagonal((-1, 1, 1, 1))); g.flip_normals(); O['Flap_R'] = moved(None, 'Flap_R', T(V((-FLAP.x, FLAP.y, FLAP.z))), g)
    for e, ys in (('F', -1), ('R', 1)):
        ax = R['Axle'].data if ys < 0 else turned(R['Axle'].data, 'Axle_R'); O['Axle_' + e] = moved(None, 'Axle_' + e, T(V((0, ys * AY, WR))), ax)
        O['Shaft_' + e] = moved(None, 'Shaft_' + e, Matrix(), R['Shaft'].data)
        for side, xs in (('L', -1), ('R', 1)):
            n = e + side
            for k in ('Wheel', 'Caliper'): O['%s_%s' % (k, n)] = moved(None, '%s_%s' % (k, n), T(V((xs * WX, ys * AY, WR))), R[k].data if xs > 0 else turned(R[k].data, k + '_right'))
            for k in ('Spring', 'ShockTop', 'ShockRod', 'Link'): O['%s_%s' % (k, n)] = moved(None, '%s_%s' % (k, n), Matrix(), R[k].data)
    for k in R: bpy.data.objects.remove(R[k])
    pose(O); return O


def pose(O, lift=(0, 0, 0, 0), steer=0, rear=0, spin=0, jaw=0, ten=0, flaps=0):
    """lift: how far each wheel moved up from normal ride height, in metres, in the order FL FR RL RR. Angles in degrees."""
    lift = dict(zip(('FL', 'FR', 'RL', 'RR'), lift)); T = Matrix.Translation; RT = Matrix.Rotation
    for e, ys, st in (('F', -1, steer), ('R', 1, rear)):
        l, r = lift[e + 'L'], lift[e + 'R']; mid = (l + r) / 2; roll = math.atan2(l - r, 2 * WX)       # +roll about Y lifts the -X side
        AX = T(V((0, ys * AY, WR + mid))) @ RT(roll, 4, 'Y'); O['Axle_' + e].matrix_world = AX

        def stretch(name, a, b, L0=None):
            d = (V(a) - V(b)).length; O[name].matrix_world = T(V(a)) @ aim(a, b) @ Matrix.Diagonal((1, 1, d / L0 if L0 else 1, 1))
        ax_pt = lambda p: AX @ (V((p.x, ys * (abs(p.y) - AY), p.z - WR)))
        stretch('Shaft_' + e, (0, ys * SHAFT_A.y, SHAFT_A.z), ax_pt(SHAFT_B), (SHAFT_A - SHAFT_B).length)
        for side, xs in (('L', -1), ('R', 1)):
            n = e + side; W = T(V((xs * WX, ys * AY, WR + lift[n]))) @ RT(radians(st), 4, 'Z'); O['Caliper_' + n].matrix_world = W; O['Wheel_' + n].matrix_world = W @ RT(radians(spin), 4, 'X')
            a = V((xs * SPRING_TOP.x, ys * AY, SPRING_TOP.z)); b = AX @ V((xs * SPRING_BOT.x, 0, SPRING_BOT.z - WR))
            stretch('Spring_' + n, a, b, coil_length()); stretch('ShockTop_' + n, a, b); O['ShockRod_' + n].matrix_world = T(b) @ aim(a, b)
            stretch('Link_' + n, (xs * LINK_A.x, ys * LINK_A.y, LINK_A.z), ax_pt(V((xs * LINK_B.x, LINK_B.y, LINK_B.z))), (LINK_A - LINK_B).length)
    O['Jaw'].rotation_euler.x = radians(jaw); O['TenTon'].location = TEN + V((0, 0, ten))
    for s in 'LR': O['Flap_' + s].rotation_euler.x = radians(-flaps)
    bpy.context.view_layer.update()
