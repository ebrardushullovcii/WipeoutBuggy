"""Puts pictures from work/ next to each other: sheet.py out.jpg columns width file..."""
import sys
from PIL import Image
out, n, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); ims = [Image.open(f).convert('RGB') for f in sys.argv[4:]]; ims = [i.resize((w, i.height * w // i.width), Image.LANCZOS) for i in ims]; h = max(i.height for i in ims); g = 6
s = Image.new('RGB', (n * w + (n - 1) * g, -(-len(ims) // n) * (h + g) - g), 'white')
for k, i in enumerate(ims): s.paste(i, (k % n * (w + g), k // n * (h + g)))
s.save(out, quality=88)
