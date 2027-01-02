# Paints the three texture sheets: Enamel (surfaces), Signs (graphics) and Water, plus the shared roughness/metal maps.
# Swatch treatment follows the water cannon's paint.py so both share the same sunburnt finish.
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
import numpy as np,random,os
from math import *
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('maps',exist_ok=True)
R=random.Random(23);np.random.seed(71)
S=1024
HEX=dict(aqua='109d9e',orange='ff9324',red='f04b26',ivory='fff0c6',blue='203648',rub='101c29',steel='9fb7b9',gold='d89340',wood='ab5830',rope='e4b977',deep='155668',tread='34495a',yellow='ffbc31',mint='63cdbb',pine='dda562',pink='ff7a5c')
C=lambda n:'#'+HEX.get(n,n)
Y,X=np.indices((S,S))/S
def noise(w,h):return np.array(Image.fromarray(np.random.normal(size=(h,w)).astype('f')).resize((S,S),Image.Resampling.BICUBIC))
class Pen:
 def __init__(s,c):s.im=Image.new('RGB',(S,S),C(c));s.d=ImageDraw.Draw(s.im)
 def text(s,x,y,t,w,h,c,ft='Archivo Black',rot=0):
  f=face(ft,242);l,a,r,b=f.getbbox(t);m=Image.new('L',(r-l,b-a));ImageDraw.Draw(m).text((-l,-a),t,font=f,fill=255)
  m=m.resize((int(w),int(h)),Image.Resampling.LANCZOS)
  if rot:m=m.rotate(rot,expand=True,resample=Image.Resampling.BICUBIC)
  s.im.paste(C(c),(int(x-m.width/2),int(y-m.height/2)),m)
 def oval(s,x,y,r,c,ry=None):ry=ry or r;s.d.ellipse((x-r,y-ry,x+r,y+ry),C(c))
 def poly(s,p,c):s.d.polygon(p,C(c))
 def rr(s,x0,y0,x1,y1,r,c):s.d.rounded_rectangle((x0,y0,x1,y1),r,fill=C(c))
 def line(s,p,c,w):s.d.line(p,C(c),w,joint='curve')
def logo(p,x,y,r,ring=True):
 if ring:
  for k,c in [(1,'blue'),(.94,'ivory'),(.843,'red')]:p.oval(x,y,k*r,c)
 def path(q,c):p.poly([(x+a*r,y+b*r) for a,b in q],c)
 for j in range(3):p.d.line((x-r*.76,y+(.07-j*.105)*r,x-r*(.07+j*.092),y+(.07-j*.105)*r),C('ivory'),int(.046*r))
 path([(-.84,.13),(-.58,.13),(-.34,.18),(-.21,.12),(-.08,-.05),(.07,-.18),(.23,-.234),(.41,-.205),(.57,-.1),(.63,.027),(.51,-.02),(.41,.006),(.4,.102),(.51,.18),(.82,.15),(.77,.38),(.59,.61),(.35,.78),(.11,.851),(-.1,.84),(-.45,.74),(-.73,.44)],'ivory')
 path([(-.76,.21),(-.38,.26),(-.16,.20),(.06,-.034),(.22,-.139),(.36,-.133),(.31,-.044),(.33,.126),(.51,.249),(.79,.235),(.68,.446),(.38,.687),(.07,.802),(-.34,.715)],'aqua')
 path([(-.69,.29),(-.31,.36),(-.09,.28),(.12,.078),(.21,.04),(.24,.2),(.42,.33),(.728,.36),(.53,.585),(.29,.754),(0,.81),(-.3,.756),(-.5,.622)],'blue')
def wrench(p,x,y,l,w,a,c):
 def q(u,v):return x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)
 p.poly([q(-l,-w),q(l,-w),q(l,w),q(-l,w)],c)
 for s in (-1,1):
  cx=s*l*1.0;r=w*2.5
  jaw=[]
  for k in range(33):
   t=.62+(tau-1.24)*k/32;jaw.append((cx+s*r*cos(t),r*sin(t)))
  jaw+=[(cx+s*r*.1,-r*.42),(cx-s*r*.12,0),(cx+s*r*.1,r*.42)]
  p.poly([q(u,v) for u,v in jaw],c)
def surface(i,n):
 p=Pen({'hazard':'yellow'}.get(n,n));d=p.d
 if n in('wood','pine'):
  cs=['#9c4823','#b76233','#c8773e'] if n=='wood' else ['#c98b4a','#eab877','#d59a57']
  for j in range(68):
   x=R.uniform(0,S);f=R.random()*8;d.line([(x+6*sin(y/108+f)+1.6*sin(y/53+f*3),y) for y in range(0,1080,10)],R.choice(cs),R.randint(1,7))
 if n=='rope':
  for j in range(-40,80):d.line((j*34,0,j*34-740,S),'#ae7842',7)
 if n=='tread':
  for a in range(-1,17):
   for b in range(-1,17):
    x,y=a*64+32,b*64+32;s=18 if (a+b)%2 else -18
    d.line((x-18,y-s,x+18,y+s),'#4f6776',11);d.line((x-18,y-s-3,x+18,y+s-3),'#6b8492',3)
 if n=='hazard':
  for x in range(-1024,1100,256):p.poly([(x,S),(x+128,S),(x+128+S,0),(x+S,0)],'blue')
 return p.im
def sign(n):
 p=Pen('blue');d=p.d
 def frame(cs=(('blue',10,100),('ivory',26,88),('aqua',48,68))):
  for c,a,r in cs:p.rr(a,a,S-a,S-a,r,c)
 def screws():
  for x in (92,932):
   for y in (92,932):p.oval(x,y,20,'blue');p.oval(x,y,13,'steel')
 if n=='badge':
  frame();screws();p.text(512,300,'HIGH',720,300,'ivory');p.text(512,640,'TIDE',720,300,'ivory')
  p.d.line([(150+k*7.24,868+20*sin(k*.36)) for k in range(101)],C('yellow'),26)
 if n=='dial':
  p=Pen('blue')
  for r,c in [(510,'blue'),(478,'gold'),(440,'fff6de')]:p.oval(512,512,r,c)
  for a0,a1,c in [(135,195,'red'),(195,270,'yellow'),(270,405,'aqua')]:p.d.arc((130,130,894,894),a0,a1,C(c),70)
  for j in range(28):
   a=radians(135+270*j/27);p.d.line([(512+r*cos(a),512+r*sin(a)) for r in (300 if j%9==0 else 330,388)],C('blue'),15 if j%9 else 24)
  p.text(512,730,'WATER',330,86,'blue','Barlow')
 if n=='danger':
  for y,h in [(62,84),(878,90)]:
   for x in range(-250,1192,156):p.poly([(x,y),(x+h,y+h),(x+h+87,y+h),(x+87,y)],'yellow')
  p.text(512,322,'NO SURFING',930,185,'yellow');p.text(512,575,'THIS MEANS YOU',900,150,'ivory','Barlow Condensed');p.text(512,755,'- THE TANK',560,96,'ivory','Barlow')
 if n=='logo':logo(p,512,512,500)
 if n=='wrench':
  p=Pen('blue')
  for r,c in [(511,'blue'),(470,'ivory'),(425,'yellow')]:p.oval(512,512,r,c)
  wrench(p,512,512,205,58,radians(-45),'blue')
 if n=='garage':
  frame((('blue',0,10),('ivory',22,60),('red',52,46)))
  p.text(512,530,'GARAGE',850,560,'ivory')
 if n=='chevron':
  p=Pen('red')
  for y in (-60,460,980):p.poly([(130,y+330),(512,y),(894,y+330),(894,y+560),(512,y+230),(130,y+560)],'ivory')
 if n=='spiral':
  p=Pen('ivory')
  pts=[(512+(12+r)*cos(t),512+(12+r)*sin(t)) for t,r in [(k*.09,k*.09*24) for k in range(232)]]
  for a in pts:p.oval(a[0],a[1],37,'blue')
 if n=='tools':
  p=Pen('deep')
  for x in range(40,1024,48):
   for y in range(40,1024,48):p.oval(x,y,6,'blue')
  p.d.rectangle((0,0,1023,1023),outline=C('gold'),width=26)
  for k,(x,l) in enumerate([(150,170),(270,140),(385,115)]):wrench(p,x,330,l,26,pi/2,'steel')
  for k,(x,c) in enumerate([(520,'red'),(610,'yellow'),(700,'orange')]):p.rr(x-24,130,x+24,310,20,c);p.d.rectangle((x-9,310,x+9,500),C('steel'))
  p.rr(800,130,850,540,14,'wood');p.rr(745,120,915,215,18,'steel')
  p.d.arc((110,610,430,930),20,340,C('red'),44);p.rr(520,650,900,890,26,'red');p.rr(545,720,875,745,6,'blue');p.rr(640,615,780,660,14,'steel')
  p.text(710,820,'TINA',180,72,'ivory')
 if n=='screen':
  p=Pen('0b2230');p.rr(24,24,1000,1000,70,'0c3a49')
  for y in range(60,980,26):p.d.line((40,y,984,y),'#0f4757',5)
  for x in (330,700):p.oval(x,560,112,'39f0d0');p.oval(x,560,60,'0c3a49')
  p.d.line([(190,500),(210,400),(380,370),(450,240),(650,240),(720,370),(850,410),(850,520)],C('39f0d0'),30,joint='curve')
  p.rr(120,790,904,890,40,'0b2230');p.rr(140,806,680,874,30,'yellow');p.text(512,140,'REPAIR',430,96,'ff7a5c')
 if n=='bandaid':
  p=Pen('e9b184');p.rr(330,60,694,964,40,'fbe0bd')
  for x in (90,170,250,774,854,934):
   for y in range(130,960,130):p.oval(x,y,15,'c98d5f')
 if n=='checker':
  p=Pen('ivory')
  for a in range(8):
   for b in range(8):
    if (a+b)%2:p.d.rectangle((a*128,b*128,a*128+127,b*128+127),C('blue'))
 if n=='iris':
  p=Pen('blue')
  for k in range(60):
   t=k/59;c=[int(a+(b-a)*t) for a,b in zip((6,86,110),(42,226,206))];p.d.ellipse((512-500*(1-t*.55),)*2+(512+500*(1-t*.55),)*2,tuple(c))
  for k in range(72):
   a=tau*k/72;p.d.line((512+260*cos(a),512+260*sin(a),512+470*cos(a),512+470*sin(a)),'#0a7f8c' if k%2 else '#5ff2dd',7)
  p.d.ellipse((8,8,1016,1016),outline=C('blue'),width=64)
 if n=='drive':
  frame((('blue',0,10),('ivory',22,60),('blue',46,46)));p.text(512,330,'DRIVE THRU',880,250,'yellow');p.text(512,700,'CAR WASH + REPAIRS',880,190,'ivory','Barlow Condensed')
 if n=='clear':
  frame((('blue',0,10),('yellow',22,60),('blue',50,46)));p.text(512,320,'SURFERS',860,210,'ivory');p.text(512,665,'KEEP OUT',860,290,'yellow')
 if n=='duckeye':
  p=Pen('rub');p.oval(380,340,170,'ffffff');p.oval(650,690,80,'9fd8ff')
 return p.im
ROUGH=dict(aqua=80,orange=78,red=85,ivory=101,blue=109,rub=178,steel=83,gold=95,wood=180,rope=186,deep=90,tread=140,yellow=83,hazard=110,mint=88,pine=186)
METAL=dict(aqua=51,orange=37,red=30,ivory=17,blue=90,steel=205,gold=176,deep=77,tread=90,yellow=40,hazard=20,mint=30)
def weather(im,n,k=1.):
 a0=noise(9,9);f=noise(70,70);g=noise(420,420);fine=noise(1024,1024);s=noise(225,8)
 e=np.minimum(np.minimum(Y,1-Y),np.minimum(X,1-X)+.012) if n in('mint','pine','tread') else np.minimum(Y,1-Y)
 edge=np.exp(-e*24);drip=np.clip((s*.51+noise(60,3)*.48+f*.1+.2)*np.exp(-Y*3),0,1)
 mass=a0*.036+f*.029+g*.03+fine*.022+.026*s
 if n in('wood','pine'):mass+=noise(292,4)*.076+noise(48,3)*.09
 if n=='rope':mass+=.15*np.sin((X*1024+Y*740)*tau/34)+fine*.06
 if n=='steel':mass+=.06*noise(9,750)
 wear=g*.46+fine*.18+f*.36+a0*.15
 rust=np.clip((wear+edge*1.42+drip*.7-1.87)*2,0,1);chips=np.clip((wear+edge*1.12-1.83)*4,0,1)
 if n in('rub','wood','rope','pine') or k<1:rust*=.08;chips*=.12
 if n in('ivory','mint'):rust*=.4
 a=np.array(im).astype('f')*(1+k*(mass-.24*edge-.2*drip))[:,:,None]
 a+=np.clip((s+f*.2-1)*.15,0,.28)[:,:,None]*np.array([56,55,46])*k
 a+=(np.array([154,65,30])-a)*rust[:,:,None];a+=(np.array([202,195,158])-a)*chips[:,:,None]
 a+=np.maximum(0,1-abs(edge-.04)*65)[:,:,None]*15*k
 r=ROUGH.get(n,100);m=METAL.get(n,0)
 return a,np.stack([255+0*a0,r+18*f+9*a0+60*rust+fine*7,m+chips*44],2)
def sheet(name,names,fn,k):
 A=Image.new('RGB',(4096,4096));O=Image.new('RGB',(4096,4096),(255,110,0))
 for i,n in enumerate(names):
  a,o=weather(fn(i,n),n,k)
  for img,ar in ((A,a),(O,o)):img.paste(Image.fromarray(np.clip(ar,0,255).astype('uint8')),(i%4*S,i//4*S))
 if k<1:A=A.resize((2048,2048),Image.Resampling.LANCZOS)
 A.save(f'maps/{name}.png',compress_level=6);O.resize((A.width//2,)*2,Image.Resampling.BILINEAR).save(f'maps/{name}_ORM.png')
SURF=['aqua','orange','red','ivory','blue','rub','steel','gold','wood','rope','deep','tread','yellow','hazard','mint','pine']
SIGN=['badge','dial','danger','logo','wrench','garage','chevron','spiral','tools','screen','bandaid','checker','iris','drive','clear','duckeye']
sheet('Enamel',SURF,surface,1.);sheet('Signs',SIGN,lambda i,n:sign(n),.6)
# --- water: 2x2 cells of 1024. side column | surface | jet | foam
def lerp(a,b,t):return np.array(a)*(1-t[...,None])+np.array(b)*t[...,None]
def wav(fx,fy,ph,k=1):return np.sin(tau*(fx*X+fy*Y)+ph+k*np.sin(tau*(X*2+Y*1)+ph*2))
W=Image.new('RGB',(2048,2048))
# side column, tiles in X
a=lerp((58,226,238),(0,84,186),np.clip(Y**.8,0,1))
b=np.zeros((S,S))
for fx,fy,ph in [(1,-2.3,0),(2,-3.1,2),(1,-4.4,4)]:b+=np.clip(wav(fx,fy,ph,1.3)-.72,0,1)*2.2
a+=b[...,None]*np.array([20,42,38])*(1-Y*.65)[...,None]
im=Image.fromarray(np.clip(a,0,255).astype('uint8'));d=ImageDraw.Draw(im,'RGBA')
for k in range(150):
 x=R.random()*S;y=S*R.random()**.8;r=R.choice([3,4,5,7,10,15])
 for dx in(-S,0,S):d.ellipse((x+dx-r,y-r,x+dx+r,y+r),outline=(190,250,255,170),width=3);d.arc((x+dx-r*.6,y-r*.6,x+dx+r*.6,y+r*.6),180,280,(255,255,255,230),3)
W.paste(im,(0,0))
# surface, tiles in X (X runs round the tank)
f=(np.sin(tau*(Y*7+.35*np.sin(tau*X*2)))+np.sin(tau*(Y*13+.3*np.sin(tau*(X*3+.2)))))*.5
a=lerp((0,150,214),(66,222,236),np.clip(.5+.32*f+.12*wav(2,1,1),0,1))
st=np.clip(np.sin(tau*(Y*9+.22*np.sin(tau*X*3)+.1*np.sin(tau*X*7)))-.9,0,1)*10*(np.clip(np.sin(tau*(X*2+Y*3.3))+.35,0,1))
a+=(np.array([236,255,252])-a)*np.clip(st,0,1)[...,None]
W.paste(Image.fromarray(np.clip(a,0,255).astype('uint8')),(S,0))
# jet: long streaks along Y
s1=np.sin(tau*X*9+1.4*np.sin(tau*Y*.8))*.5+np.sin(tau*X*17+1.1*np.sin(tau*Y*1.3+2))*.5
a=lerp((18,150,232),(150,238,250),np.clip(.42+.55*s1,0,1));a+=(np.array([245,255,255])-a)*np.clip(s1*3-2.1,0,1)[...,None]
W.paste(Image.fromarray(np.clip(a,0,255).astype('uint8')),(0,S))
n=noise(14,14)*.5+noise(40,40)*.3
a=lerp((206,244,250),(255,255,255),np.clip(.6+n*.6,0,1))
W.paste(Image.fromarray(np.clip(a,0,255).astype('uint8')),(S,S))
W.save('maps/Water.png')
# --- glass, one bay per tile: soft tint, bright painted glints
A=.13+0*X
g=np.zeros((S,S))
for x0,w in [(.19,.055),(.285,.018),(.74,.026)]:
 u=X-.0-(x0+(1-Y)*.12);g=np.maximum(g,np.clip((w-abs(u))/.007,0,1)*np.clip((Y-.07)*12,0,1)*np.clip((.9-Y)*12,0,1))
edge=np.clip((.03-np.minimum(X,1-X))/.03,0,1)*.32
al=np.clip(A+g*.38+edge,0,1)
rgb=lerp((150,226,232),(255,255,255),np.clip(g+edge*.5,0,1))
Image.fromarray(np.dstack([rgb,al*255]).clip(0,255).astype('uint8'),'RGBA').save('maps/Glass.png')
