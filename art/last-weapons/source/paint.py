# Paints the shared colour + ORM atlas and the three bed sheets. Needs Pillow and NumPy; the finished maps are committed.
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
 canvas(n,a,b);soft=n in('white','foam','tooth','glass','bolt','halo','lotion','ghost') or 'flame' in n or 'pink' in n
 if not soft:
  for i in range(9):x,y=random.uniform(0,W/Z),random.uniform(0,H/Z);l=random.uniform(3,17);line([(x,y),(x+l,y+random.uniform(-2,2))],mix(b,'ffffff',.25),.7)
 if n in('wood','wooddk','brown'):
  for i in range(46):y=random.uniform(0,H/Z);c=mix(a,b,random.random());d.line([(x*Z,(y+4*sin(x*.06+i))*Z) for x in range(-2,132,6)],c,int(random.uniform(1,3)*Z))
 stamp(n,r,m,2 if soft else 4.2,0 if soft else .5)

def iris(n,r,a,b,ring,pup=(.62,.66),cx=160,cy=160,back='fffdf4',slit=None):
 canvas(n,back)
 for k in range(40):t=1-k/40;ell(cx,cy,r*t,r*t,mix(a,b,(k/40)**.7))
 for k in range(80):t=random.uniform(0,tau);p,q=r*.6,r*random.uniform(.75,.97);line([(cx+p*cos(t),cy+p*sin(t)),(cx+q*cos(t),cy+q*sin(t))],mix(b,random.choice([a,'ffffff']),.4),1.6)
 d.ellipse(((cx-r)*Z,(cy-r)*Z,(cx+r)*Z,(cy+r)*Z),outline=hx(ring),width=7*Z)
 if slit:poly(bez((cx,cy-r*.92),(cx+r*slit*2,cy),(cx,cy+r*.92))+bez((cx,cy+r*.92),(cx-r*slit*2,cy),(cx,cy-r*.92)),'0a0a18')
 else:ell(cx,cy,r*pup[0],r*pup[1],'0a0a18')
 ell(cx-r*.34,cy-r*.40,r*.25,r*.25,'ffffff');ell(cx+r*.34,cy+r*.38,r*.11,r*.11,'f2fbff');stamp(n,.12,0,.6)
iris('eye',92,'075a62','2fe6cc','052b38')
iris('eyevamp',70,'7a0a14','ff5a3c','3a0610',(.42,.46))
iris('cateye',126,'c86a00','ffe23c','4a2600',slit=.34)
iris('eyevio',78,'3a1f9a','a48cff','1c0f52',(.52,.55))
iris('eyeblue',86,'0c3f8a','58b8ff','07204a')
# ---- sunscreen: the number grows with the level
C1=[('17b8a6','fff4d8','5'),('ffc21c','0b1b30','50'),('ff7a2a','fff4d8','500'),('e23a2c','fff4d8','5000'),('0b1b30','ffd63c','')]
for i,(bg,fg,t) in enumerate(C1):
 n='spf%d'%(i+1);canvas(n,'fff4d8')
 for k in range(5):poly(bez((0,18+k*0),(64,-6),(128,18),(192,42),(256,18))+[(256,0),(0,0)],bg)
 rect(0,60,256,214,bg);[line([(0,y),(256,y)],fg,4) for y in(68,206)]
 # a smiling sun peeks over the label
 for k in range(9):a=pi+pi*k/8;line([(128+30*cos(a),60+30*sin(a)),(128+44*cos(a),60+44*sin(a))],'ffb01c',6)
 poly([(128+25*cos(pi+pi*k/20),60+25*sin(pi+pi*k/20)) for k in range(21)],'ffb01c')
 txt(128,97,42,'SPF',fg)
 if t:txt(128,159,{1:92,2:92,3:84,4:70}[len(t)],t,fg)
 else:line([(128+66*cos(q)/(1+sin(q)**2),160+92*sin(q)*cos(q)/(1+sin(q)**2)) for q in(tau*k/80 for k in range(81))],fg,15)
 txt(128,234,24,'EXTRA SLIPPERY','0b1b30');stamp(n,.3,0,3)
canvas('bats','b5161d','f8413a')
def bat(x,y,s,c):
 poly([(x+s*u,y+s*v) for u,v in((0,-.28),(.10,-.44),(.16,-.24),(.44,-.42),(1,-.10),(.78,-.02),(.62,.20),(.42,.06),(.20,.32),(0,.46),(-.20,.32),(-.42,.06),(-.62,.20),(-.78,-.02),(-1,-.10),(-.44,-.42),(-.16,-.24),(-.10,-.44))],c)
for j in range(5):
 for i in range(-1,4):bat(i*86+(43 if j%2 else 0)+10,28+j*52,27,'0b1b30')
stamp('bats',.7,0,3)
canvas('satin','8f1024','d83048')
for j in range(-1,9):
 for i in range(-1,6):
  x,y=i*51+(26 if j%2 else 0),j*40;poly([(x,y-38),(x+25,y),(x,y+38),(x-25,y)],mix('a8162c','ff6a78',.25+.5*((i*7+j*3)%5)/5));line([(x-25,y),(x,y-38)],'ff9aa0',2);line([(x+25,y),(x,y+38)],'5a0814',2.4);ell(x,y+38,4,4,'ffd63c')
stamp('satin',.25,0,1)
canvas('sun','eee6d2')
for w,c,o in((30,'cfc6b4',4),(24,'ffffff',0)):
 line([(160+58*cos(t),160+o+58*sin(t)) for t in np.linspace(0,tau+.3,60)],c,w)
 for k in range(10):a=tau*k/10+.15;line([(160+92*cos(a),160+o+92*sin(a)),(160+138*cos(a+.06),160+o+138*sin(a+.06))],c,w*.85)
line(bez((132,170),(160,200),(188,170)),'0b1b30',9);ell(140,146,9,12,'0b1b30');ell(180,146,9,12,'0b1b30');stamp('sun',.12,0,1)
canvas('shades','0b1b30','2c3f7a');poly([(20,0),(90,0),(0,150),(0,60)],'6f8fd8');poly([(120,0),(146,0),(20,256),(0,256),(0,236)],'5a78c4');stamp('shades',.05,0,.5)
# ---- cat
canvas('nopet','ffd63c');d.rounded_rectangle((10*Z,10*Z,374*Z,246*Z),22*Z,outline=hx('0b1b30'),width=9*Z);txt(192,86,82,'DO NOT','0b1b30');txt(192,176,104,'PET','b5161d');stamp('nopet',.4,0,4)
def fluff(n,a,b,c):
 canvas(n,a,b)
 for i in range(900):x,y=random.uniform(-6,518),random.uniform(0,262);l=random.uniform(12,30);t=random.uniform(-.5,.5);line([(x,y),(x+l*t,y-l)],mix(mix(a,b,1-y/256),c,random.uniform(0,.55)),random.uniform(1.5,3.4))
fluff('furry','41618a','86aed2','dcecfa');stamp('furry',.8,0,2)
# ---- ghosts
canvas('boardcover','17b8a6','3fd4c0')
for i in range(6):
 for j in range(4):hibiscus(45+i*88+(40 if j%2 else 0),44+j*80,24,'fff4d8','ffc21c',i+j)
[ell(x,y,30,16,'a8623a') for x,y in((390,210),)];ell(390,210,22,10,'8a4424');stamp('boardcover',.75,0,3)
canvas('boo','bcd8ea','ffffff');txt(256,150,250,'BOO!','0b1b30');stamp('boo',.6,0,1)
canvas('wash','fffdf4');d.rounded_rectangle((6*Z,6*Z,250*Z,250*Z),14*Z,outline=hx('c23a34'),width=6*Z);txt(128,42,42,'WASH AT','0b1b30')
line([(44,92),(62,178),(194,178),(212,92)],'0b1b30',10);line(bez((50,104),(80,84),(104,104),(128,122),(152,104),(176,84),(206,104)),'0b1b30',8);txt(128,146,50,'40°','c23a34','Archivo Black');txt(128,214,24,'DO NOT TUMBLE HAUNT','0b1b30');stamp('wash',.8,0,2)
canvas('basket','c78d3e')
for j in range(11):
 for i in range(22):x,y=i*24+(12 if j%2 else 0),j*24;d.rounded_rectangle(((x-11)*Z,(y+2)*Z,(x+11)*Z,(y+21)*Z),7*Z,hx(mix('b06a22','f2bc62',((i*5+j*3)%7)/7)));line([(x-9,y+20),(x+9,y+20)],'6a3a10',2.4)
stamp('basket',.7,0,3)
# ---- baby towers
canvas('onboard','ffc21c');poly([(160,2),(318,160),(160,318),(2,160)],'0b1b30');poly([(160,16),(304,160),(160,304),(16,160)],'ffd63c');txt(160,114,48,'TOWER','0b1b30');txt(160,160,34,'ON','0b1b30');txt(160,206,48,'BOARD','0b1b30');stamp('onboard',.35,0,3)
canvas('zigzag','2a1270')
for w,c in((46,'6a48ff'),(20,'e8e0ff')):line([(i*32-20,160+(46 if i%2 else -46)) for i in range(19)],c,w)
top=bez((0,0),(256,60),(512,0));poly([(0,0),(512,0)]+[(x,y+34) for x,y in top[::-1]],'ff8a92')
for x in(190,322):d.rounded_rectangle(((x-34)*Z,40*Z,(x+34)*Z,122*Z),14*Z,hx('fffdf0'))
d.rounded_rectangle((222*Z,214*Z,290*Z,300*Z),14*Z,hx('fffdf0'));stamp('zigzag',.3,0,1)
canvas('spout','0a4a9a');[ell(160,160,158*(1-k/30),158*(1-k/30),mix('0a4a9a','8ff0ff',k/30)) for k in range(30)];swirl(160,160,150,1.6,26,'ffffff',.4);swirl(160,160,150,1.4,16,'2f9af0',3.2);stamp('spout',.1,0,1)
canvas('propeller','fff4d8')
for k in range(8):poly([(160,160)]+[(160+158*cos(tau*(k+q/8)/8),160+158*sin(tau*(k+q/8)/8)) for q in range(9)],('e23a2c','ffc21c')[k%2])
ell(160,160,34,34,'0b1b30');stamp('propeller',.4,0,2)
canvas('stripes','fff4d8');[rect(0,i*64,256,i*64+32,'e23a2c') for i in range(5)];stamp('stripes',.6,0,3)
canvas('fabric','12688c','1f93b4')
def anchor(x,y,s,c):
 line([(x,y-s),(x,y+s)],c,s*.26);line([(x-s*.55,y-s*.45),(x+s*.55,y-s*.45)],c,s*.24);d.ellipse(((x-s*.28)*Z,(y-s*1.4)*Z,(x+s*.28)*Z,(y-s*.84)*Z),outline=hx(c),width=int(s*.2*Z));line(bez((x-s*.95,y+s*.25),(x-s*.6,y+s*1.25),(x+s*.6,y+s*1.25),(x+s*.95,y+s*.25)),c,s*.26)
def duck(x,y,s):
 ell(x,y,s,s*.62,'ffd63c');ell(x+s*.62,y-s*.72,s*.5,s*.5,'ffd63c');poly([(x-s*1.15,y-s*.5),(x-s*.5,y-s*.1),(x-s*.7,y+s*.4)],'ffd63c');poly([(x+s*1.0,y-s*.85),(x+s*1.5,y-s*.62),(x+s*1.0,y-s*.48)],'ff7a2a');ell(x+s*.72,y-s*.82,s*.1,s*.1,'0b1b30')
for j in range(4):
 for i in range(6):x,y=44+i*88+(44 if j%2 else 0),44+j*82;(anchor(x,y,15,'fff4d8') if (i+j)%2 else duck(x,y,17))
stamp('fabric',.8,0,3)
canvas('bib','fff4d8');d.rounded_rectangle((8*Z,8*Z,312*Z,312*Z),30*Z,outline=hx('e23a2c'),width=14*Z);duck(150,170,74);stamp('bib',.7,0,3)
canvas('five','0b1b30');ell(128,128,120,120,'fff4d8');ell(128,128,108,108,'0b1b30');ell(128,128,100,100,'ff9a1f');txt(128,120,120,'05','fff4d8',o=7);stamp('five',.36)
canvas('hazard','ffc21c');[poly([(i*64,256),(i*64+32,256),(i*64+160,0),(i*64+128,0)],'0b1b30') for i in range(-3,5)];stamp('hazard',.4,0,5)
atlas.save('maps/Weapons6_Paint.png');orm.save('maps/Weapons6_ORM.png')
# ---- three bed sheets, 1024, tile both ways: the good white one, grandma's roses, and then only the picnic cloth was left
def sheet(n,fn,s=512):
 global im,d,W,H
 random.seed(n);W=H=s*Z;im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im);fn();a=np.asarray(im.resize((1024,1024),Image.Resampling.LANCZOS)).astype(float)
 y,x=np.mgrid[0:1024,0:1024];w=1+.022*np.sin(x*tau/4)*np.sin(y*tau/4);Image.fromarray(np.uint8((a*w[...,None]).clip(0,255))).save('maps/Sheet_%s.png'%n)
def tiled(f,x,y,*a):[f(x+i,y+j,*a) for i in(-512,0,512) for j in(-512,0,512)]
def plain():
 rect(0,0,512,512,'f4f8fc')
 for y in(64,320):rect(0,y,512,y+10,'c4dcee');rect(0,y+18,512,y+22,'c4dcee')
def rose(x,y,r):
 for k in range(3):t=.6+k*2.1;ell(x+r*1.25*cos(t),y+r*1.25*sin(t),r*.55,r*.30,'4fb08a')
 ell(x,y,r,r,'ff8fa8');ell(x,y,r*.74,r*.74,'f0587c');swirl(x,y,r*.7,1.6,r*.22,'ffd0da',1)
def roses():
 rect(0,0,512,512,'fff1dc')
 for x in range(0,512,64):rect(x,0,x+6,512,'ffd9c8')
 for i,(x,y,r) in enumerate(((90,80,44),(300,60,34),(430,190,46),(190,230,38),(60,350,34),(300,380,48),(460,440,34),(170,460,30))):tiled(rose,x,y,r)
def picnic():
 rect(0,0,512,512,'fff6ea')
 for i in range(4):rect(i*128,0,i*128+64,512,'f2908a')
 for j in range(4):
  for i in range(4):rect(i*128+64,j*128,i*128+128,j*128+64,'f2908a');rect(i*128,j*128,i*128+64,j*128+64,'d8242c')
 tiled(lambda x,y:(ell(x,y,34,26,'8a2a2a'),ell(x+30,y+24,9,8,'8a2a2a')) and None,350,170);d.ellipse((70*Z,340*Z,150*Z,420*Z),outline=hx('b06a3a'),width=5*Z)
sheet('White',plain);sheet('Roses',roses);sheet('Picnic',picnic)
