from PIL import Image,ImageDraw,ImageFont,ImageOps
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
import numpy as np,random,math
from math import *
random.seed(27)
rng=np.random.default_rng(81)
font=face
bold='Archivo Black'; narrow='Barlow Condensed'
ink='#102337'; vanilla='#fff1ce'; aqua='#00bdb9'; teal='#00858c'; fire='#fa5123'; gold='#ffb818'
def tile(size,c):
 global I,D
 I=Image.new('RGB',size,c);D=ImageDraw.Draw(I)
def noise(w,h,f):
 return np.array(Image.fromarray(rng.standard_normal((max(2,h//f),max(2,w//f))).astype('float32')).resize((w,h),Image.Resampling.BICUBIC))
def save(name,n=1,dirt=0,wear=0):
 w,h=I.size
 a=np.array(I,dtype='float32'); y,x=np.mgrid[:h,:w].astype('float32');y/=h;x/=w
 coarse=noise(w,h,38); fine=noise(w,h,1);med=noise(w,h,5)
 a+=(n*(fine*4+med*2+coarse*2+noise(w,h,97)*3))[:,:,None]
 if dirt:
  m=(np.clip(y-.38,0,1)**2*1.35)*(noise(w,h,12)*.26+fine*.15+coarse*.23+.41)
  m+=np.clip(med+fine*.46+coarse*.55-1.65,0,1)*(y**2)*.8
  a+=(np.array([203,151,92])-a)*np.clip(m*dirt,0,.92)[:,:,None]
 if wear:
  m=np.clip(noise(w,h,2)+.5*coarse+fine*.45+med*.65-3.15,0,1)*wear
  a+=(np.array([255,232,187])-a)*m[:,:,None]
 Image.fromarray(np.clip(a,0,255).astype('uint8')).save('maps/'+name+'.png')
def word(p,t,f,sz,c,**kw):D.text((p[0],p[1]-(sz*.1 if f==narrow else 0)),t,font=font(f,sz),anchor='mm',fill=c,**kw)
def circle(x,y,r,c):D.ellipse((x-r,y-r,x+r,y+r),fill=c)
def slash(box,t,sz,c,stroke=0,bg=ink):
 x,y,w,h=box
 k=Image.new('L',(sz*3,sz*2));dr=ImageDraw.Draw(k);dr.text((sz*1.5,sz),t,font=font(bold,sz),anchor='mm',fill=255,stroke_width=stroke)
 k=k.transform(k.size,Image.Transform.AFFINE,(1,.24,-.24*sz,0,1,0),Image.Resampling.BICUBIC)
 k=k.crop(k.getbbox()).resize((w,h),Image.Resampling.LANCZOS)
 I.paste(c,(x,y,x+w,y+h),k)
def gradient(stops):
 for j in range(I.height):
  t=j/I.height
  for (t0,c0),(t1,c1) in zip(stops,stops[1:]):
   if t0<=t<=t1:
    D.line((0,j,I.width,j),tuple(round(a+(b-a)*(t-t0)/(t1-t0)) for a,b in zip(c0,c1)))
def emblem(x,y,r):
 circle(x,y,r,ink);circle(x,y,.9*r,vanilla);circle(x,y,.8*r,fire)
 for j in range(3):
  q=y+r*(.0+.16*j)
  D.line((x-.78*r,q,x+.78*r,q),vanilla,round(.06*r))
 def wave(pts,c):
  D.polygon([(x+a*r,y+b*r) for a,b in pts],fill=c)
 wave([(-.83,.2),(-.35,.12),(.05,-.26),(.3,-.35),(.55,-.32),(.7,-.15),(.44,-.19),(.28,-.06),(.27,.11),(.43,.26),(.8,.24),(.55,.62),(.2,.83),(-.24,.8),(-.66,.57)],vanilla)
 wave([(-.76,.32),(-.33,.23),(.06,-.13),(.27,-.2),(.13,.02),(.19,.24),(.39,.39),(.67,.4),(.38,.7),(.03,.8),(-.41,.68)],teal)
 wave([(-.65,.45),(-.33,.4),(-.07,.25),(.08,.46),(.44,.55),(.13,.76),(-.28,.72)],ink)
tile((1024,1024),gold)
gradient([(0,(255,197,5)),(.46,(255,166,0)),(.85,(255,93,9)),(1,(233,54,12))])
for a,b,c in [(351,673,fire),(362,662,vanilla),(379,645,ink),(393,631,teal),(408,616,aqua),(502,522,vanilla)]:
 D.polygon([(a,0),(b,0),(b-23,1024),(a+23,1024)],c)
circle(512,580,184,ink);circle(512,580,174,vanilla)
slash((367,487,290,180),'05',248,ink)
word((512,706),'SUNSKIPPER',narrow,40,teal)
save('bonnet',.83,0,.6)
tile((1536,896),aqua)
gradient([(0,(8,211,187)),(.65,(0,175,173)),(1,(0,101,122))])
for shift,c in [(0,teal),(-18,vanilla),(-68,fire),(-89,gold)]:
 pts=[(i,245+shift+55*sin(i*.0043)-.00028*(i-650)**2) for i in range(0,1540,4)]
 D.polygon(pts+[(1536,-500),(0,-500)],c)
for dy,c in [(0,vanilla),(29,teal),(44,ink)]:
 pts=[(i,dy+640-240*(i/1536)**3+40*sin(i*.004)) for i in range(0,1540,4)]
 D.polygon(pts+[(1536,896),(0,896)],c)
for p in [(1030,580,1500,316,1420,430),(1140,520,1450,244,1390,398),(1150,476,1360,229,1290,418)]:
 D.polygon(p,vanilla)
circle(760,439,262,ink);circle(760,439,249,vanilla)
slash((549,298,422,273),'05',360,ink)
word((745,616),'SUNSKIPPER',narrow,55,teal)
for i,c in enumerate([ink,fire,vanilla]):
 D.polygon([(220,360+i*74),(480,360+i*74),(455,424+i*74),(195,424+i*74)],c)
 word((340,394+74*i),['O C E A N','RADIALS','SALT  CO.'][i],narrow,49,[vanilla,vanilla,ink][i])
save('flanks',1,1,.8)
tile((1024,1024),gold)
gradient([(0,(255,200,10)),(.37,(255,174,0)),(.75,(252,86,0)),(1,(235,49,9))])
save('mango',1.31,.41,1.1)
for name,color in [('rubber',(43,47,54)),('tube',(28,43,55)),('alloy',(170,180,182)),('seat',(26,47,61)),('carib',(0,170,163)),('harness',(240,68,19)),('sand',(227,188,140))]:
 tile((512,512),color)
 if name in ['seat','harness']:
  for j in range(0,512,4):
   D.line((0,j,512,j),tuple(a+10 for a in color))
   D.line((j,0,j,512),tuple(int(a*.72) for a in color))
 if name=='alloy':
  for j in range(512):
   D.line((0,j,512,j),tuple(a+random.randint(-8,7) for a in color))
 if name=='rubber':
  for j in range(900):
   x,y=random.randrange(512),random.randrange(512)
   D.line((x,y,x+random.randrange(1,11),y+random.randrange(-4,5)),random.choice(['#525451','#343537','#1c1d22']))
 save(name,1.23 if name in ['rubber','sand'] else .9,0,.16 if name=='rubber' else .07)
tile((1536,1536),(39,43,50))
def arc(t,ang,delta,r,sz,c,face=bold):
 for i,ch in enumerate(t):
  v=ang+(i-(len(t)-1)/2)*delta; a=radians(v)
  tmp=Image.new('L',(200,200))
  ImageDraw.Draw(tmp).text((100,100),ch,font=font(face,sz),anchor='mm',fill=255)
  tmp=tmp.rotate(-v if delta>0 else 180-v,Image.Resampling.BICUBIC)
  I.paste(c,(round(668+r*sin(a)),round(668-r*cos(a))),tmp)
for i in range(92):
 a=2*pi*i/92
 for r1,r2 in [(445,482),(596,644)]:
  D.line((768+r1*sin(a),768+r1*cos(a),768+r2*sin(a+.025),768+r2*cos(a+.025)),(55,57,61),6)
for a in [0,180]:
 arc('SAND    CAT',a,7.7,538,89,'#c5bda4')
 arc('ALL   TERRAIN',a+90,4.55,542,53,'#928c7f',narrow)
 for b in [-55,55]:
  arc('///',a+b,3.2,538,76,'#f9ae36')
save('tyre',1.3,0,.28)
tile((1024,448),vanilla)
D.rounded_rectangle((10,10,1013,437),40,outline=ink,width=18)
D.rounded_rectangle((36,32,988,146),22,fill=aqua)
word((512,92),'P A C I F I C    •    0 5',bold,63,ink)
word((512,270),'SPLASH',bold,198,ink)
save('plate',1,.27,.6)
tile((1024,512),gold)
for j in range(8):
 for i in range(5):
  D.rectangle((i*64,j*64,i*64+64,j*64+64),ink if (i+j)%2 else vanilla)
emblem(566,255,215)
save('flag',1,0,.3)
tile((512,512),ink);emblem(256,256,252);save('logo')
tile((512,512),ink)
for i in range(43):
 a=radians(-130+i*6.2)
 D.line([256+v*r for r in (165 if i%3==0 else 187,211) for v in (sin(a),-cos(a))],fire if i>33 else vanilla,6)
D.line((256,256,130,132),fire,11);circle(256,256,27,vanilla)
word((256,380),'RPM',bold,42,vanilla);save('gauge')
