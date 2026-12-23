# contact sheet: python sheet.py out.png cols a.png b.png ...
import sys
from PIL import Image
o,c,*f=sys.argv[1:];c=int(c);im=[Image.open('work/'+x+'.png').convert('RGB') for x in f];w,h=im[0].size
s=Image.new('RGB',(w*c,h*((len(im)+c-1)//c)))
for i,x in enumerate(im):s.paste(x,(i%c*w,i//c*h))
s.save('work/'+o)
