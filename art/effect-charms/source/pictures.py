"""Turns ../work/*.png into the JPGs of ../renders, each below 400 KB, and joins the six chase pictures: python pictures.py"""
import os
from PIL import Image
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'; os.makedirs(W + 'renders', exist_ok=True); CARS = ('hero-buggy', 'monster-truck', 'ice-cream-truck', 'tow-truck', 'motorcycle', 'shopping-cart')
def save(im, name):
    for q in range(92, 40, -4):
        im.save(W + 'renders/%s.jpg' % name, quality=q, optimize=True)
        if os.path.getsize(W + 'renders/%s.jpg' % name) < 390_000: break
    print(name, im.size, q, os.path.getsize(W + 'renders/%s.jpg' % name) // 1000, 'KB')
get = lambda n: Image.open(W + 'work/%s.png' % n).convert('RGB')
for n in ('effects', 'effects-aerial', 'effects-seat', 'charms', 'wet-socks', 'grudge', 'show-off', 'snacks', 'cactus-hug', 'hot-dog', 'scores', 'enemy', 'feet'): save(get(n), n)
for c in CARS: save(get('car-%s-back' % c), 'car-' + c)
S = Image.new('RGB', (1920, 1620))
for i, c in enumerate(CARS): S.paste(get('car-%s-chase' % c).resize((960, 540), Image.LANCZOS), (i % 2 * 960, i // 2 * 540))
save(S, 'chase')
