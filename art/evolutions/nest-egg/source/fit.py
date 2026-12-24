"""On which side of the gumball machine does the sergeant sit? Tries all sides for every place on all six cars, against the car, the drivers, every other weapon and the view, and then whether every set of six still fits.

python fit.py [car ...]     tests, and keeps the result in work
python fit.py write         puts the results together in ../places.json

Needs the shapes that shapes.py, cars.py and racks.py of car-places leave in car-places/work. Her own is made here
"""
import bpy          # first, it brings mathutils along
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__)); ART_ = os.path.normpath(os.path.join(HERE, '..', '..', '..')); SRC_ = os.path.join(ART_, 'car-places', 'source'); sys.path.insert(0, SRC_); sys.dont_write_bytecode = True
WORK = os.path.join(HERE, '..', 'work'); SEAT, UP, BIG = .76, .39, .8               # from the foot of the gumball machine to where she sits. The shelf turns, she always looks back at the player
LISTS = {'hero-buggy': 'more-weapons/places.json', 'monster-truck': 'monster-truck/places.json', 'ice-cream-truck': 'ice-cream-truck/places.json', 'tow-truck': 'tow-truck/places.json', 'motorcycle': 'motorcycle/places.json', 'shopping-cart': 'finds/cart-places.json'}
__file__ = os.path.join(SRC_, 'fit.py'); code = open(__file__, encoding='utf8').read(); code = code[:code.index('R_ = Q.get(')]


def shape_her():
    """Runs shapes.py of car-places for her and the shelf alone."""
    import parts
    f = os.path.join(SRC_, 'shapes.py'); keep = dict(parts.PARTS), dict(parts.NEW)
    for n in ('BroodNest', 'BroodShelf'): parts.PARTS[n] = ('Nest Egg',); parts.NEW[n] = 'evolutions/nest-egg/nest-egg'
    sys.argv = [f, '--', 'BroodNest', 'BroodShelf']; code_ = open(f, encoding='utf8').read(); a = "    clips = sorted("; assert a in code_          # the shelf has no clips, but needs one frame
    code_ = code_.replace("for t in o.animation_data.nla_tracks})", "for t in o.animation_data.nla_tracks}) or ['']")
    exec(compile(code_, f, 'exec'), {'__file__': f, '__name__': 'shapes'})
    for d, k in zip((parts.PARTS, parts.NEW), keep): d.clear(); d.update(k)


def test(car):
    g = {'__file__': __file__, '__name__': 'fit'}; sys.argv = ['fit.py', '--', car]; exec(compile(code, __file__, 'exec'), g)
    PARTS, gone, Node, hit, shape, turn, size = (g[k] for k in ('PARTS', 'gone', 'Node', 'hit', 'shape', 'turn', 'SIZE')); g['MEM'].clear()
    L = json.load(open(os.path.join(ART_, LISTS[car]), encoding='utf8'))['parts']; order = [(n, i) for n in PARTS for i in range(len(L[n]['places']))]; at = {k: i for i, k in enumerate(order)}
    X = {k: {(b.rsplit(' ', 1)[0], int(b.rsplit(' ', 1)[1]) - 1) for b in L[k[0]]['places'][k[1]].get('blocked_by', ())} for k in order}; v, f = g['load']('BroodNest'); sv, sf = g['load']('BroodShelf'); merge = g['merge']; NODE = {}; rows = []

    def node(k):
        if k not in NODE: p = L[k[0]]['places'][k[1]]; NODE[k] = Node(*shape(k[0], p['at'], p['turn_z']), str(k))
        return NODE[k]
    RN = {'Rack_' + k: Node(*q, 'rack ' + k) for k, q in g['RACK'].items()}; needs = lambda k: L[k[0]]['places'][k[1]].get('needs') or ()
    for i, p in enumerate(L['DuckDispenser']['places']):
        me = ('DuckDispenser', i); foot = np.array(p['at'], float); best = None; near = [k for k in order if k[0] != 'DuckDispenser' and 'DuckDispenser' not in gone(k[0]) and k not in X[me]]
        for a in range(-180, 180, 15):                # 0 is in front of the machine, 90 on the car's left
            to = np.array((np.sin(np.radians(a)), -np.cos(np.radians(a)), 0)); seat = foot + (to * SEAT + (0, 0, UP)) * size
            q = Node(*merge([(turn(v * BIG * size, 180) + seat, f), (turn(sv * size, a) + foot, sf)]), 'sergeant %d %d' % (i, a)); car_ = [n for n, c in g['CAR'].items() if hit(q, c)]; cam = g['view'](q, g['CAM'])
            rough = (len(car_), max(0, round(cam - .04, 2)))
            if best and rough > best[0][:2]: continue
            parts = [k for k in near if hit(q, node(k)) or any(hit(q, RN[r]) for r in needs(k) if r not in needs(me))]; score = (*rough, len(parts), cam, abs(abs(a) - 120))
            if not best or score < best[0]: best = score, a, seat, q, car_, parts
        (_, _, _, cam, _), a, seat, q, car_, parts = best
        print('OUT %s, %s %d: side %d | car and drivers %s | new neighbours in the way %s | view from the seat %d%%, chase camera %d%%' % (car, p['name'], i + 1, a, car_, ['%s %d' % (n, b + 1) for n, b in parts], 100 * g['view'](q, g['EYE']), 100 * cam), flush=True)
        for k in parts: X[me].add(k); X[k].add(me)
        skip = bool(car_); rows.append(dict(place=i + 1, name=p['name'], shelf_turn_z=a, at=[round(float(x), 3) for x in seat], turn_z=180, size=round(BIG * size, 3), **({'skip': 'touches ' + ', '.join(car_)} if skip else {}), also_blocked_by=['%s %d' % (n, b + 1) for n, b in parts]))
        if skip: order.remove(me)
    at = {k: i for i, k in enumerate(order)}; names = list(PARTS); inp = ['%d %d' % (len(names), len(order))]
    for n in names: m = [at[k] for k in order if k[0] == n]; inp.append('%d %d' % (m[0], len(m)))
    inp += [' '.join(str(int(b in gone(a))) for b in names) for a in names] + ['%d %s' % (sum(b in at for b in X[k]), ' '.join(str(at[b]) for b in X[k] if b in at)) for k in order]
    r = subprocess.run([os.path.join(ART_, 'car-places', 'work', 'sets')], input='\n'.join(inp), capture_output=True, text=True).stdout.splitlines()
    print('OUT', car, [l for l in r if l.startswith('SETS')], [[names[int(i)] for i in l.split()[1:]] for l in r if l.startswith('F ')][:4], flush=True)
    os.makedirs(WORK, exist_ok=True); json.dump(dict(fails=[l for l in r if l.startswith('SETS')][0].split()[-1], rows=rows), open(os.path.join(WORK, 'fit-%s.json' % car), 'w'))


import numpy as np
args = sys.argv[1:]
if args == ['write']:
    R = {c: json.load(open(os.path.join(WORK, 'fit-%s.json' % c))) for c in LISTS}; assert all(q['fails'] == '0' for q in R.values())
    lines = ['  "%s": [\n%s\n  ]' % (c, ',\n'.join('    ' + json.dumps(row, ensure_ascii=False) for row in q['rows'])) for c, q in R.items()]
    note = "The sergeant for each place of DuckDispenser in the car's own list, in car space, metres. BroodShelf goes to the place of DuckDispenser itself, turned by shelf_turn_z. BroodNest goes to at, turned by turn_z, at size. Both are always there with the gumball machine. also_blocked_by: parts and their places that only get in her way, on top of blocked_by of the gumball machine. It counts in both directions."
    open(os.path.join(HERE, '..', 'places.json'), 'w', encoding='utf8').write('{\n  "note": %s,\n%s\n}\n' % (json.dumps(note), ',\n'.join(lines))); json.load(open(os.path.join(HERE, '..', 'places.json'), encoding='utf8'))
else:
    if not os.path.exists(os.path.join(ART_, 'car-places', 'work', 'part_BroodShelf.npz')): shape_her()
    for c in args or LISTS: test(c)
