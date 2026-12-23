# Paints the colour and roughness/metal maps of Strike!. Needs Pillow and NumPy: python paint.py
# Brushes and swatches come from the super weapons' paint.py. It's Catching starts from this file too.
import os
D_ = os.path.dirname(os.path.abspath(__file__)); ART = os.path.normpath(os.path.join(D_, '..', '..', '..'))
t = open(ART + '/super-weapons/source/paint.py', encoding='utf8').read(); t = t[:t.index('def eye(n,iris=')]
exec(t.replace("os.path.join(D_,'..','..','screens'", "os.path.join(ART,'screens'").replace('N=4096', 'N=2048'))
random.seed(10)
def eye(n, iris, r=92, pupil=.60, veins=None):
    canvas(n, 'fffdf4', k=R[n][2] / 320)
    if veins:
        for i in range(26):
            a = random.uniform(0, tau); p = [(160 + 156 * cos(a), 160 + 156 * sin(a))]
            for q in range(5): a += random.uniform(-.16, .16); s = 156 - (156 - r - 8) * (q + 1) / 5; p.append((160 + s * cos(a), 160 + s * sin(a)))
            line(p, veins, random.uniform(1.2, 2.4))
    for k in range(40): q = 1 - k / 40; ell(160, 160, r * q, r * q, mix(iris[0], iris[1], (k / 40) ** .7))
    for k in range(90):
        a = random.uniform(0, tau); p, q = r * .62, r * random.uniform(.75, .97); line([(160 + p * cos(a), 160 + p * sin(a)), (160 + q * cos(a), 160 + q * sin(a))], mix(iris[random.random() < .5], 'ffffff', .18), 1.6)
    d.ellipse(((160 - r) * Z, (160 - r) * Z, (160 + r) * Z, (160 + r) * Z), outline=hx(mix(iris[0], '0a0a18', .6)), width=int(8 * Z)); ell(160, 160, r * pupil, r * pupil, '0a0a18'); g = max(.16, pupil * .46); ell(160 - r * pupil * .5, 160 - r * pupil * .55, r * g, r * g, 'ffffff'); stamp(n, .08, 0, .6)
def save(name, look=None):
    atlas.save(D_ + '/maps/%s_Paint.png' % name); orm.save(D_ + '/maps/%s_ORM.png' % name)
    if os.getenv('LOOK'): atlas.resize((1024, 1024)).save(os.environ['LOOK'])
if os.path.basename(os.path.dirname(D_)) == 'strike' and __name__ == '__main__':
    # ---- the lane. u goes across (6.4 m), v along (2 m) and repeats, so nothing may change between the top and the bottom edge
    def boards(n, art=None):
        random.seed(6); canvas(n, 'f0bd74', k=4)     # 512 x 128 units
        for i in range(32):
            x0, edge = i * 16, i < 4 or i > 27; c = random.choice(('6e3218', '7a3a1e', '642c14')) if edge else random.choice(('f3c47e', 'eeb768', 'f7cf92', 'e9ae5e', 'f2bf74')); d.rectangle((x0 * Z, 0, (x0 + 16) * Z, H), hx(c))
            for g in range(9):      # grain, periodic along the lane
                x, w, k, p = x0 + random.uniform(1.5, 14.5), random.uniform(.2, .9), random.choice((1, 1, 2)), random.uniform(0, tau); line([(x + w * sin(tau * k * q / 32 + p), 4 * q) for q in range(-1, 34)], mix(c, random.choice(('5a2408', '5a2408', 'ffffff')), random.uniform(.10, .24)), random.uniform(.3, .8))
            line([(x0, -2), (x0, 130)], mix(c, '3a1606', .55 if i % 4 else .9), .7 if i % 4 else 1.6)
        for x in (72, 440): line([(x, -2), (x, 130)], 'c8202a', 5); line([(x + (6 if x < 256 else -6), -2), (x + (6 if x < 256 else -6), 130)], 'fff4d8', 2.2)
        if art: art()
        stamp(n, .10, 0, 1.6)
    def arrows():
        for i, c in zip(range(-2, 3), ('0b7f86', 'd8202c', '14365e', 'd8202c', '0b7f86')):
            x, y = 256 + i * 72, 12 + 13 * abs(i); shape = lambda g: [(x, y - 1.6 * g), (x + 25 + 1.5 * g, y + 46 + g), (x + 9 + g, y + 40 + g), (x + 9 + g, y + 74 + g), (x - 9 - g, y + 74 + g), (x - 9 - g, y + 40 + g), (x - 25 - 1.5 * g, y + 46 + g)]
            poly(shape(3), 'fff4d8'); poly(shape(0), c)
    boards('lane'); boards('arrows', arrows)
    # ---- the bowling ball: marbled all the way round, so it has no seam
    canvas('ball', '2a1470'); v, u = np.mgrid[0:H, 0:W]; la, lo = (.5 - (v + .5) / H) * pi, (u + .5) / W * tau; x, y, z = np.cos(la) * np.sin(lo), np.cos(la) * np.cos(lo), np.sin(la)
    for i in range(4): x, y, z = x + .42 * np.sin(2.3 * y + 1.7 * i), y + .42 * np.sin(2.6 * z + 2.1 * i + 1), z + .42 * np.sin(2.1 * x + 1.3 * i + 2)
    m = .5 + .5 * np.sin(6.4 * x + 4.6 * y - 3.1 * z); K = [(0, '160a4e'), (.40, '2c1690'), (.66, '5a2ed8'), (.82, 'a838dc'), (.94, 'ff62b8'), (1, 'ffb8e6')]; im = Image.fromarray(np.uint8(np.stack([np.interp(m, [k for k, _ in K], [hx(c)[j] for _, c in K]) for j in range(3)], -1))); d = ImageDraw.Draw(im)
    for i in range(420): q, w = random.uniform(0, 512), random.uniform(20, 236); ell(q * 2, w * 2, random.uniform(.6, 2.2), random.uniform(.6, 2), 'e8d8ff')      # glitter
    stamp('ball', .07, 0, 1)
    eye('eyebig', ('0a6fb8', '4fd8ff'), 78, .42); eye('eyevamp', ('a00c14', 'ffd23c'), 104, .46, 'f0887a')
    # ---- the kerb of piped sunscreen. u along the lane (2 m), v round the roll
    canvas('curb', 'fffdf6', k=2)
    for i in range(-2, 10):
        p = bez((i * 64, 132), (i * 64 + 26, 90), (i * 64 + 40, 40), (i * 64 + 92, -4)); line(p, 'dcd6cc', 9); line([(a + 7, b_) for a, b_ in p], 'ffffff', 7)
    stamp('curb', .12, 0, 1)
    save('Strike')
