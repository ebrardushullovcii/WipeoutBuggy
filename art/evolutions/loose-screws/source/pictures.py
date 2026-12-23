"""Small JPGs of the finished pictures for renders/: python pictures.py. Every file stays below 400 KB."""
import os

from PIL import Image

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PICTURES = {'loose-screws': 'loose-screws', 'compare': 'compare-with-level-5', 'studio-saw-flat': 'round-saw', 'studio-saw-rolling': 'rolling', 'studio-saw-fish': 'saw-fish', 'studio-hub': 'back-soon'}        # picture in work/: name in renders/

for name, new in PICTURES.items():
    im = Image.open(HOME + "/work/%s.png" % name).convert("RGB"); im.thumbnail((1400, 1400), Image.LANCZOS); q = 90; path = HOME + "/renders/%s.jpg" % new
    while True:
        im.save(path, quality=q, optimize=True)
        if os.path.getsize(path) < 390000: break
        q -= 4
    print("OUT", new, im.size, q, os.path.getsize(path) // 1000, "KB")
