"""The labelled plan (renders/plan.jpg) and small versions of the other pictures, all below 400 KB. python source/plan.py   after look.py"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import matplotlib, json; import design as d
HERE = Path(__file__).resolve().parent; LOOK = HERE / '..' / 'work' / 'look'; OUT = HERE / '..' / 'renders'; OUT.mkdir(exist_ok=True); FONT = Path(matplotlib.get_data_path()) / 'fonts' / 'ttf' / 'DejaVuSans-Bold.ttf'
def save(im, n):
    q = 90
    while True:
        im.save(OUT / (n + '.jpg'), quality=q, optimize=True)
        if (OUT / (n + '.jpg')).stat().st_size < 395_000: break
        q -= 5
im = Image.open(LOOK / 'above.png').convert('RGB'); S = im.width / 800; at = lambda x, y: ((x + 400) * S, (240 - y) * S); g = ImageDraw.Draw(im); face = lambda n: ImageFont.truetype(str(FONT), n)
def text(x, y, t, size=30, fill='white', back='#22303c'):
    p = at(x, y); b = g.textbbox(p, t, face(size), anchor='mm', align='center'); g.rounded_rectangle((b[0] - 9, b[1] - 7, b[2] + 9, b[3] + 7), 9, fill=back); g.text(p, t, fill, face(size), anchor='mm', align='center')
for (x, s), n, w in zip(d.gangways, d.names, d.FROM_WAVE): text(x, s * 226, '%s, from wave %d' % (n, w), 34, back='#b5482c')
for x, y, t in ((0, 20, 'Tank and garage'), (126, 0, 'Wedding Cake'), (-92, 78, 'Pool'), (-92, -62, 'Dry pool'), (-92, -128, 'High dive'), (246, 0, 'Helipad'), (-172, 60, 'Funnel and slide'), (-262, 74, 'Cabin Crescent'), (-254, -134, 'Bottle launcher'), (92, -84, 'Where it lands'), (24, 141, 'Lifeboat ramps'), (208, 16, 'Ice Cube'), (208, -62, 'Its trough'), (24, -164, 'Drivable net all round'), (-292, -28, 'Race in'), (290, 26, 'Race out')): text(x, y, t, 27)
x0, y0 = at(-390, -196); g.line((x0, y0, x0 + 100 * S, y0), 'white', 8); g.text((x0 + 50 * S, y0 - 28), '100 m', 'white', face(30), anchor='mm')
x0, y0 = at(-392, 206); g.rectangle((x0, y0, x0 + 24, y0 + 24), fill='#c79a4c'); g.text((x0 + 36, y0 + 12), 'single tower square', 'white', face(26), anchor='lm'); g.rectangle((x0, y0 + 40, x0 + 24, y0 + 64), fill='#5b8f8c'); g.text((x0 + 36, y0 + 52), 'squares that can merge', 'white', face(26), anchor='lm')
save(im.resize((1920, 1152), Image.LANCZOS), 'plan')
for f in sorted(LOOK.glob('*.png')):
    if f.stem != 'above': save(Image.open(f).convert('RGB'), f.stem)
