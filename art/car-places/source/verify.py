"""Plays the game's own picking (Arsenal.cpp, PlaceParts) on the finished lists: random sets of six in random order, each part takes its first free place, and if one finds none, the others move."""
import json, os, random
ART = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); random.seed(4)
def solve(P, L, got=()):
    k = len(got)
    if k == len(L): return got
    for i, p in enumerate(P[L[k]]['places']):
        if not any('%s %d' % (L[j], got[j] + 1) in p['blocked_by'] for j in range(k)):
            r = solve(P, L, got + (i,))
            if r is not None: return r
for f in ('more-weapons/places.json', 'monster-truck/places.json', 'ice-cream-truck/places.json', 'tow-truck/places.json', 'motorcycle/places.json', 'finds/cart-places.json'):
    P = json.load(open(ART + '/' + f))['parts']; n = bad = moved = 0; assert len(P) == 41
    while n < 20000:
        L = random.sample(list(P), 6)
        if any(g in L for x in L for g in P[x]['replaces']): continue
        n += 1; r = solve(P, L); bad += r is None; moved += r is not None and any(r)
    print(f, 'sets', n, 'without a place', bad, 'not all in their first place %d%%' % (100 * moved / n))
