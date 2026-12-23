"""Small JPGs for the repo, each under 400 KB: python pictures.py    Reads the finished pictures in work/ and writes renders/"""
import io
import os
from PIL import Image, ImageDraw, ImageFont

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT = os.path.join(HOME, '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
PICTURES = {'grabby-water': 'grabby-water', 'grabby-water-ready': 'grabby-water-ready', **{'studio-' + n: n for n in ('hands', 'hands-front', 'nails', 'grab', 'dizzy')}}
COMPARE = ('level-5', 'Personal wave, level 5'), ('grabby-water-ready', 'Grabby Water')


def small(im, name):
    for q in range(92, 40, -4):
        b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
        if b.tell() < 390000: break
    open('%s/renders/%s.jpg' % (HOME, name), 'wb').write(b.getvalue()); print(name, im.size, b.tell() // 1024, 'KB')


def side_by_side(name, w=1200, gap=20, bar=64):
    """The same camera and light: level 5 on the left, the evolution on the right."""
    ims = [Image.open('%s/work/%s.png' % (HOME, n)).convert('RGB') for n, _ in COMPARE]; h = round(w * ims[0].height / ims[0].width)
    both = Image.new('RGB', (w * 2 + gap, h + bar), 'white'); d = ImageDraw.Draw(both); f = ImageFont.truetype(FONT, 34)
    for i, (im, (_, text)) in enumerate(zip(ims, COMPARE)):
        x = i * (w + gap); both.paste(im.resize((w, h), Image.LANCZOS), (x, bar)); d.text((x + w / 2, bar / 2), text, font=f, fill='#0b1b30', anchor='mm')
    small(both, name)


os.makedirs(HOME + '/renders', exist_ok=True)
for path, name in PICTURES.items(): small(Image.open('%s/work/%s.png' % (HOME, path)).convert('RGB'), name)
side_by_side('next-to-level-5')
