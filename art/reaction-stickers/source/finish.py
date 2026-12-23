# Puts the two halves of the mix behind every figure and adds the edge of the other stickers -> ../icons/<name>.png, 512 px. Pillow + NumPy.
# python finish.py [name ...]
import os,sys,numpy as np
from math import *
from PIL import Image,ImageDraw,ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));K=2;N=512*K
C=lambda h:np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
# every state: ground colour, colour of its pattern, pattern. The pattern keeps halves apart without colour
STATE={'wet':('2b86dc','57b4f5','drop'),'cold':('cfefff','86cdf0','flake'),'hot':('f24a22','ff8a3c','flame'),'zappy':('ffc21c','ffe98a','bolt'),'floaty':('5fd8b4','b4f5dc','bubble'),'bonked':('ff7fa8','ffc0d3','star')}
# name: states, middle and radius of the disc, box the figure is fitted into (left, top, right, bottom), cut: the disc cuts the figure off at the bottom
SET={'popsicle':('wet','cold'),'geyser':('wet','hot'),'conga-shock':('wet','zappy'),'bubble-trouble':('wet','floaty'),'belly-flop':('wet','bonked'),'ice-crack':('cold','hot'),'brain-freeze':('cold','zappy',dict(cut=1,zoom=1.32)),'hail-yes':('cold','floaty'),'curling':('cold','bonked'),'popcorn':('hot','zappy'),'hot-air-balloon':('hot','floaty'),'hot-potato':('hot','bonked'),'thundercloud':('zappy','floaty'),'magnetic-personality':('zappy','bonked'),'home-run':('floaty','bonked')}
def grow(a,r):
 r=int(r*K);m=np.asarray(Image.fromarray(np.uint8(a*255)))>90;m=np.pad(m,r+2);D=np.zeros_like(m)
 for q in(r,r*2/3,r/3,0):
  for t in np.linspace(0,tau,48,endpoint=False):D|=np.roll(np.roll(m,int(round(q*sin(t))),0),int(round(q*cos(t))),1)
 return np.asarray(Image.fromarray(np.uint8(D[r+2:-r-2,r+2:-r-2]*255)).filter(ImageFilter.GaussianBlur(1.6)))/255.
def lay(d,rgb,a):a=a[...,None];d[...,:3]=rgb*a+d[...,:3]*(1-a);d[...,3:]=np.maximum(d[...,3:],a)
def mark(d,kind,x,y,r):
 p=lambda P:d.polygon([(x+a*r,y+b*r) for a,b in P],fill=255)
 if kind=='drop':d.ellipse((x-r*.62,y-r*.24,x+r*.62,y+r),fill=255);p([(0,-1.05),(.56,.14),(-.56,.14)])
 elif kind=='flake':
  for i in range(3):
   a=pi*i/3+pi/6;u,v=cos(a),sin(a);d.line((x-u*r,y-v*r,x+u*r,y+v*r),fill=255,width=int(r*.24))
   for s in(-1,1):
    for t in(-1,1):b=a+t*.8;q=(x+s*u*r*.45,y+s*v*r*.45);d.line((*q,q[0]+s*cos(b)*r*.42,q[1]+s*sin(b)*r*.42),fill=255,width=int(r*.17))
 elif kind=='flame':d.ellipse((x-r*.66,y-r*.30,x+r*.66,y+r),fill=255);p([(-.64,.22),(-.62,-.55),(-.24,-.20),(.08,-1.1),(.34,-.30),(.60,-.60),(.65,.3)])
 elif kind=='bolt':p([(.18,-1.05),(-.60,.16),(-.08,.12),(-.24,1.05),(.60,-.26),(.08,-.18)])
 elif kind=='bubble':d.ellipse((x-r*.8,y-r*.8,x+r*.8,y+r*.8),outline=255,width=int(r*.24));d.ellipse((x-r*.42,y-r*.46,x-r*.08,y-r*.12),fill=255)
 elif kind=='star':p([(sin(i*pi/5)*(1 if i%2==0 else .48),-cos(i*pi/5)*(1 if i%2==0 else .48)) for i in range(10)])
def disc(a,b,cx,cy,r):
 F=np.zeros((N,N,4));y,x=np.mgrid[0:N,0:N].astype(np.float32);d=np.hypot(x-cx*K,y-cy*K)/K;cov=lambda q:np.clip((q-d)*K+.5,0,1)
 lay(F,C('fffcf2'),cov(r+17));lay(F,C('0b1b30'),cov(r+10));lay(F,C('fbf0d0'),cov(r));inner=cov(r-8)
 # seam from the top right to the bottom left, a zigzag where the two states meet
 u=((x-cx*K)+(y-cy*K))/sqrt(2)/K;v=((x-cx*K)-(y-cy*K))/sqrt(2)/K;w=62;z=np.abs(((v/w+.25)%1)-.5)*4-1;s=u-z*15
 half=np.clip(s*K*.8+.5,0,1);lay(F,C(STATE[a][0]),inner);lay(F,C(STATE[b][0]),inner*half)
 for st,m,off in((a,1-half,0),(b,half,1)):
  im=Image.new('L',(N,N));q=ImageDraw.Draw(im);g=64
  for i in range(-6,7):
   for j in range(-6,7):
    X,Y=cx+(i+.5*(j%2))*g,cy+j*g*.86
    k=((X-cx)+(Y-cy))/sqrt(2)
    if hypot(X-cx,Y-cy)<r+12 and (k<-34 if off==0 else k>34):mark(q,STATE[st][2],X*K,Y*K,19*K)
  lay(F,C(STATE[st][1]),np.asarray(im)/255.*m*inner)
 lay(F,C('0b1b30'),inner*np.clip((6.5-np.abs(s))*K*.8,0,1));lay(F,C('fbf0d0'),inner*np.clip((2.6-np.abs(s))*K*.8,0,1));return F,inner
def make(n):
 a,b,*o=SET[n];o=o[0] if o else {};cx,cy,r=o.get('disc',(256,262,212));L,T_,R_,B_=o.get('box',(20,18,492,494))
 im=Image.open(f'{R}/work/raw/{n}.png').convert('RGBA');A=np.asarray(im)[...,3];ys,xs=np.where(A>40);im=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1));w,h=im.size
 k=min((R_-L)/w,(B_-T_)/h)*K if not o.get('cut') else (B_-T_)*K/h*o.get('zoom',1.22);p=im.convert('RGBa').resize((round(w*k),round(h*k)),Image.LANCZOS).convert('RGBA');S=Image.new('RGBA',(N,N))
 S.paste(p,(round((L+R_)/2*K-p.size[0]/2),round(T_*K) if o.get('cut') else round((T_+B_)/2*K-p.size[1]/2)))
 x=np.asarray(S).astype(float)/255;al,rgb=x[...,3].copy(),x[...,:3];g=rgb.mean(-1,keepdims=True);rgb=np.clip(g+(rgb-g)*1.22,0,1);rgb=np.clip((rgb-.5)*1.05+.515,0,1)
 F,inner=disc(a,b,cx,cy,r);keep=np.ones((N,N))
 if o.get('cut'):keep=np.where(np.mgrid[0:N,0:N][0]>cy*K+30*K,inner,1.)
 al=al*keep;lay(F,C('fffcf2'),grow(al,14)*np.maximum(keep,0));ink=grow(al,9)*keep;lay(F,C('0b1b30'),ink)
 # ice and bubbles: a pale ground shows through them, not the ink of the outline
 body=np.asarray(Image.fromarray(np.uint8((al>.05)*255)).filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(1)))/255.;F[...,:3]=F[...,:3]*(1-body[...,None])+C('b4e6fb')*body[...,None];lay(F,rgb,al)
 os.makedirs(R+'/icons',exist_ok=True);Image.fromarray(np.uint8(F.clip(0,1)*255),'RGBA').resize((512,512),Image.LANCZOS).save(f'{R}/icons/{n}.png')
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor as P
 names=[n for n in SET if (len(sys.argv)<2 or n in sys.argv[1:]) and os.path.exists(f'{R}/work/raw/{n}.png')]
 with P(4) as p:list(p.map(make,names))
