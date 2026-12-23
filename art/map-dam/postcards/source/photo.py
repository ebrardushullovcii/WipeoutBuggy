"""work/king.png -> parts/king-photo.jpg, with a bit more colour, like a print from the kiosk. python photo.py"""
import os
from PIL import Image,ImageEnhance
H=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');m=Image.open(H+'/work/king.png').convert('RGB');m=ImageEnhance.Contrast(ImageEnhance.Color(m).enhance(1.18)).enhance(1.06);m.save(H+'/parts/king-photo.jpg',quality=90)
