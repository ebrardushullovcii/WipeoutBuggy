"""sheet.py out.png columns width files...: tiles pictures. Plain Python with Pillow."""
import sys
from PIL import Image
o, c, w, *f = sys.argv[1:]; c, w = int(c), int(w); I = [Image.open(x).convert('RGB') for x in f]; I = [i.resize((w, i.height * w // i.width)) for i in I]; h = max(i.height for i in I)
S = Image.new('RGB', (c * w, -(-len(I) // c) * h)); [S.paste(i, (k % c * w, k // c * h)) for k, i in enumerate(I)]; S.save(o)
