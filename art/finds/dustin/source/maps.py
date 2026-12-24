"""Paints the two pictures Dustin wears: his name and the gauge on his back. python maps.py   Needs Pillow."""
import math, os
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'maps'); FONT = os.path.join(HERE, '..', '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
PINK, CREAM, NAVY, RED, GOLD = '#ff2e7e', '#fff0cf', '#17335a', '#ef4236', '#ffb21e'
def font(px): return ImageFont.truetype(FONT, px)

def name():
    im = Image.new('RGB', (640, 224), CREAM); d = ImageDraw.Draw(im); d.rectangle((10, 10, 629, 213), outline=NAVY, width=12); d.text((320, 108), 'DUSTIN', font=font(122), fill=NAVY, anchor='mm'); im.save(OUT + '/name.png', optimize=True)

def gauge():
    """How full he is: empty, happy, burp."""
    S = 400; im = Image.new('RGB', (S, S), CREAM); d = ImageDraw.Draw(im); c = S / 2; R = 172
    for a, b, col in ((180, 240, '#3da34d'), (240, 300, GOLD), (300, 360, RED)): d.arc((c - R, c - R, c + R, c + R), a, b, fill=col, width=52)
    for a in (180, 240, 300, 360): x, y = math.cos(math.radians(a)), math.sin(math.radians(a)); d.line((c + x * 112, c + y * 112, c + x * 176, c + y * 176), fill=NAVY, width=9)
    a = math.radians(338); d.line((c, c, c + 132 * math.cos(a), c + 132 * math.sin(a)), fill=NAVY, width=20); d.ellipse((c - 26, c - 26, c + 26, c + 26), fill=NAVY); d.text((c, 296), 'BURP', font=font(84), fill=RED, anchor='mm'); im.save(OUT + '/gauge.png', optimize=True)
os.makedirs(OUT, exist_ok=True); name(); gauge()
