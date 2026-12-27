# Packs the pictures of title-alive.py into the game's textures: title-alive-car, -back, -front and -ground (PNG), and says where they go in title-alive.json.
# python title-alive-pack.py <folder with the pictures> [folder for the textures]. Needs Pillow and numpy.
# Every sheet is a grid, read row by row. All sizes and places are for a screen of 1920 x 1080.
import glob,json,os,sys
import numpy as np
from PIL import Image,ImageFilter
D=sys.argv[1];TO=sys.argv[2] if len(sys.argv)>2 else D;os.makedirs(TO,exist_ok=True)
HERE=os.path.dirname(os.path.abspath(__file__));N=52;COLS={'car':13,'back':6,'front':6}
four=lambda v:-(-int(v)//4)*4
def read(f,mode='RGBA'):return np.asarray(Image.open(f).convert(mode),np.float32)/255
def blur(a,r):return np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r)),np.float32)/255
def step(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def bleed(im):
 # clear pixels take the color of what's next to them, or edges get a dark line when the picture is scaled
 a=im[...,3:];c=im[...,:3]*a;w=a.copy();out=im.copy()
 for r in(2,6):
  k=blur(w[...,0],r)[...,None];q=np.stack([blur(c[...,i],r) for i in range(3)],2)/np.maximum(k,1/255);out[...,:3]=np.where((out[...,3:]<1/255)&(k>2/255),q,out[...,:3])
 return np.clip(out,0,1)
frames=sorted(int(os.path.basename(f)[4:6]) for f in glob.glob(D+'/car-*.png'));info={'frames':N,'fps':30,'scale':{}}
if len(frames)!=N:print('only a preview:',len(frames),'of',N,'frames')
clean=read(D+'/clean-small.png','RGB');sheets={}
for p in('car','back','front'):
 ims=[]
 for f in frames:
  im=read(f'{D}/{p}-{f:02d}.png')
  if p=='back':
   d=np.abs(im[...,:3]-clean).max(2);d=np.minimum(blur(d,1.2)*1.4,1);y=(np.arange(im.shape[0])/im.shape[0]*1080)[:,None];x=(np.arange(im.shape[1])/im.shape[1]*1920)[None]
   # On the ground every bit of shadow counts. On the wave behind it only water does, or the wave would look blurred there.
   g=step(945,965,y);im[...,3]=(step(.022,.07,d)*g+step(.06,.13,d)*(1-g))*step(600,660,y)*step(700,780,x)
  ims.append(im)
 m=np.max([i[...,3] for i in ims],0);h,w=m.shape;k=w/1920;ys,xs=np.where(m>.05)
 x0,y0=max(0,xs.min()-3),max(0,ys.min()-3);x1,y1=min(w,xs.max()+4),min(h,ys.max()+4)
 cw,ch=four(x1-x0+2),four(y1-y0+2);cols=COLS[p];rows=-(-N//cols);sheet=np.zeros((rows*ch,cols*cw,4),np.float32)
 for f,im in zip(frames,ims):
  c=bleed(im[y0:y1,x0:x1]);y,x=f//cols*ch,f%cols*cw;sheet[y:y+c.shape[0],x:x+c.shape[1]]=c
 Image.fromarray((sheet*255+.5).astype('uint8')).save(f'{TO}/title-alive-{p}.png',optimize=True)
 info[p]=dict(cols=cols,rows=rows,at=[round(float(x0/k),2),round(float(y0/k)+(.06*1920 if p=='car' else 0),2)],size=[round(cw/k,2),round(ch/k,2)],sheet=[cols*cw,rows*ch]);print(p,info[p],'MB on the card',round(sheet.shape[0]*sheet.shape[1]/2**20,1))
# the old picture's ground wears the old car's shadow. This strip covers it
full=read(D+'/clean.png','RGB');old=Image.open(HERE+'/../img/bg/title.jpg').convert('RGB').resize((full.shape[1],full.shape[0]));old=np.asarray(old,np.float32)/255
H,W=full.shape[:2];s=W/2560;d=np.abs(np.stack([blur(full[...,i]-old[...,i]+.5,5*s) for i in range(3)],2)-.5).max(2);y=np.arange(H)/H*1080
a=blur(np.minimum(step(.012,.03,d)*1.3,1),7*s);a=np.minimum(a*1.6,1)*step(900,935,y)[:,None];ys,xs=np.where(a>.02)
x0,y0=int(xs.min())//4*4,int(ys.min())//4*4;x1,y1=min(W,four(xs.max()+1)),min(H,four(ys.max()+1));out=np.dstack([full,a])[y0:y1,x0:x1]
Image.fromarray((out*255+.5).astype('uint8')).save(TO+'/title-alive-ground.png',optimize=True)
info['ground']=dict(at=[round(x0*1920/W,2),round(y0*1080/H,2)],size=[round((x1-x0)*1920/W,2),round((y1-y0)*1080/H,2)]);print('ground',info['ground'])
json.dump(info,open(TO+'/title-alive.json','w'),indent=1)
