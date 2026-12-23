# Paints the picture for the dam and its roughness/metal picture. python paint.py      needs Pillow and NumPy
# Bodies and faces come from the dam crowd's own picture, at half size. The letters are the game's font.
import os,random
from math import *
import numpy as np
from PIL import Image,ImageDraw,ImageFont
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from regions import *
Z=2;CROWD='../../surfers/crowd-dam/source/maps/surfer-dam-';FONT='../../screens/fonts/BowlbyOne-Regular.ttf';os.makedirs('maps',exist_ok=True)
hx=lambda c:tuple(int(c[i:i+2],16) for i in(0,2,4)) if type(c)==str else tuple(c)
def mix(a,b,t):return tuple(round(x*(1-t)+y*t) for x,y in zip(hx(a),hx(b)))
def canvas(n,a,b=None):
 global im,d,W,H
 random.seed(n);W,H=R[n][2]*Z,R[n][3]*Z;im=Image.new('RGB',(W,H),hx(a));d=ImageDraw.Draw(im)
 if b:
  for y in range(H):d.line((0,y,W,y),mix(a,b,1-y/H))
def field(w,h,k):a=rnd.normal(0,1,(max(2,h//k),max(2,w//k))).astype('f');return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))
def stamp(n,rough=.35,metal=0,noise=3.0):
 x,y,w,h=R[n];a=np.asarray(im.resize((w,h),Image.Resampling.LANCZOS)).astype(float);f=field(w,h,2)*.45+field(w,h,14)*.7+field(w,h,46)*.8
 a=a*(1+.0075*noise*f[:,:,None]);atlas.paste(Image.fromarray(np.uint8(a.clip(0,255))),(x,y))
 r=(rough+.022*field(w,h,9)+.03*field(w,h,40)).clip(.04,1);o=np.zeros((h,w,3),np.uint8);o[...,0]=255;o[...,1]=np.uint8(r*255);o[...,2]=round(metal*255);orm.paste(Image.fromarray(o),(x,y))
def txt(x,y,s,t,c,wide=None,o=0,oc='0b1b30'):
 f=ImageFont.truetype(FONT,s*Z)
 while wide and f.getlength(t)>wide*Z:s-=1;f=ImageFont.truetype(FONT,s*Z)
 d.text((x*Z,y*Z),t,hx(c),font=f,anchor='mm',stroke_width=o*Z,stroke_fill=hx(oc))
def ell(x,y,a,b,c):d.ellipse(((x-a)*Z,(y-b)*Z,(x+a)*Z,(y+b)*Z),hx(c))
def rect(x,y,u,v,c):d.rectangle((x*Z,y*Z,u*Z,v*Z),hx(c))
def poly(p,c):d.polygon([(x*Z,y*Z) for x,y in p],hx(c))
rnd=np.random.default_rng(5);atlas=Image.new('RGB',(2048,2048),'#1c3a58');orm=Image.new('RGB',(2048,2048),(255,110,0))
for n,(a,b,r,m) in SW.items():
 canvas(n,a,b)
 if n in('wood','rope','page'):
  for i in range(34):y=random.uniform(0,128);d.line([(x*Z,(y+3*sin(x*.06+i))*Z) for x in range(-2,132,6)],mix(a,b,random.random()),int(random.uniform(1,3)*Z))
 if n in('neon','neondk'):      # feathers and cloth: soft strokes going up
  for i in range(70):x,y=random.uniform(0,128),random.uniform(0,128);l=random.uniform(8,26);d.line((x*Z,y*Z,(x+random.uniform(-4,4))*Z,(y-l)*Z),mix(a,b,random.random()),int(random.uniform(1,2.4)*Z))
 stamp(n,r,m,1.2 if r<.15 else 4)
big=Image.open(CROWD+'color.png').convert('RGB');bo=Image.open(CROWD+'orm.png').convert('RGB');k=bo.width/4096
for n,(X,Y) in(('look1',(2048,2048)),('look2',(2048,1024))):atlas.paste(big.crop((X,Y,X+2048,Y+1024)).resize((1024,512),Image.Resampling.LANCZOS),R[n][:2]);orm.paste(bo.crop((int(X*k),int(Y*k),int((X+2048)*k),int((Y+1024)*k))).resize((1024,512),Image.Resampling.LANCZOS),R[n][:2])
canvas('sign','fff6dc');txt(384,150,236,'MAYOR','c4141c',700,0);poly([(336,262),(432,262),(432,318),(486,318),(384,404),(282,318),(336,318)],'1446b0');txt(384,452,70,'SELF-ELECTED','1446b0',560);stamp('sign',.6,0,3)
canvas('help','fffaf0');[rect(0,y,384,y+9,'9fd0f4') for y in(8,239)];txt(192,82,120,'SEND','20242c',330);txt(192,180,120,'HELP','c41a1a',330);stamp('help',.9,0,3)
canvas('plug','0b0f16');ell(128,128,122,122,'e4a412');ell(128,128,104,104,'181e28');ell(128,128,78,78,'2b3440');ell(128,128,30,30,'ffcf38');ell(128,128,16,16,'181e28');stamp('plug',.4,.1,2)
canvas('cushion','eef622');d.rectangle((0,0,256*Z-1,256*Z-1),outline=hx('0b1b30'),width=17*Z)
for x,y in((78,78),(178,78),(78,178),(178,178),(128,128)):
 for q in range(4):a=q*pi/2+pi/4;d.line((x*Z,y*Z,(x+32*cos(a))*Z,(y+32*sin(a))*Z),hx('aab800'),4*Z)
 ell(x,y,12,12,'0b1b30')
stamp('cushion',.8,0,4)
canvas('lid','c4d0d8')
for i,r in enumerate(range(188,20,-24)):ell(192,192,r,r,'8c9ca8' if i%2 else 'e6eff4')
stamp('lid',.28,.45,3)
for n,a,t in(('cover1','d8261e',('HOW','TO','SURF')),('cover2','1f64d0',('HOW','TO','STOP'))):
 canvas(n,a);d.rectangle((9*Z,9*Z,183*Z,279*Z),outline=hx('ffd63c'),width=5*Z);[txt(96,60+i*56,54,w,'fffdf0',150) for i,w in enumerate(t)];ell(96,232,24,24,'ffd63c');poly([(72,240),(88,216),(100,226),(112,212),(122,240)],a);stamp(n,.55,0,3)
canvas('patch','ffd63c');[ell(x,y,4,4,'d07c06') for x in(20,44,84,108) for y in(24,64,104)];rect(48,16,80,112,'ffe88a');stamp('patch',.6,0,2)
# the feather duster, unrolled, with two navy rows so it stands out against a bright sky as well as a dark wall: rows of feathers that hang over each other, every one with its quill and its fine hairs. Left and right edge meet
canvas('plume','c8a800');N,ROWS=9,7
for r in range(ROWS+1):
 A,B_,C,D,E=('07121f','14304a','0b1b30','3a6488','6f9cc0') if r in(2,5) else ('8a6c00','f2e600','d2b800','ffff96','fffcd0')
 y0=512-r*512/ROWS+34;l=150
 for i in range(-1,N+1):
  random.seed(r*100+i%N);x=(i+.5*(r%2)+.5)*768/N+random.uniform(-7,7);y=y0+random.uniform(-9,9);lean=random.uniform(-9,9);w=random.uniform(50,58)
  line=[(1-t*t*(.25+.75*t**6)) for t in(k/14 for k in range(15))];side=lambda s,g=1,dy=0:[(x+s*w*g*(k/14*2.2 if k<5 else line[k]*1.0)*(1 if k>4 else .9)+lean*k/14,y-l+dy+l*k/14) for k in range(15)]
  poly(side(-1,1.10,7)+side(1,1.10,7)[::-1],A);poly(side(-1)+side(1)[::-1],B_)
  for k in range(46):
   q=random.uniform(.10,.97);s=random.choice((-1,1));e=line[min(14,int(q*14)+1)]*w*random.uniform(.72,1.03);cx=x+lean*q;cy=y-l+l*q;d.line((cx*Z,(cy-16)*Z,(cx+s*e*.55)*Z,(cy-3)*Z,(cx+s*e)*Z,(cy+8)*Z),mix(C,D,random.random()**.8),int(random.uniform(1.2,2.8)*Z))
  d.line((x*Z,(y-l)*Z,(x+lean)*Z,(y-12)*Z),hx(E),3*Z)
stamp('plume',.8,0,3)
atlas.save('maps/NewEnemies_Dam.png');orm.save('maps/NewEnemies_Dam_ORM.png');print('painted')
