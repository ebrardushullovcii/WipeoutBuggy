"""Fills the tables of ../README.md, between the <!-- name --> marks, from parts.json and moves.json: python readme.py"""
import json
import os
import re

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J, M = json.load(open(HOME + '/parts.json')), json.load(open(HOME + '/moves.json'))['moves']


def names(l):
    """Rows of parts that only differ in their number become one name."""
    out, l = [], list(l)
    for stem in ('NB_Arrow_', 'R1_Arrow_'):
        if all(stem + str(k) in l for k in range(1, 9)): l = [n for n in l if not n.startswith(stem)]; out.append('`%s1` to `8`' % stem)
    for stem in ('R6_Hour_', 'R6_Minute_'):
        if stem + '1' in l: l = [n for n in l if not n.startswith(stem)]; out.append('`%s1` to `4`' % stem)
    return ', '.join(out + ['`%s`' % n for n in l]) or '-'


T = J['triangles']
SAY = {'scenic': (('Group ticket', 'A ticket machine, and a paper roll that has wrapped itself round the bucket'), ('Scenic view', 'A coin telescope 6 m long and a tall rack of postcards. They all show car parks'),
                  ('Roundabout', '**His arrows become a merry-go-round** with a striped roof, 11 m across. Flower bed round the bucket, and a turning ring of blue arrows'), ('Guided tour', 'Headset on, six closed umbrellas and an open one in his fin, and headsets on every arrow'),
                  ('Coach parties', 'A motorway sign across his back. WIDE LOADS THIS WAY, with an arrow each way'), ('Spaghetti Junction', '**A knot of little motorways, 24 m high,** with three shortcuts, lamps, 18 tiny cars with luggage, and an end that isn\'t finished')),
       'rush': (('Heavy signs', 'Thick rusty iron arrows with bolts. QUIET BEACH hangs on its last chain'), ('Wet paint', 'A paint bucket on each fin, a roller 5 m long on his back, and a white line that leaves the square'),
                ('The Number 9', '**A glass bus shelter on his back,** with a bench, two waiting fish and a timetable that has been crossed out. And a conductor\'s cap'), ('Request stop', 'A glowing red button as big as a car'),
                ('Double-decker', 'A second shelter on top of the first, with a spiral staircase'), ('Rush Hour', '**He stands on a bus station.** Three buses look out of it, and he carries a clock tower with four wrong clocks. 25 m high'))}
def tiers(key, path, mix):
    out = ['| | Does | Looks like | Show | Hide | Triangles |', '|---|---|---|---|---|---:|']
    for k in range(1, 7): c = J[path][str(k)]; out.append('| %d | %s | %s | %s | %s | %s |' % (k, *SAY[key][k - 1], names(c['show']), names(c['hide']), format(T[mix % k][0], ',')))
    return '\n'.join(out)


heavy = max(T, key=lambda q: T[q][0])
FILL = {
    'scenic': tiers('scenic', 'scenic_route', '%d,0'), 'rush': tiers('rush', 'rush_hour', '0,%d'),
    'triangles': '| | Full | LOD1 | LOD2 |\n|---|---:|---:|---:|\n' + '\n'.join('| %s | %s |' % (a, ' | '.join(format(x, ',') for x in b)) for a, b in [('As built', T['0,0']), ('Scenic route 6, Rush hour 2', T['6,2']), ('Scenic route 2, Rush hour 6', T['2,6']), ('Heaviest mix: Scenic route %s, Rush hour %s' % tuple(heavy.split(',')), T[heavy])]),
    'moves': '| Move | Seconds | What happens | Which mixes | Events |\n|---|---:|---|---|---|\n' + '\n'.join('| `%s` | %.1f | %s%s%s | %s | %s |' % (n, m['seconds'], m['about'], '. Loops' if m['loop'] else '', '. Stays in the last pose' if m.get('hold') else '', m.get('tiers', 'all'), ', '.join('`%s` %.2f' % q for q in m.get('events', {}).items()) or '-') for n, m in M.items()),
    'pieces': '| Piece | What | Full | LOD1 | LOD2 |\n|---|---|---:|---:|---:|\n' + '\n'.join('| `%s` | %s | %s |' % (n, {'Sign_Ground': 'HERE, an arrow on a stick, 2 m high', 'Sign_Ground_2': 'The same with YOUR MUM', 'Sign_Ground_3': 'The same with SHORTCUT (LONG)', 'Guide_Umbrella': 'Open umbrella, 1.5 m across. The origin is under its tip, 1.1 m above the end of the handle', 'Bus': 'The number 9, 9.8 × 4.1 × 4.4 m with bumper and mirrors', 'Bus_Double': 'With a second deck, open at the top. 6.9 m high with the flag'}[n], ' | '.join(format(x, ',') for x in v)) for n, v in J['piece_triangles'].items()),
    'collision': '| Shape | When |\n|---|---|\n' + '\n'.join('| `%s` | %s |' % (n, w[0].upper() + w[1:]) for n, w in J['collision'].items()),
}
p = HOME + '/README.md'
text = open(p, encoding='utf8').read()
for k, v in FILL.items(): text = re.sub(r'(<!-- %s -->\n).*?(\n<!-- /%s -->)' % (k, k), lambda m: m[1] + v + m[2], text, flags=re.S)
open(p, 'w', encoding='utf8').write(text)
