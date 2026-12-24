# Turns work/towers into the pictures of the upgrade board. Pillow + NumPy.
#   screens/img/towers/<tower>-<tier>.png        512 px, the board: new parts bright with a cream edge, older parts a little muted. One scale per tower, 28 m = 512 px unless towers_frame.py says otherwise
#   screens/img/towers/<tower>-<tier 6>-full.png the plain picture for the tier 6 moment
#   screens/img/towers/<tower>-0.png             the plain tower, trimmed
#   screens/unreal/towers/                       copies of all of them, for import. screens/unreal/tower-tile-back.png is the background of every tile
# python towers_finish.py [cannon freezer ...]
import os,sys,numpy as np
from PIL import Image,ImageFilter,ImageDraw
from towers_frame import frame,NEWER,LATEST
H=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));A=os.path.dirname(H);O=A+'/screens/img/towers/';U=A+'/screens/unreal/towers/';os.makedirs(U,exist_ok=True)
CREAM=np.array([251,240,208])/255;INK=np.array([14,27,40])/255;SKY=np.array([169,211,238])/255
arr=lambda im:np.asarray(im).astype(float)/255
def grow(a,r):
 p=int(r)+4;return grow_(np.pad(a,p),r)[p:-p,p:-p]
def grow_(a,r):
 # round dilation of a 0..1 mask by r pixels
 im=Image.fromarray(np.uint8((a>.5)*255));k=int(r)*2+1;D=np.zeros(a.shape,bool);m=a>.35
 for t in np.linspace(0,2*np.pi,40,endpoint=False):D|=np.roll(np.roll(m,int(round(r*np.sin(t))),0),int(round(r*np.cos(t))),1)
 for t in np.linspace(0,2*np.pi,20,endpoint=False):D|=np.roll(np.roll(m,int(round(r*.5*np.sin(t))),0),int(round(r*.5*np.cos(t))),1)
 return arr(Image.fromarray(np.uint8((D|m)*255)).filter(ImageFilter.GaussianBlur(1.1)))
def grade(rgb,sat=1.22):g=rgb.mean(-1,keepdims=True);return np.clip((np.clip(g+(rgb-g)*sat,0,1)-.5)*1.05+.515,0,1)
def over(b,ba,f,fa):o=fa+ba*(1-fa);return np.where(o>1e-4,(f*fa+b*ba*(1-fa))/np.maximum(o,1e-4),0),o
def board(src,new,behind=None,size=28,low=-1.8):
 # behind: the new parts as if nothing stood in front of them. Where an older part hides them, it gets no edge, and on top of older parts the edge is thin, so faces stay clear
 I=arr(src);n=I.shape[0];s=n/512;al=I[...,3:];c=grade(I[...,:3]);N=arr(new)[...,3]*(I[...,3]>.02);N=np.where(N>.12,np.minimum(1,N*1.15),0)
 # drop specks that peek through gaps
 N=arr(Image.fromarray(np.uint8(N*255)).filter(ImageFilter.MedianFilter(5 if s>1 else 3)));w=N[...,None]
 g=c.mean(-1,keepdims=True);old=g+(c-g)*.74;old=old*.89+SKY*.11;c2=old*(1-w)+c*w
 sh=Image.new('L',(n,n));ImageDraw.Draw(sh).ellipse((n*.5-5.0/size*n,n*(1+low/size)-.9/size*n,n*.5+5.0/size*n,n*(1+low/size)+.75/size*n),fill=90);sh=arr(sh.filter(ImageFilter.GaussianBlur(3*s)))[...,None]
 b,ba=INK*np.ones_like(c),sh;body=grow(I[...,3] if behind is None else I[...,3]*(I[...,3]>.75),2.2*s)[...,None];b,ba=over(b,ba,INK,body)     # thin ink edge around everything
 b,ba=over(b,ba,c2,al);e1=grow(N,8.5*s)[...,None];e2=grow(N,5.8*s)[...,None]
 if behind is not None:on=(I[...,3:]>.5)*1.;free=1-np.clip(arr(behind)[...,3]-N,0,1)[...,None]*on;e1,e2=[free*(e*(1-on)+grow(N,r*s)[...,None]*on) for e,r in((e1,3.6),(e2,2.2))]
 b,ba=over(b,ba,INK,e1);b,ba=over(b,ba,CREAM,e2);b,ba=over(b,ba,c,np.minimum(al,w))
 return Image.fromarray(np.uint8(np.dstack([b,ba]).clip(0,1)*255),'RGBA')
def plain(src):I=arr(src);return Image.fromarray(np.uint8(np.dstack([grade(I[...,:3]),I[...,3:]]).clip(0,1)*255),'RGBA')
def put(im,n):
 im.save(O+n,optimize=True);im.save(U+n,optimize=True)
def small(im,px=512):return im.convert('RGBa').resize((px,px),Image.LANCZOS).convert('RGBA')
if __name__=='__main__':
 for k in sys.argv[1:] or ['cannon','freezer','gusto','livewire',*NEWER,*LATEST]:
  L=lambda t:Image.open(f'{H}/work/towers/{k}-{t}.png').convert('RGBA')
  z=plain(L('0'));put(z.crop(z.getchannel('A').point(lambda v:255*(v>16)).getbbox()),f'{k}-0.png')
  for p in 'ab':
   for i in range(1,7):put(small(board(L(f'{p}{i}'),L(f'{p}{i}-new'),L(f'{p}{i}-all') if k in NEWER or k in LATEST else None,*frame(k))),f'{k}-{p}{i}.png')
   f=plain(L(p+'6'));put(f.crop(f.getchannel('A').point(lambda v:255*(v>16)).getbbox()),f'{k}-{p}6-full.png')
 b=Image.new('RGB',(336,224))
 d=ImageDraw.Draw(b)
 for y in range(224):t=min(1,y/139);d.line((0,y,336,y),tuple(round(x*(1-t)+q*t) for x,q in zip((150,200,235),(190,224,242))) if y<139 else tuple(round(x*(1-(y-139)/85)+q*(y-139)/85) for x,q in zip((238,222,176),(226,202,146))))
 b.save(A+'/screens/unreal/tower-tile-back.png')
