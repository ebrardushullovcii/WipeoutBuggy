"""Writes the names on the picture from above and draws the heights below it: python source/label.py renders/map.jpg renders/plan.jpg"""
import sys; sys.path[:0] = ['source']
from route import *
from PIL import Image, ImageDraw, ImageFont
im = Image.open(sys.argv[1]).convert('RGB'); W, H = im.size; k = W / 760; low = 330; o = Image.new('RGB', (W, H + low), '#2c3338'); o.paste(im); d = ImageDraw.Draw(o)
def F(n): return ImageFont.truetype('../screens/fonts/BowlbyOne-Regular.ttf', n)
def P(x, y): return (float(x) - 176) * k + W / 2, (92 - float(y)) * k + H / 2


def tag(x, y, lines, dx, dy, c):
    a, b = P(x, y); X, Y = a + dx, b + dy; w = max([d.textlength(lines[0], F(21))] + [d.textlength(t, F(14)) for t in lines[1:]]) + 26; h = 36 + 20 * len(lines[1:]); d.line([(a, b), (X, Y)], fill='white', width=3); d.ellipse([a - 7, b - 7, a + 7, b + 7], fill=c, outline='white', width=2); d.rounded_rectangle([X - w / 2, Y - h / 2, X + w / 2, Y + h / 2], 9, fill=c, outline='white', width=2); y_ = Y - h / 2 + 18; d.text((X, y_), lines[0], 'white', F(21), 'mm')
    for t in lines[1:]: y_ += 22; d.text((X, y_), t, 'white', F(14), 'mm')


def arrow(a, u=0.): x, y, _ = cross(a, u); t = float(line(a)[2]); p = [(5, 0), (-3, 3.6), (-1, 0), (-3, -3.6)]; d.polygon([P(x + m * cos(t) - n * sin(t), y + m * sin(t) + n * cos(t)) for m, n in p], fill='#2c3338')


for a in [*np.arange(70, LAP0 + LAP - 20, 75.), *np.arange(FORK + 45, L, 60.)]: arrow(a)
at_ = lambda a: tuple(float(v) for v in line(a)[:2]); GRAY, WARM, BLUE, HAY = '#4b5358', '#b8622a', '#1f7a78', '#8a7422'
tag(*at_(0), ['START', 'from the corn field'], -30, 95, GRAY); tag(*[float(v) for v in short(0, 81)[:2]], ['STRAIGHT THROUGH', 'shortcut, saves %.0f m' % (cuts[0][1] - cuts[0][0] - cutlen(0))], 0, -80, BLUE); tag(*[float(v) for v in short(1, 81)[:2]], ['OVER THE BARN', 'shortcut, saves %.0f m' % (cuts[1][1] - cuts[1][0] - cutlen(1))], -150, 100, BLUE)
tag(*at_(J[0]), ['THE TRACTOR', '18 m gap, both laps'], 60, 130, WARM); tag(*at_(J[1]), ['THE HAY DITCH', '16 m gap'], -170, 30, WARM); tag(*at_(J[3]), ['OVER THE FENCE', '22 m gap'], -10, 120, WARM); tag(*at_(LAP0 + SPLIT), ['LAP 1 LEFT, LAP 2 STRAIGHT ON'], 60, -95, GRAY); tag(*at_(L), ['FINISH', 'the airport is next'], -40, -95, GRAY)
for j, b in enumerate(bridges, 1): tag(*at_(b), ['HAY DROP %d' % j], *[(30, 85), (-140, 0), (-30, 90)][j - 1], HAY)
X = lambda a: 90 + a / L * (W - 150); Y = lambda z: H + low - 55 - (z - 10) * 13; a = np.arange(0, L, 1.); z = grade(a)
for p, *_, gap in jumps: z = np.where((a > p) & (a < p + gap), grade(p + gap) - 1.5, z)
d.text((90, H + 28), 'HEIGHT ALONG THE ROAD, BOTH LAPS', 'white', F(18), 'lm')
for h in (10, 20): d.line([(90, Y(h)), (W - 60, Y(h))], fill='#59636a', width=2); d.text((80, Y(h)), '%d m' % h, '#c5ccd0', F(14), 'rm')
d.polygon([(X(0), Y(8))] + list(zip(X(a), Y(z))) + [(X(L), Y(8))], fill='#d8b48c')
for p, n in zip(J, jump_names): d.text((X(p), Y(float(grade(p)) + 1.6)), n.upper(), 'white', F(13), 'mm')
for p, t in ((LAP0, 'LAP 1'), (LAP0 + LAP, 'LAP 2'), (FORK, 'WAY OUT')): d.line([(X(p), H + 62), (X(p), Y(8))], fill='white', width=2); d.text((X(p) + 8, H + 66), t, 'white', F(15), 'lm')
for v in range(0, int(L), 400): d.text((X(v), H + low - 14), '%d m' % v, '#c5ccd0', F(13), 'mm')
o.save(sys.argv[2], quality=88)
