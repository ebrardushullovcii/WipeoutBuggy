# Paints the colour + ORM atlas of the super weapons and the tiling water map. Needs Pillow and NumPy: python paint.py
import os,random,sys
from math import *
import numpy as np
from PIL import Image,ImageDraw,ImageFont
D_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D_);sys.dont_write_bytecode=True
from regions import *
random.seed(5);rnd=np.random.default_rng(5);N=4096
atlas=Image.new('RGB',(N,N),'#1c3a58');orm=Image.new('RGB',(N,N),(255,110,0))
hx=lambda c:tuple(int(c[i:i+2],16) for i in(0,2,4)) if isinstance(c,str) else c
def mix(a,b,t):return tuple(round(x*(1-t)+y*t) for x,y in zip(hx(a),hx(b)))
def canvas(n,a,b=None,k=1):
 # k: drawing units are 1/k region pixels, always painted at double size
 global im,d,W,H,Z
 Z=2*k;W,H=int(R[n][2]*2),int(R[n][3]*2);im=Image.new('RGB',(W,H),hx(a));d=ImageDraw.Draw(im)
 if b:
  for y in range(H):d.line((0,y,W,y),mix(a,b,1-y/H))
def field(w,h,k,sx=1):
 a=rnd.normal(0,1,(max(2,h//k),max(2,w//(k*sx)))).astype('f');return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))
def stamp(n,rough=.35,metal=0,noise=3.0,brush=0,rmap=None):
 x,y,w,h=R[n];a=np.asarray(im.resize((w,h),Image.Resampling.LANCZOS)).astype(float)
 f=field(w,h,3)*.4+field(w,h,18)*.7+field(w,h,70)*.9
 if brush:f=f+brush*field(w,h,2,14)
 a=a*(1+.0075*noise*f[:,:,None]);atlas.paste(Image.fromarray(np.uint8(a.clip(0,255))),(x,y))
 r=(rough+.02*field(w,h,12)+.03*field(w,h,60)+(0 if rmap is None else rmap)).clip(.04,1);o=np.zeros((h,w,3),np.uint8);o[...,0]=255;o[...,1]=np.uint8(r*255);o[...,2]=round(metal*255);orm.paste(Image.fromarray(o),(x,y))
FONT=os.path.join(D_,'..','..','screens','fonts','BowlbyOne-Regular.ttf')
def txt(x,y,s,t,c,o=0,oc='0b1b30'):d.text((x*Z,y*Z),t,hx(c),font=ImageFont.truetype(FONT,int(s*Z)),anchor='mm',stroke_width=int(o*Z),stroke_fill=hx(oc))
def ell(x,y,a,b,c):d.ellipse(((x-a)*Z,(y-b)*Z,(x+a)*Z,(y+b)*Z),hx(c))
def poly(p,c):d.polygon([(x*Z,y*Z) for x,y in p],hx(c))
def line(p,c,w):
 d.line([(x*Z,y*Z) for x,y in p],hx(c),max(1,int(w*Z)),joint='curve')
 for x,y in(p[0],p[-1]):ell(x,y,w/2,w/2,c)
def bez(*p,n=48):return [tuple(sum(comb(len(p)-1,j)*t**j*(1-t)**(len(p)-1-j)*q[k] for j,q in enumerate(p)) for k in(0,1)) for t in np.linspace(0,1,n)]
def starpts(x,y,r,q=.45,n=5,rot=0):return [(x+(r if i%2==0 else r*q)*sin(i*pi/n+rot),y-(r if i%2==0 else r*q)*cos(i*pi/n+rot)) for i in range(2*n)]
# ---- flat paint swatches
for n,(a,b,r,m) in SW.items():
 canvas(n,a,b);vinyl=n[0]=='v' and n[1:] in SW;soft=vinyl or n in('white','foam','tooth','belly','water','waterdk','glowgold','glowwhite','glowred')
 if not soft:
  for i in range(8):
   x,y=random.uniform(0,64),random.uniform(0,96);l=random.uniform(3,14);line([(x*2,y*2),((x+l)*2,(y+random.uniform(-1,1))*2)],mix(b,'ffffff',.22),.7)
 stamp(n,r,m,2 if soft else 4,0 if soft else .5)
def eye(n,iris=('075a62','2fe6cc'),r=92):
 canvas(n,'fffdf4',k=1.6)
 for k in range(40):t=1-k/40;ell(160,160,r*t,r*t,mix(iris[0],iris[1],(k/40)**.7))
 for k in range(90):
  t=random.uniform(0,tau);a,b=r*.62,r*random.uniform(.75,.97);line([(160+a*cos(t),160+a*sin(t)),(160+b*cos(t),160+b*sin(t))],random.choice(['0a7f80','7df5e2']),1.6)
 d.ellipse(((160-r)*Z,(160-r)*Z,(160+r)*Z,(160+r)*Z),outline=hx('052b38'),width=int(8*Z));ell(160,160,r*.60,r*.60,'0a0a18');ell(160-r*.32,160-r*.36,r*.27,r*.27,'ffffff');ell(160+r*.3,160+r*.34,r*.12,r*.12,'c8f6ff');stamp(n,.1,0,.6)
eye('eye')
canvas('five','0b1b30',k=1.6);ell(160,160,156,156,'fff4d8');ell(160,160,140,140,'0b1b30');ell(160,160,130,130,'ff9a1f');txt(160,154,134,'05','fff4d8',10);stamp('five',.36)
canvas('star','f8413a',k=1.6);ell(160,160,160,160,'fff4d8');ell(160,160,140,140,'f8413a');poly(starpts(160,166,128),'0b1b30');poly(starpts(160,166,104),'ffd63c');stamp('star',.3)
# ---- score reels: ten digits, 'up' points left so the strip wraps round a drum
canvas('digits','fff4d8');im=Image.new('RGB',(H,W),hx('fff4d8'));d=ImageDraw.Draw(im);w,h=R['digits'][3],R['digits'][2]
for i in range(10):
 y=(i+.5)*h/10
 d.rectangle((0,int((y-h/20)*Z)-2,w*Z,int((y-h/20)*Z)+2),hx('d9c08c'));d.text((w/2*Z,(y-6)*Z),str(i),hx('0b1b30'),font=ImageFont.truetype(FONT,int(128*Z)),anchor='mm')
im=im.rotate(90,expand=True);d=ImageDraw.Draw(im);stamp('digits',.4,0,3)
# ---- the little pinball table on the roof
canvas('table','0e3a5c',k=2)
for i in range(16):
 t=tau*i/16;poly([(128,150),(128+400*cos(t),150+400*sin(t)),(128+400*cos(t+tau/32),150+400*sin(t+tau/32))],'124a70')
for x,y,r,c in((70,96,34,'f8413a'),(186,96,34,'ffc21c'),(128,186,38,'12a99b')):ell(x,y,r+7,r+7,'fff4d8');ell(x,y,r,r,c);poly(starpts(x,y+1,r*.8),'fff4d8')
for i in range(6):poly([(116,360-i*24),(128,346-i*24),(140,360-i*24),(140,370-i*24),(128,356-i*24),(116,370-i*24)],'ffc21c')
for s in(-1,1):line(bez((128+s*114,230),(128+s*110,300),(128+s*52,330)),'f8413a',9)
stamp('table',.25,0,3)
# ---- sign over the reels
canvas('sign','f8413a',k=2);d.rectangle((6*Z,6*Z,W-6*Z,H-6*Z),outline=hx('fff4d8'),width=int(5*Z));txt(256,60,76,'BOING!','ffd63c',9);[poly(starpts(x,66,30),'fff4d8') for x in(54,458)];stamp('sign',.35)
# ---- giant beach ball, equirectangular, drawn in 1024 x 512 units. The face itself is modelled
canvas('ball','fff4d8',k=2);edge=[0,170,330,694,854,1024];cols=['ffc21c','f8413a','fff4d8','12a99b','2f8cf0']
for i,c in enumerate(cols):
 for y in range(0,H,2):d.line((edge[i]*Z,y,edge[i+1]*Z,y),mix(mix(c,'0b1b30',.16),mix(c,'ffffff',.06),min(1,1.25*(1-y/H)+.12)),2)
def dot(x,y,r,c,f=None):q=1/max(.25,cos((y/512-.5)*pi));ell(x,y,r*q,r,c)
random.seed(8)
# prints: a scatter of stars on the coral and teal, waves on blue, the race number on both sides
for x0,x1,c in((180,320,'ff7a58'),(704,844,'5fd8c6')):
 for i in range(26):
  x,y=random.uniform(x0+16,x1-16),random.uniform(60,452);q=1/max(.3,cos((y/512-.5)*pi));r=random.uniform(7,13);poly([(x+(a-x)*q,b) for a,b in starpts(x,y,r,rot=random.random())],c)
for k in range(9):
 y=70+k*46;line([(866+i*4,y+7*sin(i*.62)) for i in range(37)],'8fc8ff',5)
for x in(250,774):
 dot(x,236,62,'0b1b30');dot(x,236,56,'fff4d8');txt(x,232,56,'05','0b1b30')
# the small print every beach ball has
txt(85,196,20,'WARNING','0b1b30');line([(18,212),(152,212)],'0b1b30',3)
for i,t in enumerate(('NOT A','LIFE-SAVING','DEVICE.','REALLY NOT.')):txt(85,230+i*22,16.5,t,'c21f1a' if i==3 else '0b1b30')
for e in edge:d.line((e*Z,0,e*Z,H),hx('0b1b30'),int(8*Z))
# wear: scuffs, chips to the pale base, sand kicked up onto the lower half
for i in range(420):
 x,y=random.uniform(0,1024),random.uniform(20,492);l=random.uniform(2,15);k=random.random()
 if 372<x<652 and 130<y<440:continue
 px=im.getpixel((min(W-1,int(x*Z)),min(H-1,int(y*Z))));line([(x,y),(x+l,y+random.uniform(-3,3))],mix(px,'ffffff' if k<.7 else '0b1b30',.35 if k<.7 else .15),random.uniform(.5,1.6))
a=np.asarray(im).astype(float);h_,w_=a.shape[:2];v=np.linspace(0,1,h_)[:,None];g=field(w_,h_,60)*.5+field(w_,h_,18)*.35;m=np.clip((v-.80)*3.0+g*.22*np.clip((v-.62)*5,0,1),0,.42)[...,None];im=Image.fromarray(np.uint8(a*(1-m)+np.array(hx('e0b070'))*m));d=ImageDraw.Draw(im)
for y0,y1,c in((0,30,'fff4d8'),(30,37,'0b1b30'),(482,512,'fff4d8'),(475,482,'0b1b30')):d.rectangle((0,y0*Z,W,y1*Z),hx(c))
stamp('ball',.2,0,2.2)
# ---- giant boomerang deck. x tip to tip, trailing edge on top, 1024 x 320 units. Teeth, eyes and nose are modelled
canvas('board','ff8a1e','ffc436',k=2)
for s in(-1,1):
 X=lambda x:512+s*x
 poly([(X(512),0),(X(512),320),(X(372),320),(X(300),0)],'f8413a');poly([(X(300),0),(X(372),320),(X(338),320),(X(266),0)],'fff4d8');poly([(X(266),0),(X(338),320),(X(300),320),(X(228),0)],'0f9d92');poly([(X(228),0),(X(300),320),(X(284),320),(X(212),0)],'0b1b30')
 poly([(X(462),0),(X(512),0),(X(512),320),(X(490),320)],'fff4d8');poly(starpts(X(404),160,46,rot=.2*s),'0b1b30');poly(starpts(X(404),160,34,rot=.2*s),'ffd63c')
MO=bez((250,138),(512,214),(774,138))+bez((774,138),(706,338),(318,338),(250,138));poly(MO,'0b1b30')
poly(bez((270,156),(512,230),(754,156))+bez((754,156),(690,318),(334,318),(270,156)),'8c1230')
for i in range(260):
 x,y=random.uniform(0,1024),random.uniform(0,320);px=im.getpixel((min(W-1,int(x*Z)),min(H-1,int(y*Z))));line([(x,y),(x+random.uniform(3,20),y+random.uniform(-2,2))],mix(px,'ffffff',.28),random.uniform(.5,1.5))
stamp('board',.22,0,3)
# ---- second round: polka dots, a shark print for the boxers, two signs and a shark-toothed grin
def dots(n,a,b,c):
 canvas(n,a,b,k=2)
 for y in range(-1,5):
  for x in range(-1,9):ell(x*32+(16 if y%2 else 0)+8,y*32+12,8.5,8.5,c)
 stamp(n,.4,0,3)
dots('dotred','c4101c','f23a32','fff4d8');dots('dotmint','4cc7b4','a4f0dd','ffffff')
canvas('sharkprint','fff4d8',k=2)
for y in range(-1,6):
 for x in range(-1,8):
  u,v=x*36.6+(18.3 if y%2 else 0)+10,y*25.6+13;c='1f56a8' if (x+y)%2 else 'ff5a3a';g=.56
  poly([(u+a*g,v+q*g) for a,q in((-27,2),(-16,-7),(-6,-10),(3,-25),(9,-8),(20,-3),(31,-16),(27,0),(30,9),(20,4),(8,7),(4,17),(-3,8),(-16,8))],c);ell(u-15*g,v-2*g,1.5,1.5,'fff4d8')
stamp('sharkprint',.42,0,3)
for n,t,c,sz in(('holdon','HOLD ON!','f8413a',38),('clean','SQUEAKY CLEAN','12a99b',25)):
 canvas(n,c,k=2);d.rectangle((3*Z,3*Z,W-3*Z,H-3*Z),outline=hx('fff4d8'),width=int(3*Z));txt(128,30,sz,t,'fff4d8',5);stamp(n,.35)
canvas('chomp','2a0716','6d1230',k=2)
ell(160,176,92,46,'d53a55');ell(160,170,80,34,'ff8a92')
for i in range(9):x=i*36-2;poly([(x,-2),(x+36,-2),(x+18,66+10*sin(i*2.1))],'fffdf0');poly([(x+24,-2),(x+36,-2),(x+18,66+10*sin(i*2.1))],'e6dcc0')
for i in range(8):x=i*36+16;poly([(x,194),(x+36,194),(x+18,140-8*sin(i*1.7))],'fffdf0');poly([(x+24,194),(x+36,194),(x+18,140-8*sin(i*1.7))],'e6dcc0')
stamp('chomp',.25,0,2)
AR=os.path.join(D_,'..','..')
for f,n,x in(('more-weapons','Weapons2',0),('weapons-and-items','Arsenal',2048)):
 atlas.paste(Image.open(AR+'/%s/source/maps/%s_Paint.png'%(f,n)).convert('RGB'),(x,2048));orm.paste(Image.open(AR+'/%s/source/maps/%s_ORM.png'%(f,n)).convert('RGB'),(x,2048))
atlas.save(D_+'/maps/Super_Paint.png');orm.save(D_+'/maps/Super_ORM.png')
# ---- water sheet: u tiles along the crest, v runs from the foot (0) up over the lip (1). Same colours as the personal wave
S=2048;y,x=np.mgrid[0:S,0:S]/S;v=1-y
def grad(v,st):return np.stack([np.interp(v,[s[0] for s in st],[hx(s[1])[k] for s in st]) for k in range(3)],-1)
col=grad(v,[(0,'0a63b8'),(.25,'0f8ad6'),(.5,'20b4ea'),(.72,'5fdcf5'),(.86,'b4f4fb'),(1,'f4ffff')])
per=lambda k,ph,a:a*np.sin(tau*(k*x)+ph);w=v+per(2,.4,.02)+per(5,1.1,.012)+per(9,2,.006);m=np.zeros((S,S))
for c,t in((.13,.010),(.235,.014),(.35,.010),(.47,.017),(.585,.012),(.70,.02)):
 th=t*(.75+.6*np.sin(tau*3*x+c*40)+.45*np.sin(tau*7*x+c*90));m=np.maximum(m,np.clip((th-abs(w-c-.018*np.sin(tau*3*x+c*25)))/.003,0,1))
col=col*(1-m[...,None])+np.array(hx('dcfbff'))*m[...,None];f=np.clip((w-.87-.035*np.sin(tau*6*x)-.022*np.sin(tau*13*x+1))/.005,0,1)[...,None];col=col*(1-f)+np.array(hx('ffffff'))*f
Image.fromarray(np.uint8(col.clip(0,255))).save(D_+'/maps/Super_Water.png')

# ---- fire sheet for the fire tornado, tiles both ways along u. Same layout as the water sheet, lip at v = 1
S=1024;y,x=np.mgrid[0:S,0:S]/S;v=1-y
col=grad(v,[(0,'8a0a0a'),(.22,'c81408'),(.48,'f03c08'),(.70,'ff7a10'),(.86,'ffb820'),(1,'ffe680')])
w=v+.03*np.sin(tau*2*x+.4)+.016*np.sin(tau*5*x+1.1);m=np.zeros((S,S))
for c,t in((.16,.016),(.33,.022),(.50,.020),(.66,.026)):
 th=t*(.75+.7*np.sin(tau*3*x+c*40)+.5*np.sin(tau*7*x+c*90));m=np.maximum(m,np.clip((th-abs(w-c-.03*np.sin(tau*2*x+c*25)))/.004,0,1))
col=col*(1-m[...,None])+np.array(hx('ffc83c'))*m[...,None];f=np.clip((w-.86-.06*np.abs(np.sin(tau*4*x)))/.006,0,1)[...,None];col=col*(1-f)+np.array(hx('fff0a0'))*f
Image.fromarray(np.uint8(col.clip(0,255))).save(D_+'/maps/Super_Fire.png')
