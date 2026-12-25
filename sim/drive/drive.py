"""Lets test drivers loose on a map and writes down where cars get stuck, stop, flip, are thrown up or slide. No Unreal needed.

    python export_world.py Coast ../../work/drive       once per map: everything solid (needs bpy)
    python drive.py Coast ../../work/drive [hours]      drives every car with six kinds of drivers, 20 hours if nothing else is said
    python drive.py SaltRush ../../work/drive [hours]   the same for a race: every car, careful, plain, boosting and all over the road. Without rivals
    python report.py Coast ../../work/drive             the worst spots, each with a moment to look at

The cars drive with the game's own code: BuggySim.cpp, the shapes from CarModels.cpp, CarsNew.cpp and CarCart.cpp and the numbers in data/.
"""
import csv, json, math, os, random, re, struct, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.normpath(HERE + '/../..'); CODE = REPO + '/Game/Source/WipeoutBuggy'
CARS = ['Buggy', 'Motorcycle', 'MonsterTruck', 'TowTruck', 'IceCreamTruck', 'Lawnmower', 'BumperCar', 'SwanBoat', 'Dragster', 'StretchLimo', 'ShoppingCart']
DRIVERS = {'careful': 3, 'fast': 5, 'jumper': 4, 'offroad': 3, 'explorer': 3, 'random': 2}  # how much of the time each one gets
LEVELS = {0: {}, 1: dict(Engine=7, Suspension=6, Tires=6, Armor=7), 2: dict(Engine=10, Suspension=10, Tires=10, Armor=10)}
read = lambda f: open(f, encoding='utf-8-sig', errors='replace').read()
table = lambda name: list(csv.DictReader(open(f'{REPO}/data/{name}.csv', encoding='utf-8-sig')))


def numbers(car, stage):
    """What FGameData::Car does: every owned level replaces the number before it. A secret car borrows those of another."""
    like = next((r['Like'] for r in table('secret_cars') if r['Name'] == car), car)
    out = {k: float(v) for k, v in next(r for r in table('cars') if r['Name'] == like).items() if re.fullmatch(r'-?[\d.]+', v or '')}
    for r in table('garage_stats'):
        if r['Car'] == like and int(r['Level']) <= LEVELS[stage].get(r['Part'], 0): out[r['Stat']] = float(r['Value'])
    return out


def extract_cars_new(text):
    """Keep guards inside the car definitions, stripping only guards open at the namespace."""
    start = re.search(r'^namespace\s*\{', text, re.M)
    if not start: raise ValueError('CarsNew.cpp needs an anonymous namespace')
    guard = re.compile(r'^[ \t]*#[ \t]*(if|ifdef|ifndef|endif|else|elif)\b', re.M)
    def change(match):
        return {'endif': -1, 'else': 0, 'elif': 0}.get(match[1], 1)

    outer = sum(change(m) for m in guard.finditer(text, 0, start.start()))
    if not outer: return text[start.start():]
    depth = outer
    for directive in guard.finditer(text, start.end()):
        if depth == outer and directive[1] in ('endif', 'else', 'elif'):
            return text[start.start():directive.start()]
        depth += change(directive)
    raise ValueError('Missing #endif around the namespace in CarsNew.cpp')


def build(work, program='drive'):
    """Copies the driving code next to small stand-ins for Unreal's headers, cuts the cars out of the game's code and compiles it all."""
    inc = work + '/code'; os.makedirs(inc, exist_ok=True); binary = f'{work}/{program}'
    for f in ('CoreMinimal.h', 'UObject/Object.h', 'BuggyTuning.generated.h', 'PhysicsProxy/SingleParticlePhysicsProxy.h', 'Engine/World.h', 'PhysicalMaterials/PhysicalMaterial.h'):
        os.makedirs(os.path.dirname(f'{inc}/{f}'), exist_ok=True); put(f'{inc}/{f}', '#pragma once\n#include "unreal.h"\n')
    for f in ('BuggySim.cpp', 'BuggySim.h', 'BossForces.h', 'BuggyTuning.h', 'MapForces.h', 'CarModels.h', 'CarsNew.h', 'CarCart.h'): put(f'{inc}/{f}', read(f'{CODE}/{f}'))
    put(inc + '/DrainFlood.h', '#pragma once\n#include "unreal.h"\nstruct FDrainFlood { template <class C> static FVector Push(const C*, const FVector&) { return FVector(); } };  // the flood of one race, which the test has not\n')
    block = lambda s, start, end='\n}\n': s[s.index(start):s.index(end, s.index(start)) + len(end)]
    models = read(CODE + '/CarModels.cpp'); models = block(models, 'namespace\n{'); models = models[:models.index('\tconst TArray<FCarModel>& All()')] + '}\n'
    new = extract_cars_new(read(CODE + '/CarsNew.cpp')); cart = read(CODE + '/CarCart.cpp'); cart = cart[cart.index('FCarModel MakeShoppingCart'):]
    drive = block(read(CODE + '/GameData.cpp'), 'void FCarInfo::Drive'); names = re.findall(r'FCarModel (Make\w+)\(\)', models + new + cart)
    ini = [l for l in read(REPO + '/Game/Config/DefaultBuggy.ini').splitlines() if re.match(r'\w+=', l)]
    plain = ''.join('T.%s.%s = %sf; ' % (l.split('=', 1)[0], *q.split('=')) for l in ini if '(' in l for q in l.split('=', 1)[1].strip().strip('()').split(',')) + ''.join('T.%s = %s; ' % tuple(l.strip().split('=', 1)) for l in ini if '(' not in l)
    rows = ',\n'.join('{"%s%d", {%s}}' % (c, s, ', '.join('{"%s", %ff}' % q for q in numbers(c, s).items())) for c in CARS for s in LEVELS)
    put(inc + '/cars.inl', '#include "CarModels.h"\n#include "CarsNew.h"\n#include "CarCart.h"\n#include "BuggyTuning.h"\n' + models + new + cart + '''
const FCarModel& FCarModel::Of(FName Name) { static const TArray<FCarModel> List = { %s }; for (const FCarModel& C : List) if (C.Name == Name) return C; return List[0]; }
struct FCarInfo { TMap<FName, float> Stats; FName Name; void Drive(UBuggyTuning& T) const; };
%s
static const std::map<std::string, std::map<std::string, float>> TABLE = { %s };
const FCarModel& ShapeOf(const std::string& n) { return FCarModel::Of(FName(n)); }
UBuggyTuning NumbersOf(const std::string& n, int stage) { UBuggyTuning T; %s if (n == "Buggy" && stage == 1) return T; FCarInfo I; I.Name = FName(n); for (auto& q : TABLE.at(n + std::to_string(stage))) I.Stats[FName(q.first)] = q.second; I.Drive(T); return T; }
''' % (', '.join(n + '()' for n in names), drive, rows, plain))
    sources = [f'{d}/{f}' for d in (HERE, inc) for f in os.listdir(d) if f.endswith(('.h', '.cpp', '.inl'))]
    if not os.path.exists(binary) or os.path.getmtime(binary) < max(map(os.path.getmtime, sources)):
        cc = next(c for c in ('clang++', 'g++') if subprocess.run(['which', c], capture_output=True).returncode == 0)
        subprocess.run([cc, '-std=c++20', '-O3', '-march=native', '-w', '-pthread', '-I', inc, '-I', HERE, f'{HERE}/{program}.cpp', '-o', binary, *os.getenv('CXXEXTRA', '').split()], check=True)
    return binary


def put(f, text):
    """Writes only what changed, so nothing is compiled twice."""
    if not os.path.exists(f) or read(f) != text: open(f, 'w', encoding='utf8').write(text)


def world(name):
    """Dam@-50 is the dam with its lake at -50 m, which is dry. Without the @ a map has the water it starts with."""
    return name.split('@')[0]


def box(a, b, depth, low, top):
    """One straight line of data/map_guards.csv as in MapGuards.cpp: an upright box behind the line from a to b, on the right of the way."""
    long = math.dist(a, b); back = ((b[1] - a[1]) / long * depth, (a[0] - b[0]) / long * depth); p = [(x + i * back[0], y + i * back[1], z) for x, y in (a, b) for i in (0, 1) for z in (low, top)]
    return [[(p[a], p[b], p[c]) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)) for a, b, c in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))]]


def post(at, r, low, top, n=12):
    ring = [(at[0] + r * math.cos(2 * math.pi * k / n), at[1] + r * math.sin(2 * math.pi * k / n)) for k in range(n)]; out = []
    for p, q in zip(ring, ring[1:] + ring[:1]): out += [((*p, low), (*q, low), (*q, top)), ((*p, low), (*q, top), (*p, top)), ((*p, top), (*q, top), (*at, top)), ((*q, low), (*p, low), (*at, low))]
    return [out]


def guards(name):
    """The invisible walls of data/map_guards.csv as triangles, front side out. WB_GUARDS=none leaves them out, or names another table to try."""
    file = os.getenv('WB_GUARDS') or REPO + '/data/map_guards.csv'
    if file == 'none' or not os.path.exists(file): return []
    out = []
    for r in csv.DictReader(open(file, encoding='utf-8-sig')):
        if r['Map'] != world(name): continue
        a, b = (float(r['X']), float(r['Y'])), (float(r['ToX']), float(r['ToY'])); depth, low, top = (float(r[k]) for k in ('Depth', 'Ground', 'Top'))
        for shape in post(a, depth, low - 1, top) if a == b else box(a, b, depth, low - 1, top):
            mid = [sum(p[i] for t in shape for p in t) / len(shape) / 3 for i in range(3)]; faces = []
            for p, q, s in shape:
                u, v = [q[i] - p[i] for i in range(3)], [s[i] - p[i] for i in range(3)]; n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
                faces.append((p, q, s) if sum(n[i] * (p[i] - mid[i]) for i in range(3)) > 0 else (p, s, q))
            out.append((r['Name'], faces))
    return out


def level(name, work):
    """The level as drive.cpp reads it: centimetres, and Y the other way round as in the game."""
    d = json.load(open(f'{work}/{world(name)}.json')); out = []; cm = lambda p: '%.1f %.1f %.1f' % (p[0] * 100, -p[1] * 100, p[2] * 100)
    if '@' in name: d['water'] = float(name.split('@')[1])
    rules = json.load(open(REPO + '/Game/Tools/map_settings.json', encoding='utf8')); fades = re.compile(rules.get('camera_sees_through') or '$^')
    out += ['water %.1f' % (d['water'] * 100), 'low %.1f %.1f %.1f' % (d['low'][0] * 100, -d['high'][1] * 100, d['low'][2] * 100), 'high %.1f %.1f %.1f' % (d['high'][0] * 100, -d['low'][1] * 100, d['high'][2] * 100)]
    for p in d['pieces']: out.append('piece %d %s' % (1 if p['role'] == 'ground' else 2 if p['role'] == 'trunk' else 3 if fades.search(p['name']) else 0, re.sub(r'\s+', '_', p['name'])))
    walls = guards(name); raw = open(f'{work}/{world(name)}.bin', 'rb').read(); n = struct.unpack('<i', raw[:4])[0]; tri, piece, surf = raw[4:4 + n * 36], raw[4 + n * 36:4 + n * 40], raw[4 + n * 40:]
    for i, (what, faces) in enumerate(walls):
        out.append('piece 4 Guard_%s' % what); tri += b''.join(struct.pack('<9f', *(v for p in f for v in p)) for f in faces); piece += struct.pack('<i', len(d['pieces']) + i) * len(faces); surf += bytes(4 * len(faces)); n += len(faces)
    with open(f'{work}/{name}-all.bin', 'wb') as f: f.write(struct.pack('<i', n) + tri + piece + surf)
    for n, m in d['markers'].items():
        kind = re.split(r'[ _•]', n)[0]; M = m['matrix']; at = [r[3] for r in M]; ahead = [M[i][1] for i in range(3)]
        if kind in ('Recovery', 'PlayerStart', 'Loot', 'Spawn', 'TowerSquare', 'Shrine', 'Launch', 'Hoop'): out.append('spot %s %s %s' % ('Fun' if kind in ('Launch', 'Hoop') else kind, cm(at), cm(ahead)))
        for p in (m.get('points') or [])[::12] if kind == 'SurferPath' else []: out.append('spot Path %s 100 0 0' % cm(p))
    for p in d['pieces']:
        if re.search('wedge|kicker|ship|ferry|barge|bridge|cone|arch|lock|horn|roof_boat', p['name'], re.I) and any(p['at'][:2]): out.append('spot Fun %s 100 0 0' % cm(p['at']))
    for g in d['geysers']:
        c = d['cannon']; out.append('spot Jet %s 100 0 0' % cm(g['at']))
        out.append('jet %d %.1f %s %s %s' % (bool(c), g['radius'] * 100, c['seconds'] if c else 0, cm(g['at']), cm(c['target'] if c else d['launch'])))
    trick = {r['Number']: r['Value'] for r in table('map_tricks') if r['Map'] == world(name)}
    if 'AirGravity' in trick: out.append('air %s %s' % (trick['AirGravity'], trick.get('FlipAfter', 0)))  # the moon
    for r in table('finale_cars'): out.append('over %s %.1f' % (r['Name'], float(r['OverWater']) * 100))
    if d.get('route'):
        r = d['route']; out.append('race %g %g' % (r['first'], r['length'])); out += ['road %s %g' % (cm(p), h) for p, h in zip(r['points'], r['half'])] + ['jump %g %g' % (j['lip'], j['gap']) for j in r['jumps']]
        for c in r['cuts']: out += ['shortcut %g %g' % (c['start'], c['end'])] + ['cut %s %g' % (cm(p), h) for p, h in zip(c['points'], c['half'])]
    put(f'{work}/{name}.txt', '\n'.join(out) + '\n'); return d


def jobs(hours, seconds=150, cars=CARS, drivers=DRIVERS, seed=1):
    """A fair mix: every car with every kind of driver, mostly with today's upgrades."""
    r = random.Random(seed); out = []; n = int(hours * 3600 / seconds); kinds = [k for k, w in drivers.items() for _ in range(w)]; r.shuffle(kinds)
    for i in range(n): out.append(dict(id=i, seed=seed * 100000 + i + 1, car=cars[i % len(cars)], stage=r.choice([1, 1, 1, 0, 2]), driver=kinds[(i // len(cars)) % len(kinds)], seconds=seconds))
    return out


def run(name, work, todo, out):
    text = ''.join('%d %d %s %d %s %g%s\n' % (j['id'], j['seed'], j['car'], j['stage'], j['driver'], j['seconds'], ' %g %g' % (j['from'], j['to']) if 'to' in j else '') for j in todo)
    subprocess.run([work + '/drive', f'{work}/{name}.txt', f'{work}/{name}-all.bin', out], input=text, text=True, check=True)


if __name__ == '__main__':
    name, work = sys.argv[1], os.path.abspath(sys.argv[2]); hours = float(sys.argv[3]) if len(sys.argv) > 3 else 20
    build(work); d = level(name, work); todo = jobs(hours, 240, drivers={'racer': 1}) if d.get('route') else jobs(hours); json.dump(todo, open(f'{work}/{name}-jobs.json', 'w')); run(name, work, todo, f'{work}/{name}-events.txt')
    counts = {}
    for l in open(f'{work}/{name}-events.txt'): w = json.loads(l)['what']; counts[w] = counts.get(w, 0) + 1
    print(name, f'{hours:g} hours of driving', counts)
