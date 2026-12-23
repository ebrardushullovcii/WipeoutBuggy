"""The pictures of the README, from what stage.py and studio.py left in work: python pictures.py -> ../renders/*.jpg, all under 400 KB"""
import io
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), 'renders')
FONT = os.path.join(os.path.dirname(os.path.dirname(HERE)), 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
os.makedirs(OUT, exist_ok=True)
load = lambda n: Image.open('%s/work/%s.png' % (HERE, n)).convert('RGB')


def save(im, name):
    for q in range(90, 40, -3):
        b = io.BytesIO()
        im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
        if len(b.getvalue()) < 390e3: break
    open('%s/%s.jpg' % (OUT, name), 'wb').write(b.getvalue())
    print('OUT', name, im.size, q, len(b.getvalue()) // 1000, 'KB')


def sheet(names, columns, width, captions=None):
    im = [load(n) for n in names]
    w = width // columns
    h = round(w * im[0].height / im[0].width)
    s = Image.new('RGB', (w * columns, h * ((len(im) + columns - 1) // columns)), (128, 146, 170))
    d, f = ImageDraw.Draw(s), ImageFont.truetype(FONT, max(14, w // 17))
    for k, i in enumerate(im):
        x, y = k % columns * w, k // columns * h
        s.paste(i.resize((w, h), Image.LANCZOS), (x, y))
        if captions: d.text((x + 14, y + h - round(w / 17) - 16), captions[k], font=f, fill='#fff3d6', stroke_width=3, stroke_fill='#142534')
    return s


for n in ('walk', 'home', 'hotel'): save(load('stage-' + n).resize((1600, 1000), Image.LANCZOS), 'coast-' + n)
save(sheet(['studio-P%d' % k for k in range(1, 7)], 3, 1650, ['1 DOOR KNOCKER', '2 HOUSEWARMING', '3 BEACH VILLA', '4 NOSY NEIGHBORS', '5 EXTENSION', '6 GRAND HOTEL']), 'path-property')
save(sheet(['studio-M%d' % k for k in range(1, 7)], 3, 1650, ['1 RUNNING SHOES', '2 LONG LEASE', '3 CAMPER VAN', '4 HOUSE KEYS', '5 FLATMATES', '6 WORLDWIDE SHIPPING']), 'path-moving')
save(sheet(['studio-move%02d' % k for k in range(18)], 6, 1800, ['HOME', 'RISE', 'IDLE', 'WALK', 'RUN', 'FOLLOW', 'SLAM', 'SLAM HITS', 'SIT', 'SIT HITS', 'KNOCKED OUT', 'SHUT', 'DRIVE', 'SLAM IN THE VAN', 'SHIP: TAPE', 'SHIP: DRILL', 'SHIP: BURST', 'CHECK IN']), 'moves')
save(sheet(['studio-' + n for n in ('face', 'granny', 'knocker', 'keys')], 2, 1600), 'close-ups')
save(sheet(['studio-' + n for n in ('post', 'mates', 'mound', 'pot-broken')], 2, 1600), 'loose')
save(sheet(['studio-sleep', 'studio-sleep-hotel'], 2, 1500), 'nightcap')
