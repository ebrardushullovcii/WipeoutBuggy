"""python sheet.py out columns width pictures...     puts pictures side by side"""
import sys
from PIL import Image
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); q = [Image.open(p).convert('RGB') for p in sys.argv[4:]]; q = [i.resize((w, i.height * w // i.width), Image.LANCZOS) for i in q]; h = q[0].height
s = Image.new('RGB', (c * w, -(-len(q) // c) * h)); [s.paste(i, (k % c * w, k // c * h)) for k, i in enumerate(q)]; s.save(o)
