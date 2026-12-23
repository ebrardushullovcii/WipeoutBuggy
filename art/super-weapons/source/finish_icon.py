# python finish_icon.py name [name ...]: the sticker outline of the other icons plus the super weapon seal behind it -> icons/<name>.png
import os,sys,numpy as np;from math import *;from PIL import Image,ImageDraw,ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));K=2;N=512*K
def grow(a,r):
 r=int(r*K);m=np.asarray(Image.fromarray(np.uint8(a*255)))>90;D=np.zeros_like(m)
 for q in(r,r*2/3,r/3,0):
  for t in np.linspace(0,tau,48,endpoint=False):D|=np.roll(np.roll(m,int(round(q*sin(t))),0),int(round(q*cos(t))),1)
 return np.asarray(Image.fromarray(np.uint8(D*255)).filter(ImageFilter.GaussianBlur(1.6)))/255.
def lay(dst,rgb,a):a=a[...,None] if a.ndim==2 else a;dst[...,:3]=np.asarray(rgb)*a+dst[...,:3]*(1-a);dst[...,3:]=np.maximum(dst[...,3:],a)
def seal(cx,cy,r,q,n=16):
 im=Image.new('L',(N,N));ImageDraw.Draw(im).polygon([((cx+(r if i%2==0 else r*q)*sin(i*pi/n))*K,(cy-(r if i%2==0 else r*q)*cos(i*pi/n))*K) for i in range(2*n)],255);return np.asarray(im)/255.
C=lambda h:[int(h[i:i+2],16)/255 for i in(0,2,4)]
for n in sys.argv[1:]:
 im=Image.open(R+'/work/icon-%s.png'%n).convert('RGBA');a=np.asarray(im)[...,3];ys,xs=np.where(a>40);im=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1));w,h=im.size;k=(512-2*24)*K/max(w,h);p=im.convert('RGBa').resize((round(w*k),round(h*k)),Image.LANCZOS).convert('RGBA');S=Image.new('RGBA',(N,N));S.paste(p,((N-p.size[0])//2,(N-p.size[1])//2));x=np.asarray(S).astype(float)/255;al,rgb=x[...,3],x[...,:3]
 g=rgb.mean(-1,keepdims=True);rgb=np.clip(g+(rgb-g)*1.22,0,1);rgb=np.clip((rgb-.5)*1.05+.515,0,1);F=np.zeros((N,N,4));cy=262
 for r,q,c in((253,.86,'fffcf2'),(245,.855,'0b1b30'),(232,.85,'ffc21c'),(214,.85,'0b1b30'),(206,.85,'12a99b')):lay(F,C(c),seal(256,cy,r,q))
 y,x_=np.mgrid[0:N,0:N];t=np.arctan2(y-cy*K,x_-N/2);ray=((np.floor(t/(tau/32))%2)==0)*seal(256,cy,206,.85);lay(F,C('5fe0cf'),ray*.55)
 lay(F,C('fffcf2'),grow(al,15));lay(F,C('0b1b30'),grow(al,10));lay(F,rgb,al)
 os.makedirs(R+'/icons',exist_ok=True);o=Image.fromarray(np.uint8(F.clip(0,1)*255),'RGBA').resize((512,512),Image.LANCZOS);o.save(R+'/icons/%s.png'%n)
 # how it reads on the loot card, on grass and small, next to its parents
 B=Image.new('RGB',(1100,360),'#F2701E');d=ImageDraw.Draw(B);d.rectangle((700,0,1100,360),'#7ab048');q=o.resize((340,340));B.paste(q,(10,10),q)
 for i,m in enumerate({'pinball':('beach-ball','boomerang-surfboard'),'tsunami':('personal-wave',),'sharknado':('shark-pack','tornado-drift'),'nuclear-ducks':('rubber-duck-army','bubble-blower'),'meteor-shower':('meteor-landing','coconut-mortar'),'fire-tornado':('fire-trail','tornado-drift'),'kraken':('giant-octopus','harpoon-chain'),'dance-floor':('disco-ball','loud-speakers'),'ghost-army':('ghost-cars','roof-tower'),'storm-grid':('lightning-link','laser-headlights')}[n]):z=Image.open(next(f for f in (R+'/../%s/icons/%s.png'%(d_,m) for d_ in('weapons-and-items','more-weapons','last-weapons')) if os.path.exists(f))).resize((150,150));B.paste(z,(370+i*165,20),z);z=z.resize((64,64));B.paste(z,(800+i*80,40),z)
 for s,x in((150,440),(64,720),(48,1000)):q=o.resize((s,s),Image.LANCZOS);B.paste(q,(x,200 if s>100 else 40),q)
 B.save(R+'/work/icon-test-%s.png'%n)
