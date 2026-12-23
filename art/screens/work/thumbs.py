from PIL import Image
import glob, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('../img/thumbs', exist_ok=True)
for f in glob.glob('../renders/*.png'):
    n = os.path.basename(f)[:-4]
    if n.endswith('-720'): continue
    i = Image.open(f).convert('RGB'); i.thumbnail((640, 360), Image.LANCZOS); i.save(f'../img/thumbs/{n}.jpg', quality=86)
print(len(glob.glob('../img/thumbs/*.jpg')), 'thumbnails')
