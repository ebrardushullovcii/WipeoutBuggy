"""Cuts the rivals' pictures into round faces for the screens: python race_faces.py <img/rivals> <out>"""
import glob, os, sys
from PIL import Image, ImageDraw
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
for f in glob.glob(src + '/*.jpg'):
    im = Image.open(f).convert('RGB'); n = min(im.size); im = im.crop(((im.width - n) // 2, (im.height - n) // 2, (im.width + n) // 2, (im.height + n) // 2)).resize((192, 192), Image.LANCZOS)
    mask = Image.new('L', (768, 768)); ImageDraw.Draw(mask).ellipse((2, 2, 765, 765), fill=255); im.putalpha(mask.resize((192, 192), Image.LANCZOS))
    im.save(os.path.join(out, 'rival-' + os.path.basename(f)[:-4] + '.png'))
