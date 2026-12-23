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
brow 462331 50
rose fa3f40 37
red cc1b38 42
wine 811a29 52
gold ffab20 26 55
lemon ffd335 35
teal 00b4b3 34
mint 78ffe3 30
deep 203259 38
ink 191d33 44
boot 6a3926 35
coral e88858 49
tan f8a674 51
nose f38157 44
line a83b2e 54
lash 2e1223 44
silver d5fcfa 43
root 729db3 46
yellow ffbd08 34
gum 954930 50
steel c5f5fa 24 65
azure 1974ce 31 20
rust 993620 32 49
cyan 12daf8 33 22
sea 055b79 39
orange b9683b 38
foam a4f3fb 27 19
brass ec8727 29 62
ice ddfffa 26"""
for i,line in enumerate(colors.splitlines()):
 k,c,r,*m=line.split();put(k,c,(i%8)*128,1536+(i//8)*128,128,128,int(r)/100,int(m[0])/100 if m else 0,2)
profile=[(-177,10,11,-75),(-171,54,56,-70),(-160,85,81,-69),(-147,106,102,-58),(-129,124,123,-43),(-109,143,136,-33),(-86,159,154,-21),(-61,175,164,-13),(-40,177,169,-6),(-15,178,166,-5),(13,175,165,-4),(48,186,166,0),(91,182,156,1),(126,170,135,3),(157,139,103,1),(179,77,62,0),(185,11,10,0)]
z,a=np.mgrid[185:-177:768j,-np.pi:np.pi:2048j]
x=np.sin(a)*np.interp(z,*np.array(profile).T[:2]);u=abs(x)
base=rgb('ffb278')+((np.cos(a)-1)*15-14*(z/190)**2)[:,:,None]
def blend(b,col,f):return b+(rgb(col)-b)*np.clip(f,0,1)[:,:,None]
def layer(col,f):
 global base
 base=blend(base,col,f*(abs(a)<1.48))
g=lambda X,Z,w,h:np.exp(-((u-X)/w)**2-((z-Z)/h)**2)
layer('f06053',g(127,-54,40,34)*.93)
layer('b66449',g(76,17,65,52)*.74)
layer('c54537',g(0,-60,49,25)*.83)
for i in range(14):
 X,Z=rand.uniform(89,137),rand.uniform(-63,-38)
 layer('9d4123',g(X,Z,rand.uniform(1,3),rand.uniform(1,3))*.59)
def edge(f):return np.clip(f*2+.45,0,1)
# A nervous half smile, caught between volunteering and asking for help
t=(x-8)/55
T=-99+6*t+8*t*t-5*np.sin(t*3)
B=T-(1-t**2)*19
inside=edge(55-abs(x-8))*edge(T-z)*edge(z-B)
layer('a34031',edge(57-abs(x-8))*edge(T+2-z)*edge(z-B+3))
layer('501029',inside)
layer('fff4dc',inside*edge(z-T+7)*edge(T-z-1))
layer('e65c5c',inside*edge(-111-(x-6)**2*.009-z)*edge(z-B-1))
for j in range(2):
 layer('ae432e',.53*g(60+3*j,-94,1.6,5))
 layer('bc694e',.32*g(72+j*3,-34-j*4,24,3))
layer('9c472c',.25*g(0,-130,22,3))
for i in range(2):
 layer('ba6038',.36*np.exp(-((z-108-11*i-.003*x**2)/2)**2-(x/53)**4))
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
tile('hair','643224',512,768,512,512,.43,3,True)
tile('pants','bc8d58',1024,1536,512,512,.52)
tile('suit','78c9eb',1536,1536,512,512,.37)
# Office ID, simple hand-lettered capitals
glyphs={'K':['101','101','110','101','101'],'E':['111','100','110','100','111'],'V':['101','101','101','101','010'],'I':['111','010','010','010','111'],'N':['1001','1101','1111','1011','1001'],'T':['111','010','010','010','010'],'R':['110','101','110','101','101']}
d=Image.new('RGB',(512,512),'#fffef2');q=ImageDraw.Draw(d)
def label(word,x,y,k,c):
 for letter in word:
  for j,row in enumerate(glyphs[letter]):
   for i,b in enumerate(row):
    if b=='1':q.rectangle((x+i*k,y+j*k,x+i*k+k,y+j*k+k),c)
  x+=(len(row)+1)*k
q.rectangle((0,0,512,136),'#204581')
label('INTERN',35,25,18,'#ffffff')
label('KEVIN',35,304,22,'#132240')
q.rectangle((35,162,156,276),'#84daef')
q.ellipse((60,176,131,267),'#f49d66')
q.ellipse((55,169,134,218),'#593322')
for x in [79,111]:q.ellipse((x-13,212,x+13,239),fill='#fff9ef',outline='#191d33',width=6)
for y in [179,213,248]:q.rectangle((183,y,459 if y!=248 else 312,y+15),'#78b4cf')
for i in range(50):
 x=35+9*i;q.rectangle((x,445,x+rand.randint(1,6),488),'#26305c')
put('badge',d,1024,768,512,512,.35,noise=1.5)
# Yellow note with a wavering question mark
d=Image.new('RGB',(512,512),'#ffe126');q=ImageDraw.Draw(d)
q.rectangle((0,0,512,80),'#ffcb10')
q.polygon([(418,512),(512,418),(512,512)],'#fff48d')
pts=[(141,193),(146,151),(166,115),(206,92),(266,87),(321,94),(363,134),(362,184),(331,219),(268,257),(243,282),(237,323)]
q.line(pts,'#292240',53,joint='curve')
for x,y in [pts[0],pts[-1],(232,408)]:q.ellipse((x-28,y-27,x+27,y+27),'#292240')
put('note',d,1536,768,512,512,.58,noise=3)
d=Image.new('RGB',(1024,256),'#d61433');q=ImageDraw.Draw(d)
for i in range(-1,6):
 for o,w,c in [(0,75,'#13274b'),(8,7,'#e0f5ff'),(56,7,'#e0f5ff')]:
  a=i*205+o
  q.polygon([(a,0),(a+w,0),(a+148+w,256),(a+148,256)],c)
put('tie',d,1024,1280,1024,256,.44,noise=5)
tile('leather','683627',0,1280,512,256,.38)
tile('card','e7fbff',512,1280,512,256,.54)
A.save('source/Kevin_Paint.png');O.save('source/Kevin_ORM.png');json.dump([uv,profile],open('source/regions.json','w'))
