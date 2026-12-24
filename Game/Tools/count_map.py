"""Counts what a map draws, from its export: triangles, kinds, pieces, material slots, by role and by paint, heaviest first.
Run: python count_map.py <Tools folder> <folder with layout.json> <Map> [plants folder]. TOP=100 shows more rows."""
import json, os, re, struct, sys, collections
tools, folder, name = sys.argv[1:4]; plants = sys.argv[4] if len(sys.argv) > 4 else None
S = json.load(open(f'{tools}/map_settings.json')); own = json.load(open(f'{tools}/maps/{name}.json'))
see = own.get('camera_sees_through', S['camera_sees_through']); rules = {**S['plants'], **own.get('plants', {})}
def glb(path):
    raw = open(path, 'rb').read(); g = json.loads(raw[20:20 + struct.unpack('<I', raw[12:16])[0]]); out = collections.Counter(); lo = [1e9] * 3; hi = [-1e9] * 3
    for m in g['meshes']:
        for p in m['primitives']:
            out[g['materials'][p['material']]['name'] if 'material' in p else '-'] += g['accessors'][p['indices']]['count'] // 3
            a = g['accessors'][p['attributes']['POSITION']]; lo = [min(x) for x in zip(lo, a['min'])]; hi = [max(x) for x in zip(hi, a['max'])]
    return out, [round(b - a, 1) for a, b in zip(lo, hi)]
layout = json.load(open(f'{folder}/layout.json')); kinds = collections.defaultdict(list)
for p in layout['places']:
    if p['role'] not in ('tank', 'tank_trim') and p['mesh']: kinds[p['mesh'], p['role']].append(p['matrix'])
roles = collections.defaultdict(lambda: [0, 0, 0, 0]); mats = collections.Counter(); rows = []
for (n, r), ms in kinds.items():
    if r == 'plant':
        if not plants: roles[r][1] += len(ms); roles[r][0] += 1; continue
        t, size = glb(f"{plants}/{json.load(open(f'{plants}/plants.json'))[n]['lods'][0]}.glb")
    else: t, size = glb(f'{folder}/{n}.glb')
    if n.endswith('_Solid'): r = 'solid, never drawn'
    elif r == 'solid' and re.search(see, n): r = 'solid, can fade'
    k = roles[r]; k[0] += 1; k[1] += len(ms); k[2] += sum(t.values()) * len(ms); k[3] += len(t)
    if r != 'solid, never drawn': mats.update({m: x * len(ms) for m, x in t.items()})
    rows.append((sum(t.values()) * len(ms), n, r, len(ms), sum(t.values()), len(t), size))
print(f'{name}: role, kinds, pieces, triangles, material slots')
for r, k in sorted(roles.items(), key=lambda x: -x[1][2]): print(f'  {r:20} {k[0]:5} {k[1]:6} {k[2]:9} {k[3]:5}')
print('materials', len(mats)); print('  ' + ', '.join(f'{m} {t}' for m, t in mats.most_common()))
for r in sorted(rows, reverse=True)[:int(os.environ.get('TOP', 45))]: print('%9d %-34s %-16s x%-5d %7d m%d %s' % r)
