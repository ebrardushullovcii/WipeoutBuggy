"""Draws the decals. Plain Python with Pillow. The PNGs are committed, so this is only needed for new art. All lettering is the game's own font."""
import os, math, random
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); O = H + '/maps/'; FONT = H + '/../../screens/fonts/BowlbyOne-Regular.ttf'; SS = 2
RED, DEEP, CREAM, GOLD, NAVY, MINT = '#d3122e', '#7c0a20', '#fff0d2', '#ffb21f', '#14233b', '#58cfb0'


def new(w, h, bg=None): im = Image.new('RGBA', (w * SS, h * SS), bg or (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def S(p): return [(x * SS, y * SS) for x, y in p]
def save(im, n): im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(O + n + '.png')


def fit(im, box, s, c, stroke=0, sc=None, turn=0):
    """Text stretched to fill a box."""
    ft = ImageFont.truetype(FONT, 300); l, t, r, b = ft.getbbox(s, stroke_width=stroke * 3)
    q = Image.new('RGBA', (int(r - l + 8), int(b - t + 8)), (0, 0, 0, 0)); ImageDraw.Draw(q).text((4 - l, 4 - t), s, c, ft, stroke_width=stroke * 3, stroke_fill=sc)
    x0, y0, x1, y1 = [int(a * SS) for a in box]; q = q.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    if turn: q = q.rotate(turn, Image.BICUBIC, expand=True)
    im.alpha_composite(q, (int((x0 + x1 - q.width) / 2), int((y0 + y1 - q.height) / 2)))


def ring_text(im, s, r, c, size, start, up=True):
    ft = ImageFont.truetype(FONT, int(size * SS)); a = start; W = im.width / 2
    for ch in s:
        w = ft.getlength(ch); st = w / 2 / (r * SS); a += st if up else -st; q = Image.new('RGBA', (int(size * SS * 2),) * 2, (0, 0, 0, 0)); ImageDraw.Draw(q).text((q.width / 2, q.height / 2), ch, c, ft, anchor='mm')
        q = q.rotate(-math.degrees(a) + (0 if up else 180), Image.BICUBIC); im.alpha_composite(q, (int(W + r * SS * math.sin(a) - q.width / 2), int(W - r * SS * math.cos(a) - q.height / 2))); a += st if up else -st
def arc(s, r, size): return ImageFont.truetype(FONT, int(size * SS)).getlength(s) / (r * SS)


# the lightning bolt with the lucky number: cream with a gold shadow. The left side is the mirror image, with its own 7
BOLT = [(20, 150), (330, 40), (300, 112), (560, 20), (520, 98), (1000, 60), (650, 214), (690, 150), (400, 262), (440, 184)]
for n, flip in (('bolt_r', False), ('bolt_l', True)):
    im, d = new(1024, 300); P = [(1024 - x, y) if flip else (x, y) for x, y in BOLT]
    d.polygon(S([(x + 10, y + 16) for x, y in P]), GOLD); d.polygon(S(P), CREAM); save(im, n)
im, d = new(512, 512); d.ellipse(S([(10, 10), (502, 502)]), GOLD); d.ellipse(S([(30, 30), (482, 482)]), CREAM); d.ellipse(S([(52, 52), (460, 460)]), NAVY); d.ellipse(S([(66, 66), (446, 446)]), CREAM); fit(im, (150, 110, 372, 402), '7', RED, 5, DEEP); save(im, 'seven')
# the name on the rear deck, crooked on purpose: one letter has slipped
im, d = new(1400, 440); w = 238
for i, ch in enumerate('DODGY'):
    x = 70 + i * 254; dy, t = ((0, 2), (6, -3), (-4, 3), (44, -13), (2, 2))[i]; fit(im, (x + 12, 62 + dy, x + w + 12, 376 + dy), ch, GOLD, 7, GOLD, t); fit(im, (x, 48 + dy, x + w, 362 + dy), ch, CREAM, 7, NAVY, t)
save(im, 'dodgy')
im, d = new(800, 380, CREAM); d.rounded_rectangle(S([(16, 16), (784, 364)]), 40, None, NAVY, 14 * SS); fit(im, (70, 56, 730, 184), 'NOT MY', NAVY); fit(im, (70, 204, 730, 324), 'FAULT', RED); save(im, 'plate')
im, d = new(420, 300, NAVY); d.rounded_rectangle(S([(10, 10), (410, 290)]), 24, None, GOLD, 8 * SS); fit(im, (40, 34, 380, 98), 'INSERT', CREAM); fit(im, (40, 112, 380, 176), 'COIN', GOLD); fit(im, (40, 212, 380, 262), 'NO REFUNDS', CREAM); save(im, 'coin')
im, d = new(1024, 1024); a = 'DING DING'; n = arc(a, 392, 118); ring_text(im, a, 392, CREAM, 118, -n / 2); ring_text(im, a, 392, CREAM, 118, math.pi + n / 2, False); save(im, 'sidewall')
im, d = new(256, 256); d.ellipse(S([(4, 4), (252, 252)]), GOLD); d.ellipse(S([(20, 20), (236, 236)]), RED); d.polygon(S([(150, 40), (76, 140), (122, 140), (102, 216), (182, 108), (134, 108)]), CREAM); save(im, 'emblem')
# a ride ticket stuck under the headlight
im, d = new(300, 160, CREAM); d.rectangle(S([(8, 8), (292, 152)]), None, RED, 5 * SS); fit(im, (26, 24, 274, 78), 'ONE RIDE', RED); fit(im, (26, 96, 274, 136), 'USED 1994', NAVY); save(im, 'ticket')
# instruments: a bump counter that never was at zero, and a speed that is mostly hope
def dial(n, words, hand, marks=9):
    im, d = new(256, 256); d.ellipse(S([(2, 2), (254, 254)]), NAVY); d.ellipse(S([(14, 14), (242, 242)]), CREAM)
    for i in range(marks): a = math.radians(-130 + 260 * i / (marks - 1)); d.line(S([(128 + math.sin(a) * r, 128 - math.cos(a) * r) for r in (84, 104)]), RED if i > marks - 4 else NAVY, 7 * SS)
    fit(im, (70, 168, 186, 200), words, NAVY); a = math.radians(hand); d.line(S([(128 - math.sin(a) * 18, 128 + math.cos(a) * 18), (128 + math.sin(a) * 80, 128 - math.cos(a) * 80)]), RED, 10 * SS); d.ellipse(S([(114, 114), (142, 142)]), NAVY); save(im, n)
dial('gauge0', 'OUCH', 118); dial('gauge1', 'BUMPS', 96); dial('gauge2', 'VOLTS', 60); dial('gauge3', 'FUN', 128)
print('drawn')
