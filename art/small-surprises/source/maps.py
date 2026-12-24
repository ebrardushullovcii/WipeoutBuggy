"""Paints everything that has writing or a picture on it. python maps.py [name ...]   ->   maps/   Needs Pillow."""
import math, os, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'maps'); FONT = os.path.join(HERE, '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf'); os.makedirs(OUT, exist_ok=True)
def font(px): return ImageFont.truetype(FONT, px)
def text(d, x, y, t, px, col, w=None):
    """In the middle of x, y, as big as px, or smaller when it would be wider than w."""
    while w and d.textlength(t, font=font(px)) > w: px -= 1
    d.text((x, y), t, font=font(px), fill=col, anchor='mm'); return px
def new(w, h, col): im = Image.new('RGB', (w, h), col); return im, ImageDraw.Draw(im)
def fridge(): im, d = new(400, 300, '#ffe98a'); text(d, 200, 78, 'EAT ME', 74, '#17335a', 360); text(d, 200, 158, 'FIRST', 74, '#17335a', 360); text(d, 200, 240, '14 YEARS AGO', 34, '#e2402f', 340); return im
def phone(): im, d = new(1160, 260, '#fff3da'); text(d, 580, 128, 'TELEPHONE', 160, '#c81f1c', 1060); return im
def beans(): im, d = new(360, 288, '#ff7a22'); d.rectangle((0, 190, 360, 288), fill='#fff3da'); text(d, 180, 96, 'BEANS', 92, '#fff8ea', 320); text(d, 180, 240, 'MOSTLY', 54, '#17335a', 300); return im
def query(): im, d = new(256, 256, '#ef4236'); text(d, 128, 128, '?', 210, '#17335a'); text(d, 124, 124, '?', 196, '#fff8ea'); return im
def menu():
    im, d = new(720, 520, '#fff3da'); d.rounded_rectangle((14, 14, 706, 506), 40, outline='#17335a', width=16); text(d, 360, 120, 'LUNCH BREAK', 90, '#c81f1c', 620); text(d, 360, 275, '8 SECONDS', 120, '#17335a', 620); text(d, 360, 420, 'CHEW FASTER', 70, '#17335a', 560); return im
def horn():
    im, d = new(512, 512, '#c89a5e'); r = random.Random(2)
    for _ in range(26): x, y = r.uniform(0, 512), r.uniform(0, 512); d.line((x, y, x + r.uniform(-120, 120), y + r.uniform(-60, 60)), fill=r.choice(('#b98a4e', '#d6aa70')), width=5)
    im = im.filter(ImageFilter.GaussianBlur(1.5)); d = ImageDraw.Draw(im); text(d, 256, 215, 'LUNCH', 150, '#7a3d16', 470); text(d, 256, 340, 'DO NOT HONK', 60, '#7a3d16', 440); return im
def helmet():
    im, d = new(900, 640, '#ffc21f'); d.rounded_rectangle((16, 16, 884, 624), 44, outline='#17335a', width=20); text(d, 450, 165, 'NO HELMET,', 150, '#17335a', 790); text(d, 450, 335, 'NO ATTACK', 150, '#c81f1c', 790); text(d, 450, 500, 'QUEUE HERE', 84, '#17335a', 700); return im
def list_():
    im, d = new(512, 640, '#fffaf0'); text(d, 256, 62, 'INSPECTION', 74, '#17335a', 440)
    for i, (t, ok) in enumerate((('HELMET', 0), ('SURFBOARD', 1), ('SUNBURN', 1), ('MANNERS', 0), ('SNACKS', 1))):
        y = 160 + i * 94; d.rectangle((44, y - 28, 100, y + 28), outline='#17335a', width=8); d.text((130, y), t, font=font(50), fill='#17335a', anchor='lm')
        if ok: d.line((52, y, 70, y + 22, 108, y - 34), fill='#3da34d', width=15, joint='curve')
        else: d.line((52, y - 22, 94, y + 22), fill='#e2402f', width=14); d.line((94, y - 22, 52, y + 22), fill='#e2402f', width=14)
    return im
def free():
    im, d = new(1400, 420, '#12a7b5'); d.rounded_rectangle((16, 16, 1384, 404), 60, outline='#ffc21f', width=20); text(d, 700, 140, 'FREE', 190, '#ffc21f', 1200); text(d, 700, 305, 'EVERYTHING', 170, '#fff8ea', 1260); return im
def nest():
    """The whole nest from above, 21.6 m across: straw that somebody wove in a hurry."""
    n = 1720; im, d = new(n, n, '#a8743c'); r = random.Random(5); c = n / 2; cols = ('#d9a14e', '#e8bd6c', '#c98f45', '#b57a3a', '#8a5a32', '#f0cd85', '#6f4727')
    for i in range(7600):
        q = c * r.random() ** .55 * 1.02; a = r.uniform(0, 6.283); L = r.uniform(50, 155) / max(q, 80); w = r.randint(5, 12); sl = r.uniform(-34, 34) + (60 if i % 9 == 0 else 0) * r.choice((-1, 1)); P = [(c + (q + sl * t) * math.cos(a + L * t), c + (q + sl * t) * math.sin(a + L * t)) for t in (-.5, -.25, 0, .25, .5)]; d.line([(x + 2, y + 4) for x, y in P], fill='#5f3b22', width=w + 3, joint='curve'); d.line(P, fill=r.choice(cols[:6] if i % 5 else cols[4:]), width=w, joint='curve')
    return im
ALL = [f for n, f in list(globals().items()) if callable(f) and n in ('fridge', 'phone', 'beans', 'query', 'free', 'helmet', 'list_', 'bib', 'menu', 'horn', 'nest', 'wrap')]
if __name__ == '__main__':
    for f in ALL:
        if len(sys.argv) < 2 or f.__name__ in sys.argv[1:]: f().save(os.path.join(OUT, f.__name__.strip('_') + '.png'), optimize=True); print('RESULT', f.__name__)
