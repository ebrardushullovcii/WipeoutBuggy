# python sheet.py out.png columns files...
import sys;from PIL import Image
out,c=sys.argv[1],int(sys.argv[2]);I=[Image.open(f).convert('RGB') for f in sys.argv[3:]];w,h=I[0].size;S=Image.new('RGB',(w*c,h*((len(I)+c-1)//c)))
for i,m in enumerate(I):S.paste(m.resize((w,h)),(i%c*w,i//c*h))
S.save(out)
