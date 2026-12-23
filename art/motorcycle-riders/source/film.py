"""Eight loops side by side, with names. Needs Pillow, ffmpeg and the pictures from VIEWS=film-Tuna,film-Coconut,... render.py"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); work = os.path.abspath(sys.argv[1]); out = os.path.abspath(sys.argv[2])
NAMES = dict(Tuna='BIG TUNA', Coconut='DJ COCONUT', Kevin='KEVIN', Lou='LUCKY LOU', Puddle='PROFESSOR PUDDLE', Floats='SIR FLOATS', Torque='TINA TORQUE', Pinchy='PINCHY')
font = ImageFont.truetype(os.path.join(here, '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf'), 26)
pipe = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x960', '-r', '24', '-i', '-',
                         '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-map_metadata', '-1', out], stdin=subprocess.PIPE)
sheets = []
for f in range(1, 49):
    sheet = Image.new('RGB', (1920, 960)); d = ImageDraw.Draw(sheet)
    for i, (nick, name) in enumerate(NAMES.items()):
        x, y = i % 4 * 480, i // 4 * 480; still, now = (Image.open('%s/film/%s_%02d.jpg' % (work, nick, k)) for k in (1, f))
        a, b, c, e = json.load(open('%s/film/%s.json' % (work, nick))); part = (int(a * 480) + 3, int(480 - e * 480) + 3, int(c * 480) - 3, int(480 - b * 480) - 3)
        sheet.paste(still, (x, y)); sheet.paste(now.crop(part), (x + part[0], y + part[1]))
        d.text((x + 18, y + 432), name, font=font, fill=(255, 246, 226), stroke_width=4, stroke_fill=(22, 38, 62))
    sheets.append(sheet.tobytes())
for _ in range(4):
    for b in sheets: pipe.stdin.write(b)
pipe.stdin.close(); assert pipe.wait() == 0
