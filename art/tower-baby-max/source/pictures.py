"""JPGs under 400 KB from work/ into renders/: python pictures.py"""
import glob
import io
import os

from PIL import Image

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in sorted(glob.glob(HOME + '/work/studio-*.png') + [HOME + '/work/%s.png' % n for n in ('past-the-big-one', 'next-to-the-others')]):
    im = Image.open(path).convert('RGB'); name = os.path.basename(path).replace('studio-', '').replace('.png', '.jpg')
    if im.width == im.height: im = im.resize((1000, 1000), Image.Resampling.LANCZOS)
    for q in (92, 88, 84, 80, 74, 68):
        b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True)
        if b.tell() < 390000: break
    open(HOME + '/renders/' + name, 'wb').write(b.getvalue()); print(name, im.size, q, b.tell() // 1000, 'KB')
