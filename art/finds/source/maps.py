"""Paints the signs, cards and fields into maps/. Uses the game's own fonts from screens/fonts and our own icons. Needs Pillow. python maps.py"""
import os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); A = os.path.dirname(os.path.dirname(H)); O = H + '/maps/'; SS = 2
NAVY, RED, CREAM, GOLD, TEAL, INK, GREEN, WHITE = '#17335a', '#e23a2e', '#fff0cf', '#e0a020', '#12a7b5', '#14182a', '#3da34d', '#ffffff'
def font(k, s): return ImageFont.truetype(A + '/screens/fonts/' + {'sign': 'BowlbyOne-Regular.ttf', 'road': 'BarlowSemiCondensed-ExtraBold.ttf', 'thin': 'BarlowSemiCondensed-SemiBold.ttf'}[k], round(s * SS))
class Pic:
    def __init__(s, w, h, bg=None): s.w, s.h = w, h; s.im = Image.new('RGBA', (w * SS, h * SS), bg or (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im)
    def text(s, t, x, y, size, c=NAVY, f='sign', turn=0, wide=None):
        F = font(f, size)
        while wide and s.d.textlength(t, font=F) > wide * SS: size *= .96; F = font(f, size)
        if not turn: s.d.text((x * SS, y * SS), t, fill=c, font=F, anchor='mm'); return
        q = Image.new('RGBA', s.im.size); ImageDraw.Draw(q).text((x * SS, y * SS), t, fill=c, font=F, anchor='mm'); s.im.alpha_composite(q.rotate(turn, center=(x * SS, y * SS), resample=Image.BICUBIC)); s.d = ImageDraw.Draw(s.im)
    def box(s, a, b, c, d, col, w=0, r=0): s.d.rounded_rectangle([q * SS for q in (a, b, c, d)], r * SS, None if w else col, col if w else None, max(1, int(w * SS)))
    def oval(s, x, y, a, b, col, w=0): s.d.ellipse([q * SS for q in (x - a, y - b, x + a, y + b)], None if w else col, col if w else None, max(1, int(w * SS)))
    def poly(s, p, col): s.d.polygon([(x * SS, y * SS) for x, y in p], col)
    def line(s, p, col, w): s.d.line([(x * SS, y * SS) for x, y in p], col, int(w * SS), joint='curve'); [s.d.ellipse([(x - w / 2) * SS, (y - w / 2) * SS, (x + w / 2) * SS, (y + w / 2) * SS], col) for x, y in (p[0], p[-1])]
    def icon(s, path, x, y, size): i = Image.open(A + '/' + path).convert('RGBA'); i = i.crop(i.getbbox()); i.thumbnail((size * SS, size * SS), Image.LANCZOS); s.im.alpha_composite(i, (int(x * SS - i.width / 2), int(y * SS - i.height / 2))); s.d = ImageDraw.Draw(s.im)
    def save(s, n, outline=0):
        im = s.im
        if outline: a = im.getchannel('A').filter(ImageFilter.MaxFilter(outline * SS * 2 // 2 * 2 + 1)); q = Image.new('RGBA', im.size, NAVY); q.putalpha(a); q.alpha_composite(im); im = q
        im.resize((s.w, s.h), Image.LANCZOS).save(O + n + '.png', optimize=True)


def signs():
    p = Pic(512, 322); p.box(12, 12, 500, 310, GOLD, 10, 26); p.text('PRICELESS', 256, 128, 92, RED, wide=440); p.text('do not touch', 256, 232, 62, NAVY, 'road'); p.save('tag')
    p = Pic(768, 440); p.box(14, 14, 754, 426, GOLD, 12, 24); p.text('LOOK.', 384, 120, 110, NAVY); p.text("DON'T TOUCH.", 384, 250, 96, RED, wide=670); p.text('Yes, you.', 384, 360, 58, NAVY, 'road'); p.save('nest')
    p = Pic(768, 334); p.box(14, 14, 754, 320, GOLD, 12, 24); p.text('RESERVED', 384, 130, 128, RED, wide=670); p.text('for one duck', 384, 242, 74, NAVY, 'road'); p.save('pond')
    p = Pic(640, 336); p.text('GONE', 320, 112, 128, TEAL); p.text('FISHING', 320, 232, 118, TEAL, wide=570); p.save('gone')
    p = Pic(640, 336); p.text('TOO', 320, 106, 138, RED); p.text('SMALL', 320, 234, 146, RED, wide=590); p.save('small')
    p = Pic(680, 128)
    for i in range(16): x = 25 + 42 * i; p.line([(x, 6), (x, 62 if i % 5 == 0 else 40)], INK, 5); i % 5 == 0 and p.text(str(i), min(655, max(26, x + (16 if i == 0 else -16 if i == 15 else 0))), 94, 46, INK, 'road')
    p.save('ruler')
    p = Pic(2048, 288); p.text('WHEEL OF MISFORTUNE', 1024, 146, 168, RED, wide=1840); [p.oval(x, 144, 26, 26, GOLD) for x in (56, 1992)]; p.save('name')
    for i in range(1, 6): p = Pic(384, 384); p.box(14, 14, 370, 370, NAVY, 14, 40); p.text(str(i), 192, 196, 260, (RED, '#ea6a14', NAVY, GREEN, TEAL)[i - 1]); p.save('n%d' % i)
    p = Pic(2048, 434); p.text('THE JURY', 1024, 158, 210, NAVY); p.text('is always right. And always laughing.', 1024, 336, 104, RED, 'road', wide=1840); p.save('jury')
    for i, (t, c) in enumerate((('1', RED), ('-7', RED), ('LOL', NAVY))): p = Pic(512, 586); p.box(18, 18, 494, 568, c, 14, 40); p.text(t, 256, 300, 300, c, wide=400); p.save('score%d' % (i + 1))
    p = Pic(2048, 540); p.box(26, 26, 2022, 514, RED, 22, 60); p.text('LEAP OF SHAME', 1024, 272, 260, RED, wide=1820); p.save('leap')
    p = Pic(1536, 286); p.text('5 HOOPS. 1 JUMP. 0 EXCUSES.', 768, 146, 120, NAVY, 'road', wide=1400); p.save('leap2')
    p = Pic(1024, 284); p.text('SPLASH MARKET', 512, 104, 112, RED, wide=930); p.text('please return carts. Please.', 512, 212, 64, NAVY, 'road', wide=900); p.save('market')
    p = Pic(768, 538); p.box(0, 0, 768, 150, RED); p.text('MEGA SALE!', 384, 78, 104, WHITE, wide=700); p.text('SAND', 250, 262, 128, NAVY); p.text('now with 20% more sand', 384, 366, 58, NAVY, 'road', wide=690); p.poly([(600 + (92 if i % 2 else 66) * math.cos(i * math.pi / 12), 250 + (92 if i % 2 else 66) * math.sin(i * math.pi / 12)) for i in range(24)], '#ffc21f'); p.text('99', 600, 252, 74, RED); p.text('Only at Splash Market', 384, 470, 48, RED, 'road'); p.save('flyer')
    r = random.Random(5); p = Pic(128, 2048); W = ('SPLASH MARKET', '-' * 14, 'LEEK', 'BAGUETTE', 'MILK', 'MELON', 'SAND', 'SAND', 'MORE SAND', 'DUCK', 'DUCK', 'DUCK', 'LAMP POST', 'BRICKS', 'WHEEL', 'WHEEL', 'WHEEL', 'NO WHEEL', '-' * 14)
    for i in range(82): t = W[i % len(W)]; F = font('road', 12); y = 16 + i * 24.6; p.d.text((8 * SS, y * SS), t, fill=NAVY, font=F, anchor='lm'); '-' in t or t.startswith('SPLASH') or p.d.text((120 * SS, y * SS), '%d.%02d' % (r.randint(0, 99), r.randint(0, 99)), fill=NAVY, font=F, anchor='rm')
    p.save('receipt')


def fields():
    ring = lambda p, c: (p.oval(192, 192, 186, 186, c, 13), None)
    good = {'double-jump': 'weapons-and-items/icons/air-time.png', 'magnet': 'icons/magnet.png', 'lucky': 'icons/lucky.png', 'armor': 'icons/armor.png', 'repair': 'icons/repair.png', 'boost': 'weapons-and-items/icons/speed-is-power.png'}
    for n, f in good.items(): p = Pic(384, 384); ring(p, GREEN); p.icon(f, 192, 192, 268); p.save('field-' + n)
    for n, f in {'banana': 'weapons-and-items/icons/banana-board.png', 'gulls': 'weapons-and-items/icons/seagull-thief.png'}.items(): p = Pic(384, 384); ring(p, RED); p.icon(f, 192, 192, 262); p.save('field-' + n)
    def bad(n, draw): q = Pic(384, 384); draw(q); a = q.im.getchannel('A').filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.MaxFilter(13)); b = Image.new('RGBA', q.im.size, NAVY); b.putalpha(a); b.alpha_composite(q.im); p = Pic(384, 384); ring(p, RED); p.im.alpha_composite(b); p.save('field-' + n)
    def square(p):
        r = lambda s, t: [(192 + s * math.cos(t + math.pi / 4 + i * math.pi / 2), 192 + s * math.sin(t + math.pi / 4 + i * math.pi / 2)) for i in range(4)]; p.poly(r(138, .26), '#2b2e3a'); p.poly(r(88, .26), '#ff7a22'); p.oval(192, 192, 24, 24, '#dfe7ea')
        for i in range(4): a = .26 + i * math.pi / 2; p.line([(192 + 74 * math.cos(a), 192 + 74 * math.sin(a)), (192 + 30 * math.cos(a), 192 + 30 * math.sin(a))], '#fff0cf', 14)
    def hiccup(p):
        p.poly([(70, 120), (300, 84), (322, 214), (190, 236), (150, 306), (142, 244), (90, 250)], WHITE); p.text('HIC!', 196, 164, 82, RED, turn=9)
        for x, y, k in ((262, 272, 30), (312, 246, 18), (232, 318, 16)): p.oval(x, y, k, k, '#7fd6f2'); p.oval(x - k * .3, y - k * .3, k * .25, k * .25, WHITE)
    def tons(p): p.poly([(112, 128), (272, 128), (322, 306), (62, 306)], '#3b4254'); p.oval(192, 104, 44, 40, '#3b4254', 20); p.text('10', 192, 200, 96, '#fff0cf'); p.text('TONS', 192, 270, 52, '#ffc21f')
    def mirror(p):
        for y, s, c in ((140, 1, '#ff7a22'), (244, -1, '#12a7b5')): q = lambda x: 192 + s * (x - 192); p.poly([(q(78), y - 24), (q(218), y - 24), (q(218), y - 58), (q(312), y), (q(218), y + 58), (q(218), y + 24), (q(78), y + 24)], c)
    bad('square-wheels', square); bad('hiccups', hiccup); bad('ten-tons', tons); bad('mirrored', mirror)


if __name__ == '__main__':
    os.makedirs(O, exist_ok=True); signs(); fields(); fs = sorted(f for f in os.listdir(O) if f.endswith('.png')); os.makedirs(H + '/../work', exist_ok=True); m = Image.new('RGB', (1600, 1000), '#6f8fa8')
    x = y = 4; row = 0
    for f in fs:
        i = Image.open(O + f).convert('RGBA'); i.thumbnail((300, 150))
        if x + i.width > 1596: x = 4; y += row + 6; row = 0
        b = Image.new('RGBA', i.size, CREAM); b.alpha_composite(i); m.paste(b.convert('RGB'), (x, y)); x += i.width + 6; row = max(row, i.height)
    m.save(H + '/../work/maps.png'); print(len(fs), 'maps')
