"""Pictures on the coast map. python coast.py action|driver|home [width] [samples]
Uses the map, the crowd and the buggy with their own helpers and never changes them."""
import sys, os, importlib.util, random
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.dirname(os.path.dirname(HERE)); A_ = sys.argv[1:]; NAME = A_[0]; WID = int(A_[1]) if len(A_) > 1 else 800; SPP = int(A_[2]) if len(A_) > 2 else 12
try: import openvdb
except ImportError: sys.modules['openvdb'] = type(sys)('openvdb')              # the bosses' helpers ask for it, these pictures don't need it
sys.dont_write_bytecode = True; BOSS = ART + '/bosses/source'; sys.path.insert(0, BOSS)
sp = importlib.util.spec_from_file_location('crowd_stage', ART + '/surfers/crowd/source/stage.py'); cs = importlib.util.module_from_spec(sp); sp.loader.exec_module(cs)
sys.argv = ['x', '--', 'van', '100', '8', 'work']; t = open(BOSS + '/shots.py', encoding='utf8').read(); t = t[:t.index("exec(open(os.path.join(ROOT, 'source', 'scenes.py'))")]; b = {'__name__': 'boss', '__file__': BOSS + '/shots.py'}; exec(compile(t, 'boss', 'exec'), b)
sys.path.remove(BOSS)
for m in ('kit', 'anim', 'tiers', 'stage', 'sheet', 'moves'): sys.modules.pop(m, None)
sys.path.insert(0, HERE)
import stage as st, moves, bpy
from mathutils import Vector as V, Matrix
from math import *
D = bpy.data; S = b['S']; on, line, buggy = b['on'], b['line'], b['buggy']; arm, O = cs.load(); [setattr(o, 'hide_viewport', True) for o in O.values()]; g = st.model(); st.cpu(S, SPP); R = random.Random(4); C = {}; LOOK = cs.LOOKS
with D.libraries.load(HERE + '/../team-shirts.blend') as (x, y): y.objects = ['Team_Shirt_surfer_LOD0', 'Captain_Set_surfer', 'Shirt_Shrunk']
SHIRT = {o.name.split('.')[0]: o for o in y.objects}


def surfer(p, ang, clip, f, look, lod=0, shirt=0):
    'shirt: 1 = on the team, 2 = the captain'
    for n in [None] + ['Team_Shirt_surfer_LOD0', 'Captain_Set_surfer'][:shirt]:
        k = (n or look, lod, clip, f)
        if k not in C: C[k] = cs.skinned(arm, SHIRT[n] if n else O[look, lod], clip, f)
        cs.put(C[k], on(p[0], p[1]), ang)


def square(i): o = D.objects['TowerSquare_%02d' % i]; m = o.matrix_world; return m.translation.copy(), m.to_euler().z
def snap(loc, tgt, lens, h=.625): st.shoot(HERE + '/../work/shot_' + NAME + '.png', loc, tgt, lens, (WID, int(WID * h)), S)


face = lambda p, q: atan2(q[1] - p[1], q[0] - p[0]) + pi / 2          # turn a model at p toward q
if NAME in ('action', 'home'):
    c, a = square(4); q = line(3); Q = min(range(len(q)), key=lambda j: (q[j] - c).length); yaw = degrees(a); FW = V((sin(a), -cos(a), 0)); SD = V((cos(a), sin(a), 0)); F = lambda s, f: (c + SD * s + FW * f)[:2]
if NAME == 'action':                               # the team stands up to the crowd
    p, sh, hi = moves.pose(g, 'Fire', .53); st.tower(g, 0, 0, c - V((0, 0, .02)), yaw - 30, p, sh, hi); spots = []
    for i, (s, f, cl, fr, sh_) in enumerate(((-3.4, 11.2, 'Attack', 19, 1), (-1.0, 12.6, 'Attack', 22, 2), (1.6, 11.6, 'Attack', 16, 1), (-5.6, 13.4, 'Run', 5, 1), (3.9, 13.2, 'Run', 13, 1), (.8, 9.6, 'Cheer', 12, 1), (-3.0, 9.0, 'Run', 8, 1))): w = F(s, f); surfer(w, face(w, F(-13, 14)) if i < 5 else face(w, F(-10, 22)), cl, fr, LOOK[i % 6], 0, sh_); spots.append(w)
    for i in range(46):
        for _ in range(30):
            s, f = R.uniform(-22, -5.5), R.uniform(9.5, 19); w = F(s, f)
            if all(hypot(w[0] - x, w[1] - y) > 1.25 for x, y in spots): break
        spots.append(w); near = s > -8.5; surfer(w, face(w, F(0, 12)) + R.uniform(-.25, .25), 'Hit' if near else 'Run', 1 + R.randrange(9 if near else 18), R.choice(LOOK), 0 if s > -12 else 1)
    o = D.objects.new('fly', g['P']['X_Shirt_Roll'].data); S.collection.objects.link(o); w = F(-9.6, 8); o.location = (*w, c.z + 9.6); o.rotation_euler = (.5, .4, a + .6)
    e = F(9.5, 27); cam = on(*e); cam.z = c.z + 3.0; t_ = F(-3.2, 7.5); snap(cam, (*t_, c.z + 6.3), 27)
if NAME == 'home':
    p, sh, hi = moves.pose(g, 'Wave', .92); st.tower(g, 6, 2, c - V((0, 0, .02)), yaw + 17, p, sh, hi)
    for i in range(24): w = F(R.uniform(-13, 13), R.uniform(11, 17)); surfer(w, face(w, F(-30, 15)), 'Run', 1 + R.randrange(18), R.choice(LOOK), 0, 1 + (i == 5))
    e = F(12, 34); cam = on(*e); cam.z = c.z + 10.5; snap(cam, (*F(-.5, 0), c.z + 10.4), 27, .8)
if NAME == 'driver':
    best = []; dg = bpy.context.evaluated_depsgraph_get()
    for i in range(1, 36):
        c, a = square(i)
        for k in range(1, 5):
            q = line(k)
            for j in range(12, len(q) - 12, 5):
                p = q[j]; dv = c - p; dv.z = 0
                if not 47 < dv.length < 53: continue
                d = q[j + 8] - q[j - 8]; d.z = 0; off = degrees(d.normalized().angle(dv.normalized())); off = min(off, 180 - off); fr = degrees(V((sin(a), -cos(a), 0)).angle((-dv).normalized()))
                if off > 16 or fr > 50: continue
                e = on(p.x, p.y, 1.55); clear = 0
                for z in (1.5, 4, 8, 12): w = c + V((0, 0, z)); v = w - e; ok, *_ = S.ray_cast(dg, e + v.normalized() * 4, v.normalized(), distance=v.length - 9); clear += not ok
                best.append((-clear, round(off + fr * .4, 1), i, k, j, round(dv.length, 1)))
    best.sort(); print('BEST', best[:4], flush=True); _, _, i, k, j, _ = best[0]; c, a = square(i); p, sh, hi = moves.pose(g, 'Idle', .3); pos = on(*line(k)[j].xy); an = face(pos, c); st.tower(g, 0, 1, c - V((0, 0, .02)), degrees(face(c, pos)) + 22, p, sh, hi)
    car = buggy(pos, an); hd = V((sin(an), -cos(an), 0)); f1, f0 = on(*(pos + hd * 1.6).xy), on(*(pos - hd * 1.6).xy); car.rotation_euler = (Matrix.Rotation(an, 3, 'Z') @ Matrix.Rotation(atan2(f0.z - f1.z, 3.2), 3, 'X')).to_euler(); bpy.context.view_layer.update()
    nana = [o for o in b['_car'][0].objects if o.name.startswith('Nana seated')]; P_ = [v.co for o in nana for v in o.data.vertices]; top = max(v.z for v in P_); hd_ = [v for v in P_ if v.z > top - .42]; eye = V((0, sum(v.y for v in hd_) / len(hd_), top - .16))
    for o in nana: o.hide_render = True
    for i_ in range(16):
        w = pos.lerp(c, .34 + .5 * i_ / 16); w = (w.x + R.uniform(-5, 5), w.y + R.uniform(-5, 5))
        if hypot(w[0] - c.x, w[1] - c.y) > 6: surfer(w, face(w, c), 'Run', 1 + R.randrange(18), R.choice(LOOK), 1 if i_ > 5 else 0, i_ % 3 == 0)
    snap(car.matrix_world @ eye, (c.x, c.y, c.z + 6), 23, .5625)
