"""Finished pictures from ../work to ../renders, as .jpg under 400 KB."""
import os
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.makedirs(ROOT + '/renders', exist_ok=True)
for n in ('coast', 'crowd', 'desert', 'dam', 'looks', 'sacks', 'back', 'moves', 'ending', 'burst', 'face', 'face-desert', 'face-dam', 'detector', 'pan', 'horn', 'far'):
    p = ROOT + '/renders/%s.jpg' % n
    for q in range(93, 40, -4):
        Image.open(ROOT + '/work/%s.png' % n).convert('RGB').save(p, quality=q, optimize=True)
        if os.path.getsize(p) < 395000: break
    print(n, q, os.path.getsize(p) // 1000, 'KB')
