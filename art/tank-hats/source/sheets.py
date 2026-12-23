"""Puts the pictures from ../work together: python sheets.py [folder for large ones] -> ../renders, each under 400 KB."""
import io
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); W = HERE + '/../work/'; OUT = HERE + '/../renders/'; BIG = sys.argv[1] if len(sys.argv) > 1 else None; os.makedirs(OUT, exist_ok=True)
FONT = HERE + '/../../screens/fonts/BowlbyOne-Regular.ttf'
HATS = ['SunHat', 'IceCreamCone', 'MoonCheese', 'CowboyHat', 'Cactus', 'SharkFin', 'HardHat', 'ShowerCap', 'Crown']
TITLE = ['Sun hat', 'Ice cream cone', 'Moon cheese', 'Cowboy hat', 'Cactus', 'Shark fin', 'Hard hat', 'Shower cap', "Kelvin's crown"]
get = lambda n: Image.open(W + n + '.png').convert('RGB')


def save(im, name, width=1600):
    if BIG: im.save(os.path.join(BIG, name + '.jpg'), quality=93)
    if im.width > width: im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    for q in range(90, 40, -4):
        b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True)
        if b.tell() < 390000: break
    open(OUT + name + '.jpg', 'wb').write(b.getvalue()); print(name, im.size, b.tell() // 1000, 'KB', q)


def grid(ims, cols, gap=12, back='#0b1b30'):
    w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols; s = Image.new('RGB', (cols * w + (cols + 1) * gap, rows * h + (rows + 1) * gap), back)
    for i, x in enumerate(ims): s.paste(x, (gap + i % cols * (w + gap), gap + i // cols * (h + gap)))
    return s


cells = []
for n, t in zip(HATS, TITLE):
    c = Image.new('RGB', (1240, 677), '#0b1b30')
    for k, x in ((0, 0), (2, 1)): c.paste(get('pair-%s-%d' % (n, k)).crop((250, 30, 960, 740)).resize((617, 617), Image.LANCZOS), (x * 623, 60))
    ImageDraw.Draw(c).text((620, 28), t.upper(), font=ImageFont.truetype(FONT, 38), fill='#fff4d8', anchor='mm'); cells.append(c)
save(grid(cells, 3), 'all-nine', 1900)
save(grid([get('driver-' + n) for n in ('HardHat',)], 1, 0), 'driver-80-m'); save(grid([get('driver-' + n) for n in ('SunHat', 'Crown')], 1), 'driver-80-m-more', 1200)
save(grid([get('far-' + n) for n in ('SunHat', 'CowboyHat', 'SharkFin', 'MoonCheese')], 2), 'from-200-m')
save(get('floor-HardHat'), 'floor'); save(get('floor-IceCreamCone'), 'floor-ice-cream'); save(get('back-ShowerCap'), 'from-behind', 1000)
save(get('studio-with-kelvin'), 'with-kelvin'); save(get('studio-from-below'), 'from-below'); save(get('studio-lods'), 'lighter-versions'); save(Image.open(W + 'icons.png').convert('RGB'), 'icons', 2000)
for n in ('sun-hat', 'sun-hat-tag', 'ice-cream-cone', 'moon-cheese', 'cowboy-hat', 'cactus', 'cactus-hat', 'shark-fin', 'hard-hat', 'shower-cap', 'crown'): save(get('studio-' + n), 'close-up-' + n, 1300)
