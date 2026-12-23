from PIL import Image,ImageDraw,ImageFont
import numpy as np,math,random,os
from math import *
R=random.Random(11);R2=random.Random(5);np.random.seed(131)
S=1024
atlas=Image.new('RGB',(4096,2048))
orm=Image.new('RGB',atlas.size)
pal=['18adaa','ffad21','f33530','fff4da','1e3359','10162b','acc9d6','eb9428','bd6333','dbb974','17608f','04bcfe','10b6c3','137fb4','ff8821','132d43',
 '9af9ff','4fdefa','267de1','ddefff','594bd5','ca2952','53e2cc','7627cc','16263f','ffc348','2889be','eaffff','ff4655','fd7422','fff7e2','51bbe7']
def C(i):return '#'+pal[i] if type(i)==int else '#'+i
def noise(w,h):
 return np.array(Image.fromarray(np.random.normal(size=(h,w)).astype('f')).resize((S,S),Image.Resampling.BICUBIC))
Y,X=np.indices((S,S))/S
def font(ft,size):
 mac='/System/Library/Fonts/Supplemental/'+ft+'.ttf'
 if os.path.exists(mac):return ImageFont.truetype(mac,size)
 if ft=='Arial Black':return ImageFont.truetype('C:/Windows/Fonts/ariblk.ttf',size)
 f=ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf',size);f.set_variation_by_axes([700,75 if 'Condensed' in ft else 100]);return f
def text(x,y,txt,w,h,c,ft='Arial Black'):
 f=font(ft,242)
 l,t,r,b=f.getbbox(txt);img=Image.new('L',(r-l,b-t));ImageDraw.Draw(img).text((-l,-t),txt,font=f,fill=255)
 im.paste(C(c),(int(x-w/2),int(y-h/2),int(x-w/2)+w,int(y-h/2)+h),img.resize((w,h),Image.Resampling.LANCZOS))
def oval(x,y,r,c): d.ellipse((x-r,y-r,x+r,y+r),C(c))
def poly(p,c):d.polygon(p,C(c))
def flake(x,y,r,c):
 for j in range(6):
  a=j*pi/3
  def pt(l,h):return x+r*(sin(a)*l+cos(a)*h),y+r*(cos(a)*l-sin(a)*h)
  for k in [-1,1]:
   d.line([pt(.41,0),pt(.673,.28*k)],C(c),int(r*.113))
  d.line([pt(0,0),pt(1,0)],C(c),int(r*.125))
  oval(*pt(1,0),r*.085,c)
 oval(x,y,r*.24,c)
def logo(x,y,r):
 for k,c in [(1,4),(.948,3),(.848,10)]:oval(x,y,k*r,c)
 flake(x,y,r*.703,3)
for i,p in enumerate(pal):
 im=Image.new('RGB',(S,S),C(i));d=ImageDraw.Draw(im)
 if i==8:
  for j in range(68):
   x=R.uniform(0,1024);phase=R.random()*8
   d.line([(x+6*sin(y/108+phase)+1.6*sin(y/53+phase*3),y) for y in range(0,1080,10)],R.choice(['#9c4823','#b76233','#c8773e']),R.randint(1,7))
 if i==9:
  for j in range(-40,80):d.line((j*34,0,j*34-740,1024),'#ae7842',7)
 if i==11:
  for k in range(110):
   x=R.randrange(1024);y=R.randrange(1024);r=R.randint(5,42);d.arc((x-r,y-r,x+r,y+r),90,278,'#82fcff',3)
 if i==12:
  logo(512,512,490)
 if i==13:
  for a,b,c in [(10,4,3),(24,5,4),(43,10,10)]:d.rounded_rectangle((a,a,1024-a,1024-a),100-a,fill=C(c))
  text(512,400,'02',700,520,3)
  text(512,806,'BRAIN FREEZE',800,150,3,'DIN Condensed Bold')
  for x in [90,934]:
   for y in [90,934]:oval(x,y,20,4);oval(x,y,14,6)
 if i==14:
  # gauge
  for r,c in [(510,4),(475,3),(440,'fff6de')]:oval(512,512,r,c)
  for j in range(41):
   a=radians(135+270*j/40);c=4 if j<32 else 2
   d.line([(512+r*cos(a),512+r*sin(a)) for r in (340 if j%4==0 else 382,425)],C(c),14 if j%4 else 23)
  d.arc((198,198,826,826),265,334,C(0),35);d.arc((198,198,826,826),339,405,C(2),35)
  text(512,720,'COLD',226,94,4,'DIN Alternate Bold')
  poly([(404,587),(545,559),(810,266),(475,453)],2);oval(512,512,66,4);oval(512,512,28,7)
 if i==15:
  for y,h in [(62,84),(854,90)]:
   for x in range(-250,1192,156):poly([(x,y),(x+h,y+h),(x+h+87,y+h),(x+87,y)],1)
  text(512,324,'DANGER',915,190,1)
  text(512,596,'ICE HAZARD',910,160,3,'DIN Condensed Bold')
  text(512,761,'NO LICKING',620,79,3,'DIN Alternate Bold')
 if i in [16,17,18,31]:
  for j in range(75):
   x,y=R.randrange(1024),R.randrange(1024)
   poly([(x,y),(x+R.randrange(1,32),y+R.randrange(-66,99)),(x+R.randrange(14,45),y+R.randrange(15,77))],R.choice([16,17,31]) if i!=18 else 26)
 if i==24:
  oval(512,512,481,2);oval(512,512,409,5)
  text(512,512,'2x',688,485,3)
 if i==25:
  oval(512,512,502,4);oval(512,512,450,3)
  text(512,512,'02',756,530,4)
 if i==26:
  for j in range(8):
   for k in range(2):d.line([(j*128+64,64+k*448),(j*128+64,380+k*448)],C(19),12)
 if i==30:
  for j in range(31):
   y=20+32*j
   d.line((200 if j%5==0 else 500,y,850,y),C(4),18 if j%5==0 else 10)
 # tiles 11, 14, 23 and 26 were spare; they now hold the tier signs and the rink
 if i==11:
  d.rectangle((0,0,1024,1024),C(3))
  for x in range(-1024,1100,512):poly([(x,1024),(x+256,1024),(x+1280,0),(x+1024,0)],2)
 if i==14:
  d.rectangle((0,0,1024,1024),C(5))
  for r,c in [(512,5),(490,25),(446,5),(424,25)]:poly([(512,512-r),(512+r,512),(512,512+r),(512-r,512)],c)
  def car(x,y,a=-.24):return 512+x*cos(a)-y*sin(a),420+x*sin(a)+y*cos(a)
  poly([car(*q) for q in [(-128,-20),(-92,-128),(92,-128),(128,-20),(166,8),(166,92),(-166,92),(-166,8)]],5)
  poly([car(*q) for q in [(-88,-24),(-66,-98),(66,-98),(88,-24)]],25)
  for x in [-1,1]:
   poly([car(x*u,v) for u,v in [(92,80),(158,80),(158,146),(92,146)]],5)
   oval(*car(x*122,40),23,25)
   d.line([(512+x*92+46*sin(k/11*pi*2+.5),586+k*15.5) for k in range(12)],C(5),40,joint='curve')
 if i==23:
  d.rectangle((0,0,1024,1024),C('8fe6ff'))
  for j in range(26):
   x,y=R2.randrange(1024),R2.randrange(1024);w,h=R2.randint(60,260),R2.randint(30,120)
   d.ellipse((x-w,y-h,x+w,y+h),C(R2.choice(['7bdcfb','a6eeff','9beaff'])))
  for j in range(17):
   x,y=R2.randrange(1024),R2.randrange(1024);r=R2.randint(170,560);a=R2.randrange(360);l=R2.randint(35,95)
   for o in [0,26]:d.arc((x-r-o,y-r-o,x+r+o,y+r+o),a,a+l,C('f4ffff'),9)
  for j in range(9):
   x,y=R2.randrange(1024),R2.randrange(1024);a=R2.random()*tau
   for k in range(6):
    q=(x+cos(a)*R2.randint(35,90),y+sin(a)*R2.randint(35,90));d.line([(x,y),q],C('3aa9dc'),7);x,y=q;a+=R2.uniform(-.8,.8)
 if i==26:
  for r,c in [(512,4),(496,30),(446,2)]:poly([(512+r/cos(pi/8)*cos(pi/8+k*pi/4),512+r/cos(pi/8)*sin(pi/8+k*pi/4)) for k in range(8)],c)
  text(512,512,'STOP',760,330,30,'DIN Condensed Bold')
 n=noise(9,9);f=noise(70,70);g=noise(420,420);fine=noise(1024,1024);s=noise(225,8)
 edges=np.minimum(Y,1-Y);edge=np.exp(-edges*24);drip=np.clip((s*.51+noise(60,3)*.48+f*.1+.2)*np.exp(-Y*3),0,1)
 mass=n*.036+f*.029+g*.035+fine*.029+.026*s
 if i==8:mass+=noise(292,4)*.076+noise(48,3)*.11
 if i==9:mass+=.15*np.sin((X*1024+Y*740)*tau/34)+fine*.08
 if i==6:mass+=.06*noise(9,750)
 if i in [5,8]:mass+=.078*n
 if i==23:mass*=.35
 if i in [16,17,18,31]:mass+=.36*(.5-Y)+.065*f
 if i in [19,27]:mass+=.23*(.5-Y);mass*=.61
 wear=g*.46+fine*.18+f*.36+n*.15
 rust=np.clip((wear+edge*1.42+drip*.7-1.87)*2,0,1)
 chips=np.clip((wear+edge*1.12-1.83)*4,0,1)
 if i>=11 or i in [5,8,9]:rust*=.08;chips*=.12
 a=np.array(im).astype('f')*(1+mass-.26*edge-.22*drip)[:,:,None]
 a+=np.clip((s+f*.2-1)*.15,0,.28)[:,:,None]*np.array([56,55,46])
 a+=(np.array([154,65,30])-a)*rust[:,:,None]
 a+=(np.array([202,195,158])-a)*chips[:,:,None]
 a+=np.maximum(0,1-abs(edges-.04)*65)[:,:,None]*15
 rough=[80,78,85,101,109,178,83,95,180,186,90,84,83,93,79,110,50,57,59,157,74,104,82,34,90,90,80,53,55,80,93,63][i]
 metal=[51,37,42,17,113,0,205,176,0,0,77,0,57,48,37,8,15,30,45,0,57,5,46,0,15,4,8,12,20,36,40,16][i]
 o=np.stack([255+0*n,rough+18*f+9*n+60*rust+fine*7,metal+chips*44],2)
 for img,ar in [(atlas,a),(orm,o)]:
  img.paste(Image.fromarray(np.clip(ar,0,255).astype('uint8')).resize((512,512),Image.Resampling.LANCZOS),(i%8*512,i//8*512))
atlas.save('../work/Enamel.png',compress_level=2);orm.resize((2048,1024),Image.Resampling.BILINEAR).save('../work/Salt.png')
