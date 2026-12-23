"""Small JPGs for the repo, each under 400 KB: python pictures.py [folder for full-size copies]    Reads the finished pictures in work/ and writes renders/"""
import io
import os
import sys
from PIL import Image

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICTURES = {'popsicle': 'in-the-game', 'popsicle-from-above': 'in-the-game-from-above', 'bursting': 'bursting-in-the-game'} | {'studio-' + n: 'close-up-' + n for n in ('front', 'face', 'back', 'bite', 'feet', 'looks', 'bump', 'burst', 'stick')}

os.makedirs(HOME + '/renders', exist_ok=True)
for path, name in PICTURES.items():
    im = Image.open('%s/work/%s.png' % (HOME, path)).convert('RGB')
    for q in range(92, 40, -4):
        b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True, progressive=True)
        if b.tell() < 390000: break
    open('%s/renders/%s.jpg' % (HOME, name), 'wb').write(b.getvalue()); print(name, im.size, b.tell() // 1024, 'KB')
    if len(sys.argv) > 1: im.save(os.path.join(sys.argv[1], name + '.jpg'), quality=93)
