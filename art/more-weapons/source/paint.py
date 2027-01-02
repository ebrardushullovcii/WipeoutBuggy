# Paints the shared colour + ORM atlas and the tiling wind map. Needs Pillow and NumPy; the finished maps are committed.
import os,random
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
from math import *
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from regions import *
os.chdir(os.path.dirname(os.path.abspath(__file__)));Z=2;rnd=np.random.default_rng(5)
atlas=Image.new('RGB',(2048,2048),'#1c3a58');orm=Image.new('RGB',(2048,2048),(255,110,0))
hx=lambda c:tuple(int(c[i:i+2],16) for i in(0,2,4)) if type(c)==str else tuple(c)
def mix(a,b,t):return tuple(round(x*(1-t)+y*t) for x,y in zip(hx(a),hx(b)))
def canvas(n,a,b=None):
 global im,d,W,H
 random.seed(n);W,H=R[n][2]*Z,R[n][3]*Z;im=Image.new('RGB',(W,H),hx(a));d=ImageDraw.Draw(im)
 if b:
  for y in range(H):d.line((0,y,W,y),mix(a,b,1-y/H))
def field(w,h,k,sx=1):
 a=rnd.normal(0,1,(max(2,h//k),max(2,w//(k*sx)))).astype('f');return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))
def stamp(n,rough=.35,metal=0,noise=3.0,brush=0):
 x,y,w,h=R[n];a=np.asarray(im.resize((w,h),Image.Resampling.LANCZOS)).astype(float);f=field(w,h,2)*.45+field(w,h,14)*.7+field(w,h,46)*.8
 if brush:f=f+brush*field(w,h,2,14)
 a=a*(1+.0075*noise*f[:,:,None]);atlas.paste(Image.fromarray(np.uint8(a.clip(0,255))),(x,y))
 r=(rough+.022*field(w,h,9)+.03*field(w,h,40)).clip(.04,1);o=np.zeros((h,w,3),np.uint8);o[...,0]=255;o[...,1]=np.uint8(r*255);o[...,2]=round(metal*255);orm.paste(Image.fromarray(o),(x,y))
def font(s,f='Archivo Black'):return face(f,int(s*Z))
def txt(x,y,s,t,c,f='Anton',o=0,oc='0b1b30'):d.text((x*Z,y*Z),t,hx(c),font=font(s,f),anchor='mm',stroke_width=int(o*Z),stroke_fill=hx(oc))
def turned(x,y,s,t,c,a,f='Anton'):
 # lettering turned by a degrees around its centre
 g=Image.new('L',(W,H),0);ImageDraw.Draw(g).text((W/2,H/2),t,255,font=font(s,f),anchor='mm');g=g.rotate(a,Image.Resampling.BICUBIC);im.paste(Image.new('RGB',(W,H),hx(c)),(int(x*Z-W/2),int(y*Z-H/2)),g)
def ell(x,y,a,b,c):d.ellipse(((x-a)*Z,(y-b)*Z,(x+a)*Z,(y+b)*Z),hx(c))
def rect(x,y,u,v,c):d.rectangle((x*Z,y*Z,u*Z,v*Z),hx(c))
def poly(p,c):d.polygon([(x*Z,y*Z) for x,y in p],hx(c))
def line(p,c,w):
 d.line([(x*Z,y*Z) for x,y in p],hx(c),int(w*Z),joint='curve')
 for x,y in(p[0],p[-1]):ell(x,y,w/2,w/2,c)
def bez(*p,n=40):return [tuple(sum(comb(len(p)-1,j)*t**j*(1-t)**(len(p)-1-j)*q[k] for j,q in enumerate(p)) for k in(0,1)) for t in np.linspace(0,1,n)]
def heart(x,y,r,c,a=0):
 P=[]
 for i in range(40):
  t=tau*i/40;u,v=r*sin(t)**3,-r*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t))/16;P.append((x+u*cos(a)-v*sin(a),y+u*sin(a)+v*cos(a)))
 poly(P,c)
def swirl(x,y,r,turns,w,c,a0=0,n=90):
 p=[(x+r*t*cos(a0+turns*tau*t),y+r*t*sin(a0+turns*tau*t)) for t in(i/n for i in range(n+1))]
 for i in range(n):line(p[i:i+2],c,w*(.35+.65*i/n))
def hibiscus(x,y,r,c,cc,a=0):
 for k in range(5):
  t=a+tau*k/5;ell(x+r*.55*cos(t),y+r*.55*sin(t),r*.5,r*.5,c)
 ell(x,y,r*.24,r*.24,cc);line([(x,y),(x+r*.8*cos(a+.6),y+r*.8*sin(a+.6))],cc,r*.12)
# ---- flat paint swatches: darker foot, lighter head, brushed enamel, stray scuffs
for n,(a,b,r,m) in SW.items():
 canvas(n,a,b);soft=n in('white','foam','tooth','glass','glowgold','sauce') or 'flame' in n or 'pink' in n
 if not soft:
  for i in range(9):x,y=random.uniform(0,W/Z),random.uniform(0,H/Z);l=random.uniform(3,17);line([(x,y),(x+l,y+random.uniform(-2,2))],mix(b,'ffffff',.25),.7)
 if n in('wood','bamboo','rope'):
  for i in range(46):y=random.uniform(0,H/Z);c=mix(a,b,random.random());d.line([(x*Z,(y+4*sin(x*.06+i))*Z) for x in range(-2,132,6)],c,int(random.uniform(1,3)*Z))
 stamp(n,r,m,2 if soft else 4.2,0 if soft else .5)
# ---- eyes, the same teal iris as every other character
for n,r in(('eye',92),('eyemad',78)):
 canvas(n,'fffdf4')
 for k in range(40):t=1-k/40;ell(160,160,r*t,r*t,mix('075a62','2fe6cc',(k/40)**.7))
 for k in range(90):t=random.uniform(0,tau);a,b=r*.62,r*random.uniform(.75,.97);line([(160+a*cos(t),160+a*sin(t)),(160+b*cos(t),160+b*sin(t))],random.choice(['0a7f80','7df5e2']),1.6)
 d.ellipse(((160-r)*Z,(160-r)*Z,(160+r)*Z,(160+r)*Z),outline=hx('052b38'),width=7*Z);ell(160,160,r*.62,r*.66,'0a0a18');ell(160-r*.34,160-r*.38,r*.27,r*.27,'ffffff');ell(160+r*.3,160+r*.34,r*.12,r*.12,'c8f6ff');stamp(n,.12,0,.6)
canvas('five','0b1b30');ell(160,160,150,150,'fff4d8');ell(160,160,136,136,'0b1b30');ell(160,160,126,126,'ff9a1f');txt(160,150,150,'05','fff4d8',o=9);stamp('five',.36)
canvas('dizzy','fffdf4');swirl(160,160,150,3.2,22,'0b1b30');stamp('dizzy',.15,0,.6)
# ---- tornado: heart boxers, holiday shirt, striped sock, washing machine
canvas('hearts','fff1e6','fffaf2')
for j in range(5):
 for i in range(5):
  x=51+102*i+(51 if j%2 else 0);y=51+102*j
  for q in(0,-512):heart(x+q,y,33,'e23a4c',.18*(1 if (i+j)%2 else -1));ell(x+q-11,y-13,6,5,'ff9aa0')
stamp('hearts',.7,0,3)
canvas('shirt','0a7f86','12a99b')
for i,(x,y,r,c,a) in enumerate(((90,90,74,'ff7a58',.2),(270,60,56,'fff4d8',1),(430,120,78,'ffc21c',.5),(160,250,64,'ffc21c',.9),(330,260,80,'ff7a58',.1),(60,400,70,'fff4d8',.4),(230,430,72,'ff7a58',1.1),(420,410,72,'fff4d8',.7),(480,270,44,'ff7a58',.3))):
 for k in(-1,1):line(bez((x,y),(x+k*r*1.2,y-r*.5),(x+k*r*1.7,y+r*.9)),'7fe0b8',r*.28)
 hibiscus(x,y,r,c,'e23a2c' if c!='ff7a58' else 'ffd63c',a)
stamp('shirt',.65,0,3)
canvas('sock','fff4d8')
for i in range(4):rect(0,i*64,256,i*64+32,'12a99b' if i%2 else 'ff7a58')
stamp('sock',.75,0,4)
canvas('checks','fff4d8');[rect(i*32,j*32,i*32+32,j*32+32,'0b1b30') for i in range(8) for j in range(8) if (i+j)%2];stamp('checks',.4)
canvas('drum','2a0716')
for k in range(36):t=1-k/36;ell(192,192,190*t,190*t,mix('ff5f8f','ffd3dc',(k/36)**.8))
for a,c,w in((0,'fff4f2',26),(2.1,'e23a4c',20),(4.2,'fff4f2',18),(1.1,'12a99b',14),(5.2,'ffc21c',12)):swirl(192,192,184,1.05,w,c,a)
for i in range(30):t,r=random.uniform(0,tau),random.uniform(60,178);q=random.uniform(4,12);ell(192+r*cos(t),192+r*sin(t),q,q,'fffafa')
stamp('drum',.18,0,1)
canvas('knob','fff4d8');ell(192,192,188,188,'0b1b30');ell(192,192,176,176,'fff4d8')
def arc(r0,r1,a0,a1,c,n=24):poly([(192+r0*cos(radians(a0+(a1-a0)*i/n)),192-r0*sin(radians(a0+(a1-a0)*i/n))) for i in range(n+1)]+[(192+r1*cos(radians(a1+(a0-a1)*i/n)),192-r1*sin(radians(a1+(a0-a1)*i/n))) for i in range(n+1)],c)
for a0,a1,c in((218,164,'12b8a6'),(162,112,'ffd63c'),(110,64,'ff8a1e'),(62,-38,'f8413a')):arc(172,104,a0,a1,c)
turned(192-137*cos(radians(11)),192-137*sin(radians(-11)),30,'SILK','fff4d8',79);turned(192+138*cos(radians(137)),192-138*sin(radians(137)),30,'WOOL','0b1b30',47);turned(192+138*cos(radians(87)),192-138*sin(radians(87)),30,'JEANS','0b1b30',-3)
for i,ch in enumerate('TORNADO'):
 a=50-12.8*i;turned(192+138*cos(radians(a)),192-138*sin(radians(a)),46,ch,'fff4d8',a-90)
stamp('knob',.35,0,2)
# ---- the tornado's grin: big, a little unhinged, one gold tooth
canvas('grin','3a0a1c');poly(bez((0,60),(256,150),(512,60))+[(512,320),(0,320)],'4a0c22')
for k in range(22):ell(256,300,190*(1-k/40),110*(1-k/30),mix('4a0c22','8f1a3c',k/22))
top=bez((0,0),(256,96),(512,0));poly([(0,0),(512,0)]+[(x,y+52) for x,y in top[::-1]],'fffdf0')
for x in range(58,500,66):line([(x,0),(x,46+96*2*(x/512)*(1-x/512)-4)],'d8c9a4',3)
x=256+66*1-8;poly([(x+4,30),(x+62,30),(x+60,92),(x+6,96)],'ffc21c');line([(x+18,70),(x+18,50)],'fff4a8',5)
for i in range(5):x=130+i*52;poly([(x,320),(x+46,320),(x+42,286),(x+4,286)],'fffdf0')
stamp('grin',.25,0,1)
exec(open('paint2.py').read()) if os.path.exists('paint2.py') else None
atlas.save('maps/Weapons2_Paint.png');orm.save('maps/Weapons2_ORM.png')
# ---- wind sheet, tiles both ways. v is one ridge from its groove (0) to its lip (1), u runs along the ridge
S=1024;y,x=np.mgrid[0:S,0:S]/S;v=1-y
def grad(v,stops):return np.stack([np.interp(v,[s[0] for s in stops],[(hx(s[1])[k]) for s in stops]) for k in range(3)],-1)
col=grad(v,[(0,'c42658'),(.10,'e8487a'),(.35,'ff6f94'),(.62,'ff93aa'),(.80,'ffb4c0'),(.90,'ffe4e2'),(.97,'ff9db2'),(1,'c42658')])
w=v+.02*np.sin(tau*2*x+.4)+.012*np.sin(tau*5*x+1.1)
m=np.zeros((S,S))
for c,t,q in((.17,.014,1),(.28,.02,2),(.41,.016,3),(.53,.026,4),(.66,.02,5)):
 th=t*(.35+.75*np.sin(tau*2*x+c*40)+.5*np.sin(tau*3*x+c*90));m=np.maximum(m,np.clip((th-abs(w-c-.02*np.sin(tau*2*x+c*25)))/.004,0,1))
col=col*(1-m[...,None])+np.array(hx('fff1ee'))*m[...,None]
f=np.clip((w-.855-.026*np.sin(tau*4*x)-.018*np.sin(tau*9*x+1))/.006,0,1)*np.clip((.965-v)/.01,0,1);col=col*(1-f[...,None])+np.array(hx('fffaf6'))*f[...,None]
Image.fromarray(np.uint8(col.clip(0,255))).resize((512,512),Image.Resampling.LANCZOS).save('maps/Weapons2_Wind.png')
