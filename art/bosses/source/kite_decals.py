"""Flat artwork for the kite captain: the manta's face, the portrait on its back, hearts, mirror, buckle, eyes. Pillow only."""
import os, math; from PIL import Image, ImageDraw, ImageFilter
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps'); K = 2
NAVY, CREAM, PINK, GOLD, TAN, DARK, TEAL, WHITE, CORAL = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,) for h in ('151d38', 'fff0d2', 'ff2388', 'ffbf2e', 'e08a4e', '4a1024', '12a5a8', 'fffaf0', 'ff5a4a')]
def new(w, h): im = Image.new('RGBA', (w * K, h * K), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def save(im, n): im.resize((im.width // K, im.height // K), Image.LANCZOS).save(os.path.join(M, n + '.png'))
S = lambda p: [(x * K, y * K) for x, y in p]
def bez(*p, n=24):
    o = []
    for i in range(n + 1):
        t = i / n; q = list(p)
        while len(q) > 1: q = [(a[0] * (1 - t) + b[0] * t, a[1] * (1 - t) + b[1] * t) for a, b in zip(q, q[1:])]
        o.append(q[0])
    return o
def star(d, x, y, r, c, n=4, k=.3, a0=0): d.polygon(S([(x + r * (1 if i % 2 == 0 else k) * math.sin(math.pi * i / n + a0), y - r * (1 if i % 2 == 0 else k) * math.cos(math.pi * i / n + a0)) for i in range(2 * n)]), fill=c)
def ell(d, x, y, rx, ry, c, w=0, o=None): d.ellipse((*S([(x - rx, y - ry)])[0], *S([(x + rx, y + ry)])[0]), fill=c, outline=o, width=w * K)
# the manta's face on her belly: a bored diva with a beauty mark. 1024 x 768
im, d = new(1024, 768)
for x in (200, 824): ell(d, x, 330, 74, 46, (255, 120, 150, 255))
mouth = bez((290, 380), (512, 470), (734, 330)) + bez((734, 330), (690, 660), (400, 640), (290, 380)); d.polygon(S(mouth), fill=DARK); d.line(S(mouth + mouth[:1]), fill=NAVY, width=12 * K, joint='curve')
d.polygon(S(bez((312, 396), (512, 474), (716, 350)) + bez((700, 410), (520, 530), (330, 440))), fill=WHITE); ell(d, 505, 572, 84, 26, CORAL); ell(d, 770, 468, 15, 15, NAVY)
for s, x in ((-1, 430), (1, 594)): ell(d, x, 250, 17, 11, NAVY)
save(im, 'manta_face')
# portrait on her back, as seen from the building view: himself, winking. 1024 x 1024
im, d = new(1024, 1024); ell(d, 512, 530, 420, 440, GOLD); ell(d, 512, 530, 392, 412, TEAL)
for i in range(16): a = math.pi * i / 8; d.polygon(S([(512, 530), (512 + 392 * math.cos(a), 530 + 412 * math.sin(a)), (512 + 392 * math.cos(a + .2), 530 + 412 * math.sin(a + .2))]), fill=(40, 190, 190, 255))
d.polygon(S([(330, 420), (694, 420), (700, 660), (620, 800), (512, 850), (404, 800), (324, 660)]), fill=TAN); ell(d, 512, 800, 92, 70, TAN); d.line(S([(512, 800), (512, 836)]), fill=(150, 80, 40, 255), width=10 * K)
hair = bez((300, 520), (180, 300), (330, 90), (600, 110)) + bez((600, 110), (860, 90), (900, 360), (640, 390)) + bez((640, 390), (740, 420), (720, 500), (720, 540)) + [(690, 470), (560, 440), (420, 460), (330, 540)]; d.polygon(S(hair), fill=NAVY)
for a, b in ((0, 0), (40, 45), (80, 90)): d.line(S(bez((360 + a, 400 - b * .2), (330 + a, 200 + b * .6), (620, 170 + b), (740 - a * .5, 270 + b * .3))), fill=(90, 130, 210, 255), width=13 * K, joint='curve')
ell(d, 420, 565, 58, 52, WHITE); ell(d, 428, 568, 32, 36, TEAL); ell(d, 428, 568, 17, 20, NAVY); ell(d, 438, 556, 9, 9, WHITE); d.line(S(bez((355, 545), (420, 490), (485, 545))), fill=NAVY, width=17 * K); d.line(S(bez((548, 580), (605, 545), (664, 584))), fill=NAVY, width=19 * K)
for q in ((556, 588, 540, 610), (605, 566, 606, 596), (656, 590, 674, 610)): d.line(S([q[:2], q[2:]]), fill=NAVY, width=9 * K)
d.line(S(bez((352, 478), (420, 440), (490, 482))), fill=NAVY, width=22 * K); d.line(S(bez((540, 500), (610, 462), (672, 520))), fill=NAVY, width=22 * K); ell(d, 516, 640, 34, 24, (200, 110, 60, 255))
g = bez((410, 706), (520, 770), (636, 690)) + bez((620, 760), (520, 800), (420, 760)); d.polygon(S(g), fill=WHITE); d.line(S(g + g[:1]), fill=DARK, width=9 * K, joint='curve'); star(d, 610, 712, 60, WHITE); star(d, 610, 712, 34, GOLD); save(im, 'portrait')
# hearts for the underpants, tiles. 512
im, d = new(512, 512)
def heart(x, y, r, c): ell(d, x - r * .48, y - r * .3, r * .54, r * .54, c); ell(d, x + r * .48, y - r * .3, r * .54, r * .54, c); d.polygon(S([(x - r * .96, y - r * .06), (x + r * .96, y - r * .06), (x, y + r)]), fill=c)
im.paste(PINK, (0, 0, *im.size))
for x, y in ((128, 128), (384, 384)): heart(x, y, 62, (255, 205, 226, 255))
save(im, 'hearts')
# mirror: his favourite view
for n, crack in (('mirror0', 0), ('mirror1', 1)):
    im, d = new(256, 256); ell(d, 128, 128, 126, 126, (150, 220, 240, 255)); d.polygon(S([(20, 170), (150, 10), (200, 30), (50, 220)]), fill=(225, 248, 255, 255)); star(d, 178, 176, 34, WHITE)
    if crack: [d.line(S(p), fill=NAVY, width=6 * K) for p in ([(150, 0), (120, 70), (160, 120), (110, 180), (140, 256)], [(160, 120), (256, 90)], [(120, 70), (20, 60)], [(110, 180), (10, 210)])]
    save(im, n)
im, d = new(256, 256); ell(d, 128, 128, 124, 124, NAVY); ell(d, 128, 128, 108, 108, GOLD); star(d, 128, 134, 92, WHITE, 5, .45); star(d, 128, 134, 60, PINK, 5, .45); save(im, 'buckle')
