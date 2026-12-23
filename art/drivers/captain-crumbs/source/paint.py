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
ink 111729 29
navy 112943 40
blue 11517b 46
sky 489db7 46
gold ffb329 29 57
light ffe682 31 23
bronze ba5116 36 44
lemon ffd442 40
orange f69321 40
red e72536 42
wine 96182d 53
black 331628 43
gum bd3825 47
slate 404e6b 50
snow f6fbff 51
shadow b0c5da 53
pearl f7f4e8 43
teal 11beb0 36
mint 66f3dd 35
bread ffb436 57
spot ff5822 45
silver d6e4ef 49
ocean 066b83 43
dark 263859 42
cocoa 803326 47
yellow ffe74d 35
salmon ff735a 46
ivory fff8dd 47
charcoal 222639 41'''
for i,line in enumerate(colors.splitlines()):
 k,c,r,*m=line.split();put(k,c,(i%8)*96,1664+i//8*96,96,96,int(r)/100,int(m[0])/100 if m else 0,1.7)
def blend(b,col,f):return b+(rgb(col)-b)*np.clip(f,0,1)[:,:,None]
def img(a):return Image.fromarray(a.clip(0,255).astype('uint8'))
profile=[(-162,10,10,20),(-152,81,68,13),(-131,136,107,10),(-109,175,133,4),(-86,202,148,2),(-60,217,155,3),(-36,219,158,3),(-11,211,159,3),(22,201,155,5),(58,195,144,8),(92,179,132,9),(125,150,110,11),(153,86,70,13),(166,8,8,13)]
z,a=np.mgrid[166:-162:648j,-np.pi:np.pi:1800j]
x=np.abs(np.sin(a))*np.interp(z,*np.array(profile).T[:2])
g=lambda X,Z,w,h:np.exp(-((x-X)/w)**2-((z-Z)/h)**2)
b=rgb('fffdf5')+np.stack([np.cos(a)*12-18,np.cos(a)*8-10,-np.cos(a)*4+5],-1)
b=blend(b,'8dadd7',.64*(abs(z)/158)**4)
b=blend(b,'ed7451',g(148,-54,63,35)*.85*(abs(a)<1.55))
b=blend(b,'a28b98',g(85,22,83,72)*.68*(abs(a)<1.45))
b=blend(b,'ec7737',g(0,-63,106,58)*.45*(abs(a)<1.45))
for X0,Z0,s in [(130,-52,4),(149,-41,5),(168,-47,3),(157,-57,3)]:
 b=blend(b,'bf5333',.84*g(X0,Z0,s*1.2,s)**.6*(abs(a)<1.5))
put('face',img(b),0,0,1536,640,.53,0,1.9)
y,x=np.mgrid[-1:1:512j,-1:1:512j];r=np.hypot(y,x);a=np.arctan2(y,x)
b=blend(rgb('0b233b'),'10b8b7',.56+.55*y)
b=blend(b,'a4ffdd',(.7*y+.2)*np.exp(-((r-.72)/.13)**2)*(.7+.2*np.sin(a*28)+.1*np.cos(a*47)))
b=blend(b,'101725',(r-.85)*11);b=blend(b,'091123',(.63-r)*70)
b=blend(b,'708b9a',.32*np.clip((-y-.12)*4,0,1))
for u,v,s in [(-.31,-.41,.196),(.35,.35,.085)]:
 b=blend(b,'ffffff',60*(s-np.hypot(x-u,y-v)))
put('iris',img(b),1536,0,512,512,.2)
def grad(k,x,y,w,h,c1,c2,r=.49,cloth=0):
 v,u=np.mgrid[0:1:complex(h),0:1:complex(w)]
 b=blend(rgb(c1),c2,v**1.5)
 b+=((.62+.38*np.cos(2*math.pi*u))*6-5+cloth*(np.sin((u*w+v*h)*1.6)+np.cos((u*w-v*h)*1.4)))[:,:,None]
 put(k,img(b),x,y,w,h,r,0,2.5)
grad('breast',0,640,1024,512,'fffdf2','a6bdd1')
grad('crown',0,1152,1024,336,'fffbea','cdd9e6',.54,2.4)
grad('band',0,1488,1024,176,'0e4262','101f3a',.48,2.8)
grad('mantle',1024,640,256,512,'516480','b3ccde')
grad('pinion',1280,640,256,512,'0a142a','435775')
grad('tuft',1536,512,256,640,'e4ebfc','ffffff')
grad('boot',1792,512,256,640,'ffcd33','f57716',.41)
grad('silk',1024,1152,512,320,'fe4140','dc002d',.46,2)
grad('naval',1536,1152,512,320,'136184','112541',.52,2)
grad('bill',1024,1472,1024,192,'ffe641','ff9522',.4)
grad('fry',768,1664,256,384,'ffde58','db7721',.5,2)
v,u=np.mgrid[0:1:384j,0:1:1024j]
b=blend(rgb('ff4125'),'c5002c',v*.6+u*.2)
b=blend(b,'fff4d3',np.abs(u-.24*v-.19)<.105)
b=blend(b,'ffc32d',(np.minimum(v,1-v)<.058)|(u<.07))
b=blend(b,'fff7dc',(np.minimum(v,1-v)<.021))
b+=((np.sin(2*v*384+u*2048)+np.sin(2*v*384-u*2048))*3)[:,:,None]
put('flag',img(b),1024,1664,1024,384,.55,0,4)
A.save('source/Captain_Paint.png');O.save('source/Captain_ORM.png')
json.dump((uv,profile),open('source/regions.json','w'))
