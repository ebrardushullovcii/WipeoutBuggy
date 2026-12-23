import sys
from PIL import Image,ImageDraw
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);fs=sys.argv[4:]
ims=[]
for f in fs:
    i=Image.open(f).convert('RGBA');bg=Image.new('RGBA',i.size,(90,110,120,255));bg.alpha_composite(i);i=bg.convert('RGB');h=round(i.height*w/i.width);i=i.resize((w,h));ImageDraw.Draw(i).text((6,4),f,fill=(255,0,255));ims.append(i)
rows=[ims[k:k+cols] for k in range(0,len(ims),cols)]
H=sum(max(i.height for i in r) for r in rows);S=Image.new('RGB',(w*cols,H));y=0
for r in rows:
    for x,i in enumerate(r):S.paste(i,(x*w,y))
    y+=max(i.height for i in r)
S.save(out,quality=88)
