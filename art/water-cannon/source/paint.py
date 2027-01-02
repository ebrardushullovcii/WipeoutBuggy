from PIL import Image,ImageDraw,ImageFont
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
import numpy as np,math,random
from math import *
R=random.Random(11);np.random.seed(131)
S=1024
atlas=Image.new('RGB',(4096,4096))
orm=Image.new('RGB',atlas.size)
pal=['109d9e','ff9324','f04b26','fff0c6','203648','101c29','9fb7b9','d89340','ab5830','e4b977','155668','009cdc','ffbc31','139898','ff8821','132d43']
def C(i):return '#'+pal[i] if type(i)==int else '#'+i
def noise(w,h):
 return np.array(Image.fromarray(np.random.normal(size=(h,w)).astype('f')).resize((S,S),Image.Resampling.BICUBIC))
Y,X=np.indices((S,S))/S
def text(x,y,txt,w,h,c,ft='Archivo Black'):
 f=face(ft,242)
 l,t,r,b=f.getbbox(txt);img=Image.new('L',(r-l,b-t));ImageDraw.Draw(img).text((-l,-t),txt,font=f,fill=255)
 im.paste(C(c),(int(x-w/2),int(y-h/2),int(x-w/2)+w,int(y-h/2)+h),img.resize((w,h),Image.Resampling.LANCZOS))
def oval(x,y,r,c): d.ellipse((x-r,y-r,x+r,y+r),C(c))
def poly(p,c):d.polygon(p,C(c))
def logo(x,y,r):
 for k,c in [(1,4),(.94,3),(.843,2)]:oval(x,y,k*r,c)
 def path(p,c):poly([(x+a*r,y+b*r) for a,b in p],c)
 for j in range(3):d.line((x-r*.76,y+(.07-j*.105)*r,x-r*(.07+j*.092),y+(.07-j*.105)*r),C(3),int(.046*r))
 path([(-.84,.13),(-.58,.13),(-.34,.18),(-.21,.12),(-.08,-.05),(.07,-.18),(.23,-.234),(.41,-.205),(.57,-.1),(.63,.027),(.51,-.02),(.41,.006),(.4,.102),(.51,.18),(.82,.15),(.77,.38),(.59,.61),(.35,.78),(.11,.851),(-.1,.84),(-.45,.74),(-.73,.44)],3)
 path([(-.76,.21),(-.38,.26),(-.16,.20),(.06,-.034),(.22,-.139),(.36,-.133),(.31,-.044),(.33,.126),(.51,.249),(.79,.235),(.68,.446),(.38,.687),(.07,.802),(-.34,.715)],0)
 path([(-.69,.29),(-.31,.36),(-.09,.28),(.12,.078),(.21,.04),(.24,.2),(.42,.33),(.728,.36),(.53,.585),(.29,.754),(0,.81),(-.3,.756),(-.5,.622)],4)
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
  for a,b,c in [(10,4,3),(24,5,4),(43,11,0)]:d.rounded_rectangle((a,a,1024-a,1024-a),100-a,fill=C(c))
  text(512,425,'01',721,555,3)
  text(516,828,'R I P T I D E',751,115,3,'Barlow')
  for x in [90,934]:
   for y in [90,934]:oval(x,y,20,4);oval(x,y,14,6)
 if i==14:
  # gauge
  for r,c in [(510,4),(475,3),(440,'fff6de')]:oval(512,512,r,c)
  for j in range(41):
   a=radians(135+270*j/40);c=4 if j<32 else 2
   d.line([(512+r*cos(a),512+r*sin(a)) for r in (340 if j%4==0 else 382,425)],C(c),14 if j%4 else 23)
  d.arc((198,198,826,826),265,334,C(0),35);d.arc((198,198,826,826),339,405,C(2),35)
  text(512,720,'PSI',226,94,4,'Barlow')
  poly([(404,587),(545,559),(810,266),(475,453)],2);oval(512,512,66,4);oval(512,512,28,7)
 if i==15:
  for y,h in [(62,84),(854,90)]:
   for x in range(-250,1192,156):poly([(x,y),(x+h,y+h),(x+h+87,y+h),(x+87,y)],12)
  text(512,324,'DANGER',915,190,12)
  text(512,596,'HIGH PRESSURE',910,160,3,'Barlow Condensed')
  text(512,761,'KEEP CLEAR',620,79,3,'Barlow')
 n=noise(9,9);f=noise(70,70);g=noise(420,420);fine=noise(1024,1024);s=noise(225,8)
 edges=np.minimum(Y,1-Y);edge=np.exp(-edges*24);drip=np.clip((s*.51+noise(60,3)*.48+f*.1+.2)*np.exp(-Y*3),0,1)
 mass=n*.036+f*.029+g*.035+fine*.029+.026*s
 if i==8:mass+=noise(292,4)*.076+noise(48,3)*.11
 if i==9:mass+=.15*np.sin((X*1024+Y*740)*tau/34)+fine*.08
 if i==6:mass+=.06*noise(9,750)
 if i in [5,8]:mass+=.078*n
 if i==11:mass+=.12*n
 wear=g*.46+fine*.18+f*.36+n*.15
 rust=np.clip((wear+edge*1.42+drip*.7-1.87)*2,0,1)
 chips=np.clip((wear+edge*1.12-1.83)*4,0,1)
 if i in [5,8,9,11,12,13,14,15]:rust*=.08;chips*=.12
 a=np.array(im).astype('f')*(1+mass-.26*edge-.22*drip)[:,:,None]
 a+=np.clip((s+f*.2-1)*.15,0,.28)[:,:,None]*np.array([56,55,46])
 a+=(np.array([154,65,30])-a)*rust[:,:,None]
 a+=(np.array([202,195,158])-a)*chips[:,:,None]
 a+=np.maximum(0,1-abs(edges-.04)*65)[:,:,None]*15
 rough=[80,78,85,101,109,178,83,95,180,186,90,48,83,93,79,110][i]
 metal=[51,37,42,17,113,0,205,176,0,0,77,0,57,48,37,8][i]
 o=np.stack([255+0*n,rough+18*f+9*n+60*rust+fine*7,metal+chips*44],2)
 for img,ar in [(atlas,a),(orm,o)]:
  img.paste(Image.fromarray(np.clip(ar,0,255).astype('uint8')),(i%4*S,i//4*S))
atlas.save('work/Enamel.png',compress_level=2);orm.resize((2048,2048),Image.Resampling.BILINEAR).save('work/Salt.png')
