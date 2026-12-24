"""Draws the decals of all five cars. Plain Python with Pillow and the game's own font. The PNGs are committed, so it is only needed for new art."""
import os, math, random
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)); O = H + '/maps/'; os.makedirs(O, exist_ok=True); FONT = H + '/../../screens/fonts/BowlbyOne-Regular.ttf'; SS = 2


def new(w, h, bg=(0, 0, 0, 0)): im = Image.new('RGBA', (w * SS, h * SS), bg); return im, ImageDraw.Draw(im)
def S(p): return [(x * SS, y * SS) for x, y in p]
def save(im, n): im.resize((im.width // SS, im.height // SS), Image.LANCZOS).save(O + n + '.png')


def word(s, c, stroke=0, sc=None):
    f = ImageFont.truetype(FONT, 400); l, t, r, b = f.getbbox(s, stroke_width=stroke); q = Image.new('RGBA', (int(r - l + 8), int(b - t + 8))); ImageDraw.Draw(q).text((4 - l, 4 - t), s, c, f, stroke_width=stroke, stroke_fill=sc); return q


def fit(im, box, s, c, stroke=0, sc=None, turn=0):
    q = word(s, c, stroke, sc); x0, y0, x1, y1 = [int(a * SS) for a in box]; q = q.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    if turn: w, h = q.size; q = q.rotate(turn, Image.BICUBIC, True); x0 -= (q.width - w) // 2; y0 -= (q.height - h) // 2
    im.alpha_composite(q, (max(0, x0), max(0, y0)))


def star(d, x, y, r, c, n=5, k=.45, a0=0): d.polygon(S([(x + math.sin(a0 + math.pi * i / n) * r * (k if i % 2 else 1), y - math.cos(a0 + math.pi * i / n) * r * (k if i % 2 else 1)) for i in range(2 * n)]), c)


# ---- snow cat
im, d = new(1024, 220); fit(im, (20, 20, 1004, 200), 'SNOW CAT', '#ffffff', 26, '#0d2f63'); save(im, 'snow-cat')
im, d = new(1024, 44, '#ffc21c')
for i in range(-2, 24): d.polygon(S([(i * 48, 44), (i * 48 + 24, 44), (i * 48 + 50, 0), (i * 48 + 26, 0)]), '#1c1420')
save(im, 'snow-cat-hazard')
im, d = new(512, 256, '#fff0d6'); d.rounded_rectangle(S([(10, 10), (502, 246)]), 40, None, '#1f7fd6', 20); fit(im, (50, 50, 462, 150), 'MEOW 9', '#1c1420'); fit(im, (70, 172, 442, 214), 'LIVES LEFT: 8', '#d8203e'); save(im, 'meow')

# ---- popcorn harvester
im, d = new(512, 512); d.ellipse(S([(16, 16), (496, 496)]), '#d8232f'); d.ellipse(S([(40, 40), (472, 472)]), '#fff6e4'); fit(im, (74, 130, 438, 300), 'POP', '#d8232f', 14, '#ffb81c'); fit(im, (84, 312, 428, 390), 'CORN?', '#1c1420'); save(im, 'pop')
im, d = new(1024, 104); fit(im, (20, 12, 1004, 92), 'FRESHLY RUN OVER', '#1c1420'); save(im, 'fresh')

# ---- runaway piano
im, d = new(1024, 130); fit(im, (20, 14, 1004, 116), 'RUNAWAY', '#ffc94a'); save(im, 'runaway')
im, d = new(1024, 210); fit(im, (60, 40, 964, 130), 'DOWNHILL & SONS', '#f2b233'); fit(im, (330, 150, 694, 186), 'SINCE THIS MORNING', '#f2b233'); save(im, 'steinwoe')
im, d = new(1024, 280, '#c21237'); fit(im, (90, 50, 934, 180), 'ENCORE!', '#ffd873', 16, '#5c0719'); fit(im, (190, 206, 834, 246), 'NO BRAKES IN C MINOR', '#ffe9c0'); save(im, 'encore')
im, d = new(1024, 580, '#fffdf6')
for page in (0, 1):
    x0 = 40 + page * 502
    for row in range(3):
        y0 = 130 + row * 145
        for i in range(5): d.rectangle(S([(x0, y0 + i * 18), (x0 + 442, y0 + i * 18 + 4)]), '#17131d')
        r = random.Random(row + page * 7)
        for i in range(7):
            x, y = x0 + 60 + i * 56, y0 + 72 - 10 * i + r.randint(-14, 14); d.ellipse(S([(x - 15, y - 11), (x + 15, y + 11)]), '#17131d'); d.rectangle(S([(x + 10, y - 62), (x + 15, y)]), '#17131d')
fit(im, (150, 24, 874, 92), 'OH NO, A SLOPE', '#c21237'); save(im, 'sheet')

# ---- lost luggage
im, d = new(512, 256); d.rounded_rectangle(S([(6, 6), (506, 250)]), 26, '#d8232f'); d.rounded_rectangle(S([(20, 20), (492, 236)]), 18, None, '#ffffff', 10); fit(im, (46, 54, 466, 140), 'FRAGILE', '#ffffff'); fit(im, (86, 162, 426, 206), 'TOO LATE', '#ffe14a'); save(im, 'fragile')
im, d = new(512, 512); d.ellipse(S([(10, 10), (502, 502)]), '#ffffff'); d.ellipse(S([(30, 30), (482, 482)]), '#22b8d6'); d.ellipse(S([(300, 90), (410, 200)]), '#ffd53a'); d.polygon(S([(60, 400), (452, 400), (420, 440), (256, 482), (92, 440)]), '#f3d79a'); d.line(S([(210, 410), (230, 300), (262, 210)]), '#8a5326', 60)
for a in range(-150, 40, 38): d.polygon(S([(262, 210), (262 + 130 * math.cos(math.radians(a)), 210 + 118 * math.sin(math.radians(a)) + 20), (262 + 60 * math.cos(math.radians(a + 22)), 210 + 60 * math.sin(math.radians(a + 22)))]), '#1d9a4e')
fit(im, (110, 412, 402, 456), 'SUNBREAK', '#d8232f'); save(im, 'palm')
im, d = new(512, 280); d.rounded_rectangle(S([(6, 6), (506, 274)]), 30, '#1d3f9e'); d.polygon(S([(40, 190), (150, 150), (110, 70), (150, 70), (220, 130), (330, 96), (366, 112), (226, 196), (200, 250), (172, 250), (170, 206), (70, 226)]), '#ffffff'); fit(im, (250, 170, 484, 246), 'OOPS AIR', '#ffcf1f'); fit(im, (330, 34, 480, 80), 'EST. LATE', '#8fd0ff'); save(im, 'oops')
im, d = new(400, 480, '#ffffff'); d.rectangle(S([(12, 12), (388, 468)]), None, '#17131d', 16)
for x in (130, 270): d.polygon(S([(x, 60), (x + 62, 150), (x + 24, 150), (x + 24, 290), (x - 24, 290), (x - 24, 150), (x - 62, 150)]), '#17131d')
fit(im, (50, 340, 350, 430), 'THIS WAY UP', '#d8232f'); im = im.rotate(180); save(im, 'upside')
im, d = new(512, 512); d.ellipse(S([(10, 10), (502, 502)]), '#ffffff'); d.ellipse(S([(30, 30), (482, 482)]), '#251a4e'); d.ellipse(S([(120, 90), (392, 362)]), '#ffe27a')
for x, y, r in ((190, 170, 32), (300, 210, 42), (220, 290, 26), (320, 130, 20)): d.ellipse(S([(x - r, y - r), (x + r, y + r)]), '#e8b93c')
fit(im, (90, 384, 422, 440), 'I SAW CHEESE', '#ffffff'); save(im, 'moon')
im, d = new(1024, 540); fit(im, (40, 40, 984, 330), 'LOST', '#1d3f9e', 22, '#ffffff'); fit(im, (70, 380, 954, 490), 'IF FOUND, KEEP DRIVING', '#d8232f'); save(im, 'lost')
im, d = new(512, 256); d.rounded_rectangle(S([(6, 6), (506, 250)]), 20, '#ff7a2e'); fit(im, (40, 40, 472, 150), 'HEAVY', '#17131d'); fit(im, (60, 178, 452, 222), '23 KG. MAYBE 700', '#ffffff'); save(im, 'heavy')
im, d = new(512, 300)
for i in range(6):
    for j in range(4):
        x, y = 50 + i * 86 + (j % 2) * 40, 45 + j * 76; r = 13; d.ellipse(S([(x - 2 * r, y - 1.6 * r), (x, y + .4 * r)]), '#ff2f63'); d.ellipse(S([(x, y - 1.6 * r), (x + 2 * r, y + .4 * r)]), '#ff2f63'); d.polygon(S([(x - 1.9 * r, y - .1 * r), (x + 1.9 * r, y - .1 * r), (x, y + 2 * r)]), '#ff2f63')
save(im, 'hearts')
im, d = new(360, 500, '#fff8e4'); d.rectangle(S([(0, 0), (360, 120)]), '#d8232f'); fit(im, (30, 28, 330, 96), 'LOST', '#ffffff'); fit(im, (30, 150, 330, 230), 'SINCE', '#17131d'); fit(im, (30, 246, 330, 366), '1987', '#17131d')
x = 34; r = random.Random(4)
while x < 320: w = r.choice((5, 8, 12)); d.rectangle(S([(x, 392), (x + w, 472)]), '#17131d'); x += w + r.choice((5, 8))
save(im, 'tag')

# ---- flying saucer, all in the blue of old china
B = '#2446c8'; im, d = new(920, 560); d.ellipse(S([(270, 60), (650, 440)]), B); d.ellipse(S([(366, 30), (706, 370)]), (0, 0, 0, 0))
for x, y, r in ((520, 130, 46), (780, 200, 34), (150, 180, 40), (110, 380, 26), (820, 400, 30), (640, 330, 24)): star(d, x, y, r, B)
d.arc(S([(330, 200), (420, 270)]), 200, 350, B, 28); d.arc(S([(330, 280), (470, 400)]), 20, 130, '#fbfaff', 22); fit(im, (190, 462, 730, 530), 'TAKE ME TO YOUR TEA', B); save(im, 'moonface')
im, d = new(840, 500)
for x, y, r in ((90, 100, 36), (740, 90, 44), (640, 220, 22), (180, 260, 22), (420, 60, 28)): star(d, x, y, r, B)
d.ellipse(S([(560, 270), (780, 490)]), B); d.ellipse(S([(620, 250), (830, 460)]), (0, 0, 0, 0))
d.rounded_rectangle(S([(230, 190), (490, 330)]), 60, B); d.ellipse(S([(450, 130), (590, 240)]), B); d.polygon(S([(470, 150), (440, 110), (500, 130)]), B); d.polygon(S([(556, 142), (590, 104), (580, 160)]), B)
for a, b in (((260, 310), (180, 400)), ((300, 320), (240, 430)), ((430, 310), (520, 390)), ((470, 300), (580, 350))): d.line(S([a, b]), B, 60)
d.line(S([(240, 220), (170, 180), (150, 120)]), B, 22); d.ellipse(S([(290, 215), (350, 262)]), '#fbfaff'); d.ellipse(S([(390, 250), (440, 300)]), '#fbfaff'); d.ellipse(S([(520, 172), (538, 190)]), '#fbfaff'); save(im, 'cow')
im, d = new(300, 360, '#fff8e6'); d.rectangle(S([(14, 14), (286, 346)]), None, '#ff5fb0', 14); d.ellipse(S([(80, 50), (220, 190)]), '#ffd53a'); d.ellipse(S([(120, 36), (240, 160)]), '#fff8e6'); fit(im, (44, 208, 256, 262), 'MOON', B); fit(im, (44, 278, 256, 318), 'TEA', '#ff5fb0'); save(im, 'teatag')
