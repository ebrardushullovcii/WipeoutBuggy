"""Paints maps/Signs.png, the small signs of both evolutions: python paint.py. Needs Pillow and NumPy."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, '..', '..', '..', 'screens', 'fonts', 'BowlbyOne-Regular.ttf')
YELLOW, INK, RED, CARD = '#ffc81c', '#0c1830', '#e0342a', '#d09a5a'
N, K = 512, 3                                                    # field size, and how much larger it is drawn


def text(d, y, words, size, colour, width):
    """One centred line, made smaller until it fits into the width."""
    f = ImageFont.truetype(FONT, size * K)
    while d.textlength(words, f) > width * K:
        size -= 1
        f = ImageFont.truetype(FONT, size * K)
    d.text((N * K / 2, y * K), words, font=f, fill=colour, anchor='mm')


def field(back):
    im = Image.new('RGB', (N * K, N * K), back)
    return im, ImageDraw.Draw(im)


def diamond(lines):
    im, d = field(YELLOW)
    p = lambda r: [(N * K / 2, N * K / 2 - r * K), (N * K / 2 + r * K, N * K / 2), (N * K / 2, N * K / 2 + r * K), (N * K / 2 - r * K, N * K / 2)]
    d.polygon(p(240), fill=INK)
    d.polygon(p(218), fill=YELLOW)
    for y, words, size, width in lines:
        text(d, y, words, size, INK, width)
    return im


def card():
    """A piece of cardboard and a thick pen."""
    im, d = field(CARD)
    for x in range(0, N, 16):
        d.line([(x * K, 0), (x * K, N * K)], fill='#c48e50', width=2 * K)
    text(d, 178, 'TAKE', 160, INK, 440)
    text(d, 334, 'ONE!', 160, RED, 440)
    return im


def grain(im, seed):
    """The same slight wear as on the signs of the other weapons."""
    a = np.asarray(im.resize((N, N), Image.LANCZOS)).astype(float)
    r = np.random.default_rng(seed)
    soft = Image.fromarray(np.uint8(r.uniform(0, 255, (24, 24)))).resize((N, N), Image.BICUBIC)
    a *= (.93 + .10 * np.asarray(soft) / 255)[..., None]
    return Image.fromarray(np.uint8(a.clip(0, 255)))


def save(folder, fields):
    out = Image.new('RGB', (len(fields) * N, N))
    for k, im in enumerate(fields):
        out.paste(grain(im, k), (N * k, 0))
    path = os.path.join(HERE, '..', '..', folder, 'source', 'maps', 'Signs.png')
    out.quantize(200, dither=Image.Dither.FLOYDSTEINBERG).convert('RGB').save(path, optimize=True)


save('day-out', [diamond([(206, 'DAY', 104, 214), (312, 'OUT!', 112, 250)]), diamond([(176, 'BACK', 76, 190), (256, 'AFTER', 84, 300), (338, 'LUNCH', 76, 220)])])
save('spare-sheets', [card()])
