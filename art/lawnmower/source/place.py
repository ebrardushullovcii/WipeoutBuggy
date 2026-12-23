"""Where every part goes, and how it moves. The same rules the game needs."""
from mower import *
# places the game needs, besides the driver: (position, turn about Z). Aerial: where the charms of the effects hang, free of every weapon place. Smoke: the tip of the gnome's hat. Chute: hay bales leave here, towards -X. Grass: where the bag burps
SPOTS = {'Aerial': ((.33, -.62, 1.045), 0), 'Smoke': ((-.265, -.60, 1.74), 0), 'Chute': ((-1.02, -.12, .22), -90), 'Grass': ((0, 1.045, 1.62), 0)}


def turned(me, name):
    k = bpy.data.meshes.get(name) or me.copy(); k.name = name
    if not k.get('t'): k.transform(Matrix.Rotation(pi, 4, 'Z')); k['t'] = 1
    return k


def moved(name, M, data): q = bpy.data.objects.new(name, data); bpy.context.scene.collection.objects.link(q); q.matrix_world = M; return q


def full_bag(o):
    """The shape key: 0 is the bag as modelled, 1 is full."""
    if o.data.shape_keys: return
    o.shape_key_add(name='Basis', from_mix=False); k = o.shape_key_add(name='Full', from_mix=False)
    for i, v in enumerate(o.data.vertices): k.data[i].co = swell(v.co + BAG) - BAG
    k.value = 0


def place(A, R):
    """Copies the parts to their places. Returns name -> object. FL and RL are at -X, exactly like the buggy's files."""
    T = Matrix.Translation; O = {}
    for k in ('Body', 'Cockpit'): O[k] = A[k]
    for k, p, built_there in (('GrassBag', BAG, 1), ('Deck', DECK, 1), ('Gnome', GNOME, 0), ('ChuteFlap', HINGE, 0)):
        if built_there: A[k].data.transform(T(-p))
        A[k].location = p; O[k] = A[k]
    full_bag(O['GrassBag'])
    for e, wx, wy, wr in (('F', FX, FY, FR), ('R', RX, RY, RR)):
        O['Axle_' + e] = moved('Axle_' + e, Matrix(), R['Axle_' + e].data)
        for side, xs in (('L', -1), ('R', 1)):
            for k in ('Wheel', 'Caliper'): O['%s_%s' % (k, e + side)] = moved('%s_%s' % (k, e + side), Matrix(), R[k + e].data if xs > 0 else turned(R[k + e].data, k + e + '_right'))
    O['Blades'] = moved('Blades', Matrix(), R['Blades'].data)
    for k in R: bpy.data.objects.remove(R[k])
    for k, o in O.items(): o.name = k
    pose(O); return O


def pose(O, lift=(0, 0, 0, 0), steer=0, spin=0, blades=0, drop=0, flap=0, full=0, nod=0):
    """lift: how far each wheel moved up from normal ride height, in metres, in the order FL FR RL RR. drop: 0 to 1. flap: degrees open. full: 0 to 1. Other angles in degrees."""
    lift = dict(zip(('FL', 'FR', 'RL', 'RR'), lift)); T = Matrix.Translation; RT = Matrix.Rotation
    for e, wx, wy, wr, st, k in (('F', FX, FY, FR, steer, 1), ('R', RX, RY, RR, 0, FR / RR)):
        l, r = lift[e + 'L'], lift[e + 'R']; O['Axle_' + e].matrix_world = T(V((0, wy, wr + (l + r) / 2))) @ RT(math.atan2(l - r, 2 * wx), 4, 'Y')
        for side, xs in (('L', -1), ('R', 1)): W = T(V((xs * wx, wy, wr + lift[e + side]))) @ RT(radians(st), 4, 'Z'); O['Caliper_' + e + side].matrix_world = W; O['Wheel_' + e + side].matrix_world = W @ RT(radians(spin * k), 4, 'X')
    down = V((0, 0, -DROP * drop)); O['Deck'].matrix_world = T(DECK + down); O['Blades'].matrix_world = T(BLADE + down) @ RT(radians(blades), 4, 'Z'); O['ChuteFlap'].matrix_world = T(HINGE + down) @ RT(radians(flap), 4, 'Y')
    O['Gnome'].matrix_world = T(GNOME) @ RT(radians(nod), 4, 'X'); O['GrassBag'].matrix_world = T(BAG)
    if O['GrassBag'].data.shape_keys: O['GrassBag'].data.shape_keys.key_blocks['Full'].value = full
    bpy.context.view_layer.update()
