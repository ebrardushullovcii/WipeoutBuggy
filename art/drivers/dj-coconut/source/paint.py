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
black 201034 41
brow 421538 51
rose ff247a 32
red db0b5d 42
wine 871258 52
gold ffab20 26 55
lemon ffe22f 35
teal 00cfbf 34
mint 72ffe7 28
deep 2c2156 38
ink 19102e 44
boot 5f3c98 35
coral ef6751 49
tan c77247 51
nose d56846 47
line 903637 54
lash 270f34 44
fire f047ae 36
root 311341 52
yellow ffc022 34
gum fd7125 44
steel c5f5fa 24 65
azure 2d95ed 31 20
husk 632912 62
cyan 12daf8 33 22
sea 088da0 34
lime cafa32 39
foam c8fcf6 29
shell 381523 65
ice fffcf2 40"""
for i,line in enumerate(colors.splitlines()):
 k,c,r,*m=line.split();put(k,c,(i%8)*128,1536+(i//8)*128,128,128,int(r)/100,int(m[0])/100 if m else 0,2)
profile=[(-181,9,10,-63),(-177,52,55,-78),(-163,89,86,-69),(-144,121,114,-56),(-118,151,136,-42),(-94,175,154,-29),(-72,191,169,-17),(-51,200,177,-9),(-20,199,180,-3),(12,192,179,0),(47,192,173,2),(79,185,167,4),(124,157,139,5),(158,103,97,4),(182,6,6,0)]
z,a=np.mgrid[182:-181:768j,-np.pi:np.pi:2048j]
x=np.sin(a)*np.interp(z,*np.array(profile).T[:2]);u=abs(x)
base=rgb('c5774c')+((np.cos(a)-1)*11-16*(z/200)**2)[:,:,None]
def blend(b,col,f):return b+(rgb(col)-b)*np.clip(f,0,1)[:,:,None]
def layer(col,f):
 global base
 base=blend(base,col,f*(abs(a)<1.5))
g=lambda X,Z,w,h:np.exp(-((u-X)/w)**2-((z-Z)/h)**2)
layer('e6424f',g(129,-53,48,34)*.81)
layer('9c3b4a',g(79,20,65,49)*.72)
layer('712d50',g(83,8,47,27)*.67)
layer('ed6c8e',g(85,16,41,14)*.86)
layer('b14235',g(2,-47,34,23)*.72)
for X,Z in [(109,-42),(137,-37),(142,-58),(118,-62),(154,-43)]:
 layer('942f2b',g(X,Z,2.9,2.4)*.76)
# Open smile, skin contour left intact between lips and nose
def edge(f):return np.clip(f*2+.45,0,1)
t=x/85
T=-78+22*t*t+4*t-1.7*np.cos(6*t)
B=T-55*(1-t*t)**1
inside=edge(85-u)*edge(T-z)*edge(z-B)
layer('9b2743',edge(86-u)*edge(T+3-z)*edge(z-B+5))
layer('3e1530',inside)
layer('f34b6d',inside*edge(-112-(x-10)**2*.0024-z)*edge(z-B-3))
layer('ff768a',inside*edge(-119-(x-13)**2*.0027-z)*edge(z-B-5))
D=T-19*(1-abs(t)**3)
teeth=edge(T-z-1)*edge(z-D)*inside*edge(z-B-6)
layer('fff8e5',teeth)
for tx in [-51,-19,15,47]:
 layer('c57668',edge(1.7-abs(x-tx)-(z-D)*.24)*teeth*.71)
layer('832637',np.exp(-((u-88+((z+57)/7)**2)/2.2)**2-((z+57)/14)**4)*.78)
layer('9d4139',g(0,-151,28,5)*.51)
put('face',Image.fromarray(base.clip(0,255).astype('uint8')),0,0,2048,768,.51,noise=2)
# Coir fibres wrap from the broken edge to the crown.
v,u=np.mgrid[0:1:768j,0:1:1024j]
t=np.pi*2*(u+.006*np.sin(21*u+5*v)+.002*np.cos(v*17-u*31))
h=8*np.sin(t*15)+9*np.cos(t*48)+5*np.sin(t*171)+4*np.sin(t*303+4*v)+6*np.sin(t*78+2*v)
for i in (4,9,19,53,115,390):
 noise=rng.normal(0,1,(i,1024)).astype('float32')
 h+=np.array(Image.fromarray(noise).resize((1024,768),Image.Resampling.BILINEAR))*7
c=rgb('884521')+(h+12*v-17*(1-v)**4)[:,:,None]
d=Image.fromarray(c.clip(0,255).astype('uint8'));q=ImageDraw.Draw(d)
for i in range(870):
 a=rand.randrange(1024);b=rand.randrange(768);l=rand.randrange(6,87)
 q.line((a,b,a+2,b+l*.46,a-1,b+l),rand.choice(['#b0642d','#77391c','#9f5d33','#522619']),rand.randint(1,2))
put('coir',d,0,768,1024,768,.68,noise=6)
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
tile('hair','522274',1024,768,512,512,.37,3,True)
tile('satin','0ed3ce',1536,768,512,512,.32,5)
tile('pants','4b2871',1024,1536,512,512,.54)
tile('nylon','fa207b',1536,1536,512,512,.41)
d=Image.new('RGB',(1024,256),'#291439');q=ImageDraw.Draw(d)
for x in range(64):
 for j in range(round(4+2*math.sin(x*.75)+2*math.cos(x*.43))):
  y=211-25*j
  q.rectangle((16*x,y-18,16*x+11,y),'#00eeda' if j<3 else '#ffeb36' if j<5 else '#ff3479')
for y in [8,237]:q.rectangle((0,y,1023,y+9),'#ff3384')
put('meter',d,1024,1280,1024,256,.38,noise=2)
A.save('source/Coconut_Paint.png');O.save('source/Coconut_ORM.png');json.dump([uv,profile],open('source/regions.json','w'))
