import numpy as np, math, json
from PIL import Image,ImageDraw,ImageFont
from random import Random
rand=Random(7)
rng=np.random.default_rng(65)
rgb=lambda s:np.array(list(bytes.fromhex(s)),dtype=float)
A=Image.new('RGB',(2048,2048),'#492133');O=Image.new('RGB',A.size);uv={}
def put(key,im,x,y,w,h,r=.48,m=0,noise=0):
 if type(im)==str: im=Image.new('RGB',(w,h),'#'+im)
 im=im.resize((w-16,h-16),Image.Resampling.LANCZOS)
 d=np.asarray(im,dtype=float)
 if noise:d+=rng.normal(0,noise,(*d.shape[:2],1))
 A.paste(Image.fromarray(np.pad(d.clip(0,255).astype('uint8'),((8,8),(8,8),(0,0)),mode='edge')),(x,y))
 O.paste((255,int(255*r),int(m*255)),(x,y,x+w,y+h))
 uv[key]=[(x+8)/2048,1-(y+h-8)/2048,(w-16)/2048,(h-16)/2048]
colors="""cream fff2ce 42
white fffaf3 28
black 24122b 41
brow 662325 50
rose ff3931 37
red e7281e 42
wine 811a29 52
gold ffab20 26 55
lemon ffd335 35
teal 00b4b3 34
mint 78ffe3 30
deep 13395a 38
ink 131e37 44
boot 17597a 35
coral e56849 49
tan f29e67 51
nose f77852 44
line 963731 54
lash 2e1223 44
fire d65825 45
root 822823 54
yellow ffbd08 34
gum e87115 50
steel c5f5fa 24 65
azure 1974ce 31 20
rust ad3f24 54
cyan 12daf8 33 22
sea 058a94 34
orange ff7511 38
foam a4f3fb 27 19
blackblue 09253e 42
ice ddfffa 26"""
for i,line in enumerate(colors.splitlines()):
 k,c,r,*m=line.split();put(k,c,(i%8)*128,1536+(i//8)*128,128,128,int(r)/100,int(m[0])/100 if m else 0,2)
profile=[(-192,14,16,-42),(-186,75,77,-55),(-176,115,110,-50),(-156,153,134,-37),(-134,178,154,-25),(-108,198,171,-12),(-81,211,181,-7),(-55,215,187,-2),(-27,211,187,0),(0,206,184,1),(42,201,180,2),(86,197,171,4),(131,168,145,5),(167,118,90,4),(191,8,6,0)]
z,a=np.mgrid[191:-192:768j,-np.pi:np.pi:2048j]
x=np.sin(a)*np.interp(z,*np.array(profile).T[:2]);u=abs(x)
base=rgb('f6a36b')+((np.cos(a)-1)*12-14*(z/200)**2)[:,:,None]
def blend(b,col,f):return b+(rgb(col)-b)*np.clip(f,0,1)[:,:,None]
def layer(col,f):
 global base
 base=blend(base,col,f*(abs(a)<1.48))
g=lambda X,Z,w,h:np.exp(-((u-X)/w)**2-((z-Z)/h)**2)
layer('eb4145',g(147,-55,50,45)*.95)
layer('a9353c',g(84,22,77,61)*.76)
layer('be3434',g(0,-47,65,30)*.92)
for i in range(16):
 X,Z=rand.uniform(125,179),rand.uniform(-86,-39)
 layer('972e20',g(X,Z,rand.uniform(1,4),rand.uniform(1,4))*.63)
# Windburn, laugh creases and a chipped incisor inside the smile
def edge(f):return np.clip(f*2+.45,0,1)
t=x/113
T=-91+27*t*t-9*t+2*np.cos(4*t)
B=T-54*(1-t*t)
inside=edge(113-u)*edge(T-z)*edge(z-B)
layer('b5342f',edge(114-u)*edge(T+2-z)*edge(z-B+4))
layer('45142a',inside)
layer('fe6971',inside*edge(-128-(x-17)**2*.0018-z)*edge(z-B-3))
D=T-25*(1-abs(t)**3)
teeth=edge(T-z-1)*edge(z-D)*inside*edge(z-B-4)
teeth*=edge(abs(x+23)*.8+z-D-14)
layer('fff8df',teeth)
for tx in [-74,-44,-4,36,70]:
 layer('bf7254',edge(2-abs(x-tx)-(z-D)*.19)*teeth*.78)
def wrinkle(D,L,w=1.65,amount=.8):
 layer('9a3826',np.exp(-(D/w)**2-L**4)*amount)
for i in (-1,1):
 v=z+i*9
 wrinkle(x*i-113-10*np.cos((v+72)/17),(v+77)/27,2.4)
for j in range(3):
 wrinkle(z+14+j*8-(u-158)*(.45-.37*j)+.002*(u-164)**2,(u-158)/(23-j*2),1.9,.85)
for j in range(2):wrinkle(z+42+j*10-.009*(u-78)**2,(u-81)/(37-j*10),1.9,.53)
# Scattered copper stubble
for i in range(420):
 X,Z=rand.uniform(-202,202),rand.uniform(-182,-42)
 if Z<-155+abs(X)**2*.00225:
  col='992c21' if i%4 else 'e06023'
  p=(abs(x-X)<4)&(abs(z-Z)<6)&(abs(a)<1.48)
  base[p]+=(rgb(col)-base[p])*.66*np.exp(-((x[p]-X-X*.004*(z[p]-Z))/1.5)**2-((z[p]-Z)/3.2)**2)[:,None]
put('face',Image.fromarray(base.clip(0,255).astype('uint8')),0,0,2048,768,.52,noise=2.6)
y,x=np.mgrid[-1:1:512j,-1:1:512j];r=np.hypot(x,y);a=np.arctan2(y,x)
iris=rgb('00888a')+np.clip(y,-1,1)[:,:,None]*[18,102,65]+(np.sin(73*a+r*6)+np.cos(104*a))*12 if False else rgb('008687')+y[:,:,None]*[11,111,67]+((np.sin(73*a+r*6)+np.cos(104*a))*12)[:,:,None]
for c,f in [('112638',edge((r-.879)*18)),('152035',edge((.649-r)*25)),('fffeef',edge((.166-np.hypot(x+.32,y+.42))*60)),('c7ffed',edge((.084-np.hypot(x-.39,y-.34))*80))]:iris=blend(iris,c,f)
put('iris',Image.fromarray(iris.clip(0,255).astype('uint8')),0,768,512,512,.22)
def tile(key,col,x,y,w,h,rough=.45,noise=4,hair=False):
 v,u=np.mgrid[0:1:complex(h),0:1:complex(w)]
 t=2*np.pi*(u+.014*np.sin(v*7+u*13))
 shade=10*np.sin(t*16)+4*np.sin(t*32+v*3)+5*np.cos(t*62) if hair else 1.6*np.sin(740*u+835*v)
 c=rgb(col)+(shade-50*(v-.39)**2+4*np.sin(7*u))[:,:,None]
 d=Image.fromarray(c.clip(0,255).astype('uint8'));q=ImageDraw.Draw(d)
 for j in range(w*h//490):
  a=rand.randrange(w);b=rand.randrange(h);l=rand.randrange(1,10)
  q.line((a,b,a+l,b+l//4),tuple(min(255,int(t)+24)for t in rgb(col)),1)
 put(key,d,x,y,w,h,rough,noise=noise)
tile('copper','c44821',512,768,512,512,.58,5,True)
tile('oil','ffc20c',1024,768,1024,512,.34,4)
tile('pants','14507c',1024,1536,512,512,.45)
tile('slick','00a3aa',1536,1536,512,512,.38)
# Reflective trim with diagonal tape and double stitching
d=Image.new('RGB',(1024,256),'#152744');q=ImageDraw.Draw(d)
for i in range(42):
 a=i*26
 q.line((a,22,a+12,22),'#d5912f',5);q.line((a,232,a+12,232),'#d5912f',5)
for i in range(-1,17):
 a=i*64
 q.polygon([(a,60),(a+42,60),(a+97,196),(a+55,196)],'#ff6c17' if i%4 else '#ffefb3')
put('tape',d,0,1280,1024,256,.34,noise=4)
# Lure enamel, dark blue back, pale belly, broken vertical bars
v,u=np.mgrid[0:1:256j,0:1:1024j]
h=-np.sin(2*np.pi*u)
c=blend(np.zeros((256,1024,3))+rgb('173da7'),'00c8f5',(h+.80)*1.45)
c=blend(c,'eeffdc',(h-.25)*5)
c=blend(c,'113f9e',(np.cos(v*50)-.62)*5*(v>.29)*(v<.84)*(h<-.03+.13*np.sin(v*47))*(h>-.77))
put('lure',Image.fromarray(c.clip(0,255).astype('uint8')),1024,1280,1024,256,.27,.22,noise=3)
A.save('source/Tuna_Paint.png');O.save('source/Tuna_ORM.png');json.dump([uv,profile],open('source/regions.json','w'))
