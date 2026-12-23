# Paints the colour and the roughness/metal map of the crab bombers. Needs Pillow and NumPy: python paint.py
# Brushes, swatches and paper noise are those of the other super weapons
import os,sys
D_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,D_);sys.dont_write_bytecode=True
from regions import ART
t=open(os.path.join(ART,'super-weapons','source','paint.py'),encoding='utf8').read();exec(t[:t.index("# ---- giant beach ball")].split("# ---- score reels")[0].split("canvas('five'")[0])
FONT=os.path.join(ART,'screens','fonts','BowlbyOne-Regular.ttf')
def rect(x0,y0,x1,y1,c):d.rectangle((x0*Z,y0*Z,x1*Z,y1*Z),hx(c))
def rrect(x0,y0,x1,y1,r,c=None,o=None,w=0):d.rounded_rectangle((x0*Z,y0*Z,x1*Z,y1*Z),r*Z,hx(c) if c else None,hx(o) if o else None,int(w*Z))
def fit(x,y,w,s,t,c,o=0,oc='0b1b30'):
 # lettering that never gets wider than w
 q=ImageFont.truetype(FONT,int(s*Z)).getlength(t)/Z;txt(x,y,s*min(1,w/q),t,c,o,oc)
def scuffs(n,k,a=.3):
 for _ in range(n):
  x,y=random.uniform(0,W/Z),random.uniform(0,H/Z);p=im.getpixel((min(W-1,int(x*Z)),min(H-1,int(y*Z))));line([(x,y),(x+random.uniform(3,k),y+random.uniform(-2,2))],mix(p,'ffffff' if random.random()<.7 else '0b1b30',a if random.random()<.7 else a*.4),random.uniform(.5,1.5))
random.seed(21)
# ---- the race number, and what is painted under a bomber's wings
canvas('five','0b1b30',k=2);ell(128,128,125,125,'fff4d8');ell(128,128,112,112,'0b1b30');ell(128,128,104,104,'ff9a1f');txt(128,123,106,'05','fff4d8',8);ell(90,120,7,24,'0b1b30');stamp('five',.36)   # a wider hole in the 0, or it reads as a C from afar
canvas('roundel','0b1b30',k=2);ell(128,128,125,125,'fff4d8');ell(128,128,113,113,'12a99b');ell(128,128,80,80,'fff4d8');ell(128,128,70,70,'f8413a')
# a wheel nut with two eyes: the badge of the squadron
poly([(128+56*cos(tau*i/6),128+56*sin(tau*i/6)) for i in range(6)],'0b1b30');poly([(128+48*cos(tau*i/6),128+48*sin(tau*i/6)) for i in range(6)],'ffc21c')
for s in(-1,1):ell(128+s*17,118,14,17,'fff4d8');ell(128+s*13,121,6.5,8,'0b1b30')
line(bez((104,144),(128,164),(152,144)),'0b1b30',6);stamp('roundel',.36)
# ---- pit board, both sides
for n,a,b_,t_,c in(('go','12a99b','0b1b30','GO!','fff4d8'),('wait','f8413a','0b1b30','WAIT','ffd63c')):
 canvas(n,a,k=2);ell(128,128,128,128,'fff4d8');ell(128,128,114,114,b_);ell(128,128,106,106,a);fit(128,122,182,104,t_,c,9);stamp(n,.3)
# ---- lettering
canvas('frybywire','fff4d8',k=2);rect(0,0,512,14,'f8413a');rect(0,114,512,128,'f8413a');rect(0,17,512,20,'0b1b30');rect(0,108,512,111,'0b1b30');fit(256,61,470,76,'FRY BY WIRE','ffc21c',8);scuffs(120,16);stamp('frybywire',.4)
canvas('tips','fff4d8',k=2);rrect(6,6,250,122,14,None,'0b1b30',6);fit(128,58,180,78,'TIPS','f8413a',0);stamp('tips',.5)
canvas('pitcrew','f8413a',k=2);rect(0,18,512,110,'fff4d8');fit(256,61,360,66,'PIT CREW','0b1b30')
for x in(48,464):poly([(x+30*cos(tau*i/6),64+30*sin(tau*i/6)) for i in range(6)],'0b1b30');poly([(x+23*cos(tau*i/6),64+23*sin(tau*i/6)) for i in range(6)],'ffc21c');ell(x,64,11,11,'0b1b30')
scuffs(90,14);stamp('pitcrew',.36)
canvas('splash','1c3a58','0b1b30',k=2);rrect(5,5,251,123,10,None,'ffc21c',5);fit(128,38,210,34,'CRAB','fff4d8');fit(128,82,220,44,'AIRWAYS','ffc21c');stamp('splash',.4)
# ---- gull: belly at u 0 and 1, back in the middle, v from tail to neck. Three rows of round feathers, darker on the back
canvas('feathers','ffffff',k=2);w0,h0=1024,448
for x in range(0,W,2):
 u=abs(x/W-.5)*2;d.line((x,0,x,H),mix('8fa5b6','bccad5',min(1,u/.40)) if u<.40 else mix('bccad5','fbfdfd',min(1,(u-.40)/.07)),2)
for j in range(17):
 y=h0-14-j*27
 for i in range(-1,30):
  x=(i+(.5 if j%2 else 0))*w0/28;u=abs(x/w0-.5)*2;r_=20
  if u<.43:c,l=mix('7b92a5','a9bac8',random.random()),'5d7589'
  else:c,l=mix('f1f5f7','ffffff',random.random()),'cbd8e0'
  # v runs up the canvas, so the round ends point down to the tail
  rect(x-r_*.93,y-30,x+r_*.93,y,c);d.pieslice(((x-r_)*Z,(y-r_*1.05)*Z,(x+r_)*Z,(y+r_*1.05)*Z),0,180,hx(c));d.arc(((x-r_)*Z,(y-r_*1.05)*Z,(x+r_)*Z,(y+r_*1.05)*Z),8,172,hx(l),int(2.6*Z));line([(x,y+2),(x,y+11)],l,1.4)
stamp('feathers',.55,0,2)
# ---- crab shell all the way round, face at u .5. Pale belly, freckles, a blush beside the mouth
canvas('shell','ff8c34',k=2);w0,h0=1024,512
for y in range(H):
 v=1-y/H;d.line((0,y,W,y),mix(mix('fff0cc','ffc274',min(1,v/.24)),mix('ff8a30','cf3d0c',max(0,min(1,(v-.46)/.5))),min(1,max(0,(v-.22)/.09))))
for i in range(210):
 x,y=random.uniform(0,w0),random.uniform(14,286);q=1/max(.3,cos((y/h0-.5)*pi));r_=random.uniform(3,13)
 if 330<x<694 and y>150:continue
 for k in(-w0,0,w0):ell(x+k,y,r_*q*1.18,r_*1.18,'b8360a');ell(x+k,y,r_*q,r_,random.choice(['ffb25a','ffc77e','ff9c44']))
for i in range(60):
 x=random.uniform(0,w0);y=random.uniform(412,480);ell(x,y,random.uniform(3,8),random.uniform(2,4),'f0a862')
a=np.asarray(im).astype(float);yy,xx=np.mgrid[0:H,0:W]/Z
for cx in(362,662):
 g=np.clip(1-np.hypot((xx-cx)/46,(yy-262)/28),0,1)[...,None]*.75;a=a*(1-g)+np.array(hx('ff4a3a'))*g
im=Image.fromarray(np.uint8(a.clip(0,255)));d=ImageDraw.Draw(im);stamp('shell',.3,0,2)
# ---- wings. u from the shoulder to the tip, leading edge on top. Above: grey, below: white with the badge
for n,under in(('wingtop',0),('wingbot',1)):
 canvas(n,'ffffff' if under else '9db0bf',k=2);w0,h0=1024,512
 for x in range(0,W,2):
  u=x/W;c=mix('ffffff','e6eef2',u) if under else mix('b9c7d2','8197a9',min(1,u*1.4))
  if .70<u<.79 or .855<u<.90:c='f8413a'
  elif .79<=u<.855:c='fff4d8'
  elif u>=.90:c='1c3a58'
  elif .685<u<=.70 or .90<=u<.91:c='0b1b30'
  d.line((x,0,x,H),c if isinstance(c,tuple) else hx(c),2)
 for j,(y0,l) in enumerate(((150,130),(262,150),(384,170))):     # rows of feathers with their ends to the back
  for i in range(16):
   x=20+i*44+(22 if j%2 else 0)
   if x>670:continue
   e='c3d2db' if under else '5d7589';c=mix('f3f7f9','ffffff',random.random()) if under else mix('8ba0b1','bccad5',random.random())
   rrect(x,y0-l*.55,x+42,y0+l*.42,20,c,e,2.4);line([(x+21,y0-l*.2),(x+21,y0+l*.34)],e,1.5)
 x,y,r_=395,232,150
 if under:
  for q,c in((r_,'0b1b30'),(r_*.95,'fff4d8'),(r_*.85,'12a99b'),(r_*.60,'fff4d8'),(r_*.51,'f8413a')):ell(x,y,q,q,c)
  poly(starpts(x,y+3,r_*.46),'ffd63c')
 else:
  # a wheel nut with a face, because it reads the same on both wings
  for q,c in((r_,'0b1b30'),(r_*.95,'fff4d8'),(r_*.86,'0b1b30'),(r_*.80,'ff9a1f')):ell(x,y,q,q,c)
  for q,c in((96,'0b1b30'),(84,'ffd63c')):poly([(x+q*cos(tau*i/6),y+q*sin(tau*i/6)) for i in range(6)],c)
  for e in(-1,1):ell(x+e*28,y-16,21,26,'fff4d8');ell(x+e*22,y-11,10,13,'0b1b30')
  line(bez((x-38,y+26),(x,y+58),(x+38,y+26)),'0b1b30',10)
 scuffs(260,20,.25);stamp(n,.5,0,2)
# ---- fast food cardboard: the cockpit and the tower
def stripes(k=8):[rect(i*W/Z/k,0,(i+.5)*W/Z/k,H/Z,'fff4d8') for i in range(k)]
canvas('carton','f8413a',k=2);stripes(8);rect(0,0,512,9,'fff4d8');scuffs(120,14);stamp('carton',.5,0,4)
canvas('tower','f8413a',k=2);stripes(8);rrect(26,58,358,330,24,'fff4d8','0b1b30',7);fit(192,100,280,48,'DO NOT FEED','b5161d');fit(192,287,296,62,'THE PLANES','0b1b30')
# a gull with a propeller, crossed out
ell(186,196,58,30,'c3d2db');ell(232,176,25,23,'e6eef2');poly([(250,168),(286,184),(250,190)],'ffb020');ell(238,172,5,5,'0b1b30');poly([(170,188),(130,140),(206,176)],'8ea2b2');line([(296,150),(296,218)],'0b1b30',8);ell(296,184,8,8,'f8413a');d.ellipse((116*Z,120*Z,264*Z,268*Z),outline=hx('e23a2c'),width=13*Z);line([(138,247),(242,141)],'e23a2c',13);scuffs(90,14);stamp('tower',.5,0,4)
canvas('checks','fff4d8',k=2)
for i in range(6):
 for j in range(6):
  c='d8241c' if i%2 and j%2 else 'f59a90' if i%2 or j%2 else None
  if c:rect(i*256/6,j*256/6,(i+1)*256/6,(j+1)*256/6,c)
for x,y in((80,166),(174,100),(140,200)):ell(x,y,9,7,'a8100e')
stamp('checks',.8,0,4)
canvas('flag','fff4d8',k=1);[rect(i*96,j*96,i*96+96,j*96+96,'0b1b30') for i in range(4) for j in range(4) if (i+j)%2];stamp('flag',.7,0,4)
# ---- crab mouths: one laughs, one screams with joy. Teeth top and bottom, tongue
canvas('mouthopen','2a0716','6d1230',k=2);ell(160,232,104,64,'d53a55');ell(160,224,90,48,'ff8a92');line(bez((160,186),(156,220),(160,256)),'d53a55',4)
rect(0,0,320,34,'fffdf0');rect(0,34,320,37,'c9b98c');[line([(x,0),(x,34)],'d8c9a4',3) for x in range(40,320,40)];stamp('mouthopen',.25,0,1)
canvas('grin','2a0716','5a0e28',k=2);ell(192,190,118,56,'d53a55');ell(192,186,100,42,'ff8a92');rect(0,0,384,52,'fffdf0');rect(0,52,384,55,'c9b98c');[line([(x,0),(x,52)],'d8c9a4',3) for x in range(48,384,48)]
rect(240,0,288,52,'ffc21c');stamp('grin',.25,0,1)
# ---- rubber, runway, pit box
canvas('tread','18202a',k=2)
for i in range(4):
 for s in(0,1):poly([(s*96+6,i*48+6),(s*96+88,i*48+(20 if s==0 else -8)),(s*96+88,i*48+(48 if s==0 else 20)),(s*96+6,i*48+34)] if s==0 else [(104,i*48-8),(186,i*48+6),(186,i*48+34),(104,i*48+20)],'39444f')
stamp('tread',.75,0,3)
canvas('wheel','18202a',k=2);ell(128,128,128,128,'232c36');[line([(128+r*cos(t),128+r*sin(t)) for t in np.linspace(0,tau,60)],'39444f',2) for r in(121,84)]
for k in range(2):   # lettering on the tyre, like on the buggy
 for i,c in enumerate('CRAB GRIP'):
  a_=radians(-52+13*i+180*k);g=Image.new('L',(80*Z//2,80*Z//2));ImageDraw.Draw(g).text((20*Z,20*Z),c,255,font=ImageFont.truetype(FONT,int(25*Z)),anchor='mm');g=g.rotate(-degrees(a_),resample=Image.Resampling.BICUBIC);im.paste(hx('ffc21c'),(int((128+103*sin(a_))*Z-20*Z),int((128-103*cos(a_))*Z-20*Z)),g)
ell(128,128,79,79,'0b1b30');ell(128,128,74,74,'ff9a1f');ell(128,128,56,56,'fff4d8')
for i in range(5):a_=tau*i/5;poly([(128+50*sin(a_+e),128-50*cos(a_+e)) for e in(-.30,.30)]+[(128+22*sin(a_+.42),128-22*cos(a_+.42)),(128+22*sin(a_-.42),128-22*cos(a_-.42))],'0b1b30')
ell(128,128,24,24,'f8413a');stamp('wheel',.5,0,2)
canvas('runway','39444f',k=2);rect(0,6,512,11,'fff4d8');rect(0,117,512,122,'fff4d8');[rect(110+i*76,59,110+i*76+44,69,'fff4d8') for i in range(5)];[rect(20,22+i*15,76,31+i*15,'fff4d8') for i in range(6)];scuffs(200,40,.2);[line([(random.uniform(120,300),y),(random.uniform(330,500),y+random.uniform(-3,3))],'18202a',4) for y in(44,84,80)];stamp('runway',.8,0,4)
canvas('pitring','fff4d8',k=2);[rect(i*32,14+j*32,i*32+32,46+j*32,'0b1b30') for i in range(16) for j in range(2) if (i+j)%2];rect(0,0,512,14,'ffc21c');rect(0,78,512,82,'0b1b30');rect(0,82,512,128,'f8413a');[rect(i*64,82,i*64+32,128,'fff4d8') for i in range(8)];scuffs(200,16);stamp('pitring',.6,0,4)
canvas('pitstop','ffc21c',k=2);rect(0,0,512,14,'ffc21c');rect(0,14,512,18,'0b1b30');rect(0,110,512,114,'0b1b30');rect(0,114,512,128,'f8413a');fit(256,61,460,82,'PIT STOP','0b1b30');scuffs(120,16);stamp('pitstop',.6,0,4)
canvas('hazard','ffc21c',k=2);[poly([(i*48,128),(i*48+24,128),(i*48+92,0),(i*48+68,0)],'0b1b30') for i in range(-3,7)];scuffs(60,12);stamp('hazard',.4,0,4)
# a surfboard that became a rear wing
canvas('deck','12a99b',k=2);rect(0,0,448,30,'fff4d8');rect(0,98,448,128,'fff4d8');rect(0,30,448,36,'0b1b30');rect(0,92,448,98,'0b1b30')
for s in(-1,1):ell(224+s*150,64,34,24,'ffc21c');poly(starpts(224+s*150,65,20),'f8413a')
fit(224,60,190,44,'TOO FAST','fff4d8',5);scuffs(90,16);stamp('deck',.3,0,3)
canvas('sock','f8413a',k=2);[rect(i*64,0,i*64+32,128,'fff4d8') for i in range(4)];stamp('sock',.8,0,5)
# ---- the eye of the others
exec(t[t.index("def eye(n,iris="):t.index("canvas('five'")])
# ---- plates of the big karts, painted last so everything above keeps its exact strokes
for n,a_,e_,t_,c_,o_ in(('muscle','0b1b30','ffc21c','MUSCLE CAR','ff9a1f',0),('honk','fff4d8','f8413a','HONK HONK!','0b1b30',0),('there','ffc21c','0b1b30','ARE WE THERE YET?','0b1b30',0),('heavy','12a99b','fff4d8','NOT TOO HEAVY','fff4d8',7)):
 canvas(n,a_,k=2);rect(0,0,512,9,e_);rect(0,87,512,96,e_);fit(256,45,440 if n!='there' else 470,64,t_,c_,o_)
 if n=='heavy':
  for x in(26,486):poly(starpts(x,48,20),'ffc21c')
 scuffs(90,16);stamp(n,.36)
atlas.save(D_+'/maps/Crab_Paint.png');orm.resize((2048,2048),Image.Resampling.LANCZOS).save(D_+'/maps/Crab_ORM.png')
