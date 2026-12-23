"""Places on the cars for weapons that came after art/car-places was measured. Used by build_weapons.py for the buggy and by build_content.py for every other car.

Such a weapon has no places of its own. art/steady-weapons/places.json names a part that needs at least as much room, and the new part may stand wherever that one may:

  "CornCart": {"weapon": "Popcorn cannon", "like": "Octopus", "first": ["Roof", "Hood"]}

It is blocked by everything that blocks the other one there, and by the other one itself. "first" moves the places whose names begin like that to the front.
A merged weapon says which parts it "replaces", like in the older lists.
"move" shifts it on one car, in metres, still inside the room of the other one: a small foot has to stand on the fender, where a wide one hangs over the edge.
python extra_places.py <art folder>   tries every set of six on every car. It needs a C compiler and takes about a minute.
"""
import copy, glob, json, math, os, subprocess, sys, tempfile

LISTS = ('steady-weapons',)
# Two places of the same part, or of a part and what it merges into, were never compared. Closer than this, in metres, they are in each other's way.
SAME, UNKNOWN = .95, 1.15


def label(part, i): return f'{part} {i + 1}'
def far(a, b): return math.dist(a['at'], b['at'])


def block(parts, a, i, b, j):
    for x, k, y, l in ((a, i, b, j), (b, j, a, i)):
        l = label(y, l); own = parts[x]['places'][k]['blocked_by']
        if l not in own: own.append(l)


def add(parts, art, on):
    """Adds the new parts to one car's list of parts. on: the car's name in "move"."""
    old = {n: copy.deepcopy(p) for n, p in parts.items()}; came = {}
    for folder in LISTS:
        for name, new in json.load(open(os.path.join(art, folder, 'places.json'), encoding='utf8'))['parts'].items():
            host = old[new['like']]['places']; rank = lambda i: next((k for k, w in enumerate(new.get('first', [])) if host[i]['name'].startswith(w)), 99)
            came[name] = new['like'], sorted(range(len(host)), key=lambda i: (rank(i), i))
            parts[name] = dict(weapon=new['weapon'], replaces=new.get('replaces', []), places=[dict(copy.deepcopy(host[i]), blocked_by=[]) for i in came[name][1]])
            for p in parts[name]['places']: p['at'] = [round(a + b, 3) for a, b in zip(p['at'], new.get('move', {}).get(on, {}).get(p['name'], (0, 0, 0)))]
    for name, (like, order) in came.items():
        for i, h in enumerate(order):
            here = old[like]['places'][h]
            for other, p in old.items():
                known = other != like and like not in p.get('replaces', [])
                # Whoever stands on the same spot knows what a merged weapon needs there, if the host doesn't.
                near = [] if known or other == like else [q for x, y in old.items() if x != other and x != like and x not in p['replaces'] and other not in y.get('replaces', []) for q in y['places'] if far(q, here) < .35]
                for j, q in enumerate(p['places']):
                    if known: hit = label(other, j) in here['blocked_by'] or label(like, h) in q['blocked_by']
                    elif other == like: hit = j == h or far(q, here) < SAME
                    else: hit = far(q, here) < UNKNOWN or any(label(other, j) in n['blocked_by'] for n in near)
                    if hit: block(parts, name, i, other, j)
            for other, (its, rows) in came.items():
                if other <= name or other in parts[name]['replaces'] or name in parts[other]['replaces']: continue
                for j, r in enumerate(rows):
                    q = old[its]['places'][r]
                    if far(q, here) < SAME if its == like else label(its, r) in here['blocked_by'] or label(like, h) in q['blocked_by']: block(parts, name, i, other, j)
    return parts


def buggy(art):
    """The buggy's list, as the game gets it: two files, and only the newer one says which parts of the older one are in the way."""
    places, last = (json.load(open(os.path.join(art, d, 'places.json'), encoding='utf8')) for d in ('more-weapons', 'last-weapons'))
    places['parts'].update(last['parts'])
    for part, p in places['parts'].items():
        for i, place in enumerate(p['places']):
            for other in place['blocked_by']:
                name, k = other.rsplit(' ', 1)
                if int(k) <= len(places['parts'].get(name, {}).get('places', [])): block(places['parts'], part, i, name, int(k) - 1)
    add(places['parts'], art, 'buggy'); return places


def car(path, art):
    places = json.load(open(path, encoding='utf8')); add(places['parts'], art, os.path.basename(os.path.dirname(path))); return places


def test(name, parts, solver):
    order = list(parts); at, n = {}, 0
    for p in order:
        for i in range(len(parts[p]['places'])): at[label(p, i)] = n; n += 1
    lines = [f'{len(order)} {n}']; first = 0
    for p in order: lines.append(f'{first} {len(parts[p]["places"])}'); first += len(parts[p]['places'])
    for p in order: lines.append(' '.join(str(int(q in parts[p]['replaces'])) for q in order))
    for p in order:
        for q in parts[p]['places']: b = [at[x] for x in q['blocked_by'] if x in at]; lines.append(' '.join(map(str, [len(b), *b])))
    out = subprocess.run([solver], input='\n'.join(lines), capture_output=True, text=True).stdout.splitlines()
    bad = [[order[int(k)] for k in l.split()[1:]] for l in out if l.startswith('F ')]
    return f'{name}: {next(l for l in out if l.startswith("SETS"))}' + ''.join(f'\n  no place for {" ".join(b)}' for b in bad[:5])


if __name__ == '__main__':
    from concurrent.futures import ThreadPoolExecutor
    art = sys.argv[1]; tmp = tempfile.mkdtemp(); solver = os.path.join(tmp, 'sets')
    subprocess.run(['cc', '-O2', '-w', '-o', solver, os.path.join(art, 'car-places', 'source', 'sets.c')], check=True)
    lists = {'buggy': buggy(art)['parts']}
    for f in sorted(glob.glob(os.path.join(art, '*', 'places.json')) + [os.path.join(art, 'finds', 'cart-places.json')]):
        n = os.path.basename(os.path.dirname(f))
        if n not in ('more-weapons', 'last-weapons', *LISTS) and 'Octopus' in json.load(open(f, encoding='utf8')).get('parts', {}): lists[n] = car(f, art)['parts']
    with ThreadPoolExecutor(4) as pool:
        for line in pool.map(lambda x: test(*x, solver), lists.items()): print(line, flush=True)
