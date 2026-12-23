"""Where every part goes, and how it moves. The same rules the game needs."""
from car import *
PIVOT = dict(Pole=POLE, PoleTop=JOINT, Canopy=HAT, Bell=BELL)
UNDER = dict(PoleTop='Pole', Canopy='Pole', Bell='Canopy')     # what hangs on what
T, RT = Matrix.Translation, Matrix.Rotation


def moved(name, data): q = bpy.data.objects.new(name, data); bpy.context.scene.collection.objects.link(q); return q


def turned(me, name): g = me.copy(); g.name = name; g.transform(RT(pi, 4, 'Z')); return g


def place(A, R):
    """Copies the parts to their places. Returns name -> object. FL and RL are at -X, exactly like the buggy's files."""
    O = {k: A[k] for k in ('Body', 'Cockpit', 'Ring')}
    for k, p in PIVOT.items(): R[k].data.transform(T(-p)); O[k] = R[k]
    for k in ('Wheel', 'Caliper'):
        l = turned(R[k].data, k + '_left')
        for n in ('FL', 'FR', 'RL', 'RR'): O[k + '_' + n] = moved(k + '_' + n, R[k].data if n[1] == 'R' else l)
        R[k].data.name = k + '_right'; bpy.data.objects.remove(R.pop(k))
    for k in list(R):
        if k.startswith('Rack_'): O[k] = R[k]; R[k].hide_render = True; R[k].hide_set(True)
    if not O['Ring'].data.shape_keys: ring_keys(O['Ring'])
    for k, o in O.items(): o.name = k
    pose(O); return O


def bend(way, much):
    """Tilts something that stands up towards a direction seen from above, in degrees: 0 is the car's left (+X), 90 the back."""
    a = radians(way); return RT(radians(much), 4, V((-sin(a), cos(a), 0)))


def pose(O, lift=(0, 0, 0, 0), steer=0, spin=0, pole=(0, 0), top=None, bell=(0, 0), ring={}):
    """lift: how far each wheel moved up from normal ride height, in metres, in the order FL FR RL RR. Angles in degrees.
    pole is (which way it bends, how far: 12 at most). The top bends 1.5 times as far again on its own spring unless top says otherwise.
    bell is (which way it swings, how far). ring gives each shape of the ring a value from 0 to 1."""
    lift = dict(zip(('FL', 'FR', 'RL', 'RR'), lift)); M = {k: Matrix() for k in O if k in ('Body', 'Cockpit', 'Ring') or k.startswith('Rack_')}; top = top or (pole[0], pole[1] * 1.5)
    for n, l in lift.items():
        W = T(V(((-1 if n[1] == 'L' else 1) * WX, (-1 if n[0] == 'F' else 1) * AY, WR + l))) @ RT(radians(steer if n[0] == 'F' else 0), 4, 'Z'); M['Caliper_' + n] = W; M['Wheel_' + n] = W @ RT(radians(spin), 4, 'X')
    M['Pole'] = T(POLE) @ bend(*pole); M['PoleTop'] = M['Pole'] @ T(JOINT - POLE) @ bend(*top); M['Canopy'] = M['Pole'] @ T(HAT - POLE); M['Bell'] = M['Canopy'] @ T(BELL - HAT) @ bend(bell[0], bell[1])
    for n, o in O.items():
        if n not in M: continue
        o.matrix_parent_inverse = Matrix(); up = UNDER.get(n); o.matrix_basis = M[up].inverted() @ M[n] if o.parent and up else M[n]
    ks = O['Ring'].data.shape_keys
    if ks:
        for k in SHAPES: ks.key_blocks[k].value = ring.get(k, 0)
    bpy.context.view_layer.update(); return M




def bump(t, way='Squash_Front', hard=1.0):
    """One bump, .6 s long: the ring goes flat on the side that was hit, springs back past its rest and wobbles out. The pole whips the way the car was going. t from 0 to 1."""
    t = min(1, max(0, t)); s = sin(min(t / .12, 1) * pi / 2) * math.exp(-max(0, t - .12) * 5.5) * cos(max(0, t - .12) * 15); side = {'Squash_Front': 270, 'Squash_Back': 90, 'Squash_Left': 0, 'Squash_Right': 180}[way]; k = hard * s
    return dict(ring={way: max(0, k), 'Puffed': max(0, -k) * .5}, pole=(side, 12 * hard * (sin(min(t / .2, 1) * pi / 2) if t < .2 else math.exp(-(t - .2) * 4.5) * cos((t - .2) * 17))), bell=(side, 38 * hard * sin(t * 24) * math.exp(-t * 2.2)))


def ding(t):
    """Ding Ding, the car's own trick, 4 s: the bell rings twice, the ring swells up, trembles, and lets go of its air. t in seconds."""
    up = min(1, max(0, t / .22)); up = 1 + 2.7 * (up - 1) ** 3 + 1.7 * (up - 1) ** 2 if t < .22 else 1; off = min(1, max(0, (t - 3.55) / .45)); return dict(ring={'Puffed': max(0, up * (.92 + .08 * sin(t * 19)) * (1 - off * off * (3 - 2 * off)))}, bell=(180, 34 * sin(t * 21) * math.exp(-(t % 2) * 1.1)), pole=(90, 2.5 * sin(t * 16) * (1 - off)))
