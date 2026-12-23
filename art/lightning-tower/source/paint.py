# Livewire 04 atlas: 5x5 tiles, same enamel recipe as the water cannon. Needs Pillow + NumPy and the stock Windows fonts.
from PIL import Image,ImageDraw,ImageFont
import numpy as np,random
from math import *
R=random.Random(23);np.random.seed(207)
N=5;S=820
names='aqua yellow red ivory blue rub steel gold wood rope violet water copper orange cloud spark arc glow badge sign dial danger carsign cell plum'.split()
pal=dict(aqua='109d9e',yellow='e6b000',red='f04b26',ivory='fff0c6',blue='203648',rub='141f2b',steel='9fb7b9',gold='d89340',wood='ab5830',rope='e4b977',
 violet='6236b8',water='06a6ea',copper='cf6b35',orange='ff9324',cloud='5a4a94',spark='fbf4ff',arc='8f08ff',glow='cc9600',badge='6236b8',sign='6236b8',dial='e6b000',danger='132d43',carsign='109d9e',cell='e6b000',plum='3b2668')
rough=dict(aqua=80,yellow=78,red=85,ivory=95,blue=109,rub=185,steel=83,gold=90,wood=180,rope=186,violet=80,water=45,copper=78,orange=78,cloud=205,spark=120,arc=120,glow=120,badge=83,sign=88,dial=79,danger=110,carsign=88,cell=88,plum=95)
metal=dict(aqua=51,yellow=100,red=42,ivory=12,blue=100,steel=205,gold=176,violet=48,copper=190,orange=37,plum=60,badge=40,sign=40,dial=45,carsign=30,cell=70)
clean={'rub','wood','rope','water','cloud','spark','arc','glow','badge','sign','dial','danger','carsign','cell'}
C=lambda c:'#'+pal.get(c,c)
def noise(w,h):return np.array(Image.fromarray(np.random.normal(size=(h,w)).astype('f')).resize((S,S),Image.Resampling.BICUBIC))
Y,X=np.indices((S,S))/S
K=S/1024
def font(ft):return ImageFont.truetype('C:/Windows/Fonts/'+ft+'.ttf',240)
def text(x,y,t,w,h,c,ft='ariblk',var=None):
 f=font(ft)
 if var:f.set_variation_by_axes(var)
 l,tt,r,b=f.getbbox(t);g=Image.new('L',(r-l,b-tt));ImageDraw.Draw(g).text((-l,-tt),t,font=f,fill=255)
 w,h=int(w*K),int(h*K);im.paste(C(c),(int(x*K-w/2),int(y*K-h/2),int(x*K-w/2)+w,int(y*K-h/2)+h),g.resize((w,h),Image.Resampling.LANCZOS))
def oval(x,y,r,c):d.ellipse([k*K for k in(x-r,y-r,x+r,y+r)],C(c))
def poly(p,c):d.polygon([(a*K,b*K) for a,b in p],C(c))
def rr(a,b,c,e,r,col):d.rounded_rectangle([k*K for k in(a,b,c,e)],r*K,fill=C(col))
def line(p,c,w):d.line([(a*K,b*K) for a,b in p],C(c),int(w*K))
BOLT=[(.18,-.98),(-.56,.13),(-.08,.13),(-.3,.98),(.6,-.22),(.1,-.22),(.52,-.98)]
def bolt(x,y,r,c):poly([(x+a*r,y+b*r) for a,b in BOLT],c)
import os;os.makedirs('work',exist_ok=True)
atlas=Image.new('RGB',(N*S,N*S));orm=Image.new('RGB',atlas.size)
for i,name in enumerate(names):
 im=Image.new('RGB',(S,S),C(name));d=ImageDraw.Draw(im)
 if name=='wood':
  for j in range(60):
   x=R.uniform(0,1024);ph=R.random()*8
   line([(x+6*sin(y/108+ph)+1.6*sin(y/53+ph*3),y) for y in range(0,1080,10)],R.choice(['9c4823','b76233','c8773e']),R.randint(1,7))
 if name=='rope':
  for j in range(-40,80):line([(j*34,0),(j*34-740,1024)],'ae7842',7)
 if name=='water':
  for k in range(80):
   x=R.randrange(1024);y=R.randrange(1024);r=R.randint(5,42);d.arc([q*K for q in(x-r,y-r,x+r,y+r)],90,278,'#9ff4ff',3)
 if name=='badge':
  for r,c in[(490,'blue'),(462,'ivory'),(412,'violet')]:oval(512,512,r,c)
  for k in range(12):
   a=k*pi/6+.13;poly([(512+cos(a-.05)*270,512+sin(a-.05)*270),(512+cos(a)*385,512+sin(a)*385),(512+cos(a+.05)*270,512+sin(a+.05)*270)],'ivory')
  bolt(512,512,368,'blue');bolt(500,506,318,'yellow')
 if name=='sign':
  for a,b,c in[(10,4,'blue'),(24,5,'ivory'),(43,11,'violet')]:rr(a,a,1024-a,1024-a,100-a,c)
  text(512,410,'04',735,540,'ivory');text(512,808,'LIVEWIRE',800,132,'yellow','bahnschrift',[700,100])
  for x in[90,934]:
   for y in[90,934]:oval(x,y,20,'blue');oval(x,y,14,'steel')
 if name=='dial':
  for r,c in[(510,'blue'),(475,'ivory'),(440,'fff6de')]:oval(512,512,r,c)
  bb=[q*K for q in(180,180,844,844)]
  d.arc(bb,150,285,C('aqua'),int(52*K));d.arc(bb,288,340,C('yellow'),int(52*K));d.arc(bb,343,392,C('red'),int(52*K))
  for j in range(33):
   a=radians(150+242*j/32);line([(512+r*cos(a),512+r*sin(a)) for r in((362 if j%4==0 else 392),428)],'blue' if j<25 else 'red',22 if j%4==0 else 12)
  text(512,742,'VOLTS',300,84,'blue','bahnschrift',[700,100])
  a=radians(384);u=(cos(a),sin(a));v=(-u[1],u[0])
  poly([(512+u[0]*f+v[0]*g,512+u[1]*f+v[1]*g) for f,g in[(-120,34),(360,0),(-120,-34)]],'red');oval(512,512,66,'blue');oval(512,512,28,'gold')
 if name=='danger':
  for y,h in[(20,84),(918,90)]:
   for x in range(-250,1192,156):poly([(x,y),(x+h,y+h),(x+h+87,y+h),(x+87,y)],'yellow')
  text(512,262,'DANGER',900,190,'yellow')
  bolt(180,630,235,'yellow');bolt(844,630,235,'yellow')
  text(512,520,'HIGH',400,150,'ivory','bahnschrift',[700,75]);text(512,700,'VOLTAGE',470,140,'ivory','bahnschrift',[700,75]);text(512,846,'NO WET FEET',500,66,'ivory','bahnschrift',[700,90])
 if name=='carsign':
  for a,b,c in[(10,4,'blue'),(24,5,'ivory'),(43,11,'aqua')]:rr(a,a,1024-a,1024-a,100-a,c)
  poly([(150,640),(170,540),(330,500),(420,390),(640,390),(730,500),(860,540),(884,640)],'ivory')
  poly([(388,500),(450,425),(520,425),(520,500)],'aqua');poly([(550,500),(550,425),(620,425),(668,500)],'aqua')
  for x in[312,718]:oval(x,650,108,'aqua');oval(x,650,92,'blue');oval(x,650,42,'ivory')
  bolt(512,215,150,'blue');bolt(505,211,126,'yellow');text(512,862,'DRIVE-BY CHARGE',780,84,'yellow','bahnschrift',[700,80])
 if name=='cell':
  d.rectangle([0,0,S,S],C('yellow'))
  rr(0,0,1024,150,0,'blue');rr(0,874,1024,1024,0,'blue')
  text(512,430,'MEGA',880,300,'blue');text(512,690,'BATTERY',880,150,'violet')
  for x in(200,824):
   for w,h in((86,22),(22,86)):rr(x-w/2,75-h/2,x+w/2,75+h/2,2,'yellow')
   rr(x-43,938,x+43,960,2,'yellow')
 n=noise(9,9);f=noise(70,70);g=noise(420,420);fine=noise(S,S);s=noise(225,8)
 ed=np.minimum(Y,1-Y);edge=np.exp(-ed*24);drip=np.clip((s*.51+noise(60,3)*.48+f*.1+.2)*np.exp(-Y*3),0,1)
 mass=n*.036+f*.029+g*.03+fine*.024+.026*s
 if name=='yellow':mass*=.6
 if name=='wood':mass+=noise(292,4)*.076+noise(48,3)*.11
 if name=='rope':mass+=.15*np.sin((X*1024+Y*740)*tau/34)+fine*.06
 if name=='steel':mass+=.06*noise(9,750)
 if name=='copper':mass+=.05*noise(9,500)
 if name in('rub','wood'):mass+=.078*n
 if name=='water':mass+=.1*n
 wear=g*.46+fine*.18+f*.36+n*.15
 rust=np.clip((wear+edge*1.42+drip*.7-1.87)*2,0,1);chips=np.clip((wear+edge*1.12-1.83)*4,0,1)
 if name in clean:rust*=.06;chips*=.1
 a=np.array(im).astype('f')
 if name in('spark','arc','glow'):a*=(1+.03*n)[:,:,None]
 elif name=='cloud':
  # hand painted vertical ramp: indigo belly to sunlit lavender crown
  t=np.clip(1-Y+n*.05,0,1)[:,:,None]
  st=[(0,(52,36,104)),(.35,(84,62,150)),(.68,(140,118,205)),(1,(214,202,248))]
  col=np.zeros_like(a)
  for (p,c0),(q,c1) in zip(st,st[1:]):
   k=np.clip((t-p)/(q-p),0,1);m=(t>=p)
   col=np.where(m,np.array(c0)+(np.array(c1)-np.array(c0))*(k*k*(3-2*k)),col)
  a=col*(1+.012*g+.012*f)[:,:,None]
 else:
  a*=(1+mass-.26*edge-.22*drip)[:,:,None]
  lift=np.array([1,.8,.0]) if name=='yellow' else np.ones(3)
  a+=lift*np.clip((s+f*.2-1)*.15,0,.28)[:,:,None]*np.array([56,55,46])
  a+=(np.array([154,65,30])-a)*rust[:,:,None];a+=(np.array([212,203,170])-a)*chips[:,:,None]
  a+=np.maximum(0,1-abs(ed-.04)*65)[:,:,None]*15*lift
 o=np.stack([255+0*n,rough[name]+18*f+9*n+60*rust+fine*7,metal.get(name,0)+chips*44],2)
 for img,ar in[(atlas,a),(orm,o)]:img.paste(Image.fromarray(np.clip(ar,0,255).astype('uint8')),(i%N*S,i//N*S))
atlas.resize((4096,4096),Image.Resampling.LANCZOS).save('Livewire_Enamel.png');orm.resize((2048,2048),Image.Resampling.BILINEAR).save('Livewire_ORM.png')
atlas.resize((1280,1280)).save('work/atlas_small.png')
