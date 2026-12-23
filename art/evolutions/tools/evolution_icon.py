"""The icon of an evolved weapon: its finished icon in a purple ring.

python evolution_icon.py <finished icon.png> <new icon.png>
python evolution_icon.py ../../more-weapons/icons/ufo.png ../joyride/icons/joyride.png

Purple, because effects are purple and an effect is what evolves a weapon. A round ring, so nobody takes it for the gold star of a
super weapon. Needs Pillow and NumPy.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageFilter

SIZE, K = 512, 3                                # finished size, and how much larger it is drawn
WHITE, NAVY = 'fffcf2', '0b1b30'
FIT = 414                                       # longest side of the weapon. It reaches over the ring a little


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def ring():
    """White edge, navy line, purple ring with a light from above, and a dark violet middle with a soft glow."""
    n = SIZE * K
    y, x = np.mgrid[0:n, 0:n]
    c = (n - 1) / 2
    r = np.hypot(x - c, y - c) / K
    up = (1 - y / n)[..., None]
    out = np.zeros((n, n, 4))

    def disc(radius, colour):
        a = np.clip((radius - r) * K + .5, 0, 1)[..., None]
        out[..., :3] = colour * a + out[..., :3] * (1 - a)
        out[..., 3:] = np.maximum(out[..., 3:], a)
    mix = lambda a, b, t: np.array(rgb(a)) * (1 - t) + np.array(rgb(b)) * t
    disc(252, mix(WHITE, WHITE, up)); disc(244, mix(NAVY, NAVY, up)); disc(234, mix('7a22d8', 'd49bff', up)); disc(208, mix(NAVY, NAVY, up))
    glow = np.clip(1 - r / 200, 0, 1)[..., None]
    disc(200, mix('2a1262', '8f52ea', glow ** .8))
    # a shine on the upper left of the ring, so it looks like enamel at full size
    t = np.degrees(np.arctan2(c - y, x - c))
    shine = (np.clip(1 - abs(r - 224) / 4, 0, 1) * np.clip(1 - abs(t - 128) / 26, 0, 1) ** .5)[..., None] * .85
    out[..., :3] = out[..., :3] * (1 - shine) + 255 * shine
    out[..., 3] *= 255
    return Image.fromarray(np.uint8(out.clip(0, 255)), 'RGBA')


def evolved(path):
    base = ring()
    old = Image.open(path).convert('RGBA')
    old = old.crop(old.getchannel('A').point(lambda a: 255 * (a > 40)).getbbox())
    k = FIT * K / max(old.size)
    old = old.convert('RGBa').resize((round(old.width * k), round(old.height * k)), Image.LANCZOS).convert('RGBA')
    at = ((base.width - old.width) // 2, (base.height - old.height) // 2)
    # a soft shadow lifts the weapon off the ring
    shadow = Image.new('L', (base.width // 4, base.height // 4), 0)
    shadow.paste(old.getchannel('A').resize((old.width // 4, old.height // 4)), (at[0] // 4, at[1] // 4 + 6))
    shadow = shadow.filter(ImageFilter.GaussianBlur(6)).resize(base.size)
    shadow = Image.fromarray(np.uint8(np.minimum(np.asarray(shadow) * .45, np.asarray(base.getchannel('A')))))
    base.paste(Image.new('RGBA', base.size, rgb(NAVY) + (255,)), (0, 0), shadow)
    base.alpha_composite(old, at)
    return base.resize((SIZE, SIZE), Image.LANCZOS)


if __name__ == '__main__':
    source, target = sys.argv[1:3]
    os.makedirs(os.path.dirname(os.path.abspath(target)), exist_ok=True)
    evolved(source).save(target)
    print('OUT icon', os.path.basename(target))
