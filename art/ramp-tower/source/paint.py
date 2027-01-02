"""Paints Kicker's color map and roughness/metal map. Same enamel recipe as the other towers.
python paint.py   Needs Pillow, NumPy and the open font in ../../screens/fonts. Tiles are painted side by side on 4 cores."""
from PIL import Image,ImageDraw,ImageFont
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
import numpy as np,random,os,sys
from math import *
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.dont_write_bytecode=True
from tiles import *
S=684;HERE=os.path.dirname(os.path.abspath(__file__))
pal=dict(fur='c67a40',furdark='6f3a20',cream='fff0c6',lime='86c21c',limedark='4d8420',navy='203648',rub='141f2b',steel='9fb7b9',gold='f2a600',orange='ff8420',red='f04b26',teal='109d9e',
 blue='2b7fd0',yellow='f2c400',white='fffaf0',pink='f08a86',wood='ab5830',rope='e4b977',coconut='6b4128',mouth='5a1420',flame='ff9a1a',glow='b6ff2a',deck='8ccb12',mat='17697a',
 sign='203648',badge='ff8420',coach='8ccb12',oooh='f04b26',digits='fff0c6',watch='fff0c6',star='f04b26',leg='86b929',spark='fff6d8',belt='f0a91c',plum='6d3f9c',cloth='86b929')
rough=dict(fur=150,furdark=150,cream=140,lime=165,limedark=215,navy=109,rub=185,steel=83,gold=72,orange=140,red=120,teal=165,blue=80,yellow=80,white=60,pink=140,wood=180,rope=186,coconut=190,mouth=120,deck=120,mat=150,belt=90,leg=222,cloth=222)
metal=dict(steel=205,gold=190,belt=170,navy=90,lime=0,teal=45,red=35,blue=45,orange=30,yellow=60)
clean={'rub','wood','rope','coconut','mouth','white','pink','flame','glow','spark','sign','badge','coach','oooh','digits','watch','belt','leg','cloth','limedark','fur','furdark'}
def paint(i):
 name=NAMES[i];R=random.Random(23+i);rs=np.random.RandomState(207+i);C=lambda c:'#'+pal.get(c,c)
 noise=lambda w,h:np.array(Image.fromarray(rs.normal(size=(h,w)).astype('f')).resize((S,S),Image.Resampling.BICUBIC))
 Y,X=np.indices((S,S))/S;im=Image.new('RGB',(S*2,S*2),C(name));d=ImageDraw.Draw(im);K=S*2/1000
 def text(x,y,t,w,h,c,ft='Archivo Black'):
  f=face(ft,300);l,tt,r,b=f.getbbox(t);g=Image.new('L',(r-l,b-tt));ImageDraw.Draw(g).text((-l,-tt),t,font=f,fill=255)
  w,h=int(w*K),int(h*K);im.paste(C(c),(int(x*K-w/2),int(y*K-h/2),int(x*K-w/2)+w,int(y*K-h/2)+h),g.resize((w,h),Image.Resampling.LANCZOS))
 def oval(x,y,r,c):d.ellipse([k*K for k in(x-r,y-r,x+r,y+r)],C(c))
 def poly(p,c):d.polygon([(a*K,b*K) for a,b in p],C(c))
 def rr(a,b,c,e,r,col):d.rounded_rectangle([k*K for k in(a,b,c,e)],r*K,fill=C(col))
 def line(p,c,w):d.line([(a*K,b*K) for a,b in p],C(c),max(1,int(w*K)))
 def star(x,y,r,c,k=5,q=.45,t=0):poly([(x+(r if j%2==0 else r*q)*sin(pi*j/k+t),y-(r if j%2==0 else r*q)*cos(pi*j/k+t)) for j in range(2*k)],c)
 def frame(c0,c1,c2):
  for a,b,c in[(8,84,c0),(24,74,c1),(46,58,c2)]:rr(a,a,1000-a,1000-a,b,c)
 if name in('fur','furdark'):
  for _ in range(900):                                        # short brush strokes, all combed down
   x,y=R.uniform(0,1000),R.uniform(-20,1000);l=R.uniform(20,60);line([(x,y),(x+R.uniform(-7,7),y+l)],R.choice(['bd7038','cf854a','c98044'] if name=='fur' else ['64331c','7a4326','6c381f']),R.uniform(3,8))
 if name=='wood':
  for _ in range(60):x=R.uniform(0,1000);ph=R.random()*8;line([(x+6*sin(y/108+ph),y) for y in range(0,1010,10)],R.choice(['9c4823','b76233','c8773e']),R.randint(2,7))
 if name=='coconut':
  for _ in range(1500):x,y=R.uniform(0,1000),R.uniform(0,1000);line([(x,y),(x+R.uniform(-30,30),y+R.uniform(20,70))],R.choice(['5a3520','7d4f32','8d5e3c','4d2c1a']),R.uniform(2,6))
 if name=='rope':
  for j in range(-40,80):line([(j*34,0),(j*34-740,1000)],'ae7842',7)
 if name=='deck':                                             # one panel: v runs up towards the crest
  rr(0,0,1000,1000,0,'lime')
  for j in range(-2,5):y=j*250-60;poly([(0,y+640),(500,y),(1000,y+640),(1000,y+775),(500,y+135),(0,y+775)],'navy' if j%2 else 'cream')
 if name=='mat':
  rr(0,0,1000,1000,0,'mat')
  for x in(0,500,1000):line([(x,0),(x,1000)],'0e4b5a',16);line([(x+16,0),(x+16,1000)],'3f9aa8',5)
  for y in(0,1000):line([(0,y),(1000,y)],'cream',44)
 if name=='sign':
  frame('navy','cream','limedark');text(500,372,'07',640,470,'cream');text(500,790,'KICKER',800,220,'yellow')
  for x in(92,908):
   for y in(92,908):oval(x,y,21,'navy');oval(x,y,14,'steel')
 if name=='badge':
  for r,c in((496,'navy'),(466,'cream'),(410,'orange')):oval(500,500,r,c)
  text(500,500,'07',590,400,'cream')
 if name=='coach':
  rr(0,0,1000,1000,0,'lime');text(500,210,'COACH',920,250,'cream');text(500,620,'07',620,430,'navy');line([(60,385),(940,385)],'orange',22)
 if name=='oooh':
  frame('navy','yellow','red');text(500,500,'OOOOH!',850,560,'cream')
 if name=='digits':
  for k in range(12):
   x,y=(k%4)*250,(k//4)*1000/3;rr(x,y,x+250,y+334,0,'navy');rr(x+9,y+9,x+241,y+325,26,'cream')
   if k<11:text(x+125,y+167,str(k),130 if k<10 else 200,225,'red' if k<5 else 'orange' if k<8 else 'limedark')
 if name=='watch':
  for r,c in((498,'navy'),(470,'white')):oval(500,500,r,c)
  for j in range(12):a=j*pi/6;line([(500+q*sin(a),500-q*cos(a)) for q in((350 if j%3==0 else 385),440)],'navy',30 if j%3==0 else 16)
  poly([(500,500),(500,130),(690,182),(812,300)],'red');line([(500,500),(500,120)],'navy',26);line([(500,500),(735,365)],'navy',34);oval(500,500,48,'orange')
 if name=='star':
  rr(0,0,1000,1000,0,'red')
  for x in(200,800):line([(x,0),(x,1000)],'cream',90)
  star(500,500,250,'cream')
 def stitches(x,y0,y1,c='f3e7b4',w=5,step=24):
  for y in np.arange(y0,y1,step):line([(x,y),(x,min(y1,y+step*.6))],c,w)
 if name=='leg':                                              # a whole trouser leg: left edge outside, right edge inside, hip at the bottom, cuff at the top
  line([(150,0),(150,1000)],'5f8a1c',11);stitches(168,0,1000);stitches(132,0,1000);line([(985,0),(985,1000)],'5a841a',16);stitches(962,0,1000,'c9d98a',4)
  line([(0,58),(1000,58)],'5f8a1c',8);stitches_y=[line([(x,74),(x+15,74)],'f3e7b4',5) for x in range(0,1000,24)]
 if name=='belt':
  frame('navy','cream','gold');star(500,430,360,'navy');star(500,430,300,'yellow');text(500,850,'CHAMP',760,170,'navy')
 im=im.resize((S,S),Image.Resampling.LANCZOS)
 n=noise(9,9);f=noise(70,70);g=noise(420,420);fine=noise(S,S);s=noise(225,8);ed=np.minimum(Y,1-Y);edge=np.exp(-ed*24)
 drip=np.clip((s*.51+noise(60,3)*.48+f*.1+.2)*np.exp(-Y*3),0,1);mass=n*.036+f*.029+g*.03+fine*.02+.026*s
 if name in('yellow','lime','deck','orange'):mass*=.6
 if name in('white','pink','mouth'):mass*=.3
 if name=='rope':mass+=.15*np.sin((X*1000+Y*740)*tau/34)
 if name=='steel':mass+=.06*noise(9,680)
 wear=g*.46+fine*.18+f*.36+n*.15;rust=np.clip((wear+edge*1.3+drip*.6-1.95)*2,0,1);chips=np.clip((wear+edge*1.05-1.9)*4,0,1)
 if name in clean:rust*=.05;chips*=.1
 if name in('white','mouth','pink','fur','furdark'):rust*=0;chips*=0
 a=np.array(im).astype('f')
 if name=='flame':
  st=[(0,(255,246,190)),(.22,(255,214,40)),(.55,(255,120,10)),(.85,(236,40,12)),(1,(190,14,16))];t=np.clip(1-Y+n*.03,0,1);a=np.stack([np.interp(t,[q for q,_ in st],[c[k] for _,c in st]) for k in range(3)],2).astype('f')
 elif name in('glow','spark'):a*=(1+.03*n)[:,:,None]
 else:
  e=.10 if name in('fur','furdark','white','pink','mouth') else .24
  a*=(1+mass-e*edge-(.05 if name in('fur','white') else .2)*drip)[:,:,None]
  a+=(np.array([154,65,30])-a)*rust[:,:,None];a+=(np.array([226,216,184])-a)*chips[:,:,None]
  if name not in('fur','furdark','white','pink','mouth','digits'):a+=np.maximum(0,1-abs(ed-.04)*65)[:,:,None]*13
 if name in('leg','cloth','limedark'):
  weave=1+.030*np.sin(X*S*.95)*np.sin(Y*S*.95)+.03*fine+.05*n+.035*f;a*=weave[:,:,None]
  def crease(cx,cy,length,ang,bend,w,k):                      # one painted fold: a dark valley with a sunlit ridge beside it
   nonlocal a
   dx,dy=X-cx,Y-cy;u=dx*cos(ang)+dy*sin(ang);v=-dx*sin(ang)+dy*cos(ang)-bend*u*u/max(length,.01);t=np.clip(1-(u/length)**2,0,1);d=w*(.35+.65*t)
   a*=(1-k*t*np.exp(-(v/d)**2)+k*.55*t*np.exp(-((v+1.9*d)/(1.2*d))**2))[:,:,None]
  if name=='leg':
   Q=R.uniform
   for m in range(9):crease(Q(.45,.98),.965-.085*Q(.2,1.6)-.02*(m%3),Q(.16,.42),Q(-.22,.22),Q(-.5,.5),.009,.42)          # piled up on the shoe
   for m in range(8):crease(Q(.68,1.),.545+.022*(m-3.5)+Q(-.008,.008),Q(.22,.46),(m-3.5)*.10+Q(-.08,.08),Q(-.35,.35),.009,.45)   # behind the knee
   for m in range(7):crease(Q(.55,.95),.05+.035*m,Q(.25,.5),.35-.09*m,Q(-.4,.4),.011,.38)                                 # pulled tight at the hip
   for m in range(9):crease(Q(.2,.9),Q(.2,.92),Q(.08,.2),Q(-.7,.7),Q(-.6,.6),.006,.16)
   knee=np.exp(-((X-.46)/.24)**2-((Y-(1-.47))/.075)**2);a+=(np.array([196,204,120])-a)*(np.clip(knee*(.62+.10*g+.18*f+.2*n),0,.6))[:,:,None]        # worn pale
   dirt=np.clip((.17-Y)/.17+.35*f+.22*g,0,1)*(Y<.30);a+=(np.array([112,82,48])-a)*(.74*dirt)[:,:,None]
   spl=(noise(120,120)>1.75)*(Y<.42)*np.clip((.45-Y)*3,0,1);a+=(np.array([104,74,42])-a)*(.7*spl)[:,:,None]
   seat=np.exp(-((X-.8)/.3)**2-((Y-.93)/.07)**2);a*=(1-.16*seat)[:,:,None]
  else:
   for m in range(15):crease(R.uniform(0,1),R.uniform(.04,.96),R.uniform(.14,.38),R.uniform(-.55,.55),R.uniform(-.5,.5),R.uniform(.007,.014),R.uniform(.18,.36))
   blot=np.clip(.5*f+.6*n-.55,0,.5);a+=(np.array([170,186,104])-a)*(blot*.6)[:,:,None]
 o=np.stack([255+0*n,rough.get(name,95)+14*f+8*n+60*rust+fine*6,metal.get(name,0)+chips*44],2)
 u8=lambda q:Image.fromarray(np.clip(q,0,255).astype('uint8'));return i,u8(a),u8(o)
if __name__=='__main__':
 A=Image.new('RGB',(GRID*S,GRID*S));O=Image.new('RGB',A.size)
 with Pool(4) as p:
  for i,a,o in p.imap_unordered(paint,range(len(NAMES))):
   for big,t in((A,a),(O,o)):big.paste(t,(i%GRID*S,i//GRID*S))
 A.resize((4096,4096),Image.Resampling.LANCZOS).save(HERE+'/Kicker_Enamel.png');O.resize((2048,2048),Image.Resampling.BILINEAR).save(HERE+'/Kicker_ORM.png')
 os.makedirs(HERE+'/work',exist_ok=True);A.resize((1100,1100)).save(HERE+'/work/atlas.png')
