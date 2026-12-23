# Turns the two title renders into the page's layers and writes the car's place into title.html.
# python title-layers.py <folder with title-back.png and title-car.png>. Needs Pillow.
import os,re,sys
from PIL import Image
S=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'));d=sys.argv[1]
Image.open(d+'/title-back.png').convert('RGB').save(S+'/img/bg/title.jpg',quality=88)
c=Image.open(d+'/title-car.png');x0,y0,x1,y1=c.getchannel('A').point(lambda v:255 if v>10 else 0).getbbox()
c.crop((x0,y0,x1,y1)).save(S+'/img/props/title-car.png',optimize=True)
p=S+'/title.html';h=open(p).read();h=re.sub(r'const CAR=\[.*?\]',f'const CAR=[{x0},{y0},{x1-x0},{y1-y0}]',h);open(p,'w').write(h);print(x0,y0,x1-x0,y1-y0)
