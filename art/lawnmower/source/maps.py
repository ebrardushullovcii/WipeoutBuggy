"""Draws the mower's decals: python maps.py. Pillow, and the game's own font. The PNGs are committed, so this is only needed for new art."""
import math, os, random
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); O = H + '/maps/'; os.makedirs(O, exist_ok=True); FONT = H + '/../../screens/fonts/BowlbyOne-Regular.ttf'
GREEN, DEEP, CREAM, CORAL, YEL, NAVY = '#6ea63a', '#2f6b32', '#fff0d2', '#ff5a3c', '#ffb21f', '#14233b'
SS = 2


def new(w, h, bg=None): im = Image.new('RGBA', (w * SS, h * SS), bg or (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def S(p): return [(x * SS, y * SS) for x, y in p]
def save(im, n): im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(O + n + '.png')


def fit(im, box, s, c, stroke=0, sc=None, turn=0):
    """Text stretched to fill a box."""
    ft = ImageFont.truetype(FONT, 300); l, t, r, b = ft.getbbox(s, stroke_width=stroke * 4); q = Image.new('RGBA', (int(r - l + 8), int(b - t + 8)), (0, 0, 0, 0)); ImageDraw.Draw(q).text((4 - l, 4 - t), s, c, ft, stroke_width=stroke * 4, stroke_fill=sc)
    x0, y0, x1, y1 = [int(a * SS) for a in box]; q = q.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    if turn: q = q.rotate(turn, Image.BICUBIC, expand=True)
    im.alpha_composite(q, ((x0 + x1 - q.width) // 2, (y0 + y1 - q.height) // 2))


def ring_text(im, s, r, c, size, mid):
    ft = ImageFont.truetype(FONT, int(size * SS)); W = im.width / 2; a = mid - ft.getlength(s) / (r * SS) / 2
    for ch in s:
        w = ft.getlength(ch); a += w / 2 / (r * SS); q = Image.new('RGBA', (int(size * SS * 2),) * 2, (0, 0, 0, 0)); ImageDraw.Draw(q).text((q.width / 2, q.height / 2), ch, c, ft, anchor='mm'); q = q.rotate(-math.degrees(a), Image.BICUBIC)
        x, y = W + r * SS * math.sin(a), W - r * SS * math.cos(a); im.alpha_composite(q, (int(x - q.width / 2), int(y - q.height / 2))); a += w / 2 / (r * SS)


def hood():
    # from above, 1.0 x 1.2 m, reads right for the player behind the car. A cream hood with a mown stripe either side
    im, d = new(1000, 1200); d.rectangle(S([(250, 0), (750, 1200)]), CREAM); d.rectangle(S([(196, 0), (226, 1200)]), CREAM); d.rectangle(S([(774, 0), (804, 1200)]), CREAM)
    fit(im, (290, 470, 710, 640), 'BUZZ', DEEP); fit(im, (290, 665, 710, 835), 'CUT', CORAL)
    rnd = random.Random(3)
    for x in range(286, 716, 13): h = rnd.uniform(14, 34); d.polygon(S([(x - 6, 890), (x + 7, 890), (x + rnd.uniform(-7, 9), 890 - h)]), DEEP)                 # a little unmown grass under the name
    d.rectangle(S([(280, 888), (720, 898)]), DEEP); save(im, 'hood')


def side():
    im, d = new(900, 260); fit(im, (20, 26, 880, 234), 'BUZZ CUT', CREAM, 5, DEEP); save(im, 'side')


def sign():
    # painted by hand on three planks, .74 x .46 m
    im, d = new(1110, 690); fit(im, (90, 88, 1020, 316), 'KEEP OFF', NAVY, turn=1.2); fit(im, (66, 372, 1044, 600), 'THE GRASS', NAVY, turn=-.8)
    rnd = random.Random(5)
    for x, y, l in ((230, 318, 34), (610, 316, 22), (420, 600, 30), (880, 600, 40)): d.rounded_rectangle(S([(x, y - 14), (x + 13, y + l)]), 6 * SS, NAVY)                        # paint that ran
    save(im, 'sign')


def mown():
    # lighter stripes on the rear fenders, like a lawn that was mown up and down
    im, d = new(520, 1300)
    for x in (30, 208, 386): d.rectangle(S([(x, 0), (x + 104, 1300)]), '#93c94f')
    save(im, 'mown')


def plate():
    im, d = new(600, 260); d.rounded_rectangle(S([(2, 2), (598, 258)]), 26 * SS, NAVY); d.rounded_rectangle(S([(12, 12), (588, 248)]), 20 * SS, CREAM); d.rectangle(S([(12, 34), (588, 74)]), DEEP)
    fit(im, (150, 42, 450, 67), 'LAWN & ORDER', CREAM); fit(im, (46, 96, 554, 226), 'MOW 4 ME', NAVY); save(im, 'plate')


def deck():
    # warning on the blade deck, .60 x .20 m
    im, d = new(900, 300); d.rounded_rectangle(S([(4, 4), (896, 296)]), 30 * SS, NAVY); d.rounded_rectangle(S([(16, 16), (884, 284)]), 22 * SS, YEL)
    fit(im, (300, 60, 850, 240), 'NO FEET', NAVY); cx, cy = 160, 150
    d.ellipse(S([(cx - 44, cy - 4), (cx + 44, cy + 92)]), NAVY); d.ellipse(S([(cx - 40, cy - 78), (cx + 46, cy + 40)]), NAVY)
    for k, (x, y, r) in enumerate(((-44, -84, 20), (-14, -100, 16), (14, -100, 15), (38, -88, 13), (56, -68, 11))): d.ellipse(S([(cx + x - r, cy + y - r), (cx + x + r, cy + y + r)]), NAVY)
    d.line(S([(cx - 92, cy + 92), (cx + 92, cy - 92)]), CORAL, 24 * SS); save(im, 'deck')


def sidewall(name, top, low):
    im, d = new(1000, 1000)
    for k in range(2): ring_text(im, top, 392, CREAM, 86, k * math.pi); ring_text(im, low, 392, YEL, 40, math.pi / 2 + k * math.pi)
    save(im, name)


def emblem():
    # the badge: a daisy with a mown stripe through its field
    im, d = new(512, 512); c = 256; disc = lambda r, col, x=c, y=c: d.ellipse(S([(x - r, y - r), (x + r, y + r)]), col); disc(252, NAVY); disc(236, CREAM); disc(216, GREEN)
    for x in (-150, 0, 150):
        h = math.sqrt(214 ** 2 - max(0, abs(x) + 30) ** 2) if x else 210; d.rectangle(S([(c + x - 30, c - h), (c + x + 30, c + h)]), '#8cc152')
    for k in range(10): a = math.tau * k / 10; disc(46, CREAM, c + math.sin(a) * 104, c - math.cos(a) * 104)
    disc(74, YEL); disc(52, '#ff9a1f'); save(im, 'emblem')


def gauges():
    for i, (lab, a) in enumerate((('GRASS', 128), ('MOOD', -112), ('TOES', 96))):
        im, d = new(256, 256); c = 128; d.ellipse(S([(8, 8), (248, 248)]), CREAM); d.ellipse(S([(20, 20), (236, 236)]), NAVY)
        for k in range(11):
            t = math.radians(-130 + 26 * k); r0 = 78 if k % 2 else 68; d.line(S([(c + math.sin(t) * r0, c - math.cos(t) * r0), (c + math.sin(t) * 98, c - math.cos(t) * 98)]), CORAL if k > 7 else CREAM, 7 * SS)
        t = math.radians(a); d.line(S([(c, c), (c + math.sin(t) * 82, c - math.cos(t) * 82)]), YEL, 12 * SS); d.ellipse(S([(c - 16, c - 16), (c + 16, c + 16)]), YEL); fit(im, (74, 176, 182, 206), lab, CREAM); save(im, 'gauge%d' % i)


if __name__ == '__main__': hood(); side(); sign(); plate(); mown(); deck(); sidewall('tire_r', 'LAWN ORDER', 'KEEP ROLLING'); sidewall('tire_f', 'TRIMMER', 'TICKLES'); emblem(); gauges()
