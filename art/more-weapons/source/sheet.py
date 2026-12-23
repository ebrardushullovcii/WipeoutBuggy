# Tiles pictures: python sheet.py out.png columns files...
import sys;from PIL import Image
o,c,f=sys.argv[1],int(sys.argv[2]),sys.argv[3:];I=[Image.open(x).convert('RGBA') for x in f];w,h=max(i.width for i in I),max(i.height for i in I);S=Image.new('RGB',(w*c,h*(-(-len(I)//c))),'#6f8f9a')
for k,i in enumerate(I):S.paste(i,(k%c*w,k//c*h),i)
if max(S.size)>2000:S.thumbnail((2000,2000))
S.save(o)
