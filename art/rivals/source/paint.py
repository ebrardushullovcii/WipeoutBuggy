from colors import *
from PIL import Image,ImageDraw,ImageFont
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
import numpy as np,random,os
from math import *
os.makedirs('source/maps',exist_ok=True)
random.seed(998); rnd=np.random.default_rng(7)
def mix(a,b,t):return '#'+bytes(round(u*(1-t)+v*t) for u,v in zip(bytes.fromhex(a[-6:]),bytes.fromhex(b[-6:]))).hex()
def start(a,b=None):
 global pic,d
 pic=Image.new('RGB',(1024,512),a);d=ImageDraw.Draw(pic)
 if b:
  for i in range(512):d.line((0,i,1024,i),mix(a,b,i/511))
def stamp(n,rough=.45,metal=0,img=None,noise=4):
 x,y,w,h=rects[n];pad=6
 im=(img if img is not None else pic).convert('RGB').resize((w-2*pad,h-2*pad),Image.Resampling.LANCZOS)
 a=np.asarray(im).astype(float)
 def field(k):return np.asarray(Image.fromarray(rnd.normal(0,1,(max(1,h//k),max(1,w//k))).astype('f')).resize(im.size,Image.Resampling.BICUBIC))
 a+=noise*(field(1)+field(9)*.65+field(45)*.62)[:,:,None]
 a=np.pad(a,((pad,pad),(pad,pad),(0,0)),mode='edge')
 atlas.paste(Image.fromarray(np.uint8(a.clip(0,255))),(x,y));orm.paste((255,round(rough*255),round(metal*255)),(x,y,x+w,y+h))
def txt(x,y,size,label,c,font='Archivo Black'):
 d.text((x,y),label,c,font=face(font,size),anchor='mm')
def ell(x,y,a,b,c):d.ellipse((x-a,y-b,x+a,y+b),c)
def curve(*p):
 return [tuple(sum(comb(len(p)-1,j)*t**j*(1-t)**(len(p)-1-j)*v for j,v in enumerate(q)) for q in zip(*p)) for t in np.linspace(0,1,64)]
def flower(x,y,r,c):
 for i in range(5):
  t=i*tau/5+x
  d.polygon([(x+r*(a*cos(t)-b*sin(t)),y+r*(b*cos(t)+a*sin(t))) for a,b in curve((0,0),(-.9,.92),(.2,1.1),(.88,.77),(0,0))],c)
 ell(x,y,r*.12,r*.12,W)
N='#0a1c34';W='#fff1cc';Y='#ffbb15'
for K,team in enumerate(teams):
 for row in team:
  name,num,A,B,C,H,G,S,D,P=row
  A,B,C,H,G,S,D,P=['#'+x for x in row[2:]]
  atlas=Image.new('RGB',(2048,1216),N);orm=Image.new('RGB',atlas.size,(255,133,0))
  for n,(col,r,m) in swatches(row).items():
   start('#'+col);stamp(n,r,m,noise=3 if n not in ('white','ice') else 1)
  start(mix(S,D,.21),S)
  for _ in range(230):ell(random.randrange(1024),random.randrange(512),2,2,mix(S,D,.28))
  stamp('skin',.54)
  start(mix(S,D,.48),mix(S,D,.25))
  for j in range(160,0,-1):
   ell(512,264,j*1.62,j*2.1,mix(S,D,.38*(j/160)**2))
  for i in [-1,1]:
   for j in range(58,0,-1):ell(512+i*115,296,j*.85,j,mix(S,P,1-j/66))
   for j in range(12):ell(512+i*random.randrange(95,151),random.randrange(264,303),random.randint(1,3),2,D)
  def mouth(p,q,col):
   d.polygon([(512+x,y) for x,y in curve(*p)+curve(*q)[::-1]],col)
  if K==0:
   # keep clear skin between nose and mouth; touching the nose made the teeth read as a moustache
   mouth([(-78,370),(4,396),(58,366),(100,336)],[(-78,370),(-16,470),(78,440),(100,336)],'#ab2434')
   mouth([(-68,376),(8,399),(62,369),(91,345)],[(-68,376),(0,446),(64,424),(91,345)],'#481522')
   mouth([(-60,380),(10,401),(62,372),(88,349)],[(-60,380),(-14,420),(62,400),(88,349)],'#fffae6')
   ell(383,307,4,4,'#56232c')
  else:
   # a normal easy smile in lip tones, well below the nose. No white band around the mouth.
   lip=mix(D,P,.35)
   mouth([(-90,366),(-36,390),(48,386),(94,352)],[(-90,366),(-46,466),(66,456),(94,352)],lip)
   mouth([(-78,374),(-34,397),(46,392),(82,361)],[(-78,374),(-40,452),(58,443),(82,361)],'#3d1121')
   mouth([(-68,381),(-32,399),(44,394),(74,368)],[(-68,381),(-32,418),(46,412),(74,368)],'#fff3d6')
   mouth([(-34,431),(-12,417),(24,415),(42,425)],[(-34,431),(-14,443),(26,441),(42,425)],'#e0525c')
   for _ in range(270):
    x=random.randrange(-175,175);y=random.randrange(333,485)
    if y>420-x*x*.003 and not(K==1 and abs(x)<92 and y<452):ell(x+512,y,1.45,2.3,mix(D,N,.46))
  stamp('face',.5,noise=2.5)
  start(mix(H,N,.19),mix(H,G,.4))
  for i in range(84):
   x=random.randrange(1024);d.line(curve((x,0),(x-25,182),(x+40,355),(x,512)),mix(H,G,random.random()*.53),3)
  stamp('hair',.39)
  stamp('iris',.22,img=Image.open('../surfers/source/maps/eye.png'),noise=0)
  start(B,mix(B,N,.6))
  for i in range(9):
   for j in range(4):flower(122*i+60*(j%2),25+126*j,random.randint(50,78),mix(B,C,.25+.25*random.random()))
  for y,h,c in [(428,9,W),(449,34,A),(486,28,N)]:d.rectangle((0,y,1024,y+h),c)
  stamp('short',.64,noise=6)
  start(A,mix(A,N,.28))
  if K==2:
   for i in range(5):d.rectangle((0,20+i*110,1024,75+i*110),W)
  else:
   for i in range(-1,3):
    x=i*512
    for t,c in [(80,B),(15,W),(0,C),(-35,A)]:d.polygon([(x-256,100+t),(x,281+t),(x+256,100+t),(x+256,-190),(x-256,-190)],c)
  for x in (0,512,1024):
   for r,c in [(106,N),(98,W),(88,B if K!=2 else A)]:ell(x,256,r,r,c)
   txt(x,244,103,num,W,'Anton')
  stamp('shirt',.59,noise=6)
  for n,base,txtcol in [('badge',A,W),('plate',W,N)]:
   start(base)
   for r,c in [(252,N),(235,W),(221,N),(211,base)]:ell(512,256,r*2,r,c)
   temp=pic.resize((512,512));pic=temp;d=ImageDraw.Draw(pic)
   txt(256,227,266,num,txtcol,'Anton');txt(256,384,34,['R I P','F L Y','T U G'][K],txtcol);stamp(n,.32)
  start(mix(A,W,.21),mix(A,N,.29))
  if K==0:
   for h,c in [(113,N),(102,W),(78,B),(9,C)]:d.rectangle((0,256-h,1024,256+h),c)
   for x in (70,185,300):
    for a,c in [(0,W),(18,B)]:d.polygon([(x+a,0),(x+90+a,0),(x+241+a,256),(x+90+a,512),(x+a,512),(x+145+a,256)],c)
  elif K==1:
   for i in range(12):
    for j in range(3):flower(i*97+43*(j%2),158*j+75,random.randrange(32,68),mix(A,W,.46))
  else:
   for s in [-1,1]:
    def p(x,y):return (512+s*x,y)
    d.polygon([p(0,190),p(214,180),p(305,107),p(240,345),p(111,395),p(0,407)],N)
    for j in range(6):
     x=j*47;y=189-58*(j/5)**4
     d.polygon([p(x,y),p(x+46,y-6),p(x+26,y+114-j*8)],W)
     if j<5:
      y=406-86*(j/5)**2
      d.polygon([p(x,y),p(x+46,y-14),p(x+19,y-90+j*7)],W)
    d.polygon([p(119,109),p(224,34),p(211,101),p(162,130)],N)
    d.polygon([p(143,105),p(213,54),p(204,95),p(164,118)],Y)
    ell(*p(175,97),9,17,N)
  for j in range(850):
   x=random.randrange(1024);y=random.randrange(512)
   d.line((x,y,x+random.randint(1,11),y+random.randint(-3,3)),mix(A,W,.57),1)
  stamp('wrap',.33,noise=5)
  start('#ffc668','#bc5925')
  for _ in range(104):
   y=random.randrange(512);d.line(curve((0,y),(267,y-51),(409,y+40),(1024,y)),random.choice(['#e89143','#ffbd63']),3)
  stamp('wood',.46)
  for im,tag in [(atlas,'paint'),(orm,'orm')]:im.save('source/maps/'+name+'-'+tag+'.png')
