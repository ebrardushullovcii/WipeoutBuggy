# sheet.py: all six loaded cars in one picture, from ../work/<car>.png
from PIL import Image, ImageDraw, ImageFont
import os
os.chdir(os.path.dirname(os.path.abspath(__file__))); F = ImageFont.load_default(26); S = Image.new('RGB', (1980, 1000), '#cfc4b6'); d = ImageDraw.Draw(S)
for i, (n, t) in enumerate((('hero-buggy', 'Buggy'), ('monster-truck', 'Monster truck'), ('ice-cream-truck', 'Ice cream truck'), ('tow-truck', 'Tow truck'), ('motorcycle', 'Motorcycle'), ('shopping-cart', 'Shopping cart'))):
    im = Image.open('../work/%s.png' % n).convert('RGB'); k = 720 / im.width; im = im.resize((720, round(im.height * k)), Image.LANCZOS); y = (im.height - 498) // 2; S.paste(im.crop((31, y, 689, y + 498)), (i % 3 * 661, i // 3 * 502)); d.text((i % 3 * 661 + 18, i // 3 * 502 + 12), t, '#2a2030', font=F)
S.save('../work/all-cars.png')
