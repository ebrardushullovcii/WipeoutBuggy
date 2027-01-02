"""Paints Whistler's color map and roughness/metal map. Same recipe as Kicker's cloth: matte, worn, painted by hand.
python paint.py   Needs Pillow, NumPy and the open font in ../../screens/fonts."""
from PIL import Image,ImageDraw,ImageFont
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
import numpy as np,random,os,sys
from math import *
from multiprocessing import Pool
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.dont_write_bytecode=True
from tiles import *
S=684;HERE=os.path.dirname(os.path.abspath(__file__))
pal=dict(skin='9b6a55',skindark='5f3c33',tusk='f1e2bd',cream='f3e6c4',red='d8342a',reddark='8f1f22',navy='203648',rub='17222d',steel='93a7a8',gold='e0a01c',orange='f07a22',teal='16918f',yellow='eab60c',white='fdf8ee',pink='d98480',
 timber='efe3c6',wood='a86238',rope='dcb274',suit='d8342a',towel='17828a',mouth='4a1319',beacon='4fd0ff',halo='ffd45a',slate='a56a45',belly='f8e3bd',shorts='e8301f',emblem='f3e6c4',sign='d8342a',norun='f3e6c4',closed='d8342a',taxi='eab60c',bus='17828a',plaster='e9b58c',hazard='f3e6c4',check='eab60c',tank='f3e6c4')
rough=dict(tusk=135,white=70,steel=120,gold=95,navy=170,rub=195,slate=150,belly=165,skin=190,skindark=190,mouth=150,beacon=120,halo=120)
metal=dict(steel=190,gold=175)
hide={'skin','skindark','slate','belly'};cloth={'suit','towel','shorts','tank','orange','red','reddark','navy'};board={'timber','wood'};signs={'emblem','sign','norun','closed','taxi','bus','hazard','check'}
def paint(i):
 name=NAMES[i];R=random.Random(31+i);rs=np.random.RandomState(311+i);C=lambda c:'#'+pal.get(c,c);Q=R.uniform
 noise=lambda w,h:np.array(Image.fromarray(rs.normal(size=(h,w)).astype('f')).resize((S,S),Image.Resampling.BICUBIC))
 Y,X=np.indices((S,S))/S;im=Image.new('RGB',(S*2,S*2),C(name));d=ImageDraw.Draw(im);K=S*2/1000
 def text(x,y,t,w,h,c):
  f=face('Archivo Black',300);l,tt,r,b=f.getbbox(t);g=Image.new('L',(r-l,b-tt));ImageDraw.Draw(g).text((-l,-tt),t,font=f,fill=255);w,h=int(w*K),int(h*K);im.paste(C(c),(int(x*K-w/2),int(y*K-h/2),int(x*K-w/2)+w,int(y*K-h/2)+h),g.resize((w,h),Image.Resampling.LANCZOS))
 def oval(x,y,r,c):d.ellipse([k*K for k in(x-r,y-r,x+r,y+r)],C(c))
 def poly(p,c):d.polygon([(a*K,b*K) for a,b in p],C(c))
 def rr(a,b,c,e,r,col):d.rounded_rectangle([k*K for k in(a,b,c,e)],r*K,fill=C(col))
 def line(p,c,w):d.line([(a*K,b*K) for a,b in p],C(c),max(1,int(w*K)))
 def frame(c0,c1,c2):
  for a,b,c in[(8,84,c0),(24,74,c1),(46,58,c2)]:rr(a,a,1000-a,1000-a,b,c)
 def sew(x0,y0,x1,y1,c='f3e7b4',w=5,step=24):
  n=int(hypot(x1-x0,y1-y0)/step)
  for k in range(n):a,b=k/n,(k+.6)/n;line([(x0+(x1-x0)*a,y0+(y1-y0)*a),(x0+(x1-x0)*b,y0+(y1-y0)*b)],c,w)
 def ringsign(x,y,r):                                         # our emblem: a life ring with a plaster on it
  for k in range(8):d.pieslice([q*K for q in(x-r,y-r,x+r,y+r)],k*45-22.5,k*45+22.5,fill=C('red' if k%2 else 'white'))
  oval(x,y,r*.52,'navy');oval(x,y,r*.46,'cream' if name=='emblem' else name)
  a=radians(-38);u=(cos(a),sin(a));v=(-sin(a),cos(a));L=r*.62;W=r*.21;c=(x+r*.42,y+r*.40)
  P=lambda s,t:(c[0]+u[0]*s+v[0]*t,c[1]+u[1]*s+v[1]*t)
  poly([P(-L,-W*1.18),P(L,-W*1.18),P(L,W*1.18),P(-L,W*1.18)],'navy');[oval(*P(s*L,0),W*1.18,'navy') for s in(-1,1)]
  poly([P(-L,-W),P(L,-W),P(L,W),P(-L,W)],'plaster');[oval(*P(s*L,0),W,'plaster') for s in(-1,1)];poly([P(-L*.36,-W),P(L*.36,-W),P(L*.36,W),P(-L*.36,W)],'d99a6e')
  for s in(-.22,0,.22):
   for t in(-.45,.45):oval(*P(s*L,t*W),r*.022,'a8683f')
 if name in board:
  base=['e7d9b8','f5ead0','dccca6'] if name=='timber' else ['9c4823','b76233','c8773e']
  for _ in range(70):x=Q(0,1000);ph=R.random()*8;line([(x+6*sin(y/108+ph),y) for y in range(0,1010,10)],R.choice(base),R.randint(2,8))
 if name=='rope':
  for j in range(-40,80):line([(j*34,0),(j*34-740,1000)],'ae7842',7)
 if name=='suit':                                             # old bathing suit: wide stripes around the body
  for k in range(9):y=k*1000/8;rr(0,y,1000,y+1000/16,0,'cream')
  line([(985,0),(985,1000)],'8f1f22',14);sew(960,0,960,1000)
 if name=='towel':
  for y,h,c in((90,110,'cream'),(250,40,'yellow'),(420,160,'cream'),(710,40,'yellow'),(800,110,'cream')):rr(0,y,1000,y+h,0,c)
 if name=='shorts':
  rr(0,0,1000,120,0,'cream');sew(0,142,1000,142);line([(60,0),(60,1000)],'cream',84);sew(118,0,118,1000);sew(0,955,1000,955)
 if name=='tank':
  rr(0,0,1000,1000,0,'cream');text(500,640,'LIFE',400,150,'red');text(500,825,'GUARD',500,150,'red');sew(0,40,1000,40,'c9b58a');sew(0,960,1000,960,'c9b58a')
 if name=='emblem':
  for r,c in((496,'navy'),(468,'cream')):oval(500,500,r,c)
  ringsign(500,500,410)
 if name=='sign':
  frame('navy','cream','red');text(500,360,'09',640,440,'cream');text(500,790,'WHISTLER',850,190,'yellow')
  for x in(92,908):
   for y in(92,908):oval(x,y,21,'navy');oval(x,y,14,'steel')
 if name=='norun':frame('navy','red','cream');text(500,320,'NO',560,300,'red');text(500,690,'RUNNING!',850,250,'navy')
 if name=='closed':frame('navy','cream','red');text(500,315,'BEACH',760,300,'cream');text(500,690,'CLOSED',840,300,'cream')
 if name=='taxi':
  frame('navy','navy','yellow');text(500,470,'TAXI',830,430,'navy')
  for k in range(12):
   for q in range(2):
    if (k+q)%2:rr(70+k*72,790+q*70,70+k*72+72,860+q*70,0,'navy')
 if name=='bus':frame('navy','cream','teal');text(500,290,'BUGGY',780,240,'cream');text(500,600,'STOP',700,290,'yellow');text(500,860,'EVERY 9 SEC',700,90,'cream')
 if name=='hazard':
  for x in range(-1000,1400,250):poly([(x,1000),(x+1000,0),(x+1125,0),(x+125,1000)],'red')
 if name=='check':
  for a in range(8):
   for b in range(8):
    if (a+b)%2:rr(a*125,b*125,a*125+125,b*125+125,0,'navy')
 if name=='plaster':
  rr(330,0,670,1000,0,'dca07a')
  for a in range(5):
   for b in range(12):oval(380+a*60,50+b*82,11,'b5764c')
 if name=='white':pass
 im=im.resize((S,S),Image.Resampling.LANCZOS)
 n=noise(8,8);f=noise(60,60);g=noise(400,400);fine=noise(S,S);s=noise(225,8);ed=np.minimum(Y,1-Y);edge=np.exp(-ed*24);drip=np.clip((s*.51+noise(60,3)*.48+f*.1+.2)*np.exp(-Y*3),0,1)
 a=np.array(im).astype('f');rgh=rough.get(name,205 if name in cloth or name=='plaster' else 178)+8*f+6*n
 def tint(col,m):
  nonlocal a;a+=(np.array(col)-a)*np.clip(m,0,1)[:,:,None]
 def crease(cx,cy,length,ang,bend,w,k):
  nonlocal a
  dx,dy=X-cx,Y-cy;u=dx*cos(ang)+dy*sin(ang);v=-dx*sin(ang)+dy*cos(ang)-bend*u*u/max(length,.01);t=np.clip(1-(u/length)**2,0,1);q=w*(.35+.65*t);a*=(1-k*t*np.exp(-(v/q)**2)+k*.55*t*np.exp(-((v+1.9*q)/(1.2*q))**2))[:,:,None]
 if name in hide:                                             # hide: blotches, fine wrinkles, old scars
  wr=.5+.5*np.sin((Y+.035*n+.018*f)*pi*(46 if name[:4]=='skin' else 26)+3*np.sin(X*5+n));big=1 if name[:4]=='skin' else .45
  a*=(1+.06*n+.05*f+.03*g-.085*big*wr**5)[:,:,None]
  if name[:4]=='skin':
   tint((196,140,116),np.clip(.35*n+.5*f-.35,0,.35))
   for _ in range(12):crease(Q(0,1),Q(.05,.95),Q(.12,.4),Q(-.25,.25),Q(-.3,.3),Q(.007,.013),Q(.22,.4))
   for _ in range(9):crease(Q(0,1),Q(0,1),Q(.03,.08),Q(-1.2,1.2),0,.003,-.45)
  else:
   for _ in range(8):crease(Q(0,1),Q(.05,.95),Q(.06,.2),Q(-.3,.3),Q(-.3,.3),.006,.16)
 elif name in cloth:
  a*=(1+.028*np.sin(X*S*.95)*np.sin(Y*S*.95)+.03*fine+.045*n+.035*f)[:,:,None]
  for _ in range(15):crease(Q(0,1),Q(.04,.96),Q(.12,.36),Q(-.5,.5),Q(-.5,.5),Q(.007,.014),Q(.18,.38))
  tint(np.array(im).astype('f').mean((0,1))*.55+np.array([250,238,205])*.45,np.clip(.5*f+.6*n-.5,0,.45)*.65)                            # sun-bleached
  tint((120,88,54),np.clip(.6*np.exp(-Y*16)+.25*f*np.exp(-Y*7),0,.5))
 elif name in('beacon','halo'):a*=(1+.03*n)[:,:,None]
 elif name=='white':a*=(1+.015*n)[:,:,None]
 else:                                                        # painted wood and metal: brush marks, chips, rust, sand from below
  a*=(1+.036*n+.03*f+.03*g+.02*fine+.03*s-.20*edge-.18*drip)[:,:,None];wear=g*.46+fine*.18+f*.40+n*.18;ch=np.clip((wear+edge*1.1-1.35)*4,0,1);under=(168,108,64) if name in('timber','cream','red','hazard') else (150,82,44)
  if name not in('mouth','rope','tusk','pink','emblem'):tint(under,ch*(.85 if name not in signs else .5))
  if name=='tusk':
   for _ in range(16):crease(Q(0,1),Q(0,1),Q(.1,.4),pi/2+Q(-.08,.08),Q(-.1,.1),.004,.32)
   tint((196,150,92),np.clip(.9*np.exp(-(1-Y)*4)+.3*f*np.exp(-(1-Y)*3),0,.7))
  if name in('timber','cream','red','wood'):tint((176,142,96),np.clip(.42*np.exp(-(1-Y)*9)+.3*n*np.exp(-(1-Y)*5),0,.45))
  rgh=rgh+45*ch
 o=np.stack([255+0*n,rgh+fine*5,metal.get(name,0)+0*n],2);u8=lambda q:Image.fromarray(np.clip(q,0,255).astype('uint8'));return i,u8(a),u8(o)
if __name__=='__main__':
 A=Image.new('RGB',(GRID*S,GRID*S));O=Image.new('RGB',A.size)
 with Pool(4) as p:
  for i,a,o in p.imap_unordered(paint,range(len(NAMES))):
   for big,t in((A,a),(O,o)):big.paste(t,(i%GRID*S,i//GRID*S))
 A.resize((4096,4096),Image.Resampling.LANCZOS).save(HERE+'/Whistler_Enamel.png');O.resize((2048,2048),Image.Resampling.BILINEAR).save(HERE+'/Whistler_ORM.png');os.makedirs(HERE+'/work',exist_ok=True);A.resize((1100,1100)).save(HERE+'/work/atlas.png')
