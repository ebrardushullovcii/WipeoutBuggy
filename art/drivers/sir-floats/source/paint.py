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
brow 431439 50
rose ff2765 37
red d40b60 42
wine 811a29 52
gold ffb41b 25 52
lemon ffd335 35
teal 00b4b3 34
mint 78ffe3 30
deep 311665 38
ink 160e31 44
boot 6435c8 35
coral c36844 49
tan e98c59 51
nose db6746 44
line 7f292c 54
lash 2e1223 44
silver d5fcfa 43
root 729db3 46
yellow ffbd08 34
gum ba6914 50
steel eedfff 29 38
azure 1974ce 31 20
rust 993620 32 49
cyan 12daf8 33 22
sea 055b79 39
orange ff71ae 38
foam a4f3fb 27 19
brass ffa517 22 60
ice ddfffa 26"""
for i,line in enumerate(colors.splitlines()):
 k,c,r,*m=line.split();put(k,c,(i%8)*128,1536+(i//8)*128,128,128,int(r)/100,int(m[0])/100 if m else 0,2)
profile=[(-177,10,11,-75),(-171,76,56,-70),(-160,113,81,-69),(-147,130,102,-58),(-129,147,123,-43),(-109,158,136,-33),(-86,170,154,-21),(-61,182,164,-13),(-40,184,169,-6),(-15,178,166,-5),(13,175,165,-4),(48,179,166,0),(91,173,156,1),(126,151,135,3),(157,112,103,1),(179,69,62,0),(185,11,10,0)]
z,a=np.mgrid[185:-177:768j,-np.pi:np.pi:2048j]
x=np.sin(a)*np.interp(z,*np.array(profile).T[:2]);u=abs(x)
base=rgb('ce7446')+((np.cos(a)-1)*15-14*(z/190)**2)[:,:,None]
def blend(b,col,f):return b+(rgb(col)-b)*np.clip(f,0,1)[:,:,None]
def layer(col,f):
 global base
 base=blend(base,col,f*(abs(a)<1.48))
g=lambda X,Z,w,h:np.exp(-((u-X)/w)**2-((z-Z)/h)**2)
layer('cc363d',g(127,-54,40,34)*.93)
layer('872942',g(76,17,65,52)*.74)
layer('ac302d',g(0,-60,49,25)*.83)
for i in range(3):
 X,Z=rand.uniform(112,150),rand.uniform(-63,-38)
 layer('7e3221',g(X,Z,rand.uniform(1,3),rand.uniform(1,3))*.59)
def edge(f):return np.clip(f*2+.45,0,1)
t=x/81
T=-97+24*t*t+7*t-2*np.cos(3*t)
B=T-31*(1-t*t)
inside=edge(81-u)*edge(T-z)*edge(z-B)
layer('85232f',edge(82-u)*edge(T+2-z)*edge(z-B+4))
layer('43102c',inside)
layer('fb6770',inside*edge(-119-(x+8)**2*.003-z)*edge(z-B-3))
D=T-14*(1-abs(t)**4)
teeth=edge(T-z-1)*edge(z-D)*inside*edge(z-B-4)
layer('fff8df',teeth)
for tx in [-59,-34,0,34,59]:
 layer('ac6546',edge((1.2)-abs(x-tx)-(z-D)*.22)*teeth*.82)
def crease(a,l,w=1.6,opacity=.7):
 layer('a44537',opacity*np.exp(-((a/w)**2+l**4)))
for d in [-1,1]:
 crease(x*d-85-4*np.cos((z+69-6*d)/10),(z+69-6*d)/16,1.8)
crease(z+142-.004*x*x,x/29)
put('face',Image.fromarray(base.clip(0,255).astype('uint8')),0,0,2048,768,.52,noise=2.7)
y,x=np.mgrid[-1:1:512j,-1:1:512j];r=np.hypot(x,y);a=np.arctan2(y,x)
iris=rgb('525097')+y[:,:,None]*[56,126,109]+((np.sin(73*a+r*6)+np.cos(104*a))*12)[:,:,None]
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
tile('hair','471537',512,768,512,512,.43,3,True)
tile('pants','26184f',1024,1536,512,512,.52)
tile('suit','5d27c8',1536,1536,512,512,.37)
# Laminated vinyl with heat-welded seams and pale reflected bands
for i,(key,c) in enumerate([('purple','7540de'),('pink','ff3275')]):
 v,u=np.mgrid[0:1:512j,0:1:512j]
 l=7*np.sin(8*np.pi*u)+9*np.cos(6*v)-31*(2*v-1)**8
 l+=4*np.sin(60*u+14*v)*np.abs(2*v-1)**5
 a=rgb(c)+l[:,:,None]
 a=blend(a,'ffc8e0' if i else 'd8beff',.46*np.exp(-((v-.25)/.045)**2))
 put(key,Image.fromarray(a.clip(0,255).astype('uint8')),1024+i*512,768,512,512,.23,.07,noise=1.6)
# The house crest and repeating diamond tape
d=Image.new('RGB',(256,256),'#5d24ae');q=ImageDraw.Draw(d)
q.ellipse((7,7,249,249),outline='#ffe566',width=11)
q.polygon([(47,91),(99,123),(128,56),(157,123),(209,91),(179,176),(77,176)],'#ffbc21')
q.rectangle((78,181,178,193),'#fff7ad')
for x,y in [(47,91),(128,56),(209,91)]:q.ellipse((x-11,y-11,x+11,y+11),'#fff19b')
q.polygon([(128,122),(144,143),(128,164),(112,143)],'#ff2860')
put('crest',d,768,1280,256,256,.24,.24)
for key,x,w,k in [('trim',0,768,'#5220b0'),('tube',1024,1024,'#fa226b')]:
 d=Image.new('RGB',(w,256),k);q=ImageDraw.Draw(d)
 for a in range(0,w,128):
  if key=='trim':q.polygon([(a+64,26),(a+109,123),(a+64,221),(a+19,123)],'#ffbc1c')
  else:q.rectangle((a,0,a+52,256),'#ffb0c5')
 for v in [8,236]:q.rectangle((0,v,w,v+12),'#fff6b1')
 put(key,d,x,1280,w,256,.24,.09,noise=2)
A.save('source/Floats_Paint.png');O.save('source/Floats_ORM.png');json.dump([uv,profile],open('source/regions.json','w'))
