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
profile=[(-205,17,13),(-199,93,66),(-178,157,106),(-155,202,142),(-129,241,167),(-96,278,183),(-60,304,197),(-28,321,203),(7,332,207),(41,331,206),(75,317,204),(105,298,192),(134,274,175),(157,229,158),(172,166,125),(186,81,72),(188,8,8)]
z,a=np.mgrid[188:-205:768j,-np.pi:np.pi:2048j]
x=np.sin(a)*np.interp(z,*np.array(profile).T[:2]);u=abs(x)
def blend(b,col,f):return b+(rgb(col)-b)*np.clip(f,0,1)[:,:,None]
def edge(f):return np.clip(f*1.6+.45,0,1)
base=rgb('ff4820')+((np.cos(a)-1)*9-19*(z/200)**2)[:,:,None]
def layer(col,f):
 global base
 base=blend(base,col,f*(abs(a)<1.50))
g=lambda X,Z,w,h:np.exp(-((u-X)/w)**2-((z-Z)/h)**2)
layer('ff8e26',g(7,12,243,148)*.89)
layer('eb173f',g(196,0,70,48)*.91)
layer('a10e32',g(194,86,141,20)*.83)
for i in range(18):
 X,Z=rand.uniform(167,253),rand.uniform(-36,47)
 layer('ffac47',g(X,Z,rand.uniform(2,7),rand.uniform(2,7))*.72)
# Sideways grin, tongue, squared teeth and one missing tooth
t=x/161
T=-28+43*t*t+14*t+4*np.sin(6*t)
B=T-92*(1-t*t)
inside=edge(161-u)*edge(T-z)*edge(z-B)
layer('ac1c2c',edge(164-u)*edge(T+4-z)*edge(z-B+5))
layer('381327',inside)
layer('f4495c',inside*edge(-88-(x+21)**2*.0029-z)*edge(z-B-3))
layer('ff8492',inside*edge(-98-(x+21)**2*.003-z)*edge(z-B-4))
D=T-34*(1-abs(t)**3)
teeth=edge(T-z-1)*edge(z-D)*inside*edge(z-B-4)
teeth*=edge(abs(x-33)-22+(T-z)*.12)
layer('fff8df',teeth)
for tx in [-108,-76,-34,12,56,95]:
 layer('b56d4b',edge(3-abs(x-tx)-(z-D)*.18)*teeth*.74)
layer('ac2534',np.exp(-((u-164+.01*(z-13-14*t)**2)/3.4)**2-((z-13-14*t)/21)**4)*.95)
layer('c33830',g(0,-136,73,6)*.68)
put('face',Image.fromarray(base.clip(0,255).astype('uint8')),0,0,2048,768,.37,noise=3.5)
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
tile('belly','ffb553',512,768,512,512,.46)
tile('band','00b8bc',1024,1536,512,512,.64)
tile('mitt','f52727',1536,1536,512,512,.28)
v,u=np.mgrid[0:1:512j,0:1:1024j]
c=blend(np.zeros((512,1024,3))+rgb('ff7123'),'d40e36',v**1.75)
d=Image.fromarray(c.clip(0,255).astype('uint8'));q=ImageDraw.Draw(d)
for i in range(720):
 a=rand.randrange(1024);b=rand.randrange(512);r=rand.choice([1,1,2,3,5,7])
 q.ellipse((a-r,b-r,a+r,b+r),rand.choice(['#f84a29','#ef3529','#ff9544','#db1834']))
put('shell',d,1024,768,1024,512,.31,noise=3)
d=Image.new('RGB',(2048,256),'#009fae');q=ImageDraw.Draw(d)
for y in (20,223):
 q.rectangle((0,y,2048,y+14),'#78fbe9')
for j in range(2):
 for i in range(10):
  x=1370+i*68;y=60+68*j
  q.rectangle((x,y,x+68,y+68),'#fffada' if (i+j)%2 else '#142142')
q.polygon([(0,93),(918,92),(808,136),(1283,76),(647,185),(750,138),(0,160)],'#ffe32d')
put('flag',d,0,1280,2048,256,.52,noise=6)
A.save('source/Pinchy_Paint.png');O.save('source/Pinchy_ORM.png');json.dump([uv,profile],open('source/regions.json','w'))
