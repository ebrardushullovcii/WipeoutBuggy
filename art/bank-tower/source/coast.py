"""Pictures on the coast map. python coast.py action|driver [width] [samples]
Uses the map, the crowd and the buggy with their own helpers and never changes them."""
import importlib.util
import os
import random
import sys
import types
from math import *
HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.environ.get('ART', os.path.dirname(os.path.dirname(HERE))); NAME = sys.argv[1]; WIDTH = int(sys.argv[2]) if len(sys.argv) > 2 else 800; SPP = int(sys.argv[3]) if len(sys.argv) > 3 else 12
sys.dont_write_bytecode = True; BOSS = ART + '/bosses/source'; import bpy; sys.path.insert(0, BOSS)
sys.modules.setdefault('openvdb', types.ModuleType('openvdb'))                # only the boss builder needs it, and Blender as a Python module doesn't have it
spec = importlib.util.spec_from_file_location('crowd_stage', ART + '/surfers/crowd/source/stage.py'); crowd = importlib.util.module_from_spec(spec); spec.loader.exec_module(crowd)
sys.argv = ['x', '--', 'van', '100', '8', 'work']; t = open(BOSS + '/shots.py', encoding='utf8').read(); t = t[:t.index("exec(open(os.path.join(ROOT, 'source', 'scenes.py'))")]; b = {'__name__': 'boss', '__file__': BOSS + '/shots.py'}; exec(compile(t, 'boss', 'exec'), b)
sys.path.remove(BOSS)
for m in ('kit', 'anim', 'tiers', 'stage', 'sheet', 'moves'): sys.modules.pop(m, None)
sys.path.insert(0, HERE)
import stage as st
import moves
from mathutils import Matrix, Vector as V
D = bpy.data; S = b['S']; on, line, buggy = b['on'], b['line'], b['buggy']; arm, O = crowd.load(); [setattr(o, 'hide_viewport', True) for o in O.values()]; g = st.model(); st.cycles(S, SPP); R = random.Random(4); C = {}; LOOK = crowd.LOOKS; face = lambda p, q: atan2(q[1] - p[1], q[0] - p[0]) + pi / 2


def surfer(p, angle, clip, f, look, lod=0):
    k = (look, lod, clip, f)
    if k not in C: C[k] = crowd.skinned(arm, O[look, lod], clip, f)
    return crowd.put(C[k], on(p[0], p[1]), angle, 0)


def square(i): m = D.objects['TowerSquare_%02d' % i].matrix_world; return m.translation.copy(), m.to_euler().z


def snap(loc, target, lens, h=.625):
    raw = os.path.join(st.WORK, NAME + '.png'); st.shoot(raw, loc, target, lens, (WIDTH, int(WIDTH * h)), S)
    if WIDTH >= 1200: t = open(HERE + '/shots.py', encoding='utf8').read(); a = t.index('def jpg'); q = {'st': st, 'os': os, 'NAME': NAME}; exec(t[a:t.index('def cam')], q); q['jpg'](raw)


if NAME == 'action':                            # Mr. Please is out for a walk, everybody else runs
    c, _ = square(21); q = line(3); j = min(range(len(q)), key=lambda j: (q[j] - c).length); e = on(*q[j].xy); dr = q[min(j + 6, len(q) - 1)] - q[j - 6]; dr.z = 0; dr.normalize(); sd = V((dr.y, -dr.x, 0)); sd = sd if (c - e).dot(sd) < 0 else -sd
    p, sh, hi = moves.pose(g, 'Laugh', .2); st.tower(g, 2, 3, c - V((0, 0, .02)), degrees(face(c, e)) - 6, p, sh, hi)
    at = on(*(e + dr * 1.5 + sd * .5).xy); prey = on(*(at + sd * 1.2 + dr * 3.3).xy); st.tower(g, 0, 0, at, degrees(face(at, prey)), moves.pose(g, 'Shark_Bite', .55)[0], names=[n for n in g['P'] if n.startswith('X_Shark')])
    surfer(prey, face(prey, prey + dr + sd * .3), 'Run', 5, LOOK[0])
    for i in range(46):
        w = e - dr * (5 + i * .62) + sd * R.uniform(-3.6, 3.6)
        if (w - at).length > 3: surfer(w, face(w, w + dr * 3 + sd * R.uniform(-.7, .7)), 'Run', 1 + R.randrange(18), R.choice(LOOK), 1)
    for i in range(7): w = e + dr * (6.5 + i * 1.5) + sd * R.uniform(-3, 3); surfer(w, face(w, w + dr * 3 + sd * R.uniform(-.6, .6)), 'Run', 1 + R.randrange(18), R.choice(LOOK))
    cp = on(*(e - dr * 1.2 + sd * 8.2).xy); car = buggy(cp, face(cp, cp + dr + sd * .15)); cam = on(*(e + sd * 21 + dr * 15).xy); cam.z = e.z + 6.6; t_ = e.lerp(c, .52) + dr * .5; snap(cam, (t_.x, t_.y, c.z + 6.0), 27)
if NAME == 'driver':                            # from the driver's seat, 60 m away
    best = []; dg = bpy.context.evaluated_depsgraph_get()
    for i in range(1, 36):
        c, a = square(i)
        for k in range(1, 5):
            q = line(k)
            for j in range(12, len(q) - 12, 5):
                p = q[j]; dv = c - p; dv.z = 0
                if not 57 < dv.length < 63: continue
                d = q[j + 8] - q[j - 8]; d.z = 0; off = degrees(d.normalized().angle(dv.normalized())); off = min(off, 180 - off); fr = degrees(V((sin(a), -cos(a), 0)).angle((-dv).normalized()))
                if off > 16 or fr > 50: continue
                e = on(p.x, p.y, 1.55); clear = 0
                for z in (1.5, 4, 8, 12): v = c + V((0, 0, z)) - e; clear += not S.ray_cast(dg, e + v.normalized() * 4, v.normalized(), distance=v.length - 9)[0]
                best.append((-clear, round(off + fr * .4, 1), i, k, j))
    best.sort(); _, _, i, k, j = best[0]; c, a = square(i); p, sh, hi = moves.pose(g, 'Idle', .4); st.tower(g, 0, 0, c - V((0, 0, .02)), degrees(a), p, sh, hi)
    pos = on(*line(k)[j].xy); an = face(pos, c); car = buggy(pos, an); hd = V((sin(an), -cos(an), 0)); f1, f0 = on(*(pos + hd * 1.6).xy), on(*(pos - hd * 1.6).xy); car.rotation_euler = (Matrix.Rotation(an, 3, 'Z') @ Matrix.Rotation(atan2(f0.z - f1.z, 3.2), 3, 'X')).to_euler(); bpy.context.view_layer.update()
    nana = [o for o in b['_car'][0].objects if o.name.startswith('Nana seated')]; P_ = [v.co for o in nana for v in o.data.vertices]; top = max(v.z for v in P_); hd_ = [v for v in P_ if v.z > top - .42]; eye = V((0, sum(v.y for v in hd_) / len(hd_), top - .16))
    for o in nana: o.hide_render = True
    for i_ in range(16):
        w = pos.lerp(c, .42 + .5 * i_ / 16); w = (w.x + R.uniform(-5, 5), w.y + R.uniform(-5, 5))
        if hypot(w[0] - c.x, w[1] - c.y) > 6: surfer(w, face(w, c), 'Run', 1 + R.randrange(18), R.choice(LOOK), 1)
    snap(car.matrix_world @ eye, (c.x, c.y, c.z + 5.5), 21, .5625)
