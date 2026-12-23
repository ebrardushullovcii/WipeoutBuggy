"""Where every part goes, and how it moves. The same rules the game needs."""
from dragster import *
AERIAL = V((-.36, 1.775, 1.275))                                                   # the small aerial with the effect charms goes on the right rear tower
PIVOT = dict(Engine=ENG, Blower=HINGE, SunHat=HAT, Umbrella=UMB)
UNDER = dict(Blower='Engine', SunHat='Blower')                                   # what hangs on what
STAYS = ('Wheel_RL', 'Wheel_RR', 'Caliper_RL', 'Caliper_RR', 'Axle_R')           # stays on the road when the nose comes up. Everything else hangs on Nose
T, RT = Matrix.Translation, Matrix.Rotation; PITCH = V((0, RY, RR))
aim = lambda a, b: (V(a) - V(b)).to_track_quat('Z', 'Y').to_matrix().to_4x4()    # takes local -Z from a to b


def moved(name, data): q = bpy.data.objects.new(name, data); bpy.context.scene.collection.objects.link(q); return q


def turned(me, name): g = me.copy(); g.name = name; g.transform(RT(pi, 4, 'Z')); return g


def flipped(me, name): g = me.copy(); g.name = name; g.transform(Matrix.Diagonal((-1, 1, 1, 1))); g.flip_normals(); return g


def place(A, R):
    """Copies the parts to their places. Returns name -> object. FL and RL are at -X, exactly like the buggy's files."""
    O = {k: A[k] for k in A}
    for k, p in PIVOT.items(): A[k].data.transform(T(-p))
    for n in ('closed', 'half', 'open', 'inside'):               # the waiting shapes move along
        q = A['Umbrella'].data.attributes['k_' + n].data; a = np.empty(len(q) * 3, F); q.foreach_get('vector', a); q.foreach_set('vector', (a.reshape(-1, 3) - np.array(UMB, F)).ravel())
    O['Nose'] = bpy.data.objects.new('Nose', None); bpy.context.scene.collection.objects.link(O['Nose']); O['Nose'].empty_display_size = .4
    for e in 'FR':
        O['Axle_' + e] = moved('Axle_' + e, R['Axle' + e].data); w = R['Wheel' + e].data; lw = turned(w, 'Wheel_%s_left' % e); c = R['Caliper' + e].data; lc = flipped(c, 'Caliper_%s_left' % e)
        for side in 'LR':
            n = e + side; O['Wheel_' + n] = moved('Wheel_' + n, w if side == 'R' else lw); O['Caliper_' + n] = moved('Caliper_' + n, c if side == 'R' else lc); O['Link_' + n] = moved('Link_' + n, R['Link' + e].data)
            for k in ('Spring', 'ShockTop', 'ShockRod'): O[k + '_' + n] = moved(k + '_' + n, R[k].data)
    for k in ('Nose', 'Cowl'): O['Rack_' + k] = moved('Rack_' + k, R['Rack' + k].data)
    for k in ('Front', 'Side', 'Pipe', 'Rear'): O['Rack_%s_L' % k] = moved('Rack_%s_L' % k, R['Rack' + k].data); O['Rack_%s_R' % k] = moved('Rack_%s_R' % k, flipped(R['Rack' + k].data, 'Rack_%s_right' % k))        # +X is the car's left
    O['Shaft_R'] = moved('Shaft_R', R['Shaft'].data)
    for k in R: bpy.data.objects.remove(R[k])
    for k, o in O.items(): o.name = k
    pose(O); return O


def keys(ob):
    """Turns the waiting shapes into shape keys: closed is the basis."""
    me = ob.data; q = {}
    for n in STATES: a = np.empty(len(me.vertices) * 3, F); me.attributes['k_' + n].data.foreach_get('vector', a); q[n] = a.reshape(-1, 3); me.attributes.remove(me.attributes['k_' + n])
    me.vertices.foreach_set('co', q['closed'].ravel()); me.update(); ob.shape_key_add(name='Closed')
    for name, co in (('Open', q['open']), ('Halfway', q['closed'] + q['half'] - (q['closed'] + q['open']) / 2), ('InsideOut', q['closed'] + q['inside'] - q['open'])): k = ob.shape_key_add(name=name); k.data.foreach_set('co', co.astype(F).ravel()); k.value = 0


def pose(O, lift=(0, 0, 0, 0), steer=0, spin=0, nose=0, shake=(0, 0, 0), blower=6, hat=0, umbrella=0, inside=0):
    """lift: how far each wheel moved up from normal ride height, in metres, in the order FL FR RL RR. Angles in degrees.
    nose lifts the front about the back axle, 0 to 8. shake turns the engine about X, Y and Z, up to 1.5 each. blower opens the mouth, 0 to 28. hat lifts off the engine, in metres.
    umbrella runs from 0, closed, to 1, open. inside from 0 to 1 blows it inside out."""
    lift = dict(zip(('FL', 'FR', 'RL', 'RR'), lift)); N = T(PITCH) @ RT(radians(-nose), 4, 'X') @ T(-PITCH); M = {'Nose': N, 'Body': N, 'Cockpit': N}

    def stretch(name, a, b, L0=None): M[name] = T(V(a)) @ aim(a, b) @ Matrix.Diagonal((1, 1, (V(a) - V(b)).length / L0 if L0 else 1, 1))
    AX = {}
    for e in 'FR':
        y, wx, r_ = AXLE[e]; l, r = lift[e + 'L'], lift[e + 'R']; top = N if e == 'F' else Matrix(); AX[e] = top @ T(V((0, y, r_ + (l + r) / 2))) @ RT(math.atan2(l - r, 2 * wx), 4, 'Y'); M['Axle_' + e] = AX[e]       # +turn about Y lifts the -X side
        for side, xs in (('L', -1), ('R', 1)):
            n = e + side; W = top @ T(V((xs * wx, y, r_ + lift[n]))) @ RT(radians(steer if e == 'F' else 0), 4, 'Z'); M['Caliper_' + n] = W; M['Wheel_' + n] = W @ RT(radians(spin * (RR / FR if e == 'F' else 1)), 4, 'X'); f = lambda p: V((xs * p.x, p.y, p.z)); ax = lambda p: AX[e] @ (f(p) - V((0, y, r_)))
            a, b = N @ f(SA[e]), ax(SB[e]); stretch('Spring_' + n, a, b, eye(e)); stretch('ShockTop_' + n, a, b); M['ShockRod_' + n] = T(b) @ aim(a, b); stretch('Link_' + n, N @ f(LA[e]), ax(LB[e]), (LA[e] - LB[e]).length)
    M['Engine'] = N @ T(ENG) @ Euler([radians(q) for q in shake]).to_matrix().to_4x4(); M['Blower'] = M['Engine'] @ T(HINGE - ENG) @ RT(radians(-blower), 4, 'X'); M['SunHat'] = M['Blower'] @ T(HAT - HINGE + V((0, 0, hat))); M['Umbrella'] = N @ T(UMB)
    M.update({n: N for n in O if n.startswith('Rack_')})
    stretch('Shaft_R', N @ HA, AX['R'] @ (HB - V((0, RY, RR))), (HA - HB).length)
    for n, o in O.items():
        if n not in M: continue
        o.matrix_parent_inverse = Matrix(); up = UNDER.get(n, None if n in STAYS or n == 'Nose' else 'Nose'); o.matrix_basis = M[up].inverted() @ M[n] if o.parent and up else M[n]
    k = O['Umbrella'].data.shape_keys if 'Umbrella' in O else None
    if k: k.key_blocks['Open'].value = umbrella; k.key_blocks['Halfway'].value = 4 * umbrella * (1 - umbrella); k.key_blocks['InsideOut'].value = inside
    bpy.context.view_layer.update(); return M
