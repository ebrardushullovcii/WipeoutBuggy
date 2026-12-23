"""The nine towers with one path finished and the other at tier 2, the way they look in endless. Only reads the tower folders.

load(key) brings in a tower, dress(tower, a, b) shows one build. Metres, Z up, front is -Y.
"""
import json
import os
import re

import bpy

ART = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
# key: folder, name in data/towers.csv, first path, second path
TOWERS = {
    'cannon': ('water-cannon-upgrades', 'WaterCannon', 'Flood', 'Pressure'),
    'freezer': ('freezer', 'Freezer', 'Blizzard', 'Ice Beam'),
    'fan': ('giant-fan', 'GiantFan', 'Hurricane', 'Tailwind'),
    'lightning': ('lightning-tower', 'LightningTower', 'Storm', 'Overcharge'),
    'decoy': ('decoy-tower', 'Decoy', 'Superstar', 'Stuntman'),
    'ramp': ('ramp-tower', 'RampTower', 'Stunt show', 'Kickboxer'),
    'lighthouse': ('lighthouse-tower', 'Lighthouse', 'Searchlight', 'Lookout'),
    'whirlpool': ('whirlpool-tower', 'Whirlpool', 'Spin cycle', 'Plughole'),
    'lifeguard': ('lifeguard-tower', 'LifeguardPost', 'Beach patrol', 'Rescue'),
}
BUILDS = [(k, a, b) for k in TOWERS for a, b in ((6, 2), (2, 6))]


def table(folder):
    t = {'__file__': os.path.join(ART, folder, 'source', 'tiers.py')}
    exec(open(t['__file__'], encoding='utf8').read(), t)
    return t


def cannon(a, b):
    on = table('water-cannon-upgrades')['parts'](a, b)
    return lambda n: re.split('[ _]', n)[0] in on


def freezer(a, b):
    on = {'Core', 'Cap', 'Bill'}
    for n in range(1, a + 1):
        on |= {1: {'B1', 'Gust'}, 3: {'B3', 'Load'}}.get(n, {'B%d' % n})
        on -= {5: {'Gust'}, 6: {'B3', 'Load', 'Cap'}}.get(n, set())
    for n in range(1, b + 1):
        on |= {'E%d' % n}
        on -= {3: {'Bill'}, 6: {'E3'}}.get(n, set())
    return lambda n: n.split('_')[0] in on


def fan(a, b):
    j = json.load(open(ART + '/giant-fan/parts.json'))
    on = set(j['core'])
    for t in ['H%d' % i for i in range(1, a + 1)] + ['T%d' % i for i in range(1, b + 1)]:
        on = (on | set(j['tiers'][t]['show'])) - set(j['tiers'][t]['hide'])
    return on.__contains__


def rule(key, a, b):
    if key in ('cannon', 'freezer', 'fan'):
        return {'cannon': cannon, 'freezer': freezer, 'fan': fan}[key](a, b)
    return set(table(TOWERS[key][0])['visible'](a, b)).__contains__


def load(key):
    folder = TOWERS[key][0]
    with bpy.data.libraries.load('%s/%s/%s.blend' % (ART, folder, folder)) as (x, y):
        y.objects = list(x.objects)
    obs = [o for o in y.objects if o and o.type in ('MESH', 'EMPTY')]
    for o in obs:
        bpy.context.scene.collection.objects.link(o)
        o.hide_viewport = False
    return {o.name.split('.')[0]: o for o in obs}


def dress(key, obs, a, b):
    """Shows one build and gives back the meshes that can be seen."""
    on = rule(key, a, b)
    if key == 'fan':
        j = json.load(open(ART + '/giant-fan/parts.json'))
        obs['GF_Yaw'].location.z = j['yaw_z_tailwind2'] if b >= 2 else j['yaw_z']
    if key == 'lighthouse':
        c = obs['GL_Crane']
        c['z0'] = c.get('z0', c.location.z)
        c.location.z = c['z0'] + table('lighthouse-tower')['lift'](a, b)
    seen = []
    for n, o in obs.items():
        show = o.type == 'MESH' and bool(on(n))
        o.hide_render = not show
        o.hide_set(not show)
        if show:
            seen.append(o)
    bpy.context.view_layer.update()
    return seen
