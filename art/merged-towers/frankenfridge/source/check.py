"""Do parts run through each other? python check.py    Tests what moves against what it could hit, in every clip, and measures the way through between his legs."""
from kit import *
import clips
import tower as T
from mathutils.bvhtree import BVHTree

T.model(); mesh = {n: ([v.co.copy() for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons]) for n, o in P.items() if o.data and not T.solid(n)}
def world(n, L): o = P[n]; m = L.get(n, o.matrix_basis); return world(o.parent.name, L) @ m if o.parent else m
ARMS = ['FF_Flipper_Upper', 'FF_Flipper_Fore', 'FF_Mitten', 'FF_Bottle', 'FF_Coil_Upper', 'FF_Coil_Fore', 'FF_Clip_Out', 'FF_Clip_In']; SNOW = ['FF_Snowman_1', 'FF_Snowman_2', 'FF_Snowman_3']
PAIRS = [(a, b) for a in ARMS for b in ('FF_Body', 'FF_Door', 'FF_Head', 'FF_Jaw', 'FF_Flipper_Leg', 'FF_Coil_Leg', 'FF_Scarf') if not (a.endswith('Upper') and b == 'FF_Body')] + [(a, b) for a in SNOW for b in ('FF_Body', 'FF_Door', 'FF_Sleepers', 'FF_Flipper_Leg', 'FF_Coil_Leg', 'FF_Ground', 'FF_Bottle')] + [('FF_Scarf', 'FF_Head'), ('FF_Door', 'FF_Head'), ('FF_Door', 'FF_Jaw'), ('FF_Door', 'FF_Sleepers'), ('FF_Snowman_1', 'FF_Snowman_2'), ('FF_Snowman_2', 'FF_Snowman_3'), ('FF_Snowman_1', 'FF_Snowman_3')]
worst = {}; narrow = 99; low = 99
for c, (seconds, *_) in clips.CLIPS.items():
    n = round(seconds * 7.5); last = {}
    for k in range(n + 1):
        t = seconds * k / n; L = clips.pose(c, t); tree = {}
        def get(a):
            if a not in tree:
                m = world(a, L); key = tuple(round(x, 4) for r in m for x in r); tree[a] = last[a][1] if last.get(a, (0,))[0] == key else (BVHTree.FromPolygons([m @ v for v in mesh[a][0]], mesh[a][1]) if m.to_scale().x > .01 else None); last[a] = (key, tree[a])
            return tree[a]
        for a, b in PAIRS:
            if (a in SNOW or b in SNOW) and c != 'Attack': continue
            if get(a) and get(b): h = len(get(a).overlap(get(b))); worst[a, b, c] = max(worst.get((a, b, c), (0, 0)), (h, round(t, 2)))
        for leg in ('FF_Flipper_Leg', 'FF_Coil_Leg'): m = world(leg, L); narrow = min([narrow] + [abs(p.x) for p in (m @ v for v in mesh[leg][0]) if p.z < 4.5])
        m = world('FF_Body', L); low = min([low] + [(m @ v).z for v in mesh['FF_Body'][0] if (m @ v).y < 3])
for k, v in sorted(worst.items(), key=lambda q: -q[1][0]):
    if v[0]: print('TOUCH', *k, *v)
g = [v.x for v in mesh['FF_Ground'][0] if v.z > .5 and abs(v.y) < 5]; print('OUT way through: legs %.1f m wide up to 4.5 m high, feet and signs from x %.1f to %.1f, lowest part of the body %.1f m' % (2 * narrow, max(x for x in g if x < 0), min(x for x in g if x > 0), low))
