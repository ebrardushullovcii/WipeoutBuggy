# far_sheet.py: the far part of the crowd test three times as big, before and after. work/before-crop.png is the test with the first version
from PIL import Image,ImageDraw,ImageFont
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)));F=ImageFont.load_default(26);im=Image.open('../work/crowd.png').convert('RGB');k=im.width/1440
b=Image.open('../work/before-crop.png').convert('RGB');a=im.crop([int(v*k) for v in(518,270,978,477)]).resize((1380,621),Image.LANCZOS);S=Image.new('RGB',(1380,540+8+621),'#ffffff');S.paste(b,(0,0));S.paste(a,(0,548));d=ImageDraw.Draw(S)
for y,t in((8,'Before'),(556,'Now')):d.text((13,y+1),t,'#ffffff',font=F,stroke_width=4,stroke_fill='#0b1b30')
S.save('../work/far.png')
