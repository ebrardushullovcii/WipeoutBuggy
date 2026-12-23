"""Writes the finished lists for the game from ../work/fit_<car>.json: one complete list per car, 41 parts, each place with everything that blocks it. Refuses a car where a set of six finds no place."""
import json, os, sys
from parts import PARTS, gone
import spots
SRC = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(SRC); ART = os.path.dirname(ROOT)
TO = {'hero-buggy': 'more-weapons', 'monster-truck': 'monster-truck', 'ice-cream-truck': 'ice-cream-truck', 'tow-truck': 'tow-truck', 'motorcycle': 'motorcycle', 'shopping-cart': 'finds'}; NAME = {'hero-buggy': 'buggy', 'monster-truck': 'monster truck', 'ice-cream-truck': 'ice cream truck', 'tow-truck': 'tow truck', 'motorcycle': 'motorcycle', 'shopping-cart': 'cart'}
for car, to in TO.items():
    d = json.load(open(ROOT + '/work/fit_%s.json' % car)); assert not d['fails'], (car, d['fails'][:3]); Q = spots.CARS[car]; P = d['places']; assert all(P[n] for n in PARTS)
    note = 'Blender axes, %s space, metres and degrees about Z. Use the first place that is not blocked by a part already on the car. If that fails, move the others: there is always an answer for any six weapons. Made by car-places/source.' % NAME[car]
    if Q['size'] != 1: note += ' The parts are drawn %.2f times as big here. needs: these racks from car-places/motorcycle-racks have to be shown while a part stands there.' % Q['size']
    if car == 'shopping-cart': note += ' needs: these racks have to be switched on.'
    parts = {n: {'weapon': PARTS[n][0], 'replaces': list(gone(n)), 'places': [dict({'name': p['name'], 'at': [round(x, 3) for x in p['at']], 'turn_z': p['turn'], 'blocked_by': ['%s %d' % (b.split('|')[0], int(b.split('|')[1]) + 1) for b in p['blocked']]}, **({'needs': p['racks']} if p.get('racks') else {})) for p in P[n]]} for n in PARTS}
    parts['SawFish']['each'] = [{'at': [round(x, 3) for x in h], 'turn_z': a} for h, a in Q['hubs']]; x, y, z = parts['Ant_L']['places'][0]['at']; parts['Ant_L']['each'] = [{'at': [s * x, y, z], 'turn_z': 0} for s in (1, -1)]; x, y, z = parts['WaveTaps']['places'][0]['at']; parts['WaveTaps']['each'] = [{'at': [s * x, y, z], 'turn_z': 0} for s in (1, -1)]
    # both sides have to know: the game only asks the part that is placed later
    for n in PARTS:
        for i, p in enumerate(parts[n]['places']):
            for b in p['blocked_by']: m, j = b.rsplit(' ', 1); assert '%s %d' % (n, i + 1) in parts[m]['places'][int(j) - 1]['blocked_by'], (n, i, b)
    json.dump({'note': note, 'parts': parts}, open(ART + ('/%s/cart-places.json' if car == 'shopping-cart' else '/%s/places.json') % to, 'w'), indent=1); print(car, sum(len(q['places']) for q in parts.values()), 'places')
    if car == 'hero-buggy': mine = json.load(open(ART + '/last-weapons/places.json'))['parts']; json.dump({'note': 'Copied from more-weapons/places.json, which has all 41 parts for the buggy. Made by car-places/source.', 'parts': {n: parts[n] for n in mine}}, open(ART + '/last-weapons/places.json', 'w'), indent=1)
