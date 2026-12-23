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
brow 591a24 50
rose ff3931 37
red e7281e 42
wine 811a29 52
gold ffab20 26 55
lemon ffd335 35
teal 00b4b3 34
mint 78ffe3 30
deep 13395a 38
ink 131e37 44
boot 493148 35
coral bb553c 49
tan e59162 51
nose cc6641 44
line 692229 54
lash 2e1223 44
silver d5fcfa 43
root 729db3 46
yellow ffbd08 34
gum ef5712 50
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
profile=[(-177,10,11,-75),(-171,59,56,-70),(-160,85,81,-69),(-147,99,102,-58),(-129,123,123,-43),(-109,145,136,-33),(-86,166,154,-21),(-61,179,164,-13),(-40,184,169,-6),(-15,178,166,-5),(13,178,170,-4),(48,179,166,0),(91,173,156,1),(126,151,135,3),(157,112,103,1),(179,69,62,0),(185,11,10,0)]
z,a=np.mgrid[185:-177:768j,-np.pi:np.pi:2048j]
x=np.sin(a)*np.interp(z,*np.array(profile).T[:2]);u=abs(x)
base=rgb('cf794c')+((np.cos(a)-1)*15-14*(z/190)**2)[:,:,None]
def blend(b,col,f):return b+(rgb(col)-b)*np.clip(f,0,1)[:,:,None]
def layer(col,f):
 global base
 base=blend(base,col,f*(abs(a)<1.48))
g=lambda X,Z,w,h:np.exp(-((u-X)/w)**2-((z-Z)/h)**2)
layer('d33839',g(127,-54,40,34)*.93)
layer('872942',g(76,17,65,52)*.74)
layer('af3a30',g(0,-60,49,25)*.83)
for i in range(9):
 X,Z=rand.uniform(112,150),rand.uniform(-63,-38)
 layer('7e3221',g(X,Z,rand.uniform(1,3),rand.uniform(1,3))*.59)
def edge(f):return np.clip(f*2+.45,0,1)
t=x/84
T=-86+22*t*t+6*t-3*np.cos(t*2.9)
B=T-39*(1-t*t)
inside=edge(84-u)*edge(T-z)*edge(z-B)
layer('8c232f',edge(85-u)*edge(T+2-z)*edge(z-B+4))
layer('43102c',inside)
layer('fb6770',inside*edge(-111-(x-4)**2*.003-z)*edge(z-B-3))
D=T-11*(1-abs(t)**4)-2*edge(29-u)
teeth=edge(T-z-1)*edge(z-D)*inside*edge(z-B-4)
layer('fff8df',teeth)
for tx in [-59,-34,0,34,59]:
 layer('c1866b',edge((1.5 if tx==0 else 1)-abs(x-tx)-(z-D)*.22)*teeth*.82)
def crease(a,l,w=1.6,opacity=.7):
 layer('a44537',opacity*np.exp(-((a/w)**2+l**4)))
# Smile dimples and a thumbprint of axle grease
for d in [-1,1]:
 crease(x*d-88-4*np.cos((z+62-10*d)/10),(z+62-10*d)/12,1.8)
for i in range(3):
 layer('302338',(.72-.12*i)*edge(5-i-abs(z+45+10*i-.42*(x+133)+1.2*np.sin(x*.5)))*edge(24-abs(x+132+i*4)))
put('face',Image.fromarray(base.clip(0,255).astype('uint8')),0,0,2048,768,.52,noise=2.7)
y,x=np.mgrid[-1:1:512j,-1:1:512j];r=np.hypot(x,y);a=np.arctan2(y,x)
iris=rgb('057676')+y[:,:,None]*[44,115,86]+((np.sin(73*a+r*6)+np.cos(104*a))*12)[:,:,None]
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
tile('hair','ec3e18',512,768,512,512,.43,3,True)
tile('pants','21294b',1024,1536,512,512,.52)
tile('suit','2d4881',1536,1536,512,512,.37)
# Patinated copper with warm hammer marks, recess shading, and rubbed edges
for i,(k,col) in enumerate([('copper','df6317'),('enamel','5579a0')]):
 v,u=np.mgrid[0:1:512j,0:1:512j]
 h=7*np.sin(26*u+2*v)+5*np.cos(22*v+np.sin(61*u))+2*np.sin(u*208+124*v)
 for j in [12,32,128]:
  noise=rng.normal(0,1,(j,j)).astype('float32')
  h+=np.array(Image.fromarray(noise).resize((512,512),Image.Resampling.BICUBIC))*3
 c=rgb(col)+(h-36*v**5-22*(1-v)**3)[:,:,None]
 d=Image.fromarray(c.clip(0,255).astype('uint8'));q=ImageDraw.Draw(d)
 for j in range(640):
  a=rand.randrange(512);b=rand.randrange(512);l=rand.randrange(1,8)
  q.line((a,b,a+l,b-l*.4),rand.choice(['#ecaf58','#ae4a1a'] if not i else ['#26bfba','#09626d']),1)
 put(k,d,1024+i*512,768,512,512,.32,.53 if not i else .13,noise=3)
# Recessed blue safety glass with broad diagonal reflections
y,x=np.mgrid[-1:1:256j,-1:1:256j];r=np.hypot(x,y)
a=rgb('15ddec')+np.minimum(0,-y)[:,:,None]*[8,144,68]-np.maximum(0,r-.64)[:,:,None]*[60,136,94]
a=blend(a,'fafed6',edge(.02-abs(r-.89))*1.23)
for w,o in [(.14,-.48),(.044,-.19),(.04,.73)]:a=blend(a,'ebffff',np.clip((w-abs(x+.52*y-o))*120,0,1)*.75)
put('glass',Image.fromarray(a.clip(0,255).astype('uint8')),768,1280,256,256,.19,.32)
d=Image.new('RGB',(1024,256),'#192239');q=ImageDraw.Draw(d)
for j in range(-2,18):
 a=j*64;q.polygon([(a,39),(a+33,39),(a+113,217),(a+80,217)],'#ffc120')
for y in [10,232]:q.rectangle((0,y,1024,y+14),'#ffa328')
put('caution',d,0,1280,768,256,.44,noise=4)
# Reinforced silver tape and the fluorescent warning stripe on its reverse
v,u=np.mgrid[0:1:256j,0:1:1024j]
for i,key in enumerate(['tape','stripe']):
 c=rgb('b2c9da' if not i else 'ffbd03')+(6*np.sin(268*v)+5*np.sin(671*u)-15*np.cos(7*v)+6*np.sin(14*u))[:,:,None]
 if i:c=blend(c,'1e1930',((u*6+v*.68)%1<.34)*1.)
 c=blend(c,'fff692' if i else 'eefbff',((v<.075)|(v>.925))*.87)
 put(key,Image.fromarray(c.clip(0,255).astype('uint8')),1024+i*512,1280,512,256,.33,.18 if i else .5,noise=4)
A.save('source/Torque_Paint.png');O.save('source/Torque_ORM.png');json.dump([uv,profile],open('source/regions.json','w'))
