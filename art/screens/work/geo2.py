import numpy as np,cv2,json
from PIL import Image
A='../../'
for k,f in {'drive':'personal-wave','loot':'pickups','race-items':'race-items'}.items():Image.open(f'{A}weapons-and-items/renders/{f}.png').convert('RGB').save(f'../img/bg/{k}.jpg',quality=90)
Image.open(A+'map-coast/renders/drive-open.png').convert('RGB').save('../img/bg/drive-open.jpg',quality=90)
m=json.load(open('map.json'));e=np.load('e.npy');H,W=e.shape
L=json.load(open(A+'map-coast/work/layout.json'));err=[0,0]
for p in L['plots']:
    c=int((p[1]+272)/544*(W-1));r=int((p[2]+126)/452*(H-1));err[0]+=abs(e[r,c]-p[3]);err[1]+=abs(e[H-1-r,c]-p[3])
gx=np.r_[np.arange(-272,-76),np.arange(-76,86,.5),np.arange(86,273)];gy=np.r_[np.arange(-126,-78),np.arange(-78,80,.5),np.arange(80,327)]
U=np.interp(np.linspace(-272,272,W),gx,np.arange(W)).astype(np.float32);Vv=np.interp(np.linspace(-126,326,H),gy,np.arange(H)).astype(np.float32)
g=cv2.remap(e.astype(np.float32),*np.meshgrid(U,Vv),cv2.INTER_LINEAR)
mask=(cv2.GaussianBlur(g.astype(np.float32),(0,0),2)>0.1).astype(np.uint8)
cs,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);out=[]
for c in cs:
    if cv2.contourArea(c)<120:continue
    a=cv2.approxPolyDP(c,1.6,True)[:,0,:];out.append([[round(float(x)/(W-1)*544-272,1),round(float(y)/(H-1)*452-126,1)] for x,y in a])
print(len(out),[len(o) for o in out]);hi=(cv2.GaussianBlur(g.astype(np.float32),(0,0),4)>12.5).astype(np.uint8)
cs,_=cv2.findContours(hi,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);hh=[]
for c in cs:
    if cv2.contourArea(c)<500:continue
    a=cv2.approxPolyDP(c,2,True)[:,0,:];hh.append([[round(float(x)/(W-1)*544-272,1),round(float(y)/(H-1)*452-126,1)] for x,y in a])
m['land']=out;m['hills']=hh;m['roadNames']=['Shipwreck','Beacon','Orchard','High Tide']
open('../js/mapdata.js','w').write('window.MAP='+json.dumps(m,separators=(',',':'))+';')
# race route from chart data
# wear texture: grain + vertical streaks + chips, tileable, black alpha
rng=np.random.default_rng(3);n=512
def blur(a,sx,sy):
    t=np.tile(a,(3,3));t=cv2.GaussianBlur(t,(0,0),sigmaX=sx,sigmaY=sy);return t[n:2*n,n:2*n]
def nz(a):a=a-a.min();return a/a.max()
cloud=nz(blur(rng.random((n,n)),26,26));streak=nz(blur(rng.random((n,n)),1.1,60));grain=rng.random((n,n));fine=nz(blur(rng.random((n,n)),.8,.8))
a=.10*cloud+.13*np.clip(streak-.45,0,1)*2+.07*grain
dark=np.zeros((n,n,4),np.uint8);dark[...,:3]=(14,20,27)[::1];dark[...,3]=np.clip((a-.05)*255,0,70)
Image.fromarray(dark).save('../img/wear.png')
# stickers from real renders
def stick(src,box,out,size=256):
    i=Image.open(src).convert('RGBA')
    if box:i=i.crop(box)
    i=i.crop(i.getchannel('A').getbbox());s=int(size*.8);k=s/max(i.size);i=i.resize((int(i.width*k),int(i.height*k)),Image.LANCZOS)
    c=Image.new('RGBA',(size,size),(0,0,0,0));c.alpha_composite(i,((size-i.width)//2,(size-i.height)//2));al=np.array(c.getchannel('A'))
    def dil(r):
        k_=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1));return cv2.GaussianBlur(cv2.dilate((al>90).astype(np.uint8)*255,k_),(0,0),1)
    o=Image.new('RGBA',c.size,(0,0,0,0))
    for r,col in((18,(251,240,208)),(12,(14,27,40))):
        l=Image.new('RGBA',c.size,col+(255,));l.putalpha(Image.fromarray(dil(r)));o.alpha_composite(l)
    o.alpha_composite(c);o.save(out)
i=Image.open('sprites/surfer-0.png');w,h=i.size
import sys
sys.path.insert(0,'.')
from PIL import ImageEnhance
def head(f,box,out):
    i=Image.open(f).convert('RGBA');a=i.getchannel('A');r=ImageEnhance.Color(ImageEnhance.Contrast(i.convert('RGB')).enhance(1.12)).enhance(1.2);r.putalpha(a);r.save('tmp.png');stick('tmp.png',box,out)
S=w/360
head('sprites/surfer-0.png',tuple(int(v*S) for v in(60,0,200,140)),'../img/icons/enemy-surfer.png')
head('sprites/breaker-0.png',tuple(int(v*S) for v in(108,0,252,136)),'../img/icons/enemy-breaker.png')
stick('../img/props/duckhead.png',None,'../img/icons/duck.png')
i=Image.open('../img/drivers/nana.png');print(i.size)
stick('../img/drivers/nana.png',(300,0,1060,760),'../img/icons/driver-nana-nitro.png')
i=Image.open('../img/drivers/crumbs.png');stick('../img/drivers/crumbs.png',(60,0,952,760),'../img/icons/driver-captain-crumbs.png')
i=Image.open('../img/props/chest-open.png');a=np.array(i);h,w=a.shape[:2];a[:int(.2*h),:,3]=0;a[:int(.4*h),int(.74*w):,3]=0;Image.fromarray(a).save('tmp2.png');stick('tmp2.png',None,'../img/icons/chest.png')
