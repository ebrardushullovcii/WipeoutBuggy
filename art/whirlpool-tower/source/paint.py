# Paints Gurgle_Paint.png and Gurgle_ORM.png. Pillow + NumPy + macOS fonts. Fine old porcelain: hairline cracks and rubbed gold, but spotless.
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,random,os
from math import *
from sheet import *
os.chdir(os.path.dirname(os.path.abspath(__file__)));os.makedirs('../work',exist_ok=True)
R=random.Random(6);np.random.seed(66)
HEX=dict(porc='f4f0e6',porc2='e3e6ea',gold='eeb038',brass='d9973a',purple='6a2fb0',velvet='54229a',navy='203648',teal='109d9e',orange='ff9324',red='e8412a',ivory='fff3d2',steel='8fa6ad',chrome='c4d3d8',iron='34444f',rub='18222c',mouth='3a1356',hole='0a1230',foam='f4fdff',
 spill='5fd4f2',glow='ffe08a',paper='fbf8f0',napkin='f7f3ea',ermine='faf6ec',tongue='e2608f',iris='2f7fd0',marble='f2ead8',sail='fff3d2',wood='7a4fb0',fish='ff8a3a',mat='6a2fb0',pink='ff6fa8',deep='2c1456',water='1f9fe0',lav='b99be6')
C=lambda n:'#'+HEX.get(n,n)
rgb=lambda n:tuple(int(HEX.get(n,n)[i:i+2],16) for i in(0,2,4))
FD='/System/Library/Fonts/Supplemental/'
FLAT={'whirl','porc','porc2','bowl','cistern','iris','spiral','hole','crest','foam','spill','mouth'};CHIP=dict(gold=(190,150,90),brass=(170,120,70),steel=(90,105,112),iron=(120,135,142),chrome=(150,165,172))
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
def weather(a,name,W,H,rough,metal,amount=1.,wood=0):
 yy=np.linspace(0,1,H)[:,None]*np.ones((1,W));u=W/512;v=H/512
 n=noise(int(9*u),int(9*v),W,H);f=noise(int(40*u),int(40*v),W,H);g=noise(int(190*u),int(190*v),W,H);fi=np.random.normal(size=(H,W));s=noise(int(110*u),max(2,int(5*v)),W,H)
 e=np.minimum(yy,1-yy)*H/512;edge=np.exp(-e*24)*(name not in FLAT)
 m=.034*n+.026*f+.026*g+.016*fi+.024*s+wood*(noise(int(150*u),max(2,int(3*v)),W,H)*.07+noise(int(28*u),2,W,H)*.05)
 a=a*(1+amount*(m-.2*edge))[:,:,None];chip=np.clip((g*.46+f*.4+n*.15+edge*.9-1.75)*4,0,1)*min(1,amount)
 a+=(np.array(CHIP.get(name,(232,226,206)))-a)*chip[:,:,None]*.8
 a+=np.clip((s+f*.2-1)*.15,0,.26)[:,:,None]*np.array([56,55,46])*amount
 return a,np.dstack([np.full((H,W),255.),np.clip(rough+14*f+8*n+fi*6+50*chip,20,250),np.clip(metal*(1-chip),0,255)])

def crown(p,x,y,r,c='gold',e='navy'):
 q=[(-1,.5),(-1.12,-.42),(-.55,.02),(0,-.72),(.55,.02),(1.12,-.42),(1,.5)];f=lambda k:[(x+a*r*k,y+b*r*k) for a,b in q]
 if e:p.poly(f(1.16),e)
 p.poly(f(1),c);p.d.rectangle((x-r*.98,y+r*.30,x+r*.98,y+r*.52),C(c),C(e or c),max(2,int(r*.05)))
 for a,b in((-1.12,-.46),(0,-.78),(1.12,-.46)):p.oval(x+a*r,y+b*r,r*.15,'purple' if c=='gold' else c)
def plunger(p,x,y,L,a,w=1):
 u=(sin(a),-cos(a));v=(-u[1],u[0]);q=lambda s,t:(x+u[0]*s+v[0]*t,y+u[1]*s+v[1]*t);p.poly([q(-L*.5,-9*w),q(L*.62,-9*w),q(L*.62,9*w),q(-L*.5,9*w)],'gold')
 p.poly([q(-L*.45,-16*w),q(-L*.45,16*w),q(-L*.58,40*w),q(-L*.78,52*w),q(-L*.78,-52*w),q(-L*.58,-40*w)],'red')
def drop(p,x,y,r,c='water'):
 p.poly([(x,y-r*1.7)]+[(x+r*cos(t),y+r*sin(t)) for t in[-.45+(pi+.9)*i/24 for i in range(25)]],c);p.oval(x-r*.35,y+r*.05,r*.2,'ivory')
def scroll(p,x,y,k,s,c,w):
 'one leafy curl, mirrored with s'
 pts=[(x+s*(k*(.9-.9*exp(-t*.42))*cos(t)*1.5+k*t*.16),y-k*(.9-.9*exp(-t*.42))*sin(t)*.9) for t in[i*.2 for i in range(34)]]
 p.line(pts,c,w)
 for i in(8,15,22):p.d.ellipse((pts[i][0]-w*1.5,pts[i][1]-w*2.6,pts[i][0]+w*1.5,pts[i][1]+w*.6),C(c))
def whirl(n):
 'seen from above, turns clockwise: every arm winds inward clockwise'
 y,x=np.mgrid[0:n,0:n];x=(x+.5)/n*2-1;y=1-(y+.5)/n*2;r=np.hypot(x,y);t=np.arctan2(y,x);L=np.log(np.maximum(r,.03))
 st=[(0,(6,12,48)),(.13,(10,28,92)),(.30,(14,78,178)),(.55,(28,142,224)),(.80,(70,196,240)),(1.0,(150,232,248))];col=np.zeros((n,n,3))
 for i in range(3):col[...,i]=np.interp(r,[s[0] for s in st],[s[1][i] for s in st])
 def arm(m,k,ph,w0,w1,wob=.0):
  p=((t-k*L+ph+wob*np.sin(9*L+t))*m/tau)%1;w=w0*np.clip((r-.10)/.75,0,1)**.8+w1;return np.clip((w-np.abs(p-.5)*2)*n/90*np.maximum(r,.12)*(6/m),0,1)
 for m,k,ph,w0,w1,c in((5,1.75,.35,.30,.02,(22,104,196)),(5,1.75,-.12,.26,.01,(24,120,210)),(10,1.75,.2,.10,0,(120,220,246)),(5,1.75,0,.24,.03,(246,254,255))):
  a=arm(m,k,ph,w0,w1,.05)[...,None];col=col*(1-a)+np.array(c)*a
 q=np.clip((r-.94+.018*np.sin(t*23)+.012*np.sin(t*37))*60,0,1)[...,None];col=col*(1-q)+np.array((246,254,255))*q
 return np.where(r[...,None]>1.02,np.array((246,254,255)),col).astype('f')
def tile(n):
 w,h=TILES[n][2:]
 if n=='whirl':return whirl(w)
 p=Pen(w,h,{'bowl':'porc','cistern':'porc','crest':'porc','plate':'navy','spiral':'ivory','gauge':'navy','flush':'navy','hazard':'gold','mat':'purple'}.get(n,n) if not n.startswith('card') else 'ivory')
 if n=='bowl':                                      # unrolled, the middle is the front
  for y,k in((52,14),(86,5),(h-58,14),(h-92,5)):p.d.rectangle((0,y-k,w,y+k),C('gold' if k>9 else 'purple'))
  for i in range(16):
   x=(i+.5)*w/16
   if abs(x-w/2)<330:continue
   scroll(p,x,h*.52,74,1 if i%2 else -1,'purple',8);scroll(p,x,h*.52+10,46,-1 if i%2 else 1,'4f8fd6',6);p.oval(x,h*.30,12,'gold');p.oval(x,h*.76,12,'gold')
  for s in(-1,1):scroll(p,w/2+s*235,h*.56,120,s,'purple',12);scroll(p,w/2+s*225,h*.60,80,s,'gold',8)
  p.oval(w/2,h*.5,205,'gold',235);p.oval(w/2,h*.5,192,'purple',222);p.oval(w/2,h*.5,176,'ivory',206)
  plunger(p,w/2-8,h*.56,250,.62,1.05);plunger(p,w/2+8,h*.56,250,-.62,1.05);crown(p,w/2,h*.36,74)
 if n=='cistern':
  p.d.rectangle((18,18,w-18,h-18),C('gold'));p.d.rectangle((36,36,w-36,h-36),C('velvet'));p.d.rectangle((58,58,w-58,h-58),C('gold'));p.d.rectangle((66,66,w-66,h-66),C('purple'))
  for sx in(-1,1):
   for sy in(-1,1):scroll(p,w/2+sx*330,h/2+sy*190,92,sx,'lav',9)
  p.oval(w/2,h/2,236,'gold');p.oval(w/2,h/2,222,'ivory');p.text(w/2,h/2+26,'G',250,290,'purple','Snell' if 0 else 'SnellRoundhand.ttc',0,2);crown(p,w/2,h/2-236,66)
 if n=='crest':p.oval(w/2,h/2,370,'gold');p.oval(w/2,h/2,350,'purple');p.oval(w/2,h/2,300,'ivory');plunger(p,w/2-8,h*.56,400,.62,1.7);plunger(p,w/2+8,h*.56,400,-.62,1.7);crown(p,w/2,h*.34,110)
 if n=='plate':
  for a,r,c in((6,74,'navy'),(18,66,'gold'),(36,56,'purple')):p.rr(a,a,w-a,h-a,r,c)
  p.text(w/2,h*.40,'06',540,390,'ivory');p.text(w/2,h*.79,'GURGLE',560,112,'glow','DIN Condensed Bold.ttf')
  for x in(70,w-70):
   for y in(70,h-70):p.oval(x,y,15,'navy');p.oval(x,y,10,'gold')
 if n=='porc' or n=='porc2':pass
 if n=='velvet':
  for i in range(5):
   for j in range(5):x,y=i*128-(64 if j%2 else 0),j*128;p.d.line((x,y,x+64,y+128),C('43197f'),7);p.d.line((x+64,y,x,y+128) if 0 else (x+128,y,x+64,y+128),C('43197f'),7);p.oval(x+64,y,9,'gold')
 if n=='chrome' or n=='steel':
  for y in range(0,h,3):p.d.line((0,y,w,y),'#%02x%02x%02x'%tuple(max(0,min(255,v+R.randint(-7,7))) for v in rgb(n)))
 if n=='hole':
  for k in range(60):t=k/59;r=360*(1-t);p.oval(256,256,r,'%02x%02x%02x'%tuple(int(a+(b-a)*t**.7) for a,b in zip((44,20,86),(4,6,18))))
 if n=='foam':
  for _ in range(90):x,y,r=R.uniform(0,w),R.uniform(0,h),R.uniform(8,34);p.d.arc((x-r,y-r,x+r,y+r),20,170,C('b8e8f6'),4)
 if n=='spill':
  for _ in range(120):
   x=R.uniform(0,w);k=R.uniform(3,20);p.line([(x+6*sin(y/70+x),y) for y in range(0,h+20,20)],R.choice(['8ce6fa','c6f5ff','36b6e8','f4fdff','2c9fde']),k)
 if n=='paper':
  for y in(128,256,384):
   for x in range(0,w,26):p.d.line((x,y,x+13,y),C('c9c2d6'),4)
  for i in range(4):
   for j in range(4):p.d.arc((i*128+44,j*128+44,i*128+84,j*128+84),0,360,C('ded6ec'),4)
 if n=='napkin':
  for i in range(0,512,64):p.d.rectangle((i,0,i+31,h),C('e4d8f6'))
  ov=Image.new('RGB',(w,h),C('c7aeea'));m=Image.new('L',(w,h),0);dd=ImageDraw.Draw(m)
  for i in range(0,512,64):dd.rectangle((0,i,w,i+31),fill=120)
  p.im.paste(ov,(0,0),m);p.d=ImageDraw.Draw(p.im);p.oval(256,256,120,'ivory');p.text(256,266,'G',128,150,'purple','SnellRoundhand.ttc',0,2)
 if n=='ermine':
  for i in range(4):
   for j in range(4):
    x,y=64+i*128+(64 if j%2 else 0),70+j*128
    for dx in(0,-512):p.poly([(x+dx,y-26),(x+dx+14,y+22),(x+dx+6,y+14),(x+dx,y+34),(x+dx-6,y+14),(x+dx-14,y+22)],'navy')
 if n=='iris':
  p=Pen(w,h,'navy')
  for k in range(50):t=k/49;r=250*(1-t*.55);p.oval(256,256,r,'%02x%02x%02x'%tuple(int(a+(b-a)*t) for a,b in zip((44,18,96),(150,96,232))))
  for k in range(60):a=tau*k/60;p.line([(256+130*cos(a),256+130*sin(a)),(256+236*cos(a),256+236*sin(a))],'5a2aa8' if k%2 else 'c7a4ff',4)
  p.d.ellipse((4,4,508,508),outline=C('navy'),width=32)
 if n=='spiral':
  for k in range(0,1500,3):
   for q,c in((0,'purple'),(pi,'water')):a=-k*.011+q;r=k*.185;p.oval(256+r*cos(a),256+r*sin(a),6+r*.085,c)
 if n=='gauge':
  for r,c in((254,'navy'),(236,'gold'),(214,'ivory')):p.oval(256,256,r,c)
  for a0,a1,c in((150,250,'teal'),(250,320,'glow'),(320,392,'red')):p.d.arc((70,70,442,442),a0,a1,C(c),36)
  for j in range(17):a=radians(150+242*j/16);p.line([(256+r*cos(a),256+r*sin(a)) for r in((150 if j%4 else 128),182)],'navy',9)
  p.text(256,372,'THIRST',150,44,'navy','DIN Condensed Bold.ttf');a=radians(372);p.poly([(256+170*cos(a),256+170*sin(a)),(256+22*cos(a+1.57),256+22*sin(a+1.57)),(256-60*cos(a),256-60*sin(a)),(256-22*cos(a+1.57),256-22*sin(a+1.57))],'red');p.oval(256,256,30,'navy')
 if n=='flush':
  p.rr(8,8,w-8,h-8,50,'gold');p.rr(24,24,w-24,h-24,40,'ivory');p.text(256,135,'PLEASE',330,84,'purple','DIN Condensed Bold.ttf');p.text(256,262,'FLUSH',400,130,'navy','Impact.ttf');p.text(256,402,'TWICE',400,130,'red','Impact.ttf')
 if n.startswith('card'):
  k=n[4:];p.d.rectangle((0,0,w,h),C('ivory'));p.d.rectangle((14,14,w-14,h-14),outline=C('gold'),width=12);p.d.rectangle((34,34,w-34,h-34),outline=C('purple'),width=5)
  for s in(0,1):
   q=Pen(140,190,'ivory');q.text(70,60,k,104 if k=='10' else 78,96,'purple');drop(q,70,148,24);im=q.im.rotate(180) if s else q.im;p.im.paste(im,(46,44) if not s else (w-186,h-234))
  if k=='10':
   for i,(x,y) in enumerate([(206,150),(306,150),(256,205),(206,256),(306,256),(206,340),(306,340),(256,300),(226,400) ,(286,400)]):drop(p,x,y,21)
  if k=='J':plunger(p,266,240,290,.35,1.5)
  if k=='Q':
   p.oval(262,300,92,'glow',70);p.oval(300,206,58,'glow');p.poly([(352,196),(402,212),(350,232)],'orange');p.oval(316,194,11,'navy');p.poly([(180,292),(130,238),(210,262)],'glow');crown(p,296,146,38)
  if k=='K':
   p.d.pieslice((150,190,362,430),0,180,C('porc2'),C('navy'),7);p.d.rectangle((142,282,370,316),C('purple'),C('navy'),6);p.d.pieslice((148,170,364,386),180,360,C('porc'),C('navy'),7)
   for s in(-1,1):p.oval(256+s*42,212,28,'ivory');p.oval(256+s*42,216,13,'navy')
   crown(p,256,140,46)
  if k=='A':drop(p,256,290,104)
 if n=='marble':
  for i in range(4):
   for j in range(4):
    if (i+j)%2:p.d.rectangle((i*128,j*128,i*128+127,j*128+127),C('navy'))
 if n=='sail':
  for i in range(4):p.d.rectangle((0,i*128,w,i*128+63),C('purple'))
 if n=='fish':
  for i in range(8):
   for j in range(9):x,y=i*64+(32 if j%2 else 0),j*58;p.d.arc((x-34,y-34,x+34,y+34),20,160,C('e0641c'),6)
 if n=='hazard':
  for x in range(-512,560,128):p.poly([(x,h),(x+64,h),(x+64+h,0),(x+h,0)],'navy')
 if n=='mat':
  for r,c in((238,'gold'),(222,'purple')):p.rr(256-r,256-r,256+r,256+r,60,c)
  crown(p,256,190,70);p.text(256,340,'WIPE YOUR FEET',360,64,'ivory','DIN Condensed Bold.ttf')
 return np.asarray(p.im).astype('f')
A=Image.new('RGB',(SIZE,SIZE));O=Image.new('RGB',(SIZE,SIZE))
ROUGH=dict(porc=62,porc2=66,bowl=62,cistern=95,gold=88,brass=96,purple=112,velvet=215,navy=120,teal=105,orange=108,red=105,ivory=105,steel=92,chrome=60,iron=135,rub=170,mouth=140,hole=120,foam=190,spill=55,glow=120,paper=225,napkin=215,ermine=225,tongue=110,iris=45,spiral=60,gauge=75,plate=95,crest=90,marble=80,whirl=60,sail=200,mat=225,fish=105)
METAL=dict(gold=150,brass=175,steel=190,chrome=215,iron=150)
QUIET=dict(whirl=.12,porc=.28,porc2=.3,bowl=.28,cistern=.6,iris=.12,spiral=.15,hole=.2,glow=.12,paper=.35,napkin=.4,ermine=.4,foam=.2,spill=.25,crest=.4,mouth=.3,gauge=.5,plate=.6,purple=.65,velvet=.6,gold=.5,tongue=.4)
def cracks(a,w,h,n):
 'hairline cracks in old glaze, only a breath darker'
 im=Image.new('L',(w,h),0);d=ImageDraw.Draw(im)
 for _ in range(n):
  x,y,t=R.uniform(0,w),R.uniform(0,h),R.uniform(0,tau);L=[(x,y)]
  for k in range(R.randint(4,12)):t+=R.uniform(-.8,.8);x+=22*cos(t);y+=22*sin(t);L.append((x,y))
  d.line(L,fill=R.randint(50,120),width=1)
 return a*(1-np.asarray(im)[...,None]/255*.22)
for n in NAMES:
 x,y,w,h=TILES[n];a=tile(n)
 if n in('porc','porc2','bowl'):a=cracks(a,w,h,int(26*w*h/262144))
 a,o=weather(a,n,w,h,ROUGH.get(n,105),METAL.get(n,0),QUIET.get(n,.8),0);A.paste(Image.fromarray(np.clip(a,0,255).astype('uint8')),(x,y));O.paste(Image.fromarray(np.clip(o,0,255).astype('uint8')),(x,y))
A.save('Gurgle_Paint.png',compress_level=6);O.resize((2048,2048),Image.Resampling.BILINEAR).save('Gurgle_ORM.png');A.resize((1400,1400),Image.Resampling.LANCZOS).save('../work/sheet_small.png')
