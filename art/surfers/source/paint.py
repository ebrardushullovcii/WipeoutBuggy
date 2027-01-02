from PIL import Image,ImageDraw,ImageFont,ImageFilter
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
import numpy as np, random, os
from math import *
os.chdir(os.path.dirname(os.path.abspath(__file__)))
random.seed(42); np.random.seed(42)
navy='#102437';sea='#01bfbe';ivory='#fff3d6';red='#f74230';yellow='#ffbd19'
def color(c):return np.array(bytes.fromhex(c.strip('#')).hex() and list(bytes.fromhex(c.strip('#'))))
def init(w,h,c,c2=None):
 global im,d,Y,X
 X,Y=np.meshgrid(np.linspace(0,1,w,dtype=np.float32),np.linspace(0,1,h,dtype=np.float32))
 im=Image.fromarray(np.uint8(np.tile(color(c),(h,w,1)) if not c2 else color(c)*(1-Y[:,:,None])+color(c2)*Y[:,:,None]))
 d=ImageDraw.Draw(im)
def save(name,tex=1,wear=0):
 w,h=im.size
 def noise(k):
  return np.asarray(Image.fromarray(np.random.randn(max(2,h//k),max(2,w//k)).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
 a=np.array(im).astype('f');g=noise(1)*2.9+noise(4)*1.6+noise(18)*2.4+noise(49)*2.5
 if wear:
  for i in range(w*h//180):
   x=random.randrange(w);y=random.randrange(h);r=random.random()**6*11;u=random.uniform(-pi,pi)
   d.line((x,y,x+sin(u)*r,y+cos(u)*r),random.choice([ivory,navy,'#ffda82']),random.choice([1,1,2]))
  a=a*.7+np.array(im)*.3;g+=np.maximum(0,noise(17)+noise(121)+noise(1)*.6-1.3)*wear
 if tex==2:g+=np.sin(2.9*np.arange(h)[:,None]+np.arange(w)[None,:]*1.5)*4
 Image.fromarray(np.uint8(np.clip(a+g[:,:,None]*tex,0,255))).save('maps/'+name+'.png')
def oval(x,y,a,b,c):d.ellipse((x-a,y-b,x+a,y+b),c)
def poly(points,c):d.polygon(points,c)
def curve(p,n=40):
 return [tuple(sum(comb(len(p)-1,j)*t**j*(1-t)**(len(p)-1-j)*v for j,v in enumerate(q)) for q in zip(*p)) for t in np.linspace(0,1,n)]
def text(x,y,size,string,c,style='Archivo Black'):
 d.text((x,y),string,fill=c,font=face(style,size),anchor='mm')
def bolt(x,y,r,c):
 poly([(x+r*u,y+r*v) for u,v in [(-.1,-.9),(.65,-.9),(.12,-.18),(.64,-.18),(-.48,1.04),(-.17,.14),(-.63,.14)]],c)
def bloom(x,y,r,c,f):
 for i in range(5):
  t=i*1.257+x
  p=curve([(0,0),(-.66,.65),(-.38,1.05),(.12,.96),(.95,.87),(0,0)])
  poly([(x+r*(u*cos(t)-v*sin(t)),y+r*(u*sin(t)+v*cos(t))) for u,v in p],c)
 oval(x,y,.11*r,.11*r,f)
init(640,2048,'#ffcf28','#f4341e')
for x,w,c in [(320,98,navy),(320,90,ivory),(320,77,sea),(320,9,ivory),(320,4,navy)]:
 d.rectangle((x-w,0,x+w,2048),c)
for y,h,c in [(1188,340,navy),(1200,350,ivory),(1220,325,sea),(1280,74,navy),(1390,22,ivory),(1470,16,ivory),(1590,20,navy)]:
 poly([(0,y+320),(640,y),(640,y+h),(0,y+320+h)],c)
for r,c in [(232,navy),(220,ivory),(197,navy),(182,red)]:oval(320,617,r,r,c)
for j in range(4):
 dx=sqrt(180**2-(j*28+10)**2)
 d.rectangle((320-dx,607-j*28,320+dx,611-j*28),'#ff9540')
# breaking wave
for i,c in [(0,ivory),(24,navy),(44,sea)]:
 poly(curve([(112+i*.6,626+i),(342,650+i),(358,353+i),(498-i,586+i)])+curve([(498-i,586+i),(374,510+i),(335,725),(501-i,670)])+curve([(501-i,670),(435,844-i),(150+i,855-i),(112+i*.6,626+i)]),c)
bolt(292,660,97,ivory)
for x,y,r in [(161,540,17),(218,508,10),(448,634,18)]:oval(x,y,r,r,ivory)
text(320,1014,98,'RIPTIDE',navy,'Anton');text(320,1095,38,'S U R F   C O.',ivory)
for j in range(11):bloom(random.randrange(640),random.randrange(1630,2010),random.randrange(21,77),'#b83428',yellow)
for i in range(148):
 x=random.randrange(640);y=random.randrange(2048);dx=random.uniform(-90,90);dy=random.uniform(10,155)
 d.line((x,y,x+dx,y+dy),'#ffebbb' if i%4 else '#ae623e',1)
save('deck',1,18)
for b in [0,1]:
 init(1024,512,'#133853' if b else '#038ca1','#071c30' if b else '#074664')
 for i in range(9):
  for j in range(4):
   x=i*125+60*(j%2);y=j*135+random.randrange(-23,23)
   bloom(x,y,random.randint(40,83),random.choice(['#224760','#076775'] if b else ['#11c3bb','#098ea1','#06b2ba']),ivory)
 for y,h,c in [(428,9,ivory),(447,33,red if b else yellow),(485,30,navy)]:d.rectangle((0,y,1024,y+h),c)
 for j in range(0,1024,12):d.line((j,496,j+6,496),'#97d1bb',2)
 save('short'+str(b),2)
 init(2048,1024,'#91402b' if b else '#e37b37','#b55132' if b else '#fc9953')
 a=np.array(im).astype('f')
 for u,v,r,s,col,op in [(.5,.47,.16,.52,'#d87444' if b else '#ffba73',.88),(.5,.85,.11,.18,'#c86144' if b else '#ffac68',.55)]+[(.5+i*.118,.596,.039,.078,'#ed4b3e' if b else '#ff5342',.65) for i in [-1,1]]+[(.5+i*.069,.42,.056,.077,'#612319' if b else '#c65d29',.5) for i in [-1,1]]:
  k=op*np.exp(-((X-u)/r)**2-((Y-v)/s)**2)[:,:,None];a=a*(1-k)+color(col)*k
 im=Image.fromarray(np.uint8(a));d=ImageDraw.Draw(im)
 # asymmetrical grin
 def smile(top,btm,col):
  p=curve(top)+curve(btm[::-1]);poly([(1024+x, y) for x,y in p],col)
 if not b:
  smile([(-221,616),(-103,661),(110,664),(192,580)],[(-221,616),(-130,887),(144,911),(192,580)],'#b44126')
  smile([(-216,618),(-98,651),(123,657),(188,585)],[(-216,618),(-130,861),(146,897),(188,585)],'#431424')
  smile([(-139,739),(-72,706),(14,752),(33,757)],[(-139,739),(-99,778),(-9,796),(33,782)],'#ff6569')
  smile([(-195,628),(-110,653),(129,663),(181,592)],[(-195,628),(-127,718),(133,717),(181,592)],'#fff9e6')
  poly([(1020,696),(1028,663),(1037,696)],'#6f251c')
  for i in [-1,1]:
   for j in range(13):
    x=random.randint(185,302);y=random.randint(531,596);r=random.randrange(3,8)
    oval(1024+i*x,y,r,r,'#be5732')
 else:
  smile([(-225,654),(-135,539),(170,571),(249,597)],[(-225,654),(-32,837),(169,825),(249,597)],'#481821')
  smile([(-205,654),(-104,560),(167,571),(240,602)],[(-205,654),(-20,795),(182,791),(240,602)],'#fff4d6')
  d.line(curve([(837,669),(940,702),(1164,689),(1259,620)]),'#b77856',6)
  for i in range(-2,3):d.line((1010+i*73,689-i*7-i*i*5,1015+i*73,710-i*7-i*i*5),'#cc996f',4)
  for i in range(310):
   x=random.randint(-400,400);y=random.randint(646,962)
   if y>805-(x/35)**2*1.35:oval(1024+x,y,3,5,'#853926')
 save('face'+str(b),.77)
init(1536,768,'#fa4319','#a80c20')
for x in [0,768,1536]:
 for i in [-1,1]:
  for y in [421,470,519]:
   poly([(x+i*u,y+v) for u,v in [(155,0),(332,-80),(332,-52),(155,28)]],'#791f27')
 for r,c in [(163,'#901526'),(151,ivory),(138,navy)]:oval(x,433,r,r,c)
 for i in [-1,1]:
  poly([(x+i*u,420+v) for u,v in [(32,40),(54,-65),(66,-14),(117,-42),(85,32)]],sea)
 bolt(x,425,124,yellow)
 text(x,615,27,'B R E A K E R',ivory)
save('jersey',2,8)
init(512,512,'#051324','#20e3c8')
for i in range(160):
 t=random.random()*tau;r=random.uniform(160,238)
 d.line((256+110*cos(t),256+110*sin(t),256+r*cos(t),256+r*sin(t)),random.choice(['#008578','#0c484c']),3)
oval(256,241,159,173,'#0f0a1c');oval(165,135,61,61,'white');oval(331,345,24,24,'#c4f7fd')
save('eye',.3)
init(512,512,'#cd580f','#ffe061')
for i in range(96):
 x=random.randrange(512)
 d.line(curve([(x,0),(x+14,168),(x-21,287),(x,512)]),random.choice(['#ffb12e','#ffcf52','#f9a019']),random.randrange(1,4))
save('gold',1)
init(512,512,'#180f21','#532739');save('black',1)
init(512,512,'#e53024','#ba0c23')
for y in [50,410]:d.rectangle((0,y,512,y+48),ivory)
save('band',2)
init(1024,1024,'#c7633c','#ad482b')
for j in range(450):
 x=random.randrange(1024);y=random.randrange(1024)
 r=random.randint(1,4);oval(x,y,r,r,random.choice(['#da7347','#ad4a30','#db7349']))
ink='#462535'
for x in [260,764]:
 for r,c in [(139,ink),(117,'#c05a38'),(101,ink)]:oval(x,339,r,r,c)
 poly(curve([(x-96,345),(x+11,344),(x-3,211),(x+88,324)])+curve([(x+88,324),(x+6,262),(x+33,395),(x+91,359)])+curve([(x+91,359),(x+31,471),(x-79,422),(x-96,345)]),'#d76b3f')
 for i in range(16):
  t=tau*i/16
  poly([(x+r*sin(t+u),339+r*cos(t+u)) for r,u in [(146,-.162),(186,0),(146,.165)]],ink)
for y,h in [(544,11),(571,48),(633,12)]:
 d.rectangle((0,y,1024,y+h),ink)
for i in range(24):
 x=i*43
 poly([(x,578),(x+37,578),(x+18,607)],'#d96939')
save('tatau',1)
for b in [0,1]:
 init(768,512,'#bf5c3b' if b else '#fb9858','#c5633f' if b else '#ffab68')
 a=np.array(im).astype('f')
 for u,v,r,s,col,op in [(.5,.51,.72,.106,'#ae3826' if b else '#e76542',.39),(.39,.071,.31,.14,'#a23629' if b else '#e96940',.32),(.5,.89,.4,.131,'#d47642' if b else '#ffbd78',.43)]:
  k=op*np.exp(-((X-u)/r)**2-((Y-v)/s)**2)[:,:,None];a=a*(1-k)+color(col)*k
 im=Image.fromarray(np.uint8(a));d=ImageDraw.Draw(im)
 for j in range(173):
  x=random.randrange(768);y=random.randrange(512)
  r=random.choice([1,1,1,2,2,3]);oval(x,y,r,r,random.choice(['#dd7b46','#a64d38','#b85637'] if b else ['#ffaa60','#d67f42','#f7904a']))
 save('skin'+str(b),.94)
# his corrected mouth: lower, with clear skin under the nose. ../crowd/source/mouth.py replays this script in another folder, where this step does nothing
if os.path.exists('../crowd/source/maps/surfer-face.png'):
 import shutil;shutil.copyfile('../crowd/source/maps/surfer-face.png','maps/face0.png')
