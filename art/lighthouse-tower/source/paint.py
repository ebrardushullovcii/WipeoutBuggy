# Paints Glare's color map (4096) and roughness/metal map (2048): 6 x 6 tiles, the enamel recipe of the water cannon. Needs Pillow, NumPy and the Windows fonts.
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,random,os
from math import *
from colors import NAMES,GRID as N,PAL,GLOW
R=random.Random(1887);np.random.seed(1887);S=682;K=S/1024
rough=dict(navy=100,cream=95,orange=78,teal=82,sun=74,red=85,rub=185,steel=83,brass=84,wood=180,rope=186,white=42,iris=50,hotiris=60,pupil=22,burn=118,lotion=60,plate08=88,days=88,count=95,isaw=88,flags=205,felt=225,cloth=205,star=70,mat=230,coin=88,dark=170,iris2=50,skin=105)
metal=dict(navy=60,cream=12,orange=37,teal=51,sun=60,red=42,steel=205,brass=176,star=170,plate08=40,days=20,isaw=30,coin=40)
bare='rub wood rope white iris hotiris pupil lotion flags felt cloth mat dark iris2 skin window burn'.split()+GLOW   # no rust or chips
half='plate08 days count isaw coin star'.split()                                                                    # a little
C=lambda c:'#'+PAL.get(c,c)
noise=lambda w,h:np.array(Image.fromarray(np.random.normal(size=(h,w)).astype('f')).resize((S,S),Image.Resampling.BICUBIC))
Y,X=np.indices((S,S))/S
def text(x,y,t,w,h,c,ft='ariblk',var=None):
 f=ImageFont.truetype('C:/Windows/Fonts/'+ft+'.ttf',240)
 if var:f.set_variation_by_axes(var)
 l,tt,r,b=f.getbbox(t);g=Image.new('L',(r-l,b-tt));ImageDraw.Draw(g).text((-l,-tt),t,font=f,fill=255)
 w,h=int(w*K),int(h*K);x0,y0=int(x*K-w/2),int(y*K-h/2);im.paste(C(c),(x0,y0,x0+w,y0+h),g.resize((w,h),Image.Resampling.LANCZOS))
bahn=dict(ft='bahnschrift',var=[700,88])
def oval(x,y,r,c,ry=None):ry=ry or r;d.ellipse([k*K for k in(x-r,y-ry,x+r,y+ry)],C(c))
def poly(p,c):d.polygon([(a*K,b*K) for a,b in p],C(c))
def rr(a,b,c,e,r,col):d.rounded_rectangle([k*K for k in(a,b,c,e)],r*K,fill=C(col))
def line(p,c,w):d.line([(a*K,b*K) for a,b in p],C(c),max(1,int(w*K)),joint='curve')
def star5(x,y,r,q,c,rot=0):poly([(x+(r if i%2==0 else q)*sin(pi*i/5+rot),y-(r if i%2==0 else q)*cos(pi*i/5+rot)) for i in range(10)],c)
def frame(*L):
 for a,b,c in L:rr(a,a,1024-a,1024-a,100-a,c)
def screws():
 for x in(84,940):
  for y in(84,940):oval(x,y,20,'rub');oval(x,y,14,'steel');line([(x-9,y-6),(x+9,y+6)],'rub',5)
def eyeicon(x,y,r,c='white',i='sun'):
 poly([(x+r*cos(t)*1.5,y+r*.95*sin(t)*abs(sin(t))**.35) for t in[tau*k/60 for k in range(60)]],c);oval(x,y,r*.72,i);oval(x,y,r*.34,'pupil');oval(x-r*.18,y-r*.2,r*.12,'lotion')
def irisart(inner,mid,outer,edge,rays,seed):
 r_=random.Random(seed);oval(512,512,510,edge);oval(512,512,470,outer);oval(512,512,425,mid)
 for k in range(72):
  a=tau*k/72+r_.uniform(-.02,.02);q=r_.uniform(300,452);w=r_.uniform(.008,.022);poly([(512+cos(a-w)*150,512+sin(a-w)*150),(512+cos(a)*q,512+sin(a)*q),(512+cos(a+w)*150,512+sin(a+w)*150)],r_.choice(rays))
 for q in(405,330,262):d.ellipse([k_*K for k_ in(512-q,512-q,512+q,512+q)],outline=C(outer),width=int(9*K))   # the rings of a lighthouse lens
 for q in(396,321,253):d.ellipse([k_*K for k_ in(512-q,512-q,512+q,512+q)],outline=C(inner),width=int(6*K))
 oval(512,512,215,inner)
def draw(name):
 if name=='wood':
  for j in range(60):x=R.uniform(0,1024);ph=R.random()*8;line([(x+6*sin(y/108+ph)+1.6*sin(y/53+ph*3),y) for y in range(0,1080,10)],R.choice(['9c4823','b76233','c8773e']),R.randint(1,7))
 if name=='rope':
  for j in range(-40,80):line([(j*34,0),(j*34-740,1024)],'ae7842',7)
 if name=='white':
  for k in range(9):   # she hasn't blinked in a long time
   x=R.uniform(0,1024);y=R.choice([R.uniform(0,120),R.uniform(904,1024)]);a=R.uniform(-.5,.5)+(pi/2 if y<500 else -pi/2);p=[(x,y)]
   for j in range(9):a+=R.uniform(-.5,.5);x+=cos(a)*26;y+=sin(a)*26;p.append((x,y))
   line(p,'f3b9a4',6);line(p[4:6]+[(p[5][0]+40,p[5][1]+22)],'f3b9a4',4)
 if name=='iris':irisart('ffe44e','ffc200','ee8a00','7a3208',['ffe15a','ffa400','ffd21e'],1)
 if name=='hotiris':irisart('ffd75a','ff8208','f04a00','9a1c02',['ffc040','ff6400','ffa61e'],2)
 if name=='iris2':irisart('a8f3e4','2cc4bb','0f8a8d','0b3a4a',['b8fff0','17a9a4','58dccd'],3)
 if name=='pupil':oval(512,512,512,'0c1420');oval(512,560,330,'131f30')
 if name=='burn':
  for k in range(7):   # peeling skin: pale patch, curled rim
   x,y=R.uniform(80,944),R.uniform(80,944);r=R.uniform(48,120);pts=[(x+cos(t)*r*q,y+sin(t)*r*q*.8) for t,q in[(tau*i/15,R.uniform(.62,1.15)) for i in range(15)]]
   poly([(a+9,b+13) for a,b in pts],'a81d14');poly(pts,'ffe3c8');poly([(x+(a-x)*.86,y+(b-y)*.86) for a,b in pts],'ff9d86')
 if name=='plate08':
  frame((10,4,'rub'),(24,5,'cream'),(43,11,'navy'));text(512,372,'08',760,500,'cream');text(512,738,'GLARE',790,176,'sun','bahnschrift',[700,100]);text(512,896,'SINCE 1887',520,68,'cream',**bahn);screws()
 if name=='days':
  frame((10,4,'rub'),(24,5,'cream'),(43,11,'navy'));text(512,190,'DAYS SINCE',800,150,'sun');text(512,372,'LAST BLINK',800,150,'cream');rr(120,500,904,850,30,'rub');text(512,918,'KEEP IT THAT WAY',500,52,'cream',**bahn);screws()
 if name=='count':
  d.rectangle([0,0,S,S],C('cream'))
  for y0,L in((0,'50847'),(512,'00000')):
   for i,ch in enumerate(L):
    a=14+i*200;rr(a,y0+28,a+190,y0+484,26,'rub');rr(a+8,y0+36,a+182,y0+476,20,'22334a');text(a+95,y0+256,ch,132,300,'cream' if y0==0 else 'red');line([(a+8,y0+256),(a+182,y0+256)],'rub',7)
 if name=='isaw':
  frame((10,4,'rub'),(24,5,'navy'),(48,11,'sun'));eyeicon(512,300,170,'white','orange');line([(225,178),(480,96)],'navy',46);line([(544,96),(799,178)],'navy',46);text(512,612,'I SAW',780,190,'navy');text(512,830,'THAT.',780,190,'navy');screws()
 if name=='flags':   # our own signal flags, 3 x 3
  c=1024/3
  def cell(i,bg):x,y=i%3*c,i//3*c;d.rectangle([x*K,y*K,(x+c)*K,(y+c)*K],C(bg));return x,y
  x,y=cell(0,'red');oval(x+c/2,y+c/2,95,'cream');oval(x+c/2,y+c/2,52,'navy')
  x,y=cell(1,'sun');poly([(x,y),(x+c,y),(x+c/2,y+c/2)],'navy');poly([(x,y+c),(x+c,y+c),(x+c/2,y+c/2)],'navy')
  x,y=cell(2,'teal');[poly([(x+q,y),(x+q+c/6,y),(x+q+c/6,y+c),(x+q,y+c)],'cream') for q in(c/6,c/2,c*5/6)]
  x,y=cell(3,'cream');line([(x+30,y+30),(x+c-30,y+c-30)],'red',62);line([(x+c-30,y+30),(x+30,y+c-30)],'red',62)
  x,y=cell(4,'navy');rr(x+75,y+75,x+c-75,y+c-75,4,'sun');rr(x+128,y+128,x+c-128,y+c-128,2,'red')
  x,y=cell(5,'orange');poly([(x,y),(x+c,y+c/2),(x,y+c)],'cream')
  x,y=cell(6,'cream');[poly([(x+a*c/4,y+b*c/4),(x+a*c/4+c/4,y+b*c/4),(x+a*c/4+c/4,y+b*c/4+c/4),(x+a*c/4,y+b*c/4+c/4)],'teal') for a in range(4) for b in range(4) if(a+b)%2]
  x,y=cell(7,'sun');eyeicon(x+c/2,y+c/2,92,'white','teal')
  x,y=cell(8,'navy');line([(x,y+c/2),(x+c,y+c/2)],'cream',90);line([(x,y+c/2),(x+c,y+c/2)],'red',44)
 if name=='felt':
  for k in range(26):x=R.randrange(1024);y=R.randrange(1024);d.arc([q*K for q in(x-60,y-22,x+60,y+22)],0,180,C('8a4822'),2)
 if name=='star':
  oval(512,512,512,'e8a90c');star5(512,512,470,212,'ffd23e');star5(512,512,392,178,'f0b418');star5(512,512,372,168,'ffd84e');rr(196,410,828,600,40,'b5760a');rr(208,420,816,590,34,'ffe27a');text(512,505,'SHERIFF',540,104,'navy')
 if name=='mat':
  for j in range(0,1024,18):line([(0,j),(1024,j)],R.choice(['6d4a30','8b6443','7d5a3c']),12)
  rr(40,130,984,894,20,'5a3b25');rr(64,154,960,870,14,'8b6443');text(512,512,'NO.',640,400,'231a14')
 if name=='coin':
  d.rectangle([0,0,S,S],C('teal'));rr(14,14,1010,498,50,'cream');rr(30,30,994,482,40,'teal');text(512,170,'1 LOOK',800,170,'cream');text(512,370,'10¢',420,180,'sun')
  rr(14,526,1010,1010,50,'navy');rr(30,542,994,994,40,'cream');text(512,665,'SUN CREAM',820,120,'orange');text(512,858,'SPF 0',760,220,'navy')
 if name=='window':
  d.rectangle([0,0,S,S],C('ffcf55'));poly([(0,1024),(1024,300),(1024,620),(330,1024)],'ffe494');line([(512,0),(512,1024)],'navy',70);line([(0,512),(1024,512)],'navy',70)
 if name=='sunface':
  for k in range(300):x,y=R.uniform(-60,1084),R.uniform(-60,1084);r=R.uniform(14,74);d.arc([q*K for q in(x-r*1.6,y-r,x+r*1.6,y+r)],R.uniform(0,360),R.uniform(360,560),C(R.choice(['ffcf3a','ff9608','ffe37a','ff8a00'])),R.randint(4,11))
os.makedirs('work',exist_ok=True);atlas=Image.new('RGB',(N*S,N*S));orm=Image.new('RGB',atlas.size)
for i,name in enumerate(NAMES):
 im=Image.new('RGB',(S,S),C(name));d=ImageDraw.Draw(im);draw(name)
 n=noise(9,9);f=noise(70,70);g=noise(420,420);fine=noise(S,S);s=noise(225,8);ed=np.minimum(np.minimum(Y,1-Y),1);edge=np.exp(-ed*24);drip=np.clip((s*.51+noise(60,3)*.48+f*.1+.2)*np.exp(-Y*3),0,1);mass=n*.036+f*.029+g*.03+fine*.024+.026*s
 if name in('sun','star'):mass*=.6
 if name=='wood':mass+=noise(292,4)*.076+noise(48,3)*.11
 if name=='rope':mass+=.15*np.sin((X*1024+Y*740)*tau/34)+fine*.06
 if name=='steel':mass+=.06*noise(9,680)
 if name in('felt','cloth','mat'):mass+=.05*fine+.04*g+.05*n
 if name=='rub':mass+=.078*n
 wear=g*.46+fine*.18+f*.36+n*.15;rust=np.clip((wear+edge*1.42+drip*.7-1.87)*2,0,1);chips=np.clip((wear+edge*1.12-1.83)*4,0,1)
 q=0 if name in bare else .12 if name in half else .8;rust=rust*q;chips=chips*q
 a=np.array(im).astype('f')
 if name in('glow','hot','laser','pupil','lotion','iris','hotiris','iris2','window'):a*=(1+.015*n)[:,:,None]
 elif name=='white':a*=(1+.012*n+.006*f-.05*edge)[:,:,None]
 elif name=='flame':
  t=np.clip(Y+n*.03,0,1)[:,:,None];st=[(0,(214,30,4)),(.35,(250,84,2)),(.7,(255,160,6)),(1,(255,222,70))];col=np.zeros_like(a)   # v runs from the root (light) to the tip (red)
  for(p,c0),(q_,c1) in zip(st,st[1:]):k=np.clip((t-p)/(q_-p),0,1);col=np.where(t>=p,np.array(c0)+(np.array(c1)-np.array(c0))*k,col)
  a=col
 elif name=='sunface':a*=(1+.03*n+.02*f)[:,:,None]
 elif name=='skin':t=np.clip((Y-.05)*1.1,0,1)[:,:,None];a=np.array((236,96,74))*(1-t)+np.array((246,176,132))*t;a*=(1+.02*n+.02*f)[:,:,None]
 else:
  soft=.3 if name in half or name in('flags','burn') else 1
  a*=(1+mass*(soft*.6+.4)-(.26*edge+.22*drip)*(0 if name in('flags','burn','count') else soft))[:,:,None];lift=np.array([1,.8,0]) if name in('sun','star') else np.ones(3)
  a+=lift*np.clip((s+f*.2-1)*.15,0,.28)[:,:,None]*np.array([56,55,46])*soft;a+=(np.array([154,65,30])-a)*rust[:,:,None];a+=(np.array([212,203,170])-a)*chips[:,:,None]
  if soft==1:a+=np.maximum(0,1-abs(ed-.04)*65)[:,:,None]*15*lift
 o=np.stack([255+0*n,rough.get(name,120)+(18*f+9*n+fine*7)*(.25 if name in('white','pupil','iris') else 1)+60*rust,metal.get(name,0)+chips*44],2)
 for img,ar in((atlas,a),(orm,o)):img.paste(Image.fromarray(np.clip(ar,0,255).astype('uint8')),(i%N*S,i//N*S))
atlas.resize((4096,4096),Image.Resampling.LANCZOS).save('Glare_Color.png',optimize=True);orm.resize((2048,2048),Image.Resampling.BILINEAR).save('Glare_ORM.png',optimize=True);atlas.resize((1500,1500)).save('work/atlas_small.png')
