# sheet.py: the four rows from ../work in one picture
from PIL import Image, ImageDraw, ImageFont
import os
os.chdir(os.path.dirname(os.path.abspath(__file__))); F = ImageFont.load_default(24); S = Image.new('RGB', (1500, 1332), '#ffffff'); d = ImageDraw.Draw(S)
for i, (n, t) in enumerate((('normal', '0  As always'), ('frozen', '1  Frozen'), ('screaming', '2  Screaming'), ('dizzy', '3  Dizzy'))): S.paste(Image.open('../work/%s.png' % n).convert('RGB'), (0, i * 334)); d.text((12, i * 334 + 8), t, '#2a2030', font=F)
S.save('../work/four-faces.png')
