# Paints the shared colour + ORM atlas and the tiling water map. Needs Pillow and NumPy.
import os,random
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
from math import *
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from regions import *
random.seed(5);rnd=np.random.default_rng(5);Z=2
atlas=Image.new('RGB',(2048,2048),'#1c3a58');orm=Image.new('RGB',(2048,2048),(255,110,0))
hx=lambda c:tuple(int(c[i:i+2],16) for i in(0,2,4))
def mix(a,b,t):return tuple(round(x*(1-t)+y*t) for x,y in zip(hx(a) if type(a)==str else a,hx(b) if type(b)==str else b))
def canvas(n,a,b=None):
 global im,d,W,H
 W,H=R[n][2]*Z,R[n][3]*Z;im=Image.new('RGB',(W,H),hx(a));d=ImageDraw.Draw(im)
 if b:
  for y in range(H):d.line((0,y,W,y),mix(a,b,1-y/H))
def field(w,h,k,sx=1):
 a=rnd.normal(0,1,(max(2,h//k),max(2,w//(k*sx)))).astype('f');return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))
def stamp(n,rough=.35,metal=0,noise=3.0,brush=0):
 x,y,w,h=R[n];a=np.asarray(im.resize((w,h),Image.Resampling.LANCZOS)).astype(float)
 f=field(w,h,2)*.45+field(w,h,14)*.7+field(w,h,46)*.8
 if brush:f=f+brush*field(w,h,2,14)
 a=a*(1+.0075*noise*f[:,:,None])
 atlas.paste(Image.fromarray(np.uint8(a.clip(0,255))),(x,y))
 r=(rough+.022*field(w,h,9)+.03*field(w,h,40)).clip(.04,1);o=np.zeros((h,w,3),np.uint8);o[...,0]=255;o[...,1]=np.uint8(r*255);o[...,2]=round(metal*255);orm.paste(Image.fromarray(o),(x,y))
def font(s,f='Archivo Black'):return face(f,int(s*Z))
def txt(x,y,s,t,c,f='Archivo Black',o=0,oc='0b1b30'):d.text((x*Z,y*Z),t,hx(c),font=font(s,f),anchor='mm',stroke_width=int(o*Z),stroke_fill=hx(oc))
def ell(x,y,a,b,c):d.ellipse(((x-a)*Z,(y-b)*Z,(x+a)*Z,(y+b)*Z),hx(c) if type(c)==str else c)
def poly(p,c):d.polygon([(x*Z,y*Z) for x,y in p],hx(c) if type(c)==str else c)
def line(p,c,w):
 d.line([(x*Z,y*Z) for x,y in p],hx(c),int(w*Z),joint='curve')
 for x,y in(p[0],p[-1]):ell(x,y,w/2,w/2,c)
def bez(*p,n=48):
 return [tuple(sum(comb(len(p)-1,j)*t**j*(1-t)**(len(p)-1-j)*q[k] for j,q in enumerate(p)) for k in(0,1)) for t in np.linspace(0,1,n)]
def eye(x,y,r,look=(0,0),lid=0,lidc='ffb200',mad=0,flip=1):
 ell(x,y,r*1.09,r*1.17,'0b1b30');ell(x,y,r,r*1.08,'fffdf4')
 ix,iy=x+look[0]*r,y+look[1]*r;q=r*.62
 for k in range(24):
  t=1-k/24;ell(ix,iy,q*t,q*t*1.05,mix('0b5f66','2fe0c8',(k/24)**.8) if k else '063a44')
 ell(ix,iy,q*.6,q*.65,'0a0a18');ell(ix-q*.34,iy-q*.38,q*.27,q*.27,'ffffff');ell(ix+q*.3,iy+q*.34,q*.12,q*.12,'c8f6ff')
# ---- flat paint swatches: darker foot, lighter head, brushed enamel, stray scuffs
for n,(a,b,r,m) in SW.items():
 canvas(n,a,b)
 soft=n in('white','foam','tooth','glass','lilac','violet','magenta','glowgold','belly','water','waterdk')
 if not soft:
  for i in range(9):
   x,y=random.uniform(0,W/Z),random.uniform(0,H/Z);l=random.uniform(3,17);line([(x,y),(x+l,y+random.uniform(-2,2))],'%02x%02x%02x'%mix(b,'ffffff',.25),.7)
 if n in('wood','bamboo','coco','cocolt','rope'):
  for i in range(46):
   y=random.uniform(0,H/Z);c=mix(a,b,random.random());d.line([(x*Z,(y+4*sin(x*.06+i))*Z) for x in range(-2,132,6)],c,int(random.uniform(1,3)*Z))
 stamp(n,r,m,2 if soft else 4.2,0 if soft else .5)
# ---- beach ball, equirectangular; six fat panels and a cheeky face on the wide cream one
canvas('ball','fff4d8')
cols=['f8413a','fff4d8','ffc21c','12a99b','fff4d8','2f8cf0'];edge=[0,150,390,540,690,850,1024]
edge=[0,170,330,694,854,1024];cols=['ffc21c','f8413a','fff4d8','12a99b','2f8cf0']
for i,c in enumerate(cols):
 for y in range(0,H,2):d.line((edge[i]*Z,y,edge[i+1]*Z,y),mix(mix(c,'000000',.13),c,min(1,1.35*(1-y/H)+.15)),2)
for e in edge:d.line((e*Z,0,e*Z,H),hx('0b1b30'),7*Z)
for s,x in((-1,440),(1,584)):eye(x,205,54,(.18*-s,.1))
line(bez((372,150),(430,108),(500,166)),'0b1b30',19);line(bez((652,150),(594,108),(524,166)),'0b1b30',19)
M=bez((372,268),(430,322),(594,322),(652,268))+bez((652,268),(618,440),(406,440),(372,268))
poly(M,'3a0a1c');poly(bez((388,284),(440,326),(584,326),(636,284))+bez((636,284),(600,362),(424,362),(388,284)),'fffdf0')
for x in(440,488,536,584):line([(x,314),(x,332)],'d8c9a4',2)
ell(512,381,44,15,'ff6f86');line(M+[M[0]],'0b1b30',9)
d.rectangle((0,0,W,34*Z),hx('fff4d8'));d.rectangle((0,34*Z,W,40*Z),hx('0b1b30'));d.rectangle((0,H-34*Z,W,H),hx('fff4d8'));d.rectangle((0,H-40*Z,W,H-34*Z),hx('0b1b30'))
stamp('ball',.27,0,2.4)
# ---- water balloon: cheeks puffed, about to burst
canvas('balloon','0a6fe0','35c6ff')
for i in range(26):
 x,y=random.uniform(0,1024),random.uniform(60,470)
 if abs(x-512)>210:ell(x,y,random.uniform(8,24),random.uniform(8,24),mix('2f9af0','8fe9ff',random.random()*.5))
for s in(-1,1):
 for k in range(30):ell(512+s*158,318,78*(1-k/30),66*(1-k/30),mix('1f9cf4','ff86b0',k/30*.85))
 eye(512+s*82,206,62,(.12*-s,.12))
line(bez((372,150),(420,92),(492,128)),'0b1b30',20);line(bez((652,150),(604,92),(532,128)),'0b1b30',20)
ell(512,330,36,30,'0b1b30');ell(512,331,25,19,'ff8a92');ell(512,333,13,9,'6d1230')
for s in(-1,1):line(bez((512+s*52,300),(512+s*66,330),(512+s*52,362)),'0b4fa8',7)
stamp('balloon',.12,0,1.6)
# ---- boomerang surfboard deck. x runs tip to tip, y across the plank. Trailing edge on top.
canvas('board','ff8a1e','ffc436')
for a,b,c in((0,1024,None),):pass
for s in(-1,1):
 X=lambda x:512+s*x
 poly([(X(512),0),(X(512),320),(X(372),320),(X(300),0)],'f8413a');poly([(X(300),0),(X(372),320),(X(338),320),(X(266),0)],'fff4d8');poly([(X(266),0),(X(338),320),(X(300),320),(X(228),0)],'0f9d92');poly([(X(228),0),(X(300),320),(X(284),320),(X(212),0)],'0b1b30')
 poly([(X(462),0),(X(512),0),(X(512),320),(X(490),320)],'fff4d8')
# shark mouth nose art over the bend
poly(bez((250,150),(512,214),(774,150))+bez((774,150),(700,330),(324,330),(250,150)),'0b1b30')
poly(bez((268,164),(512,226),(756,164))+bez((756,164),(690,312),(334,312),(268,164)),'c21f3a')
for i in range(9):
 x=296+i*48;y=177+22*(1-((x+24-512)/250)**2);poly([(x,y-6),(x+48,y-6),(x+24,y+46)],'fffdf0')
low=bez((268,164),(334,312),(690,312),(756,164))
for i in range(6):
 (x,y),(u,v)=low[11+i*4],low[15+i*4];poly([(x,y),(u,v),((x+u)/2,(y+v)/2-36)],'fffdf0')
for s in(-1,1):
 eye(512+s*112,92,50,(.1*-s,.16));poly([(512+s*36,66),(512+s*52,30),(512+s*182,8),(512+s*186,40)],'0b1b30')
stamp('board',.24,0,3)
# ---- mini wave face, transparent-free, matches the water blue it sits on
canvas('wave','1ba3e2','1ba3e2')
for s in(-1,1):
 eye(256+s*78,104,56,(.1*-s,.1))
 for k in range(20):ell(256+s*172,196,44*(1-k/20),30*(1-k/20),mix('1ba3e2','ff86b0',k/20*.8))
M=bez((146,186),(200,228),(312,228),(366,186))+bez((366,186),(340,316),(172,316),(146,186))
poly(M,'3a0a1c');poly(bez((158,196),(210,232),(302,232),(354,196))+bez((354,196),(320,256),(192,256),(158,196)),'fffdf0');ell(256,269,34,12,'ff6f86');line(M+[M[0]],'0b1b30',8)
stamp('wave',.14,0,1)
# ---- lettering and plates
canvas('chum','fff4d8');d.rectangle((0,0,W,16*Z),hx('f8413a'));d.rectangle((0,176*Z,W,H),hx('f8413a'))
big=im.copy();im=Image.new('RGB',(256*Z,H),hx('fff4d8'));d=ImageDraw.Draw(im);d.rectangle((0,0,W,16*Z),hx('f8413a'));d.rectangle((0,176*Z,W,H),hx('f8413a'));txt(128,96,112,'CHUM','0b1b30','Anton');one=Image.new('RGB',(128*Z,H),hx('fff4d8'));o_=ImageDraw.Draw(one);o_.rectangle((0,0,W,16*Z),hx('f8413a'));o_.rectangle((0,176*Z,W,H),hx('f8413a'));one.paste(im.resize((116*Z,H)),(6*Z,0));im=big
for q in range(4):im.paste(one,(q*128*Z,0))
stamp('chum',.5,0,5)
canvas('plate','0f9d92');d.rectangle((8*Z,8*Z,W-8*Z,H-8*Z),outline=hx('fff4d8'),width=6*Z);txt(256,62,58,'QUACK SNACKS','fff4d8','Anton');stamp('plate',.4)
canvas('eye','fffdf4');eye(160,160,150);d=ImageDraw.Draw(im)
canvas('eye','fffdf4')
for n_,yy in(('eye',0),('eyemad',0)):
 canvas(n_,'fffdf4');r=92 if n_=='eye' else 78
 for k in range(120):
  t=tau*k/120;pass
 for k in range(40):t=1-k/40;ell(160,160,r*t,r*t,mix('075a62','2fe6cc',(k/40)**.7))
 for k in range(90):
  t=random.uniform(0,tau);a,b=r*.62,r*random.uniform(.75,.97);line([(160+a*cos(t),160+a*sin(t)),(160+b*cos(t),160+b*sin(t))],random.choice(['0a7f80','7df5e2']),1.6)
 d.ellipse(((160-r)*Z,(160-r)*Z,(160+r)*Z,(160+r)*Z),outline=hx('052b38'),width=7*Z)
 ell(160,160,r*.62,r*.66,'0a0a18');ell(160-r*.34,160-r*.38,r*.27,r*.27,'ffffff');ell(160+r*.3,160+r*.34,r*.12,r*.12,'c8f6ff');stamp(n_,.12,0,.6)
canvas('five','0b1b30');ell(160,160,150,150,'fff4d8');ell(160,160,136,136,'0b1b30');ell(160,160,126,126,'ff9a1f');txt(160,150,150,'05','fff4d8','Anton',9);stamp('five',.36)
canvas('question','0b1b30');ell(160,160,150,150,'fff4d8');ell(160,160,132,132,'f8413a');txt(160,150,220,'?','fff4d8','Archivo Black',8);stamp('question',.34)
canvas('star','f8413a');P=[(160+(140 if i%2==0 else 62)*sin(i*pi/5),168-(140 if i%2==0 else 62)*cos(i*pi/5)) for i in range(10)];poly([(160+(x-160)*1.13,168+(y-168)*1.13) for x,y in P],'0b1b30');poly(P,'ffd63c');stamp('star',.35)
# ---- dials for the effect icons
canvas('dial','0b1b30');ell(192,192,188,188,'fff4d8');ell(192,192,170,170,'0b1b30')
for i in range(60):
 t=radians(225-270*i/59);c=['12b8a6','ffd63c','ff8a1e','f8413a'][min(3,int(i/59*3.99))];a=radians(225-270*(i+1)/59)
 poly([(192+r*cos(q),192-r*sin(q)) for r,q in((160,t),(160,a),(112,a),(112,t))],c)
for i in range(0,60,10):
 t=radians(225-270*i/59);line([(192+100*cos(t),192-100*sin(t)),(192+84*cos(t),192-84*sin(t))],'fff4d8',7)
stamp('dial',.3)
canvas('clock','fff4d8');ell(192,192,186,186,'fffdf0')
for i in range(12):
 t=tau*i/12;a=128 if i%3==0 else 146;line([(192+a*cos(t),192+a*sin(t)),(192+164*cos(t),192+164*sin(t))],'0b1b30',16 if i%3==0 else 9)
stamp('clock',.3)
canvas('stripes','fff4d8')
for i in range(5):d.rectangle((0,(i*64)*Z,W,(i*64+34)*Z),hx('0b1b30'))
stamp('stripes',.62,0,5)
canvas('hazard','ffc21c')
for i in range(-2,7):poly([(i*64,160),(i*64+32,160),(i*64+92,0),(i*64+60,0)],'0b1b30')
stamp('hazard',.4,0,5)
canvas('lens','0a1424','1f7f94')
for x in(70,130):poly([(x,160),(x+26,160),(x+106,0),(x+80,0)],'8fe6ee')
stamp('lens',.08,0,.5)
canvas('nana','ff9a1f');stamp('nana')
canvas('target','ffc21c');stamp('target',.5)
canvas('rainbow','ffffff')
for i,c in enumerate(['f8413a','ff9a1f','ffd63c','12b8a6','2f8cf0','b03cff']):d.rectangle((0,int(i*H/6),W,int((i+1)*H/6)),hx(c))
stamp('rainbow',.4)
atlas.save('maps/Arsenal_Paint.png');orm.save('maps/Arsenal_ORM.png')
# ---- water sheet: u tiles along the crest, v runs from the foot (0) up over the lip (1)
S=1024;y,x=np.mgrid[0:S,0:S]/S;v=1-y
def grad(v,stops):return np.stack([np.interp(v,[s[0] for s in stops],[(hx(s[1])[k]) for s in stops]) for k in range(3)],-1)
col=grad(v,[(0,'0a63b8'),(.25,'0f8ad6'),(.5,'20b4ea'),(.72,'5fdcf5'),(.86,'b4f4fb'),(1,'f4ffff')])
def per(k,ph,a):return a*np.sin(tau*(k*x)+ph)
w=v+per(2,.4,.02)+per(5,1.1,.012)+per(9,2,.006)
m=np.zeros((S,S))
for c,t in((.13,.010),(.235,.014),(.35,.010),(.47,.017),(.585,.012),(.70,.02)):
 th=t*(.75+.6*np.sin(tau*3*x+c*40)+.45*np.sin(tau*7*x+c*90));m=np.maximum(m,np.clip((th-abs(w-c-.018*np.sin(tau*3*x+c*25)))/.004,0,1))
col=col*(1-m[...,None])+np.array(hx('dcfbff'))*m[...,None]
f=np.clip((w-.87-.035*np.sin(tau*6*x)-.022*np.sin(tau*13*x+1))/.006,0,1)[...,None];col=col*(1-f)+np.array(hx('ffffff'))*f
Image.fromarray(np.uint8(col.clip(0,255))).save('maps/Arsenal_Water.png')
