# Paints the shared picture for the coast and the desert, and one roughness/metal picture. Needs Pillow and NumPy; the finished maps are committed.
# The two faces and bodies come from the crowd's own pictures, at half size.
import os,random,sys
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
from math import *
import numpy as np
from PIL import Image,ImageDraw,ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from regions import *
Z=2;CROWD='../../surfers/crowd/source/maps/surfer-crowd-'
hx=lambda c:tuple(int(c[i:i+2],16) for i in(0,2,4)) if type(c)==str else tuple(c)
def mix(a,b,t):return tuple(round(x*(1-t)+y*t) for x,y in zip(hx(a),hx(b)))
def canvas(n,a,b=None):
 global im,d,W,H
 random.seed(n);W,H=R[n][2]*Z,R[n][3]*Z;im=Image.new('RGB',(W,H),hx(a));d=ImageDraw.Draw(im)
 if b:
  for y in range(H):d.line((0,y,W,y),mix(a,b,1-y/H))
def field(w,h,k,sx=1):
 a=rnd.normal(0,1,(max(2,h//k),max(2,w//(k*sx)))).astype('f');return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))
def stamp(n,rough=.35,metal=0,noise=3.0):
 x,y,w,h=R[n];a=np.asarray(im.resize((w,h),Image.Resampling.LANCZOS)).astype(float);f=field(w,h,2)*.45+field(w,h,14)*.7+field(w,h,46)*.8
 a=a*(1+.0075*noise*f[:,:,None]);atlas.paste(Image.fromarray(np.uint8(a.clip(0,255))),(x,y))
 r=(rough+.022*field(w,h,9)+.03*field(w,h,40)).clip(.04,1);o=np.zeros((h,w,3),np.uint8);o[...,0]=255;o[...,1]=np.uint8(r*255);o[...,2]=round(metal*255);orm.paste(Image.fromarray(o),(x,y))
def font(s,f='Anton'):return face(f,int(s*Z))
def txt(x,y,s,t,c,f='Anton',o=0,oc='0b1b30'):d.text((x*Z,y*Z),t,hx(c),font=font(s,f),anchor='mm',stroke_width=int(o*Z),stroke_fill=hx(oc))
def ell(x,y,a,b,c):d.ellipse(((x-a)*Z,(y-b)*Z,(x+a)*Z,(y+b)*Z),hx(c))
def rect(x,y,u,v,c):d.rectangle((x*Z,y*Z,u*Z,v*Z),hx(c))
def poly(p,c):d.polygon([(x*Z,y*Z) for x,y in p],hx(c))
def line(p,c,w):
 d.line([(x*Z,y*Z) for x,y in p],hx(c),int(w*Z),joint='curve')
 for x,y in(p[0],p[-1]):ell(x,y,w/2,w/2,c)
def star(x,y,r,c,n=5,q=.45):poly([(x+(r if i%2==0 else r*q)*sin(i*pi/n),y-(r if i%2==0 else r*q)*cos(i*pi/n)) for i in range(2*n)],c)
for MAP in('Coast','Desert'):
 rnd=np.random.default_rng(5);atlas=Image.new('RGB',(2048,2048),'#1c3a58');orm=Image.new('RGB',(2048,2048),(255,110,0))
 for n,(a,b,r,m,ds) in SW.items():
  if n=='mitt':continue   # added later, see below
  if MAP=='Desert' and ds:a,b=ds
  canvas(n,a,b)
  if n not in('ringa','ringb','glass','cap'):
   for i in range(9):x,y=random.uniform(0,128),random.uniform(0,128);l=random.uniform(3,17);line([(x,y),(x+l,y+random.uniform(-2,2))],mix(b,'ffffff',.25),.7)
  if n in('wood','rope','card'):
   for i in range(34):y=random.uniform(0,128);d.line([(x*Z,(y+3*sin(x*.06+i))*Z) for x in range(-2,132,6)],mix(a,b,random.random()),int(random.uniform(1,3)*Z))
  if n in('sponge','scour','foam','foamdk'):
   for i in range(150):q=random.uniform(.8,3);ell(random.uniform(0,128),random.uniform(0,128),q,q,mix(a,b,random.uniform(-.0,.5)))
  stamp(n,r,m,1.5 if n in('ringa','ringb','glass') else 4)
 # ---- bodies and faces: Luna in her wetsuit for the rubber surfer, Finn for the leader
 big=Image.open(CROWD+'color.png').convert('RGB');bo=Image.open(CROWD+'orm.png').convert('RGB');k=bo.width/4096
 for n,(X,Y) in(('look1',(2048,2048)),('look2',(2048,1024))):atlas.paste(big.crop((X,Y,X+2048,Y+1024)).resize((1024,512),Image.Resampling.LANCZOS),R[n][:2]);orm.paste(bo.crop((int(X*k),int(Y*k),int((X+2048)*k),int((Y+1024)*k))).resize((1024,512),Image.Resampling.LANCZOS),R[n][:2])
 canvas('paper','efe6d0');txt(256,34,44,'THE DAILY SPLASH','20242c',f='Archivo Black' if 0 else 'Anton');[line([(14,y),(498,y)],'20242c',2) for y in(60,66)];txt(130,92,30,'I AM IN CHARGE','20242c');txt(382,92,24,'NOBODY LISTENS','20242c')
 for c in range(4):
  for i in range(13):line([(16+124*c,118+i*10),(16+124*c+random.uniform(80,108),118+i*10)],'8a857a',3)
 rect(268,116,372,236,'b8b0a0');ell(320,166,28,32,'6a665c');rect(286,200,354,236,'6a665c');stamp('paper',.85,0,3)
 canvas('boss','0b1b30','1c3a58');d.rounded_rectangle((12*Z,12*Z,500*Z,372*Z),20*Z,outline=hx('ffd63c'),width=12*Z);txt(256,142,196,'BOSS','ffd63c');poly([(206,248),(306,248),(306,290),(350,290),(256,356),(162,290),(206,290)],'ff4038');stamp('boss',.6,0,3)
 canvas('help','d8a868');[line([(0,y),(384,y+random.uniform(-2,2))],'c8945a',2) for y in range(10,256,14)];txt(192,92,124,'HELP','2a1a10');txt(192,196,92,'ME','c41a1a');stamp('help',.9,0,4)
 canvas('grate','2a3542');rect(0,0,256,256,'1a222c');[rect(x,0,x+13,256,'c8d4dc') for x in range(6,256,30)];[rect(0,y,256,y+15,'e4ecf0') for y in(20,120,220)];d.rectangle((0,0,255*Z,255*Z),outline=hx('e4ecf0'),width=16*Z);stamp('grate',.3,.6,3)
 for n,a,b in(('capA','c41a1a','fff4d8'),('capB','0a7f80','ffd63c')):canvas(n,a);[poly([(96,96)]+[(96+96*cos(tau*(k+q)/24),96+96*sin(tau*(k+q)/24)) for q in(0,.5)],mix(a,'ffffff',.35)) for k in range(24)];ell(96,96,74,74,a);star(96,96,56,b);stamp(n,.3,.4,2)
 canvas('stripe','fff4d8');[poly([(i*64,128),(i*64+32,128),(i*64+96,0),(i*64+64,0)],'f8413a') for i in range(-2,5)];stamp('stripe',.5,0,3)
 canvas('patch','f4dcb4');[ell(x,y,4,4,'c89a6a') for x in(20,44,84,108) for y in(24,64,104)];rect(48,16,80,112,'e8c494');stamp('patch',.7,0,2)
 canvas('one','ff8a5c');txt(64,64,112,'1','fff4d8',f='Archivo Black',o=4,oc='b8341a');stamp('one',.75,0,2)
 canvas('dizzy','fffdf4');q=[(64+60*(i/90)*cos(2.6*tau*i/90),64+60*(i/90)*sin(2.6*tau*i/90)) for i in range(91)];line(q,'0b1b30',9);stamp('dizzy',.2,0,1)
 canvas('medal','f59a06','ffd63c');ell(64,64,58,58,'ffcf38');star(64,64,44,'c41a1a');stamp('medal',.3,.3,2)
 keep=random.getstate(),rnd;random.seed(8);rnd=np.random.default_rng(8);canvas('mitt',*SW['mitt'][:2]);[line([(x,0),(x-128,128)],'b01418',2) for x in range(16,256,24)];[line([(x-128,0),(x,128)],'b01418',2) for x in range(16,256,24)];stamp('mitt',.7,0,4);random.setstate(keep[0]);rnd=keep[1]   # its own dice, so nothing else changes
 atlas.save('maps/NewEnemies_%s.png'%MAP)
 if MAP=='Coast':orm.save('maps/NewEnemies_ORM.png')
