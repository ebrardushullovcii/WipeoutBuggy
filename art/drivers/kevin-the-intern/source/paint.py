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
brow 4a271c 50
skin f9a970 47
blush ee8658 47
lip a83b2e 54
gold ffb22b 26 55
steel c9d6e2 24 65
azure 1f7fe0 34
deep 203259 38
ink 191d33 44
sole 3a2119 55
shoe 7d3f22 28
lace f1d9b4 60
sock 11b5a9 62
stripe fff2ce 60
odd ff8a2b 62
spot ffe07a 60
belt 5b2c1b 34
cuff a5def7 40
cord 1c63c4 44
cardedge 1f7fe0 32
plastic 23407c 30
paper fffaf0 52
lid fbf4ea 33
coffee 5a2c16 24
pen 2230a8 28
noteside f2b90a 58
red d61433 40
navy 13274b 44
line b5623a 52"""
for i,line in enumerate(colors.splitlines()):
 k,c,r,*m=line.split();put(k,c,(i%8)*128,1536+(i//8)*128,128,128,int(r)/100,int(m[0])/100 if m else 0,2)
profile=[(-177,10,11,-75),(-171,54,56,-70),(-160,85,81,-69),(-147,106,102,-58),(-129,124,123,-43),(-109,143,136,-33),(-86,159,154,-21),(-61,175,164,-13),(-40,177,169,-6),(-15,178,166,-5),(13,175,165,-4),(48,186,166,0),(91,182,156,1),(126,170,135,3),(157,139,103,1),(179,77,62,0),(185,11,10,0)]
z,a=np.mgrid[185:-177:768j,-np.pi:np.pi:2048j]
x=np.sin(a)*np.interp(z,*np.array(profile).T[:2]);u=abs(x)
base=rgb('ffb57d')+((np.cos(a)-1)*13-12*(z/190)**2)[:,:,None]
def blend(b,col,f):return b+(rgb(col)-b)*np.clip(f,0,1)[:,:,None]
front=np.clip((1.62-abs(a))/.5,0,1);front=front*front*(3-2*front)
def layer(col,f):
 global base
 base=blend(base,col,f*front)
g=lambda X,Z,w,h:np.exp(-((u-X)/w)**2-((z-Z)/h)**2)
layer('ffc796',np.exp(-(x/70)**2-((z-70)/70)**2)*.5)
layer('f4715a',g(122,-52,31,25)*.62)
layer('c97a52',g(77,14,60,48)*.42)
layer('ee7a52',g(0,-52,36,18)*.4)
def edge(f):return np.clip(f*2+.45,0,1)
# "Sure! ... Wait, what?" One corner says yes. The lip line starts well below the nose, with skin above it
X0,W=4,63
t=(x-X0)/W;q=np.clip(1-t*t,0,1)
T=-101+9*t+9*t*t-3.5*np.sin(t*3.1)
B=T-23*q**.8
lid=edge(W-abs(x-X0))
layer('9c3d2c',edge(W+2-abs(x-X0))*edge(T+2.4*q**.4-z)*edge(z-B+3.6*q**.4))
inside=lid*edge(T-z)*edge(z-B)
layer('4d1128',inside)
layer('fff6e2',inside*edge(z-(T-2-7.5*q**.6))*edge(T-1.6-z)*edge((.9-abs(t))*W))
layer('ea6464',inside*edge(9-np.hypot((x-X0-6)/2.6,(z+127)/1.0))*edge(z-B-1))
for d,h in ((-1,-101),(1,-86)):layer('a85636',.55*np.exp(-((x-X0-d*(W+5))/2.2)**2-((z-h)/6)**2))
layer('c47248',.3*np.exp(-(x/24)**2-((z+138)/2.6)**2))
for i in range(2):layer('c9764a',.42*np.exp(-((z-104-12*i-7*np.cos(x/26))/1.8)**2-((x-6)/46)**4))
put('face',Image.fromarray(base.clip(0,255).astype('uint8')),0,0,2048,768,.52,noise=2.7)
y,x=np.mgrid[-1:1:512j,-1:1:512j];r=np.hypot(x,y);a=np.arctan2(y,x)
iris=rgb('584930')+y[:,:,None]*[136,89,27]+((np.sin(73*a+r*6)+np.cos(104*a))*12)[:,:,None]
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
tile('hair','74401f',512,768,512,512,.6,3,True)
tile('pants','c99a63',1024,1536,512,512,.52)
tile('suit','8fd0f3',1536,1536,512,512,.5)
# Shirt stripes
d=A.crop((1536,1536,2048,2048));q=ImageDraw.Draw(d)
for i in range(0,512,32):q.line((i,0,i,512),'#d4f0ff',5)
A.paste(d,(1536,1536))
# Friendly marker lettering: every letter is a few strokes on a unit box
S={'I':[[(.5,0),(.5,1)]],'N':[[(.08,1),(.08,0),(.92,1),(.92,0)]],'T':[[(0,0),(1,0)],[(.5,0),(.5,1)]],'E':[[(.95,0),(.08,0),(.08,1),(.95,1)],[(.08,.5),(.8,.5)]],'R':[[(.08,1),(.08,0),(.6,0),(.88,.12),(.88,.36),(.6,.5),(.08,.5)],[(.48,.5),(.92,1)]],'K':[[(.08,0),(.08,1)],[(.92,0),(.1,.56)],[(.34,.42),(.95,1)]],'V':[[(.02,0),(.5,1),(.98,0)]],'L':[[(.08,0),(.08,1),(.92,1)]]}
def write(q,word,x,y,w,h,c,k,gap=.34,wob=0):
 n=sum(.35 if l=='I' else 1 for l in word)+gap*(len(word)-1);un=w/n
 for j,l in enumerate(word):
  lw=un*(.35 if l=='I' else 1);dy=wob*(-1)**j
  for st in S[l]:
   pts=[(x+a*lw,y+dy+b*h) for a,b in st];q.line(pts,c,k,joint='curve')
   for a,b in pts:q.ellipse((a-k/2,b-k/2,a+k/2,b+k/2),c)
  x+=lw+gap*un
# Office ID. The photographer caught him mid-blink
K=3;d=Image.new('RGB',(512*K,512*K),'#fffdf4');q=ImageDraw.Draw(d);r=lambda *v:tuple(int(i*K) for i in v)
q.rectangle(r(0,0,512,150),'#1f7fe0');write(q,'INTERN',52*K,42*K,408*K,66*K,'#ffffff',19*K)
q.rounded_rectangle(r(40,178,232,358),14*K,'#9fe3f5');q.ellipse(r(86,300,186,420),'#8fd0f3');q.rectangle(r(40,358,232,424),'#fffdf4')
q.ellipse(r(84,214,96+4,246),'#f49d66');q.ellipse(r(172,214,188,246),'#f49d66');q.ellipse(r(90,196,182,316),'#ffb57d');q.pieslice(r(84,182,188,276),180,360,'#74401f');q.polygon(r(120,190,152,172,146,192),'#74401f')
for x0 in (100,142):q.arc(r(x0,232,x0+30,254),15,165,'#191d33',6*K)
q.ellipse(r(130,254,144,268),'#ee8658');q.arc(r(116,262,156,292),20,160,'#9c3d2c',5*K)
for y,w in ((196,212),(238,212),(280,150),(322,96)):q.rounded_rectangle(r(262,y,262+w,y+18),8*K,'#a9c9e6')
write(q,'KEVIN',56*K,392*K,400*K,84*K,'#13274b',24*K)
put('badge',d.resize((512,512),Image.Resampling.LANCZOS),1024,768,512,512,.3,noise=1)
# Yellow note with a wavering question mark
d=Image.new('RGB',(512*K,512*K),'#ffdf2b');q=ImageDraw.Draw(d);q.rectangle(r(0,0,512,86),'#ffce14')
pts=[(256+118*np.cos(b),196-112*np.sin(b)) for b in np.linspace(np.pi*1.04,-np.pi*.33,40)]+[(272,300),(256,338),(254,366)]
pts=[(int(a*K),int(b*K)) for a,b in pts];q.line(pts,'#1d2246',60*K,joint='curve')
for a,b in (pts[0],pts[-1]):q.ellipse((a-30*K,b-30*K,a+30*K,b+30*K),'#1d2246')
q.ellipse(r(220,410,290,480),'#1d2246');d=d.resize((512,512),Image.Resampling.LANCZOS)
put('note',d,1536,768,512,512,.58,noise=3)
d=Image.new('RGB',(1024,256),'#d61433');q=ImageDraw.Draw(d)
for i in range(-1,6):
 for o,w,c in [(0,75,'#13274b'),(8,7,'#e0f5ff'),(56,7,'#e0f5ff')]:
  a=i*205+o
  q.polygon([(a,0),(a+w,0),(a+148+w,256),(a+148,256)],c)
put('tie',d,1024,1280,1024,256,.44,noise=5)
tile('leather','7d3f22',0,1280,512,256,.34)
# Coffee sleeve, wrapped once around the cup. The name is close
d=Image.new('RGB',(512*K,256*K),'#c98a4e');q=ImageDraw.Draw(d)
for i in range(0,512,16):q.line(r(i,0,i,256),'#bd7d42',3*K)
q.rounded_rectangle(r(140,30,372,226),22*K,'#fff6e2');write(q,'KELVIN',163*K,76*K,186*K,104*K,'#191d33',12*K,wob=6*K)
put('cup',d.resize((512,256),Image.Resampling.LANCZOS),512,1280,512,256,.6,noise=2)
A.save('source/Kevin_Paint.png');O.save('source/Kevin_ORM.png');json.dump([uv,profile],open('source/regions.json','w'))
