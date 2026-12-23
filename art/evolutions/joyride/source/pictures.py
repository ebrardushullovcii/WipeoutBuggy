"""Small JPGs for the repo, each under 400 KB: python pictures.py joyride|walkabout    Reads the finished pictures in <weapon>/work/ and writes <weapon>/renders/"""
import io
import os
import sys
from PIL import Image, ImageDraw, ImageFont

EVOLUTIONS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); WEAPON = sys.argv[1]; HOME = os.path.join(EVOLUTIONS, WEAPON)
FONT = EVOLUTIONS + '/../screens/fonts/BowlbyOne-Regular.ttf'
SHOTS = {'joyride': ('joyride', 'joyride-back', 'net', 'level-5-and-joyride'), 'walkabout': ('walkabout', 'walkabout-back', 'gulp', 'level-5-and-walkabout')}[WEAPON]


def small(im, name):
    for q in range(92, 40, -4):
        b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
        if b.tell() < 390000: break
    open('%s/renders/%s.jpg' % (HOME, name), 'wb').write(b.getvalue()); print(name, im.size, b.tell() // 1024, 'KB')


def captions(im, left, right):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, im.width // 34)
    for x, t in ((.25, left), (.75, right)): d.text((im.width * x, im.height * .955), t, font=f, fill='white', anchor='ms', stroke_width=im.width // 400, stroke_fill=(29, 45, 74))
    return im


os.makedirs(HOME + '/renders', exist_ok=True)
small(Image.open(HOME + '/work/coast.png').convert('RGB'), 'coast')
for n in SHOTS:
    im = Image.open('%s/work/studio-%s.png' % (HOME, n)).convert('RGB')
    small(captions(im, 'Level 5', WEAPON.capitalize()) if n.startswith('level') else im, n)
