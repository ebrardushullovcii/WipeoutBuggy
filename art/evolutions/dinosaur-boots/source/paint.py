# Paints the colour and roughness/metal maps: python paint.py. Needs Pillow and NumPy. The brushes come from the super weapons' paint.py
import os
D_ = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(os.path.join(D_, '..', '..', '..'))
t = open(ART + '/super-weapons/source/paint.py', encoding='utf8').read(); t = t[:t.index("eye('eye')")]
exec(t.replace("os.path.join(D_,'..','..','screens'", "os.path.join(ART,'screens'").replace('N=4096', 'N=2048'))
eye('eye', ('6a7a00', 'f4ff5a'))
# the band around the shaft: the back of the boot is at u = 0, the front at u = .5
def band(n, lines, size):
    canvas(n, 'fff4d8', k=1)
    for y in (0, 256): d.rectangle((0, (y - 20) * Z, W, (y + 20) * Z), hx('0b1b30'))
    for y in (24, 232): d.rectangle((0, (y - 5) * Z, W, (y + 5) * Z), hx('f8413a'))
    for x in (0, 1024, 2048):
        for (y, s), l in zip(size, lines): txt(x, y, s, l, 'f8413a', 6)
    for x in (512, 1536):     # a dinosaur's footprint on both sides
        ell(x, 158, 38, 34, '12a99b'); [poly([(x + a * 40 - 17, 124 + abs(a) * 14), (x + a * 58, 52 + abs(a) * 26), (x + a * 40 + 17, 124 + abs(a) * 14)], '12a99b') for a in (-1, 0, 1)]; [ell(x + a * 40, 124 + abs(a) * 10, 18, 20, '12a99b') for a in (-1, 0, 1)]
    stamp(n, .3)
band('left', ('LEFT',), ((122, 150),)); band('also', ('ALSO', 'LEFT'), ((80, 88), (168, 88)))
name = open(D_ + '/maps/name.txt').read().strip(); atlas.save(D_ + '/maps/%s_Paint.png' % name); orm.save(D_ + '/maps/%s_ORM.png' % name)
