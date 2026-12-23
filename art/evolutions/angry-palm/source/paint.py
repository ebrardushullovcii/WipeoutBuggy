# Paints the colour and roughness/metal maps: python paint.py. Needs Pillow and NumPy. The brushes come from the super weapons' paint.py
import os
D_ = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(os.path.join(D_, '..', '..', '..'))
t = open(ART + '/super-weapons/source/paint.py', encoding='utf8').read(); t = t[:t.index("eye('eye')")]
exec(t.replace("os.path.join(D_,'..','..','screens'", "os.path.join(ART,'screens'").replace('N=4096', 'N=2048'))
eye('eye', ('b83a00', 'ffd21e'), 80)
def fibres(n, count, l0, l1, wob, cols, w0, w1):     # short strokes along v that repeat around u
    w, h = R[n][2] / 2, R[n][3] / 2
    for i in range(count):
        x, y, l, s = random.uniform(0, w), random.uniform(-l1, h), random.uniform(l0, l1), random.uniform(-wob, wob); c, q = random.choice(cols), random.uniform(w0, w1)
        for dx in (-w, 0, w): line(bez((x + dx, y), (x + dx + s, y + l * .3), (x + dx - s, y + l * .7), (x + dx, y + l)), c, q)
# smooth wood of the face: u once around, v from the hips to the crown
canvas('face', 'b06428', 'd98f42', k=2); fibres('face', 520, 30, 150, 7, ('9a5420', 'c67c36', 'eaa858', 'a86028', 'dc9648'), .8, 2.6); fibres('face', 60, 30, 90, 5, ('74390f', '86461a'), .9, 1.8)
stamp('face', .60, 0, 2)
# one ring of the trunk: light and frayed at the top, dark where it sits in the next one
canvas('ring', '7a3c14', 'e09a4a', k=2); fibres('ring', 330, 12, 60, 3, ('9a5420', 'c67c36', 'f0b464', '8a4a1c'), .8, 2.4)
for i in range(70): x = random.uniform(0, 512); poly([(x - 4, -1), (x + 4, -1), (x + random.uniform(-2, 2), random.uniform(10, 30))], '6a3010')
line([(0, 126), (512, 126)], '3a1a08', 10); line([(0, 2), (512, 2)], 'f8c880', 4); stamp('ring', .66, 0, 2)
# the sign
canvas('shade', 'e0a45a', 'f4c884', k=2)
for i in range(120): x, y, l = random.uniform(-40, 480), random.uniform(0, 192), random.uniform(40, 190); line(bez((x, y), (x + l * .3, y + 3), (x + l * .7, y - 3), (x + l, y)), random.choice(('cf9048', 'f8d49a', 'd89a50')), random.uniform(.7, 1.8))
line([(0, 97), (512, 95)], '9a5c22', 3.5); line([(0, 100), (512, 98)], 'fbe0ac', 1.4)
for x in (16, 496):
    for y in (24, 168): ell(x, y, 6, 6, '6a3a12'); ell(x - 1, y - 1.5, 4.4, 4.4, 'd8dde0')
txt(256, 50, 78, 'NO', 'e2301e', 7, '4a1608'); txt(256, 134, 84, 'SHADE!', 'e2301e', 7, '4a1608'); stamp('shade', .5, 0, 2)
# sawn end of the branch that is his nose
canvas('end', 'f0c078', k=1.2); [ell(160, 160, 150 - q * 26, 150 - q * 26, ('d08c40', 'f4cc88')[q % 2]) for q in range(6)]; stamp('end', .6)
name = open(D_ + '/maps/name.txt').read().strip(); atlas.save(D_ + '/maps/%s_Paint.png' % name); orm.save(D_ + '/maps/%s_ORM.png' % name)
