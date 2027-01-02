"""Flat artwork for the shark rider: the blanket's four opinions, the hat's star and a knitted pattern. Pillow only."""
import os; from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'maps')
CREAM, NAVY, CORAL, GOLD = (255, 240, 210, 255), (18, 32, 56, 255), (255, 82, 48, 255), (255, 198, 43, 255)
def text(name, word, col=CREAM, tilt=0, strike=False, w=1024, h=512, extra=None):
    im = Image.new('RGBA', (w * 2, h * 2), (0, 0, 0, 0)); s = 900
    while True:
        f = face('Archivo Black', s); b = ImageDraw.Draw(im).textbbox((0, 0), word, font=f, stroke_width=26)
        if b[2] - b[0] < w * 2 - 60 and b[3] - b[1] < h * 2 - 60: break
        s -= 10
    d = ImageDraw.Draw(im); d.text((w, h), word, font=f, fill=col, anchor='mm', stroke_width=26, stroke_fill=NAVY)
    if tilt: im = im.rotate(tilt, Image.BICUBIC)
    if extra: extra(ImageDraw.Draw(im), w * 2, h * 2)
    im.resize((w, h), Image.LANCZOS).save(os.path.join(M, name + '.png'))
text('pony0', 'PONY'); text('pony1', 'PONY!!', GOLD, 3); text('pony2', 'PONY?', CREAM, -5)
text('pony3', 'SHARK', CORAL, 4)
im = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im); import math
for r, c in ((250, NAVY), (212, GOLD)): d.polygon([(256 + r * (1 if i % 2 == 0 else .47) * math.sin(i * math.pi / 5), 262 - r * (1 if i % 2 == 0 else .47) * math.cos(i * math.pi / 5)) for i in range(10)], fill=c)
im.resize((256, 256), Image.LANCZOS).save(os.path.join(M, 'star.png'))
# knitting: rows of little V stitches, multiplied over the wool's colour
n = 256; im = Image.new('RGB', (n, n), (255, 255, 255)); d = ImageDraw.Draw(im); k = 32
for y in range(-1, n // k + 1):
    for x in range(n // k):
        a, b = x * k, y * k
        for s in (-1, 1): d.line([(a + k / 2 + s * 13, b + 2), (a + k / 2 + s * 1, b + k - 2)], fill=(214, 206, 214), width=5)
im.filter(ImageFilter.GaussianBlur(1.2)).save(os.path.join(M, 'knit.png'))
