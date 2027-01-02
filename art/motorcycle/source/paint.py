"""Scorchfin's shared paint, metal, leather, rubber and graphic atlas."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
import random,json,math,os
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
random.seed(77)
rng=np.random.default_rng(77)
base=Image.new('RGB',(2048,2048))
orm=Image.new('RGB',base.size)
areas={}
def tile(key,i,j,w,h,col,r=85,m=22):
 global im,d,x,y,metal,rough
 x,y=i*256,j*256
 im=Image.new('RGB',(w*256,h*256),'#'+col)
 d=ImageDraw.Draw(im);metal=m;rough=r
 areas[key]=[x+4,y+4,im.width-8,im.height-8]
def finish(grain=5,wear=0):
 w,h=im.size
 for _ in range(w*h*wear//26000):
  a=random.randrange(w);b=random.randrange(h)
  for _ in range(random.randrange(2,7)):
   p=a+random.gauss(0,5);q=b+random.gauss(0,3)
   l=random.uniform(1,8)
   d.line((p,q,p+l,q-l*.41),random.choice(['#835243','#fbc48b','#c7aaa1']),random.randint(1,2))
 def noise(s):
  return np.asarray(Image.fromarray(rng.standard_normal((h//s,w//s)).astype('f')).resize((w,h)))
 v=noise(1)*.7+noise(4)*.48+noise(18)*.63+noise(50)*.55
 a=np.array(im).astype('f')+grain*v[:,:,None]
 base.paste(Image.fromarray(a.clip(1,255).astype('uint8')),(x,y))
 a=np.empty((h,w,3),dtype='uint8');a[:,:,0]=255;a[:,:,1]=(rough+10*v).clip(1,255);a[:,:,2]=metal
 orm.paste(Image.fromarray(a),(x,y))
colors=[
 ('tire','262332',184,0),('lug','36313b',175,0),('rim','151a29',74,126),('coal','2c2d3b',94,112),
 ('steel','82909d',80,190),('chrome','dae1db',55,211),('bronze','db7432',73,175),('brass','ffba4b',65,148),
 ('red','ec3022',68,37),('wine','811831',77,55),('tang','ff6016',65,22),('sun','ffbd19',68,38),
 ('cream','fff0c5',82,20),('teal','0bb4b7',65,42),('mint','79ffe5',66,30),('ocean','006078',77,62),
 ('seat','311e30',138,0),('hide','66303a',119,0),('black','100e1b',150,0),('rotor','9da4ac',109,187),
 ('heat','673360',75,164),('copper','b9512a',76,187),('glass','173855',39,126),('blue','304b83',68,150),
 ('scarlet','be1124',71,37),('hot','ff8d14',74,83),('ink','182133',105,36),('rust','96502a',94,155),
 ('sand','c5a987',155,0),('grip','393247',165,0),('edge','525061',99,110),('ivory','ffe3a1',68,41)]
for i,(k,c,r,m) in enumerate(colors):
 tile(k,i%8,i//8,1,1,c,r,m)
 if k in ('hide','seat','grip'):
  for a in range(-256,256,6):
   for t in [-1,1]:d.line((a,128-128*t,a+256,128+128*t),'#583446' if k=='seat' else '#412035')
 finish(6 if r>120 else 4,2 if k in ('red','wine','teal','tang','scarlet','sun','ocean') else 0)
def text(cx,cy,s,size,c,style='Anton',shadow=0,lean=0,narrow=1):
 font=face(style,size)
 # the open fonts have no slanted cut, so the letters lean over here, and narrow squeezes wide ones into their room
 m=Image.new('L',(im.width+800,im.height));ImageDraw.Draw(m).text((cx+400,cy),s,255,font,anchor='mm')
 m=m.transform(im.size,Image.Transform.AFFINE,(1/narrow,lean/narrow,400+cx-(cx+lean*cy)/narrow,0,1,0),Image.Resampling.BICUBIC)
 if shadow:im.paste('#eb3720',(shadow,shadow),m)
 im.paste(c,(0,0),m)
def curve(a,b,c,e):
 return [tuple((1-t)**3*p+3*t*(1-t)**2*q+3*t*t*(1-t)*r+t**3*s for p,q,r,s in zip(a,b,c,e)) for t in np.linspace(0,1,22)]
def path(a,*elts):
 ps=[a]
 for b,c,e in elts:ps+=curve(ps[-1],b,c,e)
 return ps
tile('blaze',0,4,4,2,'bb1129',70,32)
for j in range(512):
 f=j/511;d.line((0,j,1024,j),tuple(int(a*(1-f)+b*f) for a,b in zip((255,67,19),(149,8,43))))
ps=path((-30,38),((225,4),(266,184),(654,42)),((580,116),(293,111),(526,165)),((665,201),(813,89),(1020,170)),((797,138),(811,279),(466,225)),((303,196),(516,392),(765,306)),((639,423),(428,383),(334,314)),((172,190),(299,389),(421,422)),((232,423),(182,228),(-30,296)))
for offset,color in [(13,'#84162d'),(7,'#fff0b9'),(0,'#ffb009')]:
 d.line(ps+[ps[0]],color,width=offset*2+1,joint='curve');d.polygon(ps,color)
d.polygon([(x*.76,y*.78+28) for x,y in ps],'#ffdc40')
d.polygon([(x*.43,y*.47+61) for x,y in ps],'#fff6bb')
for j,c in [(459,'#6e1328'),(465,'#ffe9b2'),(481,'#00aea7')]:d.rectangle((0,j,1024,512),c)
finish(4,4)
tile('number',4,4,2,2,'fff0bf',77,22)
for i,c in [(5,'#182031'),(22,'#f9b536'),(30,'#fff1ca')]:d.ellipse((i,i,512-i,512-i),c)
text(257,235,'77',330,'#181f33','Archivo Black',10,.21,.8)
text(254,379,'SCORCHFIN',47,'#a6222d','Archivo Black',narrow=.87)
finish(3,4)
tile('fire',6,4,2,2,'182033',78,85)
for i,c in [(4,'#ffc14a'),(21,'#8b1b31'),(32,'#d9201e')]:d.ellipse((i,i,512-i,512-i),c)
ps=path((246,442),((158,437),(53,354),(167,205)),((161,292),(212,265),(206,212)),((198,122),(268,73),(295,61)),((235,173),(327,158),(307,283)),((341,267),(350,234),(346,198)),((447,319),(392,438),(246,442)))
d.polygon(ps,'#ffbc16');d.polygon([(x*.56+115,y*.61+172) for x,y in ps],'#fffadb');finish()
tile('rubber',0,6,4,1,'2a2732',183,0)
text(512,127,'B U R N O U T',153,'#f7dba9','Archivo Black',narrow=.82);finish(6)
tile('check',4,6,2,1,'fff2c4')
for i in range(6):
 for j in range(3):
  if (i+j)%2:d.rectangle((i*84+4,j*83+4,i*84+88,j*83+87),'#1b1930')
finish(3,3)
tile('plate',6,6,2,1,'ffedc7')
d.rectangle((0,0,512,64),'#038a91');text(256,34,'BURNOUT BEACH',42,'#ffe7be','Archivo Black',narrow=.87)
text(256,143,'HOT-77',179,'#1a2036',narrow=1.1);finish(4,3)
tile('stripe',0,7,4,1,'be1528')
for i,c in [(11,'#ffefc3'),(20,'#ec3122'),(56,'#79152a'),(62,'#ffdd86'),(70,'#ffb818'),(91,'#fff2bc'),(105,'#08acb5')]:
 d.rectangle((0,i,1024,256-i),c)
finish(4,3)
tile('script',4,7,4,1,'182133')
text(505,118,'SCORCHFIN',155,'#fff0bc','Archivo Black',6,.21,.87);finish()
base.save('Scorchfin.png');orm.save('Scorchfin_ORM.png')
json.dump(areas,open('atlas.json','w'),indent=1)
