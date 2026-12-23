"""Does the sergeant on top of the gumball machine touch another weapon, the car or a driver, on any of the six cars, and does every set of six still fit?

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
WORK = os.path.join(HERE, '..', 'work'); UP, BACK, BIG = 1.03, .18, .8               # from the foot of the gumball machine, in car space. She always looks back at the player
LISTS = {'hero-buggy': 'more-weapons/places.json', 'monster-truck': 'monster-truck/places.json', 'ice-cream-truck': 'ice-cream-truck/places.json', 'tow-truck': 'tow-truck/places.json', 'motorcycle': 'motorcycle/places.json', 'shopping-cart': 'finds/cart-places.json'}
__file__ = os.path.join(SRC_, 'fit.py'); code = open(__file__, encoding='utf8').read(); code = code[:code.index('R_ = Q.get(')]


def shape_her():
    """Runs shapes.py of car-places for her alone."""
    import parts
    keep = dict(parts.PARTS), dict(parts.NEW); parts.PARTS['BroodNest'] = ('Nest Egg',); parts.NEW['BroodNest'] = 'evolutions/nest-egg/nest-egg'; f = os.path.join(SRC_, 'shapes.py'); sys.argv = [f, '--', 'BroodNest']
    exec(compile(open(f, encoding='utf8').read(), f, 'exec'), {'__file__': f, '__name__': 'shapes'}); parts.PARTS.clear(); parts.PARTS.update(keep[0]); parts.NEW.clear(); parts.NEW.update(keep[1])


def test(car):
    g = {'__file__': __file__, '__name__': 'fit'}; sys.argv = ['fit.py', '--', car]; exec(compile(code, __file__, 'exec'), g)
    PARTS, gone, Node, hit, shape, turn, size = (g[k] for k in ('PARTS', 'gone', 'Node', 'hit', 'shape', 'turn', 'SIZE')); g['MEM'].clear()
    L = json.load(open(os.path.join(ART_, LISTS[car]), encoding='utf8'))['parts']; order = [(n, i) for n in PARTS for i in range(len(L[n]['places']))]; at = {k: i for i, k in enumerate(order)}
    X = {k: {(b.rsplit(' ', 1)[0], int(b.rsplit(' ', 1)[1]) - 1) for b in L[k[0]]['places'][k[1]].get('blocked_by', ())} for k in order}; v, f = g['load']('BroodNest'); NODE = {}; rows = []

    def node(k):
        if k not in NODE: p = L[k[0]]['places'][k[1]]; NODE[k] = Node(*shape(k[0], p['at'], p['turn_z']), str(k))
        return NODE[k]
    RN = {'Rack_' + k: Node(*q, 'rack ' + k) for k, q in g['RACK'].items()}; needs = lambda k: L[k[0]]['places'][k[1]].get('needs') or ()
    for i, p in enumerate(L['DuckDispenser']['places']):
        me = ('DuckDispenser', i); q = Node(turn(v * BIG * size, 180) + np.array(p['at']) + (0, BACK * size, UP * size), f, 'sergeant %d' % i)
        car_ = [n for n, c in g['CAR'].items() if hit(q, c)]; parts = [k for k in order if k[0] != 'DuckDispenser' and 'DuckDispenser' not in gone(k[0]) and k not in X[me] and (hit(q, node(k)) or any(hit(q, RN[r]) for r in needs(k) if r not in needs(me)))]
        for k in parts: X[me].add(k); X[k].add(me)
        skip = any(n.startswith('driver') for n in car_); at_ = [round(float(a + b), 3) for a, b in zip(p['at'], (0, BACK * size, UP * size))]
        rows.append(dict(place=i + 1, name=p['name'], at=at_, turn_z=180, size=round(BIG * size, 3), **({'skip': 'touches ' + ', '.join(n[7:] for n in car_ if n.startswith('driver'))} if skip else {}), also_blocked_by=['%s %d' % (a, b + 1) for a, b in parts]))
        if skip: order.remove(me)
        print('OUT %s, %s %d: car and drivers %s | new neighbours in the way %s | view from the seat %d%%, chase camera %d%%' % (car, p['name'], i + 1, car_, ['%s %d' % (a, b + 1) for a, b in parts], 100 * g['view'](q, g['EYE']), 100 * g['view'](q, g['CAM'])), flush=True)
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
    note = "Where BroodNest goes for each place of DuckDispenser in the car's own list, in car space, metres. She is always there with the gumball machine. also_blocked_by: parts and their places that only get in her way, on top of blocked_by of the gumball machine. It counts in both directions."
    open(os.path.join(HERE, '..', 'places.json'), 'w', encoding='utf8').write('{\n  "note": %s,\n%s\n}\n' % (json.dumps(note), ',\n'.join(lines))); json.load(open(os.path.join(HERE, '..', 'places.json'), encoding='utf8'))
else:
    if not os.path.exists(os.path.join(ART_, 'car-places', 'work', 'part_BroodNest.npz')): shape_her()
    for c in args or LISTS: test(c)
