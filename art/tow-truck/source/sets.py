"""Can any six weapons ride together? Plain Python, no Blender: reads what fit.py measured, tries every set of six and writes ../places.json."""
import itertools, json, os, pickle, time
from collections import Counter
from multiprocessing import Pool
import spots
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P_ = {}; exec(open(os.path.dirname(ROOT) + '/more-weapons/source/place_list.py').read(), P_); PARTS = P_['PARTS']
M = pickle.load(open(ROOT + '/work/fit.pickle', 'rb')); bad = set(M['bad']); K = [k for k in M['blocks'] if k not in bad]; BIT = {k: 1 << i for i, k in enumerate(K)}
OPT = {n: [((n, i), BIT[n, i], sum(BIT[b] for b in M['blocks'][n, i] if b in BIT)) for i in range(len(s)) if (n, i) in BIT] for n, s in spots.SPOTS.items()}


def solve(left, used, ban):
    """Always places the weapon with the fewest places left, so a dead end shows at once."""
    if not left: return ()
    best = None
    for n in left:
        free = [o for o in OPT[n] if not o[1] & ban and not used & o[2]]
        if not free: return None
        if best is None or len(free) < len(best[1]): best = n, free
    n, free = best; rest = tuple(q for q in left if q != n)
    for k, bit, b in free:
        r = solve(rest, used | bit, ban | b)
        if r is not None: return (k,) + r


def work(first):
    names = list(spots.SPOTS); n = moves = 0; fail = []
    for s in itertools.combinations(names[names.index(first) + 1:], 5):
        s = (first,) + s
        if any(p in s for q in s for p in PARTS[q].get('replaces', ())): continue
        n += 1; r = solve(s, 0, 0)
        if r is None: fail.append(s)
        else: moves += any(i for _, i in r)
    return n, moves, fail


if __name__ == '__main__':
    t = time.time()
    with Pool(3) as p: R = p.map(work, list(spots.SPOTS), 1)
    n, moves, fail = sum(r[0] for r in R), sum(r[1] for r in R), sum((r[2] for r in R), [])
    print('RESULT sets of six', n, '| fail', len(fail), '| use a spare place', moves, '| bad places', sorted(bad), '| in failures', Counter(q for s in fail for q in s).most_common(8), fail[:3], '%.0f s' % (time.time() - t))
    keep = {q: [i for i in range(len(s)) if (q, i) not in bad] for q, s in spots.SPOTS.items()}; new = {(q, i): j + 1 for q, l in keep.items() for j, i in enumerate(l)}
    J = {'note': 'Blender axes, truck space, metres and degrees about Z. Use the first place that is not blocked by a part already on the truck. If that fails, move the others: source/sets.py shows how, and there is always an answer.', 'parts': {q: {'weapon': PARTS[q]['weapon'], 'replaces': list(PARTS[q].get('replaces', ())), 'places': [{'name': s[i][2], 'at': list(s[i][0]), 'turn_z': s[i][1], 'blocked_by': sorted('%s %d' % (a, new[a, b]) for a, b in M['blocks'][q, i] if (a, b) in new)} for i in keep[q]]} for q, s in spots.SPOTS.items()}}
    json.dump(J, open(ROOT + ('/places.json' if not fail else '/work/places.json'), 'w'), indent=1); print('RESULT sets', 'FAILED' if fail else 'PASSED')
