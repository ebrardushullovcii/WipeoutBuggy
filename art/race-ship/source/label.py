"""Writes the names on the picture from above and draws the heights below it: python source/label.py   after render.py map"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; sys.path[:0] = [str(HERE)]
from route import *
from PIL import Image, ImageDraw, ImageFont
im = Image.open(ROOT / 'work/shots/map.png').convert('RGB').resize((2240, 760)); W, H = im.size; TOP, STRIP = 0, 400                 # 2 pixels are a metre, see the camera in render.py
o = Image.new('RGB', (W, TOP + H + STRIP), '#17314a'); o.paste(im, (0, TOP)); d = ImageDraw.Draw(o); F = lambda s: ImageFont.truetype(str(ROOT / '../screens/fonts/BowlbyOne-Regular.ttf'), s)
P = lambda x, y: ((float(x) - 460) * 2 + W / 2, (-105 - float(y)) * 2 + H / 2 + TOP); cream = '#fff8e6'; coral, teal, navy, purple = '#c93d2c', '#0f7f8c', '#17314a', '#6b3f8f'
s = np.arange(0, L, 3.); d.line([P(*q) for q in zip(*line(s)[:2])], fill=navy, width=5)
for i in (0, 1): x, y, _ = short(i, np.arange(0, cutlen(i), 3.)); d.line([P(*q) for q in zip(x, y)], fill=teal, width=7)


def tag(p, word, small, dx, dy, c):
    x, y = P(*(p if isinstance(p, tuple) else line(p)[:2])); X, Y = x + dx, y + dy; big, tiny = F(23), F(15); w = max(d.textlength(word, big), d.textlength(small, tiny)) + 28; h = 62 if small else 38
    d.line([(x, y), (X, Y)], fill=cream, width=4); d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=c, outline=cream, width=3); d.rounded_rectangle([X - w / 2, Y - h / 2, X + w / 2, Y + h / 2], 10, fill=c, outline=cream, width=3)
    d.text((X, Y - (12 if small else 0)), word, cream, big, 'mm'); d.text((X, Y + 15), small, cream, tiny, 'mm')


half = lambda i: tuple(float(v) for v in short(i, cutlen(i) / 2)[:2])
tag(0., 'START', 'on the sun deck', 30, -115, navy); tag(half(0), 'ROOM SERVICE', 'shortcut, saves 36 m', 0, -120, teal); tag(J[0] + 8, 'JUMP 1 • BALLROOM', '16 m gap', 70, -115, coral); tag(bridges[0], 'DROP 1 • CHANDELIER', '', 250, -250, purple)
tag(half(1), 'ADJOINING ROOMS', 'shortcut, saves 36 m', 60, 100, teal); tag(J[1] + 9, 'JUMP 2 • STAIRWELL', '18 m gap', -60, 95, coral); tag(SLIDE[0] + 82, 'THE SLIDE', '15 m down', 170, 0, navy); tag(bridges[1], 'DROP 2 • LIFEBOAT', '', 90, -65, purple)
tag(J[2] + 8, 'JUMP 3 • HOLE IN THE SHIP', '16 m gap', -190, -88, coral); tag(bridges[2], 'DROP 3 • PARKED CAR', '', 0, 90, purple); tag(J[3] + 10, 'JUMP 4 • BOW DOOR', '20 m gap, onto the beach', 70, 110, coral); tag(L, 'FINISH', 'in the corn', -60, 110, navy)
# the heights along the road
X = lambda a: W * .055 + a / L * W * .9; top, bot = TOP + H + 100, TOP + H + STRIP - 50; Z = lambda z: bot - (z + 2) / 38 * (bot - top); a = np.arange(0, L, 1.); z = grade(a); gap = np.zeros(len(a), bool)
for p, *_, g in jumps: gap |= (a > p) & (a < p + g)
z = np.where(gap, -2., z); d.text((X(0), TOP + H + 32), 'HEIGHT ALONG THE ROAD', cream, F(20), 'lm')
for h in (0, 10, 20, 30): d.line([(X(0), Z(h)), (X(L), Z(h))], fill='#36546d', width=2); d.text((X(0) - 10, Z(h)), '%d m' % h, '#b9cad6', F(14), 'rm')
for a0, a1, c in ((0, SLIDE[0], '#8fa3b0'), (SLIDE[0], J[3], '#6d8494'), (J[3], L, '#b9ad6d')): q = (a >= a0 - 1) & (a <= a1); d.polygon([(X(a[q][0]), bot), *zip(X(a[q]), Z(z[q])), (X(a[q][-1]), bot)], fill=c)
for n, p in enumerate(J, 1): d.text((X(p), Z(float(grade(p))) - 24), 'JUMP %d' % n, cream, F(16), 'mm')
for p, w in ((SLIDE[0] + 82, 'SLIDE'), (J[3] - 125, 'CAR DECK'), (J[3] + 180, 'BEACH'), (L - 60, 'CORN')): d.text((X(p), bot - 18), w, navy, F(14), 'mm')
for v in range(0, 2001, 500): d.text((X(v), bot + 22), '%d m' % v, '#b9cad6', F(14), 'mm')
d.text((X(L), bot + 22), '%d m' % L, '#b9cad6', F(14), 'mm'); (ROOT / 'renders').mkdir(exist_ok=True); o.save(ROOT / 'renders/0-map.jpg', quality=88); print('renders/0-map.jpg')
