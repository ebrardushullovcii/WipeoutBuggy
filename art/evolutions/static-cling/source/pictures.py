"""Small JPGs for the READMEs, each under 400 KB: python pictures.py"""
import os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); EVO = os.path.dirname(os.path.dirname(HERE)); WORK = EVO + '/static-cling/work'
MADE = {'static-cling': ('cat', 'cat-back', 'peg', 'washing-line', 'plop', 'level-5-and-static-cling'),
        'hall-of-mirrors': ('mirror-ant', 'mirror-ant-back', 'mirror-ant-vain', 'admirer', 'beam', 'level-5-and-hall-of-mirrors', 'cars', 'cars-front')}


def small(source, target, longest=1600):
    if not os.path.exists(source): print('missing', source); return
    a = Image.open(source).convert('RGB'); a.thumbnail((longest, longest), Image.LANCZOS); os.makedirs(os.path.dirname(target), exist_ok=True); q = 90
    while a.save(target, quality=q, optimize=True, progressive=True) or os.path.getsize(target) > 390e3: q -= 5
    print(os.path.basename(target), a.size, q, os.path.getsize(target) // 1000, 'KB')


for name, views in MADE.items():
    small(f'{EVO}/{name}/work/{name}.png', f'{EVO}/{name}/renders/{name}.jpg')
    for v in views: small(f'{WORK}/studio-{v}.png', f'{EVO}/{name}/renders/{v}.jpg', 2000 if v.startswith('cars') else 1200)
