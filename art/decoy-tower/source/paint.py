# Paints Phony_Paint.png and Phony_ORM.png. Pillow + NumPy + macOS fonts. Same worn enamel recipe as the other towers, on very cheap plywood.
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,random,os
from math import *
from sheet import *
os.chdir(os.path.dirname(os.path.abspath(__file__)));os.makedirs('../work',exist_ok=True)
R=random.Random(5);np.random.seed(55)
HEX=dict(aqua='109d9e',orange='ff9324',red='f04b26',ivory='fff0c6',blue='203648',steel='9fb7b9',gold='f7ae24',wood='ab5830',ply='dcaa68',card='c08a52',tape='a9b0ab',rope='e4b977',yellow='ffbc31',pink='ff2f86',rub='141f2b',iron='27313c',
 fur='ff5da4',curtain='e81f72',glow='ffd76a',mouth='4a1226',water='2cb4e8',leaf='4f9a2f',scorch='3a3431',deep='a5104c')
C=lambda n:'#'+HEX.get(n,n)
rgb=lambda n:tuple(int(HEX.get(n,n)[i:i+2],16) for i in(0,2,4))
FD='/System/Library/Fonts/Supplemental/'
def noise(w,h,W,H):return np.asarray(Image.fromarray(np.random.normal(size=(h,w)).astype('f')).resize((W,H),Image.Resampling.BICUBIC))
class Pen:
 def __init__(s,w,h,c,k=1):s.W,s.H,s.k=w,h,k;s.im=Image.new('RGB',(w,h),C(c));s.d=ImageDraw.Draw(s.im)
 def text(s,x,y,t,w,h,c,ft='Arial Black.ttf',rot=0,idx=0):
  f=ImageFont.truetype(ft if '/' in ft else FD+ft,240,index=idx);l,a,r,b=f.getbbox(t);m=Image.new('L',(r-l+8,b-a+8));ImageDraw.Draw(m).text((4-l,4-a),t,font=f,fill=255)
  m=m.resize((max(1,int(w)),max(1,int(h))),Image.Resampling.LANCZOS)
  if rot:m=m.rotate(rot,expand=True,resample=Image.Resampling.BICUBIC)
  s.im.paste(C(c),(int(x-m.width/2),int(y-m.height/2)),m)
 def oval(s,x,y,r,c,ry=None):ry=ry or r;s.d.ellipse((x-r,y-ry,x+r,y+ry),C(c))
 def poly(s,p,c):s.d.polygon([tuple(q) for q in p],C(c))
 def rr(s,a,b,c,e,r,col):s.d.rounded_rectangle((a,b,c,e),r,fill=C(col))
 def line(s,p,c,w):s.d.line([tuple(q) for q in p],C(c),int(w),joint='curve')
 def star(s,x,y,r,c,q=.47,a0=0):s.poly([(x+(r if i%2==0 else r*q)*sin(pi*i/5+a0),y-(r if i%2==0 else r*q)*cos(pi*i/5+a0)) for i in range(10)],c)
def tint(c,a):return tuple(max(0,min(255,int(v*(1+a)))) for v in rgb(c))
def grain(p,x0,x1,y0,y1,dark,n,w=(1,4)):
 for _ in range(n):
  x=R.uniform(x0,x1);f=R.random()*8;a=R.uniform(2,7);p.d.line([(x+a*sin(y/97+f)+1.5*sin(y/41+f*3),y) for y in range(int(y0),int(y1)+12,12)],dark if isinstance(dark,str) else R.choice(dark),R.randint(*w))
# ───────── the mural ─────────
W,H=MURAL[2:];PX=W/(2*pi*RM);PZ=H/(Z1-Z0)
X=lambda x:W/2+x*PX
Y=lambda z:(Z1-z)*PZ
def wob(pts,a=.02):return [(X(x+R.uniform(-a,a)),Y(z+R.uniform(-a,a))) for x,z in pts]
p=Pen(W,H,'ply');NP=28
for i in range(NP):
 a=W*i/NP;t=R.uniform(-.08,.06);p.d.rectangle((a,0,a+W/NP,H),tint('ply',t));grain(p,a,a+W/NP,0,H,['#c18d4c','#cf9c58','#e8bd7f','#b9813f'],26)
 for _ in range(2):   # knots
  x,y=a+R.uniform(30,W/NP-30),R.uniform(0,H);p.oval(x,y,15,'a06d35',22);p.oval(x,y,8,'7d4f22',12)
raw=np.asarray(p.im).astype('f')
EDGE=6.25                        # he only paid for the front
def brush(z0,z1,cols,n,x0=-EDGE,x1=EDGE,th=(16,34),frac=(.12,.4)):
 'hand painted: long uneven strokes, one over the other'
 for i in range(n):
  z=z1+(z0-z1)*((i+R.random())/n);l=(x1-x0)*R.uniform(*frac);x=R.uniform(x0-l*.4,x1-l*.6);a,b=max(x0+R.uniform(-.2,.15),x),min(x1+R.uniform(-.15,.2),x+l);t=(z1-z)/(z1-z0);k=min(len(cols)-2,int(t*(len(cols)-1)));f=t*(len(cols)-1)-k
  c=[u*(1-f)+v*f for u,v in zip(rgb(cols[k]),rgb(cols[k+1]))];g=R.uniform(-.05,.07);w=R.randint(*th);dz=R.uniform(-.04,.04)
  p.d.line([(X(a+(b-a)*j/9),Y(z+dz*j/9+.012*sin(j*1.7+i))) for j in range(10)],tuple(int(max(0,min(255,v*(1+g)))) for v in c),w,joint='curve')
  for e in(a,b):p.d.ellipse((X(e)-w*.45,Y(z)-w*.45,X(e)+w*.45,Y(z)+w*.45),tuple(int(max(0,min(255,v*(1+g)))) for v in c))
def ragged(z0,z1,c,x0=-EDGE,x1=EDGE):
 n=44;L=[(x0+R.uniform(-.28,.12),z0+(z1-z0)*j/n) for j in range(n+1)];Q=[(x1+R.uniform(-.12,.28),z1+(z0-z1)*j/n) for j in range(n+1)];p.poly([(X(a),Y(b)) for a,b in L+Q],c)
def drip(x,z,l,c,w=9):
 p.line([(X(x),Y(z)),(X(x)+1,Y(z-l))],c,w);p.oval(X(x)+1,Y(z-l),w*.8,c,w*1.1)
ragged(6.45,10.72,'1e8fd0');brush(6.45,10.68,['69e0ea','35c0ea','1f97dd','1a72c4','165cab'],230)
# the "water line", clearly drawn by someone who has never seen water
p.line([(X(-6.1+12.2*j/160),Y(10.22+.13*sin(j*.62))) for j in range(161)],'ivory',13);p.line([(X(-6.0+12*j/160),Y(10.0+.11*sin(j*.62+.6))) for j in range(30,120)],'ivory',7)
for x,w in((-5.2,.20),(-4.75,.08),(-3.25,.09),(3.35,.2),(3.75,.08),(5.5,.12)):   # glints
 p.poly(wob([(x,9.75),(x+w,9.8),(x+w-.22,7.1),(x-.22,7.05)]),'d9f6f6')
for _ in range(34):
 x=R.uniform(-5.9,5.9);z=R.uniform(6.95,9.6);r=R.uniform(.05,.17)
 if abs(abs(x)-1.5)<1.9 and abs(z-8.75)<1.75:continue
 b=(X(x)-r*PX,Y(z)-r*PZ,X(x)+r*PX,Y(z)+r*PZ);p.d.arc(b,R.randint(0,60),R.randint(300,372),C('d9f6f6'),6)
for x in(-3.95,3.02+1.5,-5.85,5.98):   # ribs, more or less vertical
 a=R.uniform(-.09,.09);p.poly(wob([(x-.17,10.7),(x+.17,10.7),(x+.17+a,6.5),(x-.17+a,6.5)],.03),'orange');p.line(wob([(x-.19,10.7),(x-.19+a,6.5)],.02),'blue',7);p.line(wob([(x+.19,10.7),(x+.19+a,6.5)],.02),'blue',7)
ragged(3.0,6.5,'0f8a8c');brush(3.25,6.3,['17aaa8','109d9e','0e8c90'],150)
ragged(3.0,3.42,'blue');p.line([(X(-6.1+12.2*j/60),Y(3.52+.02*sin(j*2.1))) for j in range(61)],'ivory',9)
for s in(-1,1):   # round windows. One is a bit off
 x,z,r=(-4.75,5.05,.62) if s<0 else(4.9,5.2,.57);b=[X(x)-r*PX,Y(z)-r*PZ,X(x)+r*PX,Y(z)+r*PZ]
 if s>0:b[1]-=22;b[2]+=16
 p.d.ellipse(b,C('orange'),C('blue'),9);p.d.ellipse((b[0]+30,b[1]+30,b[2]-30,b[3]-30),C('blue'));p.line([(b[0]+62,b[3]-70),(b[0]+100,b[1]+58)],'d9f6f6',11)
p.poly(wob([(-6.15+12.3*j/40,6.62) for j in range(41)],.018)+wob([(6.15-12.3*j/40,6.2) for j in range(41)],.018),'orange')
for j in range(23):p.oval(X(-5.9+j*.535),Y(6.41+R.uniform(-.02,.02)),9,'blue')
for z in(6.95,7.25):p.line([(X(-6.05+12.1*j/50),Y(z+R.uniform(-.015,.015))) for j in range(51)],'blue',8)   # the railing
for j in range(16):
 x=-5.95+j*.79
 if abs(x)>.95:p.line(wob([(x,6.6),(x,7.27)],.03),'blue',8)
# goggles: painted on with a lot of confidence
EX,EZ=1.5,8.75
for s in(-1,1):
 q=[(s*(2.8+3.3*j/14),EZ+.34+.02*sin(j*2)) for j in range(15)];w=[(s*(2.8+3.3*j/14),EZ-.34+.02*sin(j*3)) for j in range(15)]
 p.poly(wob(q+w[::-1],.012),'red')
 for dz in(-.21,.21):p.line([(x,y) for x,y in wob([(a,EZ+dz) for a,_ in q],.01)],'ivory',9)
 p.poly(wob([(s*2.7,EZ+.44),(s*3.12,EZ+.40),(s*3.12,EZ-.40),(s*2.7,EZ-.44)]),'blue')
def blob(x,z,r,c,a=.018,n=54):p.poly([(X(x+(r+R.uniform(-a,a))*cos(tau*i/n)),Y(z+(r+R.uniform(-a,a))*sin(tau*i/n))) for i in range(n)],c)
for s in(-1,1):blob(s*EX,EZ,1.60,'blue');blob(s*EX,EZ,1.50,'yellow',.012)
p.poly(wob([(-.34,EZ+.24),(.34,EZ+.24),(.34,EZ-.2),(-.34,EZ-.2)]),'blue')
for s in(-1,1):
 blob(s*EX,EZ,1.27,'blue');blob(s*EX,EZ,1.18,'6d4a26')   # the holes for the real eyes
 p.d.arc((X(s*EX)-1.40*PX,Y(EZ)-1.40*PZ,X(s*EX)+1.40*PX,Y(EZ)+1.40*PZ),200,262,C('fff3c4'),11)
for s in(-1,1):   # rouge
 for k in range(7):p.line(wob([(s*2.55-.34+k*.07,5.55+.05*k),(s*2.55+.12+k*.07,5.95+.02*k)],.03),'e8687a',12)
p.star(X(2.18),Y(4.35),24,'blue')   # beauty spot
for x,z,l,c in((-2.9,6.2,.55,'orange'),(-1.1,6.2,.3,'orange'),(3.4,6.2,.8,'orange'),(5.2,6.2,.4,'orange'),(-4.4,6.2,.34,'orange'),(-.75,7.42,.0,'yellow'),(-2.25,7.44,.62,'yellow'),(2.0,7.4,.42,'yellow'),(-5.4,8.42,.5,'red'),(4.35,8.42,.66,'red'),(3.6,3.45,.2,'ivory')):
 if l:drip(x,z,l,c,R.randint(8,13))
# the back: nobody was supposed to see this
def spray(x,z,t,w,h,c,rot=0,ft='Impact.ttf'):
 x=(x+pi*RM)%(2*pi*RM)-pi*RM;p.text(X(x)%W,Y(z),t,w*PX,h*PZ,c,ft,rot)
BK=pi*RM
spray(BK-2.35,8.9,'NOTHING',2.9,.62,'blue',3);spray(BK-2.35,8.1,'TO SEE HERE',2.9,.55,'blue',3)
spray(-BK+2.3,8.7,'PROP NO. 5',2.7,.62,'red',-4);spray(-BK+2.2,5.1,'FRONT',1.9,.7,'blue',2)
x=-BK+2.2;p.poly([(X(x+a),Y(4.35+b)) for a,b in((-.9,.12),(.35,.12),(.35,.34),(.95,0),(.35,-.34),(.35,-.12),(-.9,-.12))],'blue')
spray(BK-2.2,5.3,'THIS SIDE UP',2.6,.5,'red',-3)
for k in(-.55,.55):p.poly([(X(BK-2.2+k+a),Y(4.3+b)) for a,b in((-.1,-.45),(.1,-.45),(.1,.1),(.3,.1),(0,.5),(-.3,.1),(-.1,.1))],'red')
art=np.asarray(p.im).astype('f');painted=np.clip(np.abs(art-raw).sum(2)/60,0,1)
def weather(a,name,W,H,rough,metal,amount=1.,wood=0):
 yy=np.linspace(0,1,H)[:,None]*np.ones((1,W));u=W/512;v=H/512
 n=noise(int(9*u),int(9*v),W,H);f=noise(int(40*u),int(40*v),W,H);g=noise(int(190*u),int(190*v),W,H);fi=np.random.normal(size=(H,W));s=noise(int(110*u),max(2,int(5*v)),W,H)
 e=np.minimum(yy,1-yy)*H/512;edge=np.exp(-e*24) if name!='mural' else np.exp(-e*9)
 m=.034*n+.026*f+.026*g+.016*fi+.024*s+wood*(noise(int(150*u),max(2,int(3*v)),W,H)*.07+noise(int(28*u),2,W,H)*.05)
 a=a*(1+amount*(m-.2*edge))[:,:,None];chip=np.clip((g*.46+f*.4+n*.15+edge*.9-1.75)*4,0,1)*min(1,amount)
 a+=(np.array([222,190,140])-a)*chip[:,:,None]*.8
 a+=np.clip((s+f*.2-1)*.15,0,.26)[:,:,None]*np.array([56,55,46])*amount
 return a,np.dstack([np.full((H,W),255.),np.clip(rough+14*f+8*n+fi*6+50*chip,20,250),np.clip(metal*(1-chip),0,255)])
A=Image.new('RGB',(SIZE,SIZE));O=Image.new('RGB',(SIZE,SIZE))
def put(n,a,o):
 x,y,w,h=TILES[n];A.paste(Image.fromarray(np.clip(a,0,255).astype('uint8')),(x,y));O.paste(Image.fromarray(np.clip(o,0,255).astype('uint8')),(x,y))
a,o=weather(art,'mural',W,H,185,0,.8,.5);o[:,:,1]-=80*painted;put('mural',a,o)
# ───────── tiles ─────────
ROUGH=dict(aqua=95,orange=95,red=90,ivory=105,blue=110,steel=83,gold=70,wood=180,ply=195,card=205,tape=120,rope=190,yellow=88,pink=90,rub=170,iron=120,fur=225,curtain=170,awning=175,glow=120,mouth=150,water=50,leaf=150,scorch=215,badge=95,iris=40,flame=95,mattress=200,hearts=180,photo=70)
METAL=dict(steel=205,gold=120,blue=60,iron=150)
QUIET=dict(gold=.35,glow=.12,iris=.12,mouth=.4,photo=.5,plate=.6,badge=.6,premiere=.5,tons=.7,real=.7,souvenirs=.6,water=.4,fur=.5,curtain=.5,hearts=.5)
def frame(p,L):
 for a,r,c in L:p.rr(a,a,p.W-a,p.H-a,r,c)
def tile(n):
 w,h=TILES[n][2:];p=Pen(w,h,n if n in HEX else 'ivory');d=p.d
 if n=='wood':grain(p,0,w,0,h,['#9c4823','#b76233','#c8773e'],40)
 if n=='ply':grain(p,0,w,0,h,['#c18d4c','#cf9c58','#e8bd7f'],46);p.oval(150,190,13,'a06d35',19);p.oval(390,400,10,'a06d35',15)
 if n=='card':
  for y in range(0,h,16):p.line([(0,y),(w,y)],'b57f48',5)
 if n=='tape':
  for x in range(0,w,9):p.line([(x,0),(x,h)],'9ea6a1',2)
  for y in range(0,h,9):p.line([(0,y),(w,y)],'b6bcb7',2)
 if n=='rope':
  for j in range(-40,80):p.line([(j*17,0),(j*17-370,h)],'ae7842',4)
 if n=='fur':
  for _ in range(1500):
   x,y=R.uniform(0,w),R.uniform(0,h);l=R.uniform(24,60);a=R.uniform(-.5,.5);p.line([(x,y),(x+l*sin(a),y+l*cos(a)),(x+l*1.7*sin(a+.3),y+l*1.5*cos(a))],R.choice(['ff5da4','ff86bd','f23c8c','ff9ccb','d92a78']),R.randint(2,6))
 if n=='curtain':
  for x in range(w):
   t=x/w*tau*4;k=.5+.5*sin(t+.5*sin(t));p.line([(x,0),(x,h)],'%02x%02x%02x'%tuple(int(a+(b-a)*k) for a,b in zip(rgb('deep'),rgb('ff3d8f'))),1)
 if n=='awning':
  for i in range(4):p.d.rectangle((i*128,0,i*128+63,h),C('pink'))
 if n=='glow':
  for y in range(h):t=y/h;p.line([(0,y),(w,y)],'%02x%02x%02x'%tuple(int(a+(b-a)*t) for a,b in zip((255,250,222),(255,190,60))),1)
 if n=='water':
  for _ in range(50):x,y,r=R.uniform(0,w),R.uniform(0,h),R.uniform(4,20);d.arc((x-r,y-r,x+r,y+r),90,290,C('c9f4ff'),3)
 if n=='scorch':
  for _ in range(900):
   a=R.uniform(0,tau);r=R.uniform(20,360);p.line([(256+r*cos(a),256+r*sin(a)),(256+(r+50)*cos(a),256+(r+50)*sin(a))],R.choice(['2b2624','4a423d','55493f','1f1b1a','6b5a4a']),R.randint(3,11))
 if n=='premiere':
  frame(p,[(0,1,'gold'),(14,26,'deep'),(24,20,'ivory')]);p.text(512,170,'WORLD PREMIERE',900,190,'curtain','Impact.ttf');p.text(512,372,'STARRING: ME',760,150,'blue','Impact.ttf')
  for x in(72,952):p.star(x,372,50,'gold')
 if n=='real':
  p=Pen(w,h,'card')
  for y in range(0,h,16):p.line([(0,y),(w,y)],'b57f48',5)
  p.text(500,150,'TOTALLY THE',860,190,'blue','Chalkboard.ttc',2,1);p.text(512,365,'REAL TANK',930,210,'red','Chalkboard.ttc',-2,1)
 if n=='souvenirs':
  frame(p,[(0,1,'blue'),(12,30,'ivory'),(28,24,'pink')]);p.text(512,195,'SOUVENIRS',900,240,'ivory');p.text(512,410,'EVERYTHING IS ME',720,100,'ffe07a','DIN Condensed Bold.ttf')
 if n=='tons':
  p=Pen(w,h,'iron');p.text(512,256,'10 TONS',930,330,'ivory','Impact.ttf')
 if n=='plate':
  frame(p,[(4,50,'blue'),(12,44,'ivory'),(21,38,'pink')]);p.text(256,205,'05',360,262,'ivory');p.text(256,404,'BIG PHONY',408,74,'ffe07a','DIN Condensed Bold.ttf')
  for x in(46,466):
   for y in(46,466):p.oval(x,y,10,'blue');p.oval(x,y,7,'steel')
 if n=='badge':       # the wrench sign of the real tank, painted from memory
  p=Pen(w,h,'blue');p.oval(256,256,250,'red');p.oval(256,256,206,'ivory');p.oval(256,256,190,'yellow')
  for i in range(16):a=tau*i/16+.1;p.oval(256+229*cos(a)+R.uniform(-4,4),256+229*sin(a)+R.uniform(-4,4),13+R.uniform(-3,3),'fff6d8')
  q=lambda u,v:(256+(u*cos(-.8)-v*sin(-.8)),256+(u*sin(-.8)+v*cos(-.8)))
  p.poly([q(-120,-20),q(40,-24),q(40,24),q(-120,20)],'blue')
  for s in(-1,1):p.poly([q(a,b*s) for a,b in((20,10),(60,52),(135,50),(140,24),(82,20),(60,0),(40,0))],'blue')
  p.poly([q(-105+42*cos(tau*i/20),42*sin(tau*i/20)) for i in range(20)],'blue')
 if n=='iris':
  p=Pen(w,h,'blue')
  for k in range(50):
   t=k/49;c=tuple(int(a+(b-a)*t) for a,b in zip((6,86,110),(42,226,206)));r=250*(1-t*.55);d=p.d;d.ellipse((256-r,256-r,256+r,256+r),c)
  for k in range(60):a=tau*k/60;p.line([(256+130*cos(a),256+130*sin(a)),(256+236*cos(a),256+236*sin(a))],'0a7f8c' if k%2 else '5ff2dd',4)
  p.d.ellipse((4,4,508,508),outline=C('blue'),width=32)
 if n=='flame':        # hot rod flames, tips pointing up
  p=Pen(w,h,'iron')
  for c,k in(('red',1),('orange',.76),('yellow',.5)):
   for i in range(5):
    x=(i+.5)*w/5;hh=k*(400 if i%2 else 300);q=[(x-w/10,h)]
    for j in range(13):t=j/12;q.append((x-w/10*k*1.05*(1-t)**.8+16*sin(t*5+i)*t,h-hh*t-0))
    for j in range(12,-1,-1):t=j/12;q.append((x+w/10*k*1.05*(1-t)**.8+16*sin(t*5+i)*t,h-hh*t))
    p.poly(q+[(x+w/10,h)],c)
   p.d.rectangle((0,h-70*k,w,h),C(c))
 if n=='cross':
  p=Pen(w,h,'ivory');p.oval(256,256,250,'red');p.oval(256,256,212,'ivory')
  for s in(-1,1):p.line([(256-130,256-130*s),(256+130,256+130*s)],'red',74)
 if n=='hearts':
  p=Pen(w,h,'pink')
  for i in range(4):
   for j in range(4):
    x=64+i*128+(64 if j%2 else 0);y=64+j*128
    for dx in(0,-512):
     for k,c in((1,'ffe07a'),):p.oval(x+dx-15,y-10,19,c);p.oval(x+dx+15,y-10,19,c);p.poly([(x+dx-32,y-1),(x+dx+32,y-1),(x+dx,y+38)],c)
 if n=='mattress':
  p=Pen(w,h,'ivory')
  for i in range(8):p.d.rectangle((i*64,0,i*64+22,h),C('8fc7d6'));p.d.rectangle((i*64+30,0,i*64+34,h),C('red'))
 if n=='photo':        # his autograph, larger than the photo
  p=Pen(w,h,'ivory');p.rr(26,26,486,486,6,'pink');p.star(256,240,205,'ffe07a');im=Image.fromarray(np.clip(art,0,255).astype('uint8')).crop((int(X(-3.1)),0,int(X(3.1)),H)).resize((250,316));p.im.paste(im,(131,78));[(p.oval(196+120*k,168,25,'ivory'),p.oval(200+120*k,168,13,'109d9e'),p.oval(200+120*k,168,7,'rub'),p.poly([(168+120*k,166),(168+120*k,140),(224+120*k,140),(224+120*k,158)],'orange')) for k in(0,1)];p.d.chord((216,262,296,344),0,180,C('ivory'),C('red'),9);p.oval(256,250,17,'yellow');p.text(256,432,'Big Phony',410,118,'blue','Brush Script.ttf',8)
 return np.asarray(p.im).astype('f')
for n in NAMES:
 if n=='mural':continue
 w,h=TILES[n][2:];a,o=weather(tile(n),n,w,h,ROUGH.get(n,105),METAL.get(n,0),QUIET.get(n,.8),1 if n in('wood','ply') else 0);put(n,a,o)
# the eyes looking out of the photo
A.save('Phony_Paint.png',compress_level=6);O.resize((2048,2048),Image.Resampling.BILINEAR).save('Phony_ORM.png');A.resize((1400,1400),Image.Resampling.LANCZOS).save('../work/sheet_small.png')
