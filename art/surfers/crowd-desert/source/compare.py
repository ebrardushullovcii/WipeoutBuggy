"""Stacks the coast lineup above the desert one. Needs Pillow. python compare.py"""
import os
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__)); a, b = [Image.open(os.path.join(H, p)).convert('RGB') for p in ('../../crowd/renders/lineup.png', '../renders/desert.png')]
b = b.resize((a.width, round(b.height * a.width / b.width)), Image.LANCZOS); m = Image.new('RGB', (a.width, a.height + b.height + 8), '#16324f'); m.paste(a, (0, 0)); m.paste(b, (0, a.height + 8)); m.save(os.path.join(H, '../renders/lineup.png'), optimize=True); print(m.size)
