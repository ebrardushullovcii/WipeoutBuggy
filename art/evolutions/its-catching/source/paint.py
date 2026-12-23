# Paints the colour and roughness/metal maps of It's Catching. Needs Pillow and NumPy: python paint.py
import os
D_ = os.path.dirname(os.path.abspath(__file__)); exec(open(D_ + '/../../strike/source/paint.py', encoding='utf8').read())
if __name__ == '__main__':
    random.seed(4)
    # ---- skin: a cell under the microscope, with little cells inside. u goes round, so everything near the seam is drawn twice
    canvas('skin', '45c9b2', 'a4f1dc', k=2); spots = []
    while len(spots) < 58:
        x, y, r = random.uniform(0, 512), random.uniform(22, 234), random.choice((5, 7, 9, 12, 16))
        if all(min(abs(x - a), 512 - abs(x - a)) ** 2 + (y - b_) ** 2 > (r + q + 3) ** 2 for a, b_, q in spots) and not (min(x, 512 - x) < 74 and 60 < y < 200): spots.append((x, y, r))
    for x, y, r in spots:
        w = 1 / max(.35, cos((y / 256 - .5) * pi)); c = im.getpixel((int(x * Z) % W, int(y * Z)))
        for dx in (-512, 0, 512): ell(x + dx, y, r * w, r, mix(c, '0a8a80', .42)); ell(x + dx, y, r * w * .74, r * .74, mix(c, 'd8fff2', .45)); ell(x + dx + r * .12 * w, y + r * .1, r * w * .30, r * .30, mix(c, '067068', .6))
    stamp('skin', .26, 0, 1.6)
    eye('eyegerm', ('b06a00', 'ffe24a'), 100, .50, 'f07a6a')
    # ---- knitting: every stitch is a V. rows: colour of each stitch, from the brim up, repeated round the head
    def knit(n, ground, colours, rows, cell=8):
        canvas(n, mix(ground, '0b1b30', .35), k=2); nu, nv = 256 // cell, 128 // cell
        for j in range(nv + 1):
            row = rows[j % len(rows)]
            for i in range(nu):
                c = colours.get(row[i % len(row)], ground); x, y = i * cell, 128 - j * cell
                for s in (-1, 1): p = [(x + cell / 2, y + cell * .55), (x + cell / 2 + s * cell * .27, y - cell * .1), (x + cell / 2 + s * cell * .36, y - cell * .48)]; line(p, mix(c, '0b1b30', .16), cell * .44); line([(a - .3, b_ - .4) for a, b_ in p], mix(c, 'ffffff', .08), cell * .30)
        stamp(n, .85, 0, 2)
    # 512 x 256 pixels are 64 x 32 stitches
    for n in ('knit1', 'knit2', 'knit3'): assert R[n][2:] == (512, 256)
    FLAKE = ['w.......', '...w....', 'w..w..w.', '.w.w.w..', '..www...', 'wwwwwww.', '..www...', '.w.w.w..', 'w..w..w.', '...w....', '........']
    knit('knit1', 'd8202c', {'w': 'fff6e4', 'n': '14365e'}, ['nnnnnnnn', 'wnwnwnwn'] + FLAKE + ['w.w.w.w.', 'nnnnnnnn', '........'])
    knit('knit2', 'f7b21c', {'w': 'fff6e4', 'n': '14365e', 'r': 'e0402c'}, ['nnnnnnnn', 'nnnnnnnn', 'w..ww..w', 'ww....ww', '.ww..ww.', '..wwww..', '...ww...', 'rrrrrrrr', '.r...r..', 'rrrrrrrr', '...ww...', '..wwww..', '.ww..ww.', 'ww....ww', 'nnnnnnnn', 'nnnnnnnn'])
    knit('knit3', '7a3ae0', {'w': 'ff7ab8'}, ['wwwwwwww'] * 4 + ['........'] * 4)
    for n, a, b_ in (('rib1', 'fff6e4', 'd9c49a'), ('rib2', '1c4a7a', '0c2440'), ('rib3', 'ff8ac0', 'c84a8a')):
        canvas(n, a, k=2)
        for i in range(32):
            for y in range(-1, 13): line([(i * 8 + 1.2, y * 5.4), (i * 8 + 4, y * 5.4 + 3.4), (i * 8 + 6.8, y * 5.4)], mix(a, b_, .35), 1.2)
            line([(i * 8, 0), (i * 8, 64)], b_, 2)
        stamp(n, .85, 0, 2)
    save('Germ')
