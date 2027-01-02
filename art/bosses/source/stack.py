"""Stack the two damage strips with step labels: python stack.py <folder>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
d = sys.argv[1]; I = [Image.open(d + '/damage-%s.png' % k).convert('RGB') for k in ('van', 'giant')]; w, h = I[0].size; o = Image.new('RGB', (w, 2 * h)); k = w / 1600
for i, m in enumerate(I): o.paste(m, (0, i * h))
q = ImageDraw.Draw(o); f = face('Archivo Black', round(20 * k)); q.rectangle((0, h - 2 * k, w, h + 2 * k), '#0f2036')
for i in range(2):
    for j, t in enumerate(('0  HEALTHY', '1  DAMAGED', '2  CRITICAL', '3  BEATEN')):
        x, y = w * (.125 + .25 * j), h * (i + 1) - 24 * k; b = f.getlength(t) / 2 + 14 * k; q.rounded_rectangle((x - b, y - 16 * k, x + b, y + 15 * k), 9 * k, '#0f2036'); q.text((x, y), t, '#fff0cf', f, 'mm')
o.save(d + '/damage.png')
