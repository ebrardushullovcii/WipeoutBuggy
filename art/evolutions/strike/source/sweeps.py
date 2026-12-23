# Measures the space that every weapon part of more-weapons needs, through all its clips, and that of the two evolved parts. fit_cars.py reads the result.
# Run parts.py first. Writes only into work/sweeps: python run.py sweeps.py
import json, os, sys
D_ = os.path.dirname(os.path.abspath(__file__)); ART_ = os.path.normpath(os.path.join(D_, '..', '..', '..')); MW_ = os.path.join(ART_, 'more-weapons', 'source'); __file__ = os.path.join(MW_, 'places.py'); t = open(__file__, encoding='utf8').read(); sys.path.insert(0, MW_); sys.modules.pop('regions', None); sys.argv = ['x', '--']
i = t.index("exec(open(os.path.dirname"); k = t.index("from mathutils.bvhtree"); t = t[:i] + "exec(open(MW_+'/kit.py').read());ROOT=os.path.dirname(D_)\n" + t[k:]
s = open(os.path.join(ART_, 'super-weapons', 'source', 'sets.py'), encoding='utf8').read(); exec(s[s.index('NEW={'):s.index('a="exec')])
L4 = json.load(open(os.path.join(ART_, 'last-weapons', 'places.json')))['parts']; at = lambda n: [(tuple(q['at']), q['turn_z'], q['name']) for q in L4[n]['places']]
SNOW = [((.56, 1.835, .78), 0, 'Left exhaust'), ((-.56, 1.835, .78), 0, 'Right exhaust'), ((.56, 1.995, .78), 0, 'Left exhaust, 16 cm further back'), ((-.56, 1.995, .78), 0, 'Right exhaust, 16 cm further back')]; E_ = 'evolutions/strike/work/evolved-parts.blend'
for n, f in (('Cat', 'lightning-link'), ('IroningBoard', 'ghost-cars'), ('BabySeat', 'roof-tower')): NEW[n] = (dict(weapon=L4[n]['weapon'], root=n, step=6, spots=at(n)), 'last-weapons/%s.blend' % f)
NEW['CoffinBall'] = (dict(weapon='Strike!', root='CoffinBall', step=4, spots=at('Coffin')), E_); NEW['SnowmanGerm'] = (dict(weapon="It's Catching", root='SnowmanGerm', step=3, replaces=('Snowman',), spots=SNOW), E_)
a = "exec(open(SRC+'/place_list.py').read())"; assert a in t
t = t.replace(a, a + "\nfor n_,(p_,f_) in NEW.items():\n if n_ not in PARTS:PARTS[n_]=p_;FILES.setdefault(f_,[]).append(n_)\nfor q_ in MORE_PLACES:\n if q_ not in PARTS['SauceDancer']['spots']:PARTS['SauceDancer']['spots'].append(q_)\n").replace("ART=os.path.dirname(ROOT)", "ART=ART_").replace("print('RESULT", "print('OUT")
exec(t[:t.index("load(ART+'/hero-buggy/buggy.blend")])
