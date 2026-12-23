"""Contact sheet: python sheet.py out.png columns file..."""
import sys; from PIL import Image
o, n, f = sys.argv[1], int(sys.argv[2]), [Image.open(p).convert('RGB') for p in sys.argv[3:]]; w, h = f[0].size; r = -(-len(f) // n); s = Image.new('RGB', (w * n, h * r))
for i, m in enumerate(f): s.paste(m, (i % n * w, i // n * h))
if s.width > 1900: s = s.resize((1900, int(s.height * 1900 / s.width)))
s.save(o)
