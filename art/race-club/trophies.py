#!/usr/bin/env python3
"""The race club's trophies: the golden duck from art/screens in gold, silver and bronze. python3 art/race-club/trophies.py, needs Pillow and numpy."""
import pathlib
import numpy as np
from PIL import Image

here = pathlib.Path(__file__).resolve().parent
duck = Image.open(here.parent / 'screens/img/icons/golden-duck.png').convert('RGBA')
a = np.asarray(duck).astype(float) / 255
h = np.asarray(duck.convert('RGB').convert('HSV')).astype(float)
# Only what is yellow or orange turns. The eyes, the red gems and the price tag stay as they are.
gold = np.clip((h[..., 0] - 8) / 6, 0, 1) * np.clip((52 - h[..., 0]) / 6, 0, 1) * np.clip((h[..., 1] - 60) / 60, 0, 1)
light = a[..., :3] @ [.35, .5, .15]
for name, dark, mid, top in (('silver', (.20, .25, .32), (.66, .74, .82), (1, 1, 1)), ('bronze', (.22, .08, .04), (.74, .38, .18), (1, .84, .66))):
    t = np.clip((light - .12) / .8, 0, 1)[..., None]
    metal = np.where(t < .55, np.array(dark) + (np.array(mid) - dark) * t / .55, np.array(mid) + (np.array(top) - mid) * (t - .55) / .45)
    out = a.copy()
    out[..., :3] = a[..., :3] * (1 - gold[..., None]) + metal * gold[..., None]
    Image.fromarray((out * 255).round().astype('uint8')).save(here / f'icons/trophy-{name}.png')
duck.save(here / 'icons/trophy-gold.png')
