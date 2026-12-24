"""Drives every car over the ramp with the game's own driving code (Game/Source/WipeoutBuggy/BuggySim.cpp), without Unreal.

python drive.py                  -> the whole test, and work/drive.json. Needs clang++ or g++, and bpy to read the shapes
python drive.py 1.2              -> the same with another size, 1.35 is the one in the model, 1 is as big as on Kicker's own tower
python drive.py watch Buggy 1 75 -> one jump, step by step: car, stage, km/h, and `boost`
GAME=folder uses another copy of the repo for the driving code and data/
"""
import concurrent.futures as cf
import csv
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(HERE + '/../../../..'); GAME = os.getenv('GAME', os.path.normpath(ART + '/..')); CODE = GAME + '/Game/Source/WipeoutBuggy'; WORK = os.path.normpath(HERE + '/../work/drive'); BIG = 1.35
CARS = ['Buggy', 'Motorcycle', 'MonsterTruck', 'TowTruck', 'IceCreamTruck']; STAGES = {0: 'new', 1: 'today', 2: 'full'}; LEVELS = {0: {}, 1: dict(Engine=7, Suspension=6, Tires=6, Armor=7), 2: dict(Engine=10, Suspension=10, Tires=10, Armor=10)}
read = lambda f: open(f, encoding='utf-8-sig').read()


def numbers(car, stage):
    """what FGameData::Car does: every owned level replaces the number before it"""
    row = next(r for r in csv.DictReader(open(GAME + '/data/cars.csv', encoding='utf-8-sig')) if r['Name'] == car); out = {k: float(v) for k, v in row.items() if re.fullmatch(r'-?[\d.]+', v or '')}
    for r in csv.DictReader(open(GAME + '/data/garage_stats.csv', encoding='utf-8-sig')):
        if r['Car'] == car and int(r['Level']) <= LEVELS[stage].get(r['Part'], 0): out[r['Stat']] = float(r['Value'])
    return out


def build():
    """cuts the cars out of the game's code and compiles them together with BuggySim.cpp"""
    os.makedirs(WORK + '/inc', exist_ok=True)
    for f in ('CoreMinimal.h', 'UObject/Object.h', 'BuggyTuning.generated.h', 'PhysicsProxy/SingleParticlePhysicsProxy.h', 'Engine/World.h', 'PhysicalMaterials/PhysicalMaterial.h'):
        os.makedirs(os.path.dirname(WORK + '/inc/' + f), exist_ok=True); open(WORK + '/inc/' + f, 'w').write('#include "engine.h"\n')
    models = read(CODE + '/CarModels.cpp'); models = models[models.index('namespace\n{'):]; models = models[:models.index('\n}\n') + 3]; data = read(CODE + '/GameData.cpp'); drive = data[data.index('void FCarInfo::Drive'):]; drive = drive[:drive.index('\n}\n') + 3]; names = re.findall(r'FCarModel (Make\w+)\(\)', models)
    ini = [l for l in read(GAME + '/Game/Config/DefaultBuggy.ini').splitlines() if re.match(r'\w+=', l)]
    plain = ''.join('T.%s.%s = %sf; ' % (l.split('=', 1)[0], *q.split('=')) for l in ini if '(' in l for q in l.split('=', 1)[1].strip().strip('()').split(',')) + ''.join('T.%s = %s; ' % tuple(l.strip().split('=', 1)) for l in ini if '(' not in l)
    table = ',\n'.join('{"%s%d", {%s}}' % (c, s, ', '.join('{"%s", %ff}' % q for q in numbers(c, s).items())) for c in CARS for s in STAGES)
    open(WORK + '/inc/cars.inl', 'w').write(models + '''
const FCarModel& FCarModel::Of(FName Name) { static const TArray<FCarModel> List = { %s }; for (const FCarModel& C : List) if (C.Name == Name) return C; return List[0]; }
struct FCarInfo { TMap<FName, float> Stats; FName Name; void Drive(UBuggyTuning& T) const; };
%s
static std::map<std::string, std::map<std::string, float>> TABLE = { %s };
static const FCarModel& shapeOf(const char* n) { return FCarModel::Of(n); }
static UBuggyTuning numbersOf(const char* n, int stage) { UBuggyTuning T; %s if (std::string(n) == "Buggy" && stage == 1) return T; FCarInfo I; I.Name = n; for (auto& q : TABLE[n + std::to_string(stage)]) I.Stats[q.first] = q.second; I.Drive(T); return T; }
''' % (', '.join(n + '()' for n in names), drive, table, plain))
    cc = next(c for c in ('clang++', 'g++') if subprocess.run(['which', c], capture_output=True).returncode == 0)
    subprocess.run([cc, '-std=c++20', '-O2', '-w', '-I', WORK + '/inc', '-I', HERE, '-I', CODE, HERE + '/drive.cpp', '-o', WORK + '/drive'], check=True)


def shapes():
    """the collision shapes as the game gets them. X and Y change places, because Unreal counts the other way round and cars look along X"""
    f = WORK + '/shapes.json'; blend = os.path.normpath(HERE + '/../../good-coach-bad-coach.blend')
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(blend): return json.load(open(f))
    import bpy
    bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False); out = {}
    for o in bpy.data.objects:
        if '_Col_' not in o.name or o.type != 'MESH': continue
        o.data.calc_loop_triangles(); out[o.name] = [[list(o.matrix_world @ o.data.vertices[i].co) for i in t.vertices] for t in o.data.loop_triangles]
    json.dump(out, open(f, 'w')); return out


def world(size=BIG, change=None):
    """one file with all shapes. `size` scales them, `change` takes and gives a point of the ramp in metres"""
    f = '%s/world-%s.txt' % (WORK, ('%g' % size) + (change.__name__ if change else '')); k = size / BIG
    with open(f, 'w') as out:
        for n, tris in shapes().items():
            ramp = n == 'KK_Col_Ramp'; out.write('%s %d %d\n' % (n, ramp, len(tris)))
            for t in tris:
                p = [[c * k for c in q] for q in t]; p = [change(q) for q in p] if change and ramp else p
                out.write(' '.join('%.3f %.3f %.3f' % (q[1] * 100, q[0] * 100, q[2] * 100) for q in (p[0], p[2], p[1])) + '\n')          # swapped, so they still face out
    return f


def run(w, car, stage, tries):
    """tries: dicts with tag, kmh, off, deg, way, boost, gas, start, boost_at, watch"""
    text = ''.join('%s %g %g %g %d %d %d %g %g %d\n' % tuple({**dict(tag='x', kmh=60, off=0, deg=0, way=1, boost=0, gas=1, start=40, boost_at=25, watch=0), **t}.values()) for t in tries)
    r = subprocess.run([WORK + '/drive', w, car, str(stage)], input=text, capture_output=True, text=True, check=True); return [dict(json.loads(l), car=car, stage=STAGES[stage]) for l in r.stdout.splitlines()]


def top(car, stage, boost=False):
    """top speed on the flat in km/h. Today's buggy takes its numbers from BuggyTuning.h, like in the game"""
    if (car, stage) == ('Buggy', 1): return float(re.search(r'float %s = ([\d.]+)' % ('BoostTopSpeed' if boost else 'TopSpeed'), read(CODE + '/BuggyTuning.h').split('class UBuggyTuning')[1])[1]) * 3.6
    return numbers(car, stage)['BoostSpeed' if boost else 'TopSpeed'] * 3.6


def verdict(r):
    """what went wrong, or nothing"""
    solid = {k: v for k, v in r['hits'].items() if k not in ('ground', 'KK_Col_Ramp') and 'Guide' not in k}; out = []
    if not r['upright'] or r['tipped'] > .3: out.append('tips over')
    if r['stuck'] > 1.5: out.append('stuck')
    if any(v > 1.5 for v in solid.values()): out.append('hits ' + max(solid, key=solid.get))
    if r['landed'] and (not r['clean'] or abs(r['lean']) > 25 or r['hits'].get('ground', 0) > 4): out.append('lands badly')
    return out


STRAIGHT = [('normal', 0, 1), ('normal, no gas in the air', 0, 2), ('boost to the top', 2, 1), ('boost to the top, no gas in the air', 2, 2), ('boost all the way', 1, 1), ('boost all the way, no gas in the air', 1, 2)]


def test(w, cars=CARS, stages=STAGES, crooked=True):
    jobs = []
    for c in cars:
        for s in stages:
            v = top(c, s); a = [dict(tag=t.replace(' ', '_'), kmh=v, boost=b, gas=g, start=70, boost_at=40, way=way) for t, b, g in STRAIGHT for way in (1, -1)] + [dict(tag='slow', kmh=k, start=11 if k < 20 else 14, way=way) for k in (0, 10, 20, 30, 40, 50) for way in (1, -1)]
            if crooked: a += [dict(tag='crooked' + ('_boost' if b else ''), kmh=v, boost=b, gas=g, deg=d, off=o, start=30, boost_at=25, way=way) for b in (0, 1) for g in (1, 2) for d in range(-20, 21, 5) for o in (-3, -2, -1, 0, 1, 2, 3) for way in (1, -1)]
            jobs.append((w, c, s, a))
    with cf.ThreadPoolExecutor(os.cpu_count()) as p: return [r for q in p.map(lambda j: run(*j), jobs) for r in q]


def report(R):
    for c in dict.fromkeys(r['car'] for r in R):
        for s in dict.fromkeys(r['stage'] for r in R):
            Q = [r for r in R if r['car'] == c and r['stage'] == s]; print('\n%s, %s' % (c, s))
            for t, _, _ in STRAIGHT:
                q = [r for r in Q if r['tag'] == t.replace(' ', '_')]; r = q[0]; print('  %-38s %3d km/h, at the top %3d   far %5.1f high %4.1f air %.2f  flips %d  impact %4.1f  nose %3d lean %3d  after %3d  %s' % (t, r['kmh'], r['lip'], r['far'], r['high'], r['air'], r['flips'], r['impact'], r['nose'], r['lean'], r['after'], ', '.join(sum((verdict(z) for z in q), []))))
            print('  slow:', '  '.join('%d %s' % (r['kmh'], 'over' if (r['x'] * r['way']) > 8 and not verdict(r) else '/'.join(verdict(r)) or 'not over x=%.0f' % r['x']) for r in Q if r['tag'] == 'slow' and r['way'] == 1))
            for t in ('crooked', 'crooked_boost'):
                q = [r for r in Q if r['tag'] == t]; bad = {}
                for r in q:
                    for b in verdict(r): bad[b] = bad.get(b, 0) + 1
                if q: print('  %-14s %d tries, %d fine  %s' % (t, len(q), sum(not verdict(r) for r in q), bad))


if __name__ == '__main__':
    build()
    if sys.argv[1:2] == ['watch']:
        car, stage, v = sys.argv[2:5]
        for l in run(world(), car, int(stage), [dict(kmh=float(v), boost='boost' in sys.argv, start=70, boost_at=40, watch=1)]): print({k: q for k, q in l.items() if k not in ('car', 'stage')})
        sys.exit()
    size = float(sys.argv[1]) if len(sys.argv) > 1 else BIG; R = test(world(size)); report(R); json.dump(R, open(WORK + '/drive-%g.json' % size, 'w'))
