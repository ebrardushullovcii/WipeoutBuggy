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
colors='''cream fff2ce 48
white fffaf3 32
pearl fff4dc 23 18
black 26132a 41
plum 45183d 48
brow 635474 50
rose d81851 43
red fa244d 40
wine 8f0c41 52
gold ffad1b 26 54
lemon ffd348 38
teal 00b7b0 32
mint 7affdf 28
deep 093349 40
ink 131527 26
boot 204159 53
coral f77f53 46
tan f8aa72 51
ear c35648 53
nose f79060 44
line 973f3e 54
lash 290f2a 44
silver f7f5ff 40
root 847e9a 54
violet 7567a3 46
glass bffffc 19
gum ee7840 58
berry ae1352 53'''
for i,line in enumerate(colors.splitlines()):
 k,c,r,*m=line.split();put(k,c,(i%8)*128,1536+(i//8)*128,128,128,int(r)/100,int(m[0])/100 if m else 0,2)
profile=[(-192,12,15,-58),(-188,59,66,-61),(-178,97,98,-57),(-169,116,109,-45),(-160,137,128,-35),(-144,160,145,-23),(-122,181,158,-14),(-99,197,166,-8),(-82,208,174,-5),(-65,212,181,-2),(-43,213,183,0),(-23,208,180,1),(0,202,178,2),(49,195,177,4),(94,186,160,6),(131,161,136,8),(164,113,93,9),(185,55,45,10),(191,5,5,10)]
z,a=np.mgrid[191:-192:1024j,-np.pi:np.pi:3072j]
x=np.sin(a)*np.interp(z,*np.array(profile).T[:2])
u=np.abs(x)
base=rgb('ffb47f')+((np.cos(a)-1)*10-17*(z/210)**2)[:,:,None]
def blend(b,col,f):return b+(rgb(col)-b)*np.clip(f,0,1)[:,:,None]
def layer(col,f):
 global base
 base=blend(base,col,f*(abs(a)<1.48))
g=lambda X,Z,w,h:np.exp(-((u-X)/w)**2-((z-Z)/h)**2)
layer('ffe0a8',g(0,-123,90,88)*.7)
layer('f34554',g(143,-58,53,36)*.86)
layer('b43c50',g(78,22,67,70)*.76)
layer('de5342',g(0,-57,59,29)*.87)
layer('fff1be',g(136,-44,23,10)*.28)
for i in range(11):
 X,Z=rand.uniform(126,176),rand.uniform(-78,-48)
 layer('ac4938',g(X,Z,rand.uniform(1,3.6),rand.uniform(1.4,3.4))*.62)
# smile curves
t=x/102
T=-91+21*t**2+5*t+3*np.sin(t*3)
B=T-54*(1-t*t)
def edge(f):return np.clip(f*2+.45,0,1)
inside=edge(1-abs(t))*edge(T-z)*edge(z-B)
layer('d13d45',g(0,-144,70,15)*.72)
layer('b82a48',edge(1-abs(t))*edge(T+3-z)*edge(z-B+6))
layer('441328',inside)
layer('f66773',inside*edge(-128-(x+20)**2*.0024-z)*edge(z-B-4))
layer('ff9290',inside*edge(-133-(x+20)**2*.0024-z)*edge(z-B-4))
D=T-23*(1-abs(t)**3)
teeth=edge(T-z-1)*edge(z-D)*inside*edge(z-B-4)
layer('fffbea',teeth)
for tx in [-66,-33,2,35,64]:
 layer('b46852',edge((4 if tx==2 else 2)-abs(x-tx)-(z-D)*.27)*teeth*.74)
layer('ffffd7',g(22,-150,17,1.7)*.74)

layer('ffbe3d',teeth*(x<-66))
layer('fff7b9',teeth*(x<-66)*g(74,-86,3,9))
# tapered smile creases, under-eye folds, brow lines
def wrinkle(D,L,w=1.65,amount=.8,col='9c3f34'):
 layer('ffde9f',np.exp(-((D+3.0)/2.2)**2-L**4)*.57)
 layer(col,np.exp(-(D/w)**2-L**4)*amount)
for i in (-1,1):
 v=z-i*6
 for j in range(2):
  k=108+12*j+11*np.cos((v+80)/18)
  wrinkle(x*i-k,(v+83+j*5)/(35-j*11),2.5-j*.75,.94-j*.27)
 wrinkle(x*i-90-(v+119)*.38,(v+121)/15,1.8,.56)
for j in range(3):
 wrinkle(z+4+j*9-(u-158)*(.47-.38*j)+.002*(u-164)**2,(u-163)/(23-j*2),2.05,.9)
for j in range(2):
 wrinkle(z+48+j*9-.008*(u-75)**2,(u-81)/(48-j*13),1.9,.77)
for j in range(3):
 wrinkle(z-83-12*j-.003*(u-18)**2-1.8*np.sin(x/12+j*.4),(x+7*j)/(43+13*j),1.85,.72-j*.08)
wrinkle(z+161-.003*x*x,x/64,2.5,.6)
layer('762838',g(145,-92,5,5)*2.0*(x>0))
layer('ffb56d',g(144,-90,2.5,2.5)*(x>0))
put('face',Image.fromarray(base.clip(0,255).astype('uint8')),0,0,2048,768,.51,noise=2.4)
y,x=np.mgrid[-1:1:512j,-1:1:512j];r=np.hypot(x,y);a=np.arctan2(y,x)
iris=rgb('00888a')+np.clip(y,-1,1)[:,:,None]*[18,102,65]+(np.sin(73*a+r*6)+np.cos(104*a))*12 if False else rgb('008687')+y[:,:,None]*[11,111,67]+((np.sin(73*a+r*6)+np.cos(104*a))*12)[:,:,None]
for c,f in [('112638',edge((r-.879)*18)),('152035',edge((.649-r)*25)),('fffeef',edge((.166-np.hypot(x+.32,y+.42))*60)),('c7ffed',edge((.084-np.hypot(x-.39,y-.34))*80))]:iris=blend(iris,c,f)
put('iris',Image.fromarray(iris.clip(0,255).astype('uint8')),0,768,512,512,.22)
v,u=np.mgrid[0:1:512j,0:1:512j];u=u+.012*np.cos(v*5+u*7)
C=rgb('d6d3ea')-np.minimum(1,((v-.5)*1.85)**2)[:,:,None]*[85,80,68]+(np.sin(47*u)*6+np.cos(136*u)*4+np.cos(418*u+v*3)*3+np.cos(u*30)*9)[:,:,None]
put('frost',Image.fromarray(C.clip(0,255).astype('uint8')),512,768,512,512,.36,noise=2.2)
for i,(key,c) in enumerate([('suit','ef1a51'),('pants','1d2946')]):
 d=Image.new('RGB',(1024,1024),'#'+c);q=ImageDraw.Draw(d)
 for j in range(-1024,1024,8):q.line((j,0,j+1024,1024),fill='#dd1a52' if i==0 else '#253451',width=3)
 if not i:
  for x in [215,809]:
   q.rectangle((x-45,0,x+45,1024),'#780f45');q.rectangle((x-36,0,x+36,1024),'#fff3cd');q.rectangle((x-20,0,x+20,1024),'#ffae22')
  q.rectangle((505,0,519,1024),'#7f1336');q.rectangle((509,0,515,1024),'#ff9a68')
  for y in range(0,1024,17):q.rectangle((507,y,517,y+8),'#ffe5b7')
 else:
  for x in [256,768]:
   q.rectangle((x-60,0,x+60,1024),'#f03253')
   for j in range(22):
    for k in range(2):q.rectangle((x-48+k*48,j*48,x+k*48,j*48+48),fill='#ffefcf' if (j+k)%2 else '#181635')
 put(key,d,1024+i*512,768,512,512,.58,noise=4)
d=Image.new('RGB',(1024,256),'#ed1644');q=ImageDraw.Draw(d)
for i in range(16):
 for j in range(4):q.ellipse((64*i+13+j%2*32,j*64+13,64*i+38+j%2*32,j*64+38),'#fff3d2')
put('dots',d,0,1280,640,256,.52,noise=3)
d=Image.new('RGB',(384,256),'#e11948');q=ImageDraw.Draw(d)
for p in [0,192,384]:
 q.rectangle((p-13,0,p+13,256),'#ffbd26')
 q.rectangle((p-5,0,p+5,256),'#ffe584')
put('silk',d,640,1280,384,256,.43,noise=2)
d=Image.new('RGB',(1024,256),'#0a2544');q=ImageDraw.Draw(d)
for j in range(2):
 for k in range(16):q.rectangle((k*64,64+j*64,k*64+64,128+j*64),fill='#fff1c9' if (j+k)%2 else '#201d3e')
for y in [18,212]:q.rectangle((0,y,1024,y+22),'#ffb928')
put('check',d,1024,1280,1024,256,.48,noise=2)
# Fair Isle body, fine rib and striped racing trim
def wool(name,x0,y0,w,h,n,m,base,pattern):
 y,x=np.mgrid[0:h,0:w]
 u=x*n/w;v=y*m/h
 j=np.floor(v);i=np.floor(u);f=u-i-.5
 yarn=2*np.pi*(v-abs(f)*.84)
 stitch=12*np.cos(yarn)+6*np.sin(2*yarn)-6*np.sin(6.28*u)-18*(abs(f)**8)*256
 d=np.zeros((h,w,3))+rgb(base)
 if pattern:
  a=(i%10);b=(j-3)
  r=abs(a-4)+abs(b-5)
  d[np.logical_or(j==1,j==15)]=rgb('f45353')
  d[(j==2)|(j==14)|(r==4)|(r==3)]=rgb('fff1cb')
  d[(r<=1)]=rgb('ffbd3b')
  d[(((i+1)%10)==0)&(abs(b-5)==3)]=rgb('ffe6af')
  d[((j==18)|(j==20))&(i%4==j%4)]=rgb('6de4cf')
 else:
  stitch+=np.cos(u*np.pi)*18
 d+=1.3*stitch[:,:,None]
 put(name,Image.fromarray(d.clip(0,255).astype('uint8')),x0,y0,w,h,.76,noise=6)
wool('knit',1024,1536,1024,352,100,32,'008e91',True)
wool('rib',1024,1888,512,160,58,10,'00727c',False)
wool('plain',1536,1888,512,160,38,14,'039597',False)
A.save('source/Nana_Paint.png');O.save('source/Nana_ORM.png');json.dump([uv,profile],open('source/regions.json','w'))
