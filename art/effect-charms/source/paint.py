"""Paints maps/EffectCharms.png, the one picture for the aerial, the charms and everything on the enemies. python paint.py (Pillow, NumPy)"""
import os, random
from math import cos, sin, pi, radians
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from regions import R, SW
D = os.path.dirname(os.path.abspath(__file__)); F = lambda s: ImageFont.truetype(D + '/../../screens/fonts/BowlbyOne-Regular.ttf', s)
hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)); S = Image.new('RGB', (2048, 2048), (120, 110, 100)); g = random.Random(2)
def fade(w, h, a, b): t = np.linspace(1, 0, h)[:, None, None]; return Image.fromarray(np.uint8(np.broadcast_to(np.array(hx(a)) * (1 - t) + np.array(hx(b)) * t, (h, w, 3))))
def put(n, im): x, y, w, h = R[n]; S.paste(im.resize((w, h), Image.LANCZOS), (x, y))
for n, (a, b) in SW.items(): put(n, fade(128, 128, a, b))


def sock(n, a, c, heel, hole=False, wet=0):
    """u runs once around with the shin in the middle, v from the toe (bottom) up to the cuff."""
    im = Image.new('RGB', (512, 512), hx(a)); d = ImageDraw.Draw(im)
    for k in range(0, 9, 2): y = 118 + k * 34; d.rectangle((0, y, 512, y + 33), fill=hx(c))
    d.rectangle((0, 0, 512, 92), fill=hx(heel)); [d.rectangle((x, 0, x + 6, 92), fill=tuple(int(q * .82) for q in hx(heel))) for x in range(4, 512, 20)]                  # ribbed cuff
    for x in (0, 512): d.ellipse((x - 118, 222, x + 118, 344), fill=hx(heel))                                                                                                   # heel, at the back
    d.rectangle((0, 424, 512, 512), fill=hx(heel))
    for y in range(6, 512, 9): d.line([(x, y + (3 if (x // 8) % 2 else 0)) for x in range(0, 520, 8)], fill=tuple(int(q * .93) for q in im.getpixel((256, min(511, y)))), width=2)   # knitting
    if hole:
        d.ellipse((214, 408, 300, 478), fill=hx('1a2840')); d.ellipse((230, 420, 290, 476), fill=hx('f2ac7c')); [d.line((258 + 46 * cos(t), 443 + 38 * sin(t), 258 + 66 * cos(t), 443 + 54 * sin(t)), fill=hx('fff6de'), width=5) for t in np.arange(0, 6.2, .52)]
    q = np.asarray(im).astype(float); t = np.clip((np.arange(512) - 512 * (.55 - .5 * wet)) / 330, 0, 1)[:, None, None] * (.45 + .2 * wet); q = q * (1 - t) + q * np.array((.42, .56, .78)) * t          # soaked from the toe up
    put(n, Image.fromarray(np.uint8(q)))
sock('sockA', 'f0423a', 'fff4e0', 'ffc53a'); sock('sockB', '14a896', 'fff0d0', 'ff6e4e', hole=True); sock('sockwet', '3f86c4', 'dcecf6', '2a5c96', wet=1)


def scrawl(d, p, col, w): d.line([(x + g.uniform(-2, 2), y + g.uniform(-2, 2)) for x, y in p], fill=col, width=w, joint='curve')
def tally(d, x, y, n, col, s=1):
    for i in range(min(n, 4)): scrawl(d, [(x + i * 17 * s + 4, y), (x + i * 17 * s, y + 46 * s)], col, int(9 * s))
    if n > 4: scrawl(d, [(x - 12 * s, y + 38 * s), (x + 66 * s, y + 6 * s)], col, int(9 * s))
# the list
im = fade(512, 640, 'f4e8cc', 'fffaf0'); d = ImageDraw.Draw(im); red = hx('d8221e'); nav = hx('1d3957')
for y in range(150, 640, 98): d.line((20, y + 74, 492, y + 74), fill=hx('a9cfe4'), width=5)
d.rectangle((0, 0, 512, 40), fill=hx('d9c9a4')); d.text((256, 100), 'MY LIST', font=F(80), fill=red, anchor='mm')
for i, (t, n) in enumerate((('DAVE', 9), ('OTHER DAVE', 5), ('KEVIN', 13), ('MUM', 1))):
    y = 188 + i * 98; f = F(50 if len(t) < 7 else 39); d.text((26, y), t, font=f, fill=nav, anchor='lm'); x = 34 + d.textlength(t, font=f) + 24; k = n
    while k > 0 and x < 460: tally(d, x, y - 26, min(5, k), red, 1.05); x += 92; k -= 5
scrawl(d, [(18, 190), (180, 180)], red, 12); d.ellipse((60, 560, 452, 632), outline=red, width=10); d.text((256, 596), 'AND YOU', font=F(52), fill=nav, anchor='mm'); put('page', im)
# its cover
im = fade(512, 640, 'c02a22', 'f25a42'); d = ImageDraw.Draw(im); d.rounded_rectangle((26, 60, 486, 614), 26, outline=hx('ffd850'), width=9)
for s in (-1, 1): d.ellipse((256 + s * 92 - 66, 190, 256 + s * 92 + 66, 322), fill=(255, 255, 255), outline=nav, width=9); d.ellipse((256 + s * 72 - 25, 238, 256 + s * 72 + 25, 288), fill=nav); d.polygon([(256 + s * 22, 236), (256 + s * 182, 150), (256 + s * 190, 196), (256 + s * 34, 280)], fill=hx('10243c'))
d.text((256, 420), 'GRUDGES', font=F(72), fill=hx('fff6de'), anchor='mm'); d.text((256, 510), 'VOL. 4', font=F(58), fill=hx('ffd850'), anchor='mm'); put('cover', im)
# scores
for n, t in (('card', '6.5'), ('card7', '7')): im = fade(512, 360, 'f0e2c0', 'fffaf0'); d = ImageDraw.Draw(im); d.rectangle((0, 0, 512, 360), outline=hx('f0503c'), width=34); d.text((256, 184), t, font=F(222), fill=nav, anchor='mm'); put(n, im)
# the note
im = fade(512, 512, 'ffd21e', 'ffec70'); d = ImageDraw.Draw(im); d.text((256, 205), 'KICK', font=F(150), fill=nav, anchor='mm'); d.text((256, 365), 'ME', font=F(170), fill=red, anchor='mm'); scrawl(d, [(110, 458), (250, 446), (400, 460)], red, 13); d.rectangle((0, 0, 512, 84), fill=hx('f7c400')); put('kick', im)
# the pot
im = fade(1024, 192, 'f0dcb4', 'fff6de'); d = ImageDraw.Draw(im); [d.text((x, 100), 'HUGS', font=F(104), fill=nav, anchor='mm') for x in (512, 0, 1024)]
for x in (256, 768): d.text((x, 96), '♥', font=F(90), fill=red, anchor='mm') if False else (d.ellipse((x - 44, 48, x + 4, 100), fill=red), d.ellipse((x - 4, 48, x + 44, 100), fill=red), d.polygon([(x - 42, 84), (x + 42, 84), (x, 146)], fill=red))
put('hugs', im)
# the cactus: ribs all around, its face in the middle
U, V_ = np.meshgrid(np.arange(1024) / 1024, np.arange(512) / 512); k = .5 + .5 * np.cos(2 * pi * U * 11); q = np.array(hx('2f8f36')) * (1 - k[..., None]) + np.array(hx('66cc4a')) * k[..., None]; q *= (1.08 - .28 * V_)[..., None]; im = Image.fromarray(np.uint8(np.clip(q, 0, 255))); d = ImageDraw.Draw(im); C = 512; soft = Image.new('RGBA', im.size, (116, 212, 84, 0)); e = ImageDraw.Draw(soft); e.ellipse((C - 150, 150, C + 150, 400), fill=(116, 212, 84, 255)); soft = soft.filter(ImageFilter.GaussianBlur(24)); im.paste(soft, (0, 0), soft); d = ImageDraw.Draw(im); ink = hx('14261c')
for s in (-1, 1): d.arc((C + s * 66 - 38, 186, C + s * 66 + 38, 262), 190, 350, fill=ink, width=15); d.ellipse((C + s * 112 - 27, 262, C + s * 112 + 27, 302), fill=hx('ff8f8a'))
d.chord((C - 58, 212, C + 58, 358), 8, 172, fill=hx('5a1028')); d.chord((C - 34, 300, C + 34, 366), 200, 340, fill=hx('ff7a86')); d.arc((C - 64, 208, C + 64, 362), 2, 178, fill=ink, width=9); put('cactus', im)
# the tag on the socks
im = fade(512, 256, 'f0dcb4', 'fffaf0'); d = ImageDraw.Draw(im); d.rounded_rectangle((10, 10, 502, 246), 40, outline=hx('17a898'), width=16); d.text((256, 82), 'STILL', font=F(92), fill=nav, anchor='mm'); d.text((256, 172), 'WET', font=F(96), fill=hx('1f86c8'), anchor='mm'); put('tag', im)
# waxed paper of the tray
im = Image.new('RGB', (512, 256), (255, 255, 255)); d = ImageDraw.Draw(im); [d.rectangle((x * 32, y * 32, x * 32 + 31, y * 32 + 31), fill=hx('ee3f36') if (x + y) % 2 == 0 else hx('f9a49a')) for x in range(16) for y in range(8) if x % 2 == 0 or y % 2 == 0]; put('check', im)
im = fade(256, 256, 'b8cc10', 'eaff52'); d = ImageDraw.Draw(im); [d.arc((x - 90, 20, x + 90, 236), 0, 360, fill=(255, 255, 250), width=17) for x in (0, 256)]; put('fuzz', im)
im = fade(256, 128, 'e08a55', 'f6b888'); d = ImageDraw.Draw(im); d.rectangle((90, 0, 166, 128), fill=hx('ffe0c0')); [d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=hx('b5623a')) for x in (24, 54, 202, 232) for y in (34, 64, 94)]; put('plaster', im); put('mustard', fade(256, 128, 'f0a400', 'ffe03a'))
# colours of the free gaps don't matter. The game samples it with mipmaps, so everything has a few pixels to spare
os.makedirs(D + '/maps', exist_ok=True); S.resize((1024, 1024), Image.LANCZOS).save(D + '/maps/EffectCharms.png', optimize=True); print('painted')
