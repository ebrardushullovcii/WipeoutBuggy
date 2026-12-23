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
brow 6e3022 50
rose ff3931 37
red e7281e 42
wine 811a29 52
gold ffab20 26 55
lemon ffd335 35
teal 00b4b3 34
mint 78ffe3 30
deep 13395a 38
ink 131e37 44
boot 945129 35
coral e75b46 49
tan ffbe86 51
nose ff6041 44
line a1322d 54
lash 2e1223 44
silver d5fcfa 43
root 729db3 46
yellow ffbd08 34
gum e87115 50
steel c5f5fa 24 65
azure 1974ce 31 20
rust 993620 32 49
cyan 12daf8 33 22
sea 055b79 39
orange ff7511 38
foam a4f3fb 27 19
brass ec8727 29 62
ice ddfffa 26"""
for i,line in enumerate(colors.splitlines()):
 k,c,r,*m=line.split();put(k,c,(i%8)*128,1536+(i//8)*128,128,128,int(r)/100,int(m[0])/100 if m else 0,2)
profile=[(-177,23,11,-75),(-171,68,63,-70),(-160,103,94,-69),(-147,131,121,-58),(-129,155,142,-43),(-109,173,155,-33),(-86,188,167,-21),(-61,196,177,-13),(-40,198,182,-6),(-15,178,166,-5),(13,175,165,-4),(48,179,166,0),(91,173,156,1),(126,151,135,3),(157,112,103,1),(179,69,62,0),(185,11,10,0)]
z,a=np.mgrid[185:-177:768j,-np.pi:np.pi:2048j]
x=np.sin(a)*np.interp(z,*np.array(profile).T[:2]);u=abs(x)
base=rgb('ff7450')+((np.cos(a)-1)*15-14*(z/190)**2)[:,:,None]
def blend(b,col,f):return b+(rgb(col)-b)*np.clip(f,0,1)[:,:,None]
def layer(col,f):
 global base
 base=blend(base,col,f*(abs(a)<1.48))
g=lambda X,Z,w,h:np.exp(-((u-X)/w)**2-((z-Z)/h)**2)
layer('ff3634',g(127,-54,40,34)*.93)
layer('b94736',g(76,17,65,52)*.74)
layer('ed3431',g(0,-60,49,25)*.83)
# Sunglasses shadow from the temple all the way to the ear
q=(u-79)/68;v=(z-15-5*q)/56
lens=(abs(q)**2.9+abs(v)**2.9)**(1/2.9)
shadow=np.maximum(np.maximum((1-lens)*19+.4,np.minimum(15-u,7-abs(z-21))+.5),np.minimum(u-130,10-abs(z-30)))
layer('ffc58f',shadow*.93)
layer('ffdca9',np.exp(-((lens-.957)/.045)**2)*.37)
layer('d97350',g(73,7,47,44)*.33)
for i in range(17):
 X,Z=rand.uniform(112,150),rand.uniform(-63,-38)
 layer('b63325',g(X,Z,rand.uniform(1,3),rand.uniform(1,3))*.59)
def edge(f):return np.clip(f*2+.45,0,1)
t=x/98
T=-100+29*t*t-6*t+4*np.sin(4*t)
B=T-40*(1-t*t)
inside=edge(98-u)*edge(T-z)*edge(z-B)
layer('ad2728',edge(99-u)*edge(T+2-z)*edge(z-B+4))
layer('43102c',inside)
layer('fb6770',inside*edge(-129-(x+8)**2*.003-z)*edge(z-B-3))
D=T-16*(1-abs(t)**4)-4*edge(35-u)
teeth=edge(T-z-1)*edge(z-D)*inside*edge(z-B-4)
layer('fff8df',teeth)
for tx in [-59,-34,0,34,59]:
 layer('ac6546',edge((2 if tx==0 else 1.4)-abs(x-tx)-(z-D)*.22)*teeth*.82)
def crease(a,l,w=1.6,opacity=.7):
 layer('a44537',opacity*np.exp(-((a/w)**2+l**4)))
for d in [-1,1]:
 v=z-d*6
 crease(x*d-97-10*np.cos((v+83)/16),(v+74)/29,2.3)
 crease(x*d-109-10*np.cos((v+81)/17),(v+78)/21,1.6,.48)
for j in range(3):
 crease(z+13+j*7-(u-144)*(.43-.35*j),(u-148)/(15-2*j))
 crease(z-87-12*j-.002*(u-16)**2-1.6*np.sin(x/11+j),(x+6*j)/(52-j*9),1.8,.52)
crease(z+148-.003*x*x,x/43)
put('face',Image.fromarray(base.clip(0,255).astype('uint8')),0,0,2048,768,.52,noise=2.7)
y,x=np.mgrid[-1:1:512j,-1:1:512j];r=np.hypot(x,y);a=np.arctan2(y,x)
iris=rgb('194184')+y[:,:,None]*[24,138,110]+((np.sin(73*a+r*6)+np.cos(104*a))*12)[:,:,None]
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
tile('hair','964226',512,768,512,512,.43,3,True)
tile('pants','e5bb76',1024,1536,512,512,.52)
# Sun-faded island print on Lou's vest
d=Image.new('RGB',(512,512),'#03a7b0');q=ImageDraw.Draw(d)
for j in range(5):
 for i in range(7):
  a=81*i+41*(j%2)-9;b=106*j+39
  for n in range(5):
   t=1.256637*n+i
   x=a+16*math.sin(t);y=b+16*math.cos(t)
   q.ellipse((x-11,y-11,x+11,y+11),'#ffe4a3' if (i+j)%2 else '#fc5255')
  q.ellipse((a-7,b-7,a+7,b+7),'#ffbe03')
  for h in range(4):
   x=a+27;y=b+29+h*11
   q.polygon([(x,y),(x-29+h*4,y-7),(x,y+7),(x+29-h*4,y-10)],'#005f80')
put('suit',d,1536,1536,512,512,.47,noise=3)
# Hand drawn road map. The red path doubles back on itself before reaching X.
d=Image.new('RGB',(1024,512),'#2ac9ee');q=ImageDraw.Draw(d)
for a in range(0,1024,64):q.line((a,0,a,512),'#a3f7fd',2)
for b in range(0,512,64):q.line((0,b,1024,b),'#a3f7fd',2)
for x,y,w,h in [(102,166,225,136),(308,287,156,79),(601,160,225,113),(869,351,194,143),(371,448,74,46),(91,410,90,65),(964,107,49,37)]:
 for i,c in [(24,'#ecffd2'),(14,'#ffdc77'),(0,'#40c45c')]:
  q.ellipse((x-w-i,y-h-i,x+w+i,y+h+i),c)
 for a,b in [(x-31,y-29),(x+11,y-39)]:
  q.polygon([(a-32,b+26),(a,b-25),(a+34,b+26)],'#2ba65c')
path=[(985,401),(868,323),(802,198),(650,149),(572,206),(599,289),(676,265),(659,197),(487,138),(342,324),(215,286),(151,150)]
q.line(path,'#ffffdc',40,joint='curve')
for a,b in zip(path,path[1:]):
 n=round(math.dist(a,b)/35)
 for j in range(n):
  x,y=[u+(v-u)*j/n for u,v in zip(a,b)]
  q.ellipse((x-11,y-11,x+11,y+11),'#af2831')
for t,c in [(82,'#fff5c1'),(64,'#8a1c32'),(49,'#ff2433')]:
 for k in [-1,1]:q.line((72,155-k*89,228,155+k*89),c,t)
for t,c in [(0,'#fff3c9'),(12,'#197597'),(17,'#fff3c9')]:q.rectangle((t,t,1023-t,511-t),outline=c,width=12)
put('map',d,1024,768,1024,512,.55,noise=4)
y,x=np.mgrid[-1:1:256j,-1:1:256j];r=np.hypot(x,y)
a=rgb('3a163c')+np.maximum(0,y)[:,:,None]*[176,41,24]
for w,o in [(.13,-.48),(.041,-.19),(.04,.73)]:a=blend(a,'ffe3cc',np.clip((w-abs(x+.54*y-o))*120,0,1)*.63)
put('glass',Image.fromarray(a.clip(0,255).astype('uint8')),768,1280,256,256,.19,.27)
# Neck strap, braided straw and rib knit
for k,x,y,w,h,color in [('strap',0,1280,768,256,'#de2421'),('straw',1024,1280,512,256,'#ffca46'),('sock',1536,1280,512,256,'#fff2cb')]:
 d=Image.new('RGB',(w,h),color);q=ImageDraw.Draw(d)
 if k=='strap':
  for j in range(16):
   for a in [13,218]:q.rectangle((j*48,a,j*48+31,a+12),'#fff4ac')
 elif k=='straw':
  for a in range(-2,44):
   for b in range(22):
    X=a*13+6*(b%2);Y=b*12
    q.line((X,Y,X+10,Y+7),'#de9425',3);q.line((X,Y+3,X+10,Y+10),'#ffec6a',2)
 else:
  for i in range(42):q.line((12*i,0,12*i,256),'#ddcfa4',2)
  for v in (31,72):q.rectangle((0,v,w,v+20),'#e64931')
 put(k,d,x,y,w,h,.48,noise=4)
A.save('source/Lou_Paint.png');O.save('source/Lou_ORM.png');json.dump([uv,profile],open('source/regions.json','w'))
