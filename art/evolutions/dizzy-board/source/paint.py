"""Paints the colour map and the roughness/metal map of Dizzy Board. Needs Pillow and NumPy: python paint.py

The drawing helpers, the swatch recipe and the eye come from super-weapons/source/paint.py, so the paint matches the other weapons.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SUPER = os.path.join(HERE, '..', '..', '..', 'super-weapons', 'source')
helpers = open(os.path.join(SUPER, 'paint.py'), encoding='utf8').read()
exec(helpers[:helpers.index("eye('eye')")].replace("canvas(n,'fffdf4',k=1.6)", "canvas(n,'fffdf4',k=2.4)"))
INK = '0b1b30'
eye('eye', r=100)

# ---- the other side of his eyes
canvas('spiral', 'fffdf4', k=2.4)
line([(160 + 128 * t * cos(t * 19), 160 + 128 * t * sin(t * 19)) for t in np.linspace(.02, 1, 240)], '0b5f66', 21)
stamp('spiral', .12, 0, .6)

# ---- an arm, 960 x 300 units: orange, then the stripes of the boomerang, coral at the tip
canvas('arm', 'ff8a1e', 'ffc436', k=3.2)
lean = 46
for x0, x1, c in ((470, 494, INK), (494, 590, '0f9d92'), (590, 690, 'fff4d8'), (690, 960 + lean, 'f8413a')):
    poly([(x0 + lean, 0), (x1 + lean, 0), (x1 - lean, 300), (x0 - lean, 300)], c)
line([(690 + lean, 0), (690 - lean, 300)], INK, 5); line([(590 + lean, 0), (590 - lean, 300)], INK, 5)
for x, y in ((330, 150), (395, 150)):                # speed lines, like on a propeller
    line([(x + 18, y - 62), (x - 18, y + 62)], 'fff4d8', 13)
poly(starpts(818, 150, 66), INK); poly(starpts(818, 150, 50), 'ffd63c')
r = random.Random(3)
for _ in range(60):
    x, y, l = r.uniform(0, 940), r.uniform(10, 290), r.uniform(6, 34)
    px = im.getpixel((min(W - 1, int(x * Z)), min(H - 1, int(y * Z)))); line([(x, y), (x + l, y + r.uniform(-1, 1))], mix(px, 'ffffff', .30), r.uniform(.6, 1.6))
stamp('arm', .26, 0, 3)

# ---- his face, 512 x 512 units. The boomerang's: slanted brows and a wide grin full of teeth. The eyes are real balls, so only their rims are painted
canvas('face', 'ff8a1e', 'ffc436', k=4)
ell(256, 256, 300, 300, 'ffa52a')
for k in range(60):
    t = 1 - k / 60; ell(256, 236 + 20 * t, 256 * t, 256 * t, mix('f58a18', 'ffc23a', (k / 60) ** .7))
M = bez((66, 262), (150, 306), (362, 306), (446, 262)) + bez((446, 262), (420, 452), (92, 452), (66, 262))
poly(M, '3a0a1c')
poly(bez((92, 284), (160, 316), (352, 316), (420, 284)) + bez((420, 284), (392, 432), (120, 432), (92, 284)), '8a1530')
up, low = bez((66, 262), (150, 306), (362, 306), (446, 262), n=97), bez((446, 262), (420, 452), (92, 452), (66, 262), n=97)
for i in range(8):
    a, b = up[6 + i * 11], up[6 + (i + 1) * 11]; poly([a, b, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 48 - abs(i - 3.5) * 5)], 'fffdf0')
for i in range(7):
    a, b = low[20 + i * 8], low[20 + (i + 1) * 8]; poly([a, b, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 36 + abs(i - 3) * 4)], 'fffdf0')
line(M + [M[0]], INK, 13)
for s in (-1, 1):
    ell(256 + s * 88, 178, 84, 88, INK)
stamp('face', .24, 0, 2.2)
os.makedirs(HERE + '/maps', exist_ok=True)
for sheet, name in ((atlas, '_Paint'), (orm, '_ORM')):
    sheet.resize((2048, 2048), Image.LANCZOS).save(HERE + '/maps/' + MAPS + name + '.png')
print('OUT painted', MAPS)
