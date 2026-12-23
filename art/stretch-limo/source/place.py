"""Where every part goes, and how it moves. The same rules the game needs."""
from limo import *
PIVOT = dict(CarpetRoll=ROLL, TubWater=V((TUB.x, TUB.y, WATER)), Plant=STEM, Famous=V((TUB.x, TUB.y, WATER)))
UNDER = dict(Famous='TubWater')          # what rides on what
T, RT = Matrix.Translation, Matrix.Rotation
aim = lambda a, b: (V(a) - V(b)).to_track_quat('Z', 'Y').to_matrix().to_4x4()          # takes local -Z from a to b


def moved(name, data): q = bpy.data.objects.new(name, data); bpy.context.scene.collection.objects.link(q); return q


def turned(me, name): g = me.copy(); g.name = name; g.transform(RT(pi, 4, 'Z')); return g


def keys(O):
    """Shape keys, in local metres. TubWater: Wave_1 sloshes from left to right, Wave_2 from front to back. Flag: Flutter_1 and Flutter_2, a quarter wave apart."""
    o = O['TubWater']; o.shape_key_add(name='Basis'); R_ = TUB_R - .092
    for name, a, b in (('Wave_1', 0, 1), ('Wave_2', 1, 0)):
        k = o.shape_key_add(name=name); k.value = 0
        for v, d in zip(o.data.vertices, k.data): t = v.co[a] / R_; s = v.co[b] / R_; d.co = v.co + V((0, 0, .050 * sin(pi / 2 * max(-1, min(1, t))) * abs(t) ** .5 + .016 * cos(3 * pi * t) * (1 - s * s)))
    o = O['Flag_L']; o.shape_key_add(name='Basis')
    for name, ph in (('Flutter_1', pi / 2), ('Flutter_2', pi)):
        k = o.shape_key_add(name=name); k.value = 0
        for v, d in zip(o.data.vertices, k.data): d.co = v.co + V(((flap(v.co.y, ph, 1.2) - flap(v.co.y)) if v.co.y > .035 or v.co.z > .12 and .012 < v.co.y and v.co.z < .45 else 0, 0, 0))


def place(A, R):
    """Copies the parts to their places. Returns name -> object. FL and RL are at -X, exactly like the buggy's files."""
    O = {k: A[k] for k in ('Body', 'Cockpit', *PIVOT)}
    for k, p in PIVOT.items(): A[k].data.transform(T(-p))
    f = A['Flag']; f.data.transform(T(-FLAG)); f.name = 'Flag_L'; f.data.name = 'Flag'; O['Flag_L'] = f; keys(O); O['Flag_R'] = moved('Flag_R', f.data)
    lw = turned(R['Wheel'].data, 'Wheel_left'); lc = turned(R['Caliper'].data, 'Caliper_left'); ar = turned(R['Axle'].data, 'Axle_R')
    for e in 'FR':
        O['Axle_' + e] = moved('Axle_' + e, R['Axle'].data if e == 'F' else ar); O['Shaft_' + e] = moved('Shaft_' + e, R['Shaft'].data)
        for side in 'LR':
            n = e + side; O['Wheel_' + n] = moved('Wheel_' + n, R['Wheel'].data if side == 'R' else lw); O['Caliper_' + n] = moved('Caliper_' + n, R['Caliper'].data if side == 'R' else lc)
            for k in ('Spring', 'ShockTop', 'ShockRod', 'Link'): O[k + '_' + n] = moved(k + '_' + n, R[k].data)
    guests = R.pop('Guests')
    for k in R: bpy.data.objects.remove(R[k])
    for k, o in O.items(): o.name = k
    pose(O); return O, guests


def pose(O, lift=(0, 0, 0, 0), steer=0, spin=0, roll=0, left=1, slosh=(0, 0), wave=(0, 0), flags=(0, 0), flutter=(0, 0), plant=(0, 0)):
    """lift: how far each wheel moved up from normal ride height, in metres, in the order FL FR RL RR. Angles in degrees.
    roll spins the carpet about X, + lets it run out forwards, left is how much carpet is left on it, 1 to 0. slosh tilts the water about (Y, X), wave are its two shape keys, -1 to 1.
    flags turn on their poles, flutter are their two shape keys. plant leans to (left, back)."""
    lift = dict(zip(('FL', 'FR', 'RL', 'RR'), lift)); M = {'Body': Matrix(), 'Cockpit': Matrix()}

    def stretch(name, a, b, L0=None): M[name] = T(V(a)) @ aim(a, b) @ Matrix.Diagonal((1, 1, (V(a) - V(b)).length / L0 if L0 else 1, 1))
    for e in 'FR':
        s, wx, r_, _, _ = AXLE[e]; l, r = lift[e + 'L'], lift[e + 'R']; AX = T(V((0, s * AY, r_ + (l + r) / 2))) @ RT(math.atan2(l - r, 2 * wx), 4, 'Y'); M['Axle_' + e] = AX     # +turn about Y lifts the -X side
        ax = lambda p: AX @ V((p.x, s * (p.y - AY), p.z - r_))
        stretch('Shaft_' + e, (0, s * SHAFT_A.y, SHAFT_A.z), ax(SHAFT_B), (SHAFT_A - SHAFT_B).length)
        for side, xs in (('L', -1), ('R', 1)):
            n = e + side; W = T(V((xs * wx, s * AY, r_ + lift[n]))) @ RT(radians(steer if e == 'F' else 0), 4, 'Z'); M['Caliper_' + n] = W; M['Wheel_' + n] = W @ RT(radians(spin), 4, 'X')
            a = V((xs * SPX[0], s * (AY - SPY), SPT)); b = ax(V((xs * SPX[1], AY - SPY, SPB))); stretch('Spring_' + n, a, b, coil_length()); stretch('ShockTop_' + n, a, b); M['ShockRod_' + n] = T(b) @ aim(a, b)
            stretch('Link_' + n, (xs * LINK_A.x, s * LINK_A.y, LINK_A.z), ax(V((xs * LINK_B.x, LINK_B.y, LINK_B.z))), (LINK_A - LINK_B).length)
    k = thin(left); M['CarpetRoll'] = T(ROLL) @ RT(radians(roll), 4, 'X') @ Matrix.Diagonal((1, k, k, 1))
    M['TubWater'] = T(PIVOT['TubWater']) @ RT(radians(slosh[0]), 4, 'Y') @ RT(radians(slosh[1]), 4, 'X'); M['Famous'] = M['TubWater'].copy()
    M['Plant'] = T(STEM) @ RT(radians(plant[0]), 4, 'Y') @ RT(radians(-plant[1]), 4, 'X')
    for n, xs, a in (('L', 1, flags[0]), ('R', -1, flags[1])): M['Flag_' + n] = T(V((xs * FLAG.x, FLAG.y, FLAG.z))) @ RT(radians(a), 4, 'Z')
    for n, names, vals in (('TubWater', ('Wave_1', 'Wave_2'), wave), ('Flag_L', ('Flutter_1', 'Flutter_2'), flutter)):
        if n in O and O[n].data.shape_keys:
            for q, v in zip(names, vals): b = O[n].data.shape_keys.key_blocks[q]; b.slider_min = -1; b.value = v
    for n, o in O.items():
        if n not in M: continue
        o.matrix_parent_inverse = Matrix(); up = UNDER.get(n); o.matrix_basis = M[up].inverted() @ M[n] if o.parent and up else M[n]
    bpy.context.view_layer.update(); return M


def thin(left):
    """How thick the roll still is. It never gets thinner than its gold rod."""
    return sqrt(.22 ** 2 + (1 - .22 ** 2) * max(0, min(1, left)))
