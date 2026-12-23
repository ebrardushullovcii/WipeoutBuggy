# Paints both maps of the smoothie into source/maps. Needs Pillow and NumPy: python source/smoothie_paint.py
import os,sys
import numpy as np
from math import *
from PIL import Image,ImageDraw,ImageFont,ImageFilter
D_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D_);from smoothie_regions import SW,R
N=2048;K=N/4096;SS=2;rg=np.random.default_rng(5);tau=2*pi
hx=lambda c:tuple(int(c[i:i+2],16) for i in(0,2,4));C=lambda c:np.array(hx(c),float)
P=Image.new('RGB',(N,N),hx('f0588f'));O=Image.new('RGB',(N,N),(255,90,0));FONT=os.path.join(D_,'..','..','..','screens','fonts','BowlbyOne-Regular.ttf')
def noise(h,w,s):return np.asarray(Image.fromarray(np.uint8(rg.random((max(2,h//s),max(2,w//s)))*255)).resize((w,h),Image.BICUBIC),float)/255-.5
def put(n,im,rough,metal=0,grain=.05):
 x,y,w,h=[int(round(a*K)) for a in R[n]];a=np.asarray(im.convert('RGB').resize((w,h),Image.LANCZOS),float);a=a*(1+grain*(noise(h,w,9)+.6*noise(h,w,40)))[...,None]
 P.paste(Image.fromarray(np.uint8(np.clip(a,0,255))),(x,y));O.paste((255,int(rough*255),int(metal*255)),(x,y,x+w,y+h))
def canvas(n,c):w,h=[int(a*K*SS) for a in R[n][2:]];im=Image.new('RGB',(w,h),hx(c));return im,ImageDraw.Draw(im),w,h
def grad(n,f):w,h=[int(a*K*SS) for a in R[n][2:]];v,u=np.mgrid[0:h,0:w];return Image.fromarray(np.uint8(np.clip(f((u+.5)/w,1-(v+.5)/h),0,255)))
def ramp(x,S):return np.stack([np.interp(x,[s[0] for s in S],[hx(s[1])[k] for s in S]) for k in range(3)],-1)
def text(d,x,y,s,t,fill,edge=None,e=0):f=ImageFont.truetype(FONT,s);d.text((x,y),t,font=f,fill=hx(fill),anchor='mm',stroke_width=e,stroke_fill=hx(edge) if edge else None)
for n,(a,b,r,m) in SW.items():put(n,grad(n,lambda u,v:ramp(v,[(0,a),(1,b)])),r,m,.08)
# the smoothie from the side: thick bands that swirl into each other. u goes round and meets itself
def goo(u,v):
 q=v*3.2+.16*np.sin(tau*(u*2+.1))+.10*np.sin(tau*(u*5+v))+.05*np.sin(tau*(u*9-v*2));s=.5+.5*np.sin(tau*q);return ramp(s,[(0,'e84a86'),(.45,'f56a9d'),(.62,'ff93ba'),(.86,'ffb9d1'),(1,'ffe0ea')])*(.90+.14*v)[...,None]
put('goo',grad('goo',goo),.16)
def swirl(u,v):x,y=u-.5,v-.5;r=np.hypot(x,y);a=np.arctan2(y,x);s=.5+.5*np.sin(3*a+22*np.sqrt(r+.001));return ramp(np.clip(s*1.25-.12,0,1),[(0,'e84a86'),(.4,'f978a8'),(.6,'ffb1cc'),(1,'fff0f4')])
put('swirl',grad('swirl',swirl),.15)
def puddle(u,v):x,y=u-.5,v-.5;r=np.hypot(x,y)*2;a=np.arctan2(y,x);s=.5+.5*np.sin(2*a+13*r+.8*np.sin(3*a));return ramp(np.clip(s,0,1),[(0,'ea5089'),(.5,'f56a9d'),(.72,'ff97bc'),(1,'ffd0e0')])
put('puddle',grad('puddle',puddle),.1)
def slice_(n,rind,pith,flesh,line,seeds=None,k=10):
 im,d,w,h=canvas(n,rind);c=w/2;e=lambda r,f:d.ellipse((c-r,c-r,c+r,c+r),fill=hx(f));e(c*.93,rind);e(c*.86,pith)
 for i in range(k):
  a0=tau*i/k+.05;a1=tau*(i+1)/k-.05;p=[(c+cos((a0+a1)/2)*c*.10,c+sin((a0+a1)/2)*c*.10)]+[(c+cos(a0+(a1-a0)*j/8)*c*.76,c+sin(a0+(a1-a0)*j/8)*c*.76) for j in range(9)];d.polygon(p,fill=hx(flesh));m=(a0+a1)/2;d.line([(c+cos(m)*c*.3,c+sin(m)*c*.3),(c+cos(m)*c*.62,c+sin(m)*c*.62)],fill=hx(line),width=int(w*.012))
  if seeds:x,y=c+cos(m)*c*.36,c+sin(m)*c*.36;d.ellipse((x-w*.02,y-w*.02,x+w*.02,y+w*.02),fill=hx(seeds))
 put(n,im,.3)
slice_('lemon','f7b512','fff6cf','ffd83a','fff0a0');slice_('kiwi','7a5a2c','a9dc52','7cc23a','d8f59a','14201a',14)
im,d,w,h=canvas('brand','0e2340');d.rounded_rectangle((w*.012,h*.06,w*.988,h*.94),h*.2,fill=hx('ffd24a'));d.rounded_rectangle((w*.024,h*.11,w*.976,h*.89),h*.16,fill=hx('e2453a'));text(d,w*.5,h*.5,int(h*.58),'BOSS MIX','fffaf2','0e2340',int(h*.045));put('brand',im,.35)
im,d,w,h=canvas('full','0e2340');d.rounded_rectangle((w*.025,h*.05,w*.975,h*.95),h*.2,fill=hx('fffaf2'));d.rounded_rectangle((w*.05,h*.1,w*.95,h*.9),h*.16,fill=hx('ffd24a'));text(d,w*.5,h*.5,int(h*.52),'FULL!','e2453a','0e2340',int(h*.04));put('full',im,.35)
im,d,w,h=canvas('spf','fffaf2');d.rectangle((0,h*.62,w,h),fill=hx('ff7f5c'));d.ellipse((w*.32,h*.44,w*.68,h*.80),fill=hx('ffd24a'));text(d,w*.5,h*.24,int(h*.27),'SPF 5','0e2340');put('spf',im,.3)
im,d,w,h=canvas('flop','4fdccb')
for i in range(6):d.polygon([(w*(i*.34-.3),h),(w*(i*.34-.14),h),(w*(i*.34+.36),0),(w*(i*.34+.20),0)],fill=hx('ffd24a' if i%2 else 'fffaf2'))
put('flop',im,.5)
im,d,w,h=canvas('umbrella','4fdccb');c=w/2
for i in range(8):d.pieslice((-w*.1,-h*.1,w*1.1,h*1.1),i*45,(i+1)*45,fill=hx(('ff7f5c','fffaf2')[i%2]))
d.ellipse((c-w*.42,c-w*.42,c+w*.42,c+w*.42),outline=hx('0d8f88'),width=int(w*.02));d.ellipse((c-w*.05,c-w*.05,c+w*.05,c+w*.05),fill=hx('0e2340'));put('umbrella',im,.5)
im=grad('stripes',lambda u,v:np.where((((v*4+u)%1)<.5)[...,None],C('fffaf2'),C('e2453a')));put('stripes',im,.25)
os.makedirs(D_+'/maps',exist_ok=True);P.save(D_+'/maps/Smoothie_Paint.png');O.save(D_+'/maps/Smoothie_ORM.png',optimize=True);print('OUT painted')
