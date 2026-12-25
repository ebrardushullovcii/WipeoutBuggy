# Trim, fit, grade and outline work/raw/*.png exactly like weapons-and-items/source/finish_icons.py, then write ../<name>.png. Pillow + NumPy.
# python finish.py [name ...]
import os,sys,numpy as np
from PIL import Image,ImageFilter
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def grow(a,r):
 p=int(r)+4;return spread(np.pad(a,p),r)[p:-p,p:-p]   # padded, so an outline at the edge never comes back on the other side
def spread(a,r):
 im=Image.fromarray(np.uint8(a*255));S=im.size[0]*2;im=im.resize((S,S),Image.LANCZOS);k=np.asarray(im)>90;D=np.zeros((S,S),bool)
 pts=[(int(round(2*r*np.sin(t))),int(round(2*r*np.cos(t)))) for t in np.linspace(0,2*np.pi,48,endpoint=False)]+[(0,0)]+[(int(round(r*np.sin(t))),int(round(r*np.cos(t)))) for t in np.linspace(0,2*np.pi,24,endpoint=False)]
 for dy,dx in pts:D|=np.roll(np.roll(k,dy,0),dx,1)
 return np.asarray(Image.fromarray(np.uint8(D*255)).filter(ImageFilter.GaussianBlur(1.6)).resize((S//2,S//2),Image.LANCZOS))/255.
def finish(im,N=11,W=17,sat=1.22,m=27,like=None):
 # like: place im exactly as this other picture would be placed, so two faces of one driver swap without a jump
 # N, W: outer radius of the navy and the white edge
 a=np.asarray(im)[...,3];ys,xs=np.where((np.asarray(like)[...,3] if like else a)>40);x0,y0,x1,y1=xs.min(),ys.min(),xs.max()+1,ys.max()+1;w,h=x1-x0,y1-y0;k=(512-2*m)/max(w,h);e=int(24/k) if like else 0;im=im.crop((x0-e,y0-e,x1+e,y1+e));w,h=im.size
 p=im.convert('RGBa').resize((max(1,round(w*k)),max(1,round(h*k))),Image.LANCZOS).convert('RGBA');C=Image.new('RGBA',(512,512));C.paste(p,((512-p.size[0])//2,(512-p.size[1])//2))
 x=np.asarray(C).astype(float)/255;al=x[...,3];rgb=x[...,:3];g=rgb.mean(-1,keepdims=True);rgb=np.clip(g+(rgb-g)*sat,0,1);rgb=np.clip((rgb-.5)*1.05+.515,0,1)
 navy=np.array([11,27,48])/255;white=np.array([1,.99,.95]);A=grow(al,W);N1=grow(al,N)[...,None]
 res=rgb*al[...,None]+(navy*N1+white*(1-N1))*(1-al[...,None]);return Image.fromarray(np.uint8(np.dstack([res,np.maximum(A,al)]).clip(0,1)*255),'RGBA')
CUT={'car-hunter','crowd-carrier','small-surfer','board-giant','big-tuna','dj-coconut','pinchy','professor-puddle','lucky-lou','sir-floats','kevin-the-intern','brrnard','scaredy-crow','captain-jetlag','auntie-gravity'} # cut off at the bottom: round those corners
def soften(im):
 a=np.asarray(im).copy();y,x=np.where(a[...,3]>40);y1=y.max();row=x[y>y1-4];l,r=row.min(),row.max();q=max(8,min(44,(r-l)//5));Y,X=np.mgrid[:a.shape[0],:a.shape[1]]
 for cx,s in((l+q,-1),(r-q,1)):
  m=((X-cx)*s>0)&((X-cx)*s<=q+3)&(Y>y1-q)&(np.hypot(X-cx,Y-(y1-q))>q);a[...,3][m]=0
 return Image.fromarray(a)
# busts: an ellipse (centre x, y, radius x, y as parts of the raw picture) rounds off shoulders and loose ends
BUST={'bella-forte':(.53,.40,.50,.64),'surfer-king':(.385,.66,.395,.62),'kite-captain':(.474,.80,.40,.415),'surfer':(.5,.40,.62,.585),'tower-breaker':(.5,.42,.355,.59),'nana-nitro':(.52,.46,.50,.54),'captain-crumbs':(.5,.5,.60,.50),'tina-torque':(.56,.5,.58,.52),
 'professor-puddle-small':(.475,.65,.43,.43),'lucky-lou-small':(.55,.56,.47,.50),'tina-torque-small':(.49,.52,.45,.50),'sir-floats-small':(.46,.62,.40,.44),'kevin-the-intern-small':(.5,.52,.50,.50),
 'brrnard-small':(.51,.42,.54,.58),'scaredy-crow-small':(.50,.44,.49,.54),'bella-forte-small':(.52,.30,.56,.70),'captain-jetlag-small':(.47,.40,.52,.60),'auntie-gravity-small':(.50,.44,.54,.56)}
def bust(im,b):
 W,H=im.size;Y,X=np.mgrid[:H,:W];a=np.asarray(im).copy();e=1-np.hypot((X/W-b[0])/b[2],(Y/H-b[1])/b[3]);a[...,3]=np.uint8(a[...,3]*np.clip(e*W*.4+.5,0,1));return Image.fromarray(a)
if __name__=='__main__':
 for f in sorted(os.listdir(R+'/work/raw')):
  n=f[:-4]
  if f.endswith('.png') and not n.startswith('try') and (len(sys.argv)<2 or n in sys.argv[1:]):
   b=n.removesuffix('-worried');cut=lambda i:bust(i,BUST[b]) if b in BUST else soften(i) if b in CUT else i;raw=lambda q:cut(Image.open(f'{R}/work/raw/{q}.png').convert('RGBA'));finish(raw(n),like=raw(b) if b!=n else None).save(f'{R}/{n}.png')
