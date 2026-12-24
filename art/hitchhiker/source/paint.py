"""Paints the three pictures (coast, desert, dam) and their roughness/metal pictures: python paint.py. Needs Pillow and NumPy. Skin, eyes and freckles come from the crowd's own picture."""
import os,random
from math import *
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from regions import R,SW
Z=2;ART='../../';FONT=ART+'screens/fonts/BowlbyOne-Regular.ttf'
CROWD=Image.open(ART+'surfers/crowd/source/maps/surfer-crowd-color.png').convert('RGB');CORM=Image.open(ART+'surfers/crowd/source/maps/surfer-crowd-orm.png').convert('RGB')
TILE=dict(coco=(2048,0),finn=(2048,1024),luna=(2048,2048))
hx=lambda c:tuple(int(c[i:i+2],16) for i in(0,2,4)) if type(c)==str else tuple(c)
def mix(a,b,t):return tuple(round(x*(1-t)+y*t) for x,y in zip(hx(a),hx(b)))
def new(w,h,a,b=None):
 global im,d,W,H
 W,H=w,h;im=Image.new('RGB',(w*Z,h*Z),hx(a));d=ImageDraw.Draw(im)
 if b:
  for y in range(h*Z):d.line((0,y,w*Z,y),mix(b,a,y/(h*Z)))
def field(w,h,k):a=rnd.normal(0,1,(max(2,h//k+1),max(2,w//k+1))).astype('f');return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))
def done(xywh,rough=.5,metal=0,noise=3.):
 x,y,w,h=xywh;a=np.asarray(im.resize((w,h),Image.Resampling.LANCZOS)).astype('f');f=field(w,h,2)*.45+field(w,h,14)*.7+field(w,h,46)*.8;a=a*(1+.0075*noise*f[:,:,None]);atlas.paste(Image.fromarray(a.clip(0,255).astype('u1')),(x,y))
 r=(rough+.022*field(w,h,9)+.03*field(w,h,40)).clip(.04,1);o=np.zeros((h,w,3),'u1');o[...,0]=255;o[...,1]=(r*255).astype('u1');o[...,2]=round(metal*255);orm.paste(Image.fromarray(o),(x,y))
def ell(x,y,a,b,c):d.ellipse(((x-a)*Z,(y-b)*Z,(x+a)*Z,(y+b)*Z),hx(c))
def rect(x,y,u,v,c):d.rectangle((x*Z,y*Z,u*Z,v*Z),hx(c))
def poly(p,c):d.polygon([(x*Z,y*Z) for x,y in p],hx(c))
def line(p,c,w):
 d.line([(x*Z,y*Z) for x,y in p],hx(c),max(1,int(w*Z)),joint='curve')
 for x,y in(p[0],p[-1]):ell(x,y,w/2,w/2,c)
def dash(p,c,w,on=9,off=7):
 # a sewn seam along a path
 for (x0,y0),(x1,y1) in zip(p,p[1:]):
  L=hypot(x1-x0,y1-y0);n=max(1,int(L/(on+off)))
  for i in range(n):a,b=(i+.2)/n,(i+.2+on/(on+off))/n;line([(x0+(x1-x0)*a,y0+(y1-y0)*a),(x0+(x1-x0)*b,y0+(y1-y0)*b)],c,w)
def txt(x,y,s,t,c,rot=0,o=0,oc='0b1b30'):
 global im,d
 f=ImageFont.truetype(FONT,int(s*Z));q=Image.new('L',im.size,0);ImageDraw.Draw(q).text((x*Z,y*Z),t,255,font=f,anchor='mm',stroke_width=int(o*Z));q=q.rotate(rot,Image.Resampling.BICUBIC,center=(x*Z,y*Z)) if rot else q
 if o:im.paste(Image.new('RGB',im.size,hx(oc)),(0,0),q);q=Image.new('L',im.size,0);ImageDraw.Draw(q).text((x*Z,y*Z),t,255,font=f,anchor='mm');q=q.rotate(rot,Image.Resampling.BICUBIC,center=(x*Z,y*Z)) if rot else q
 im.paste(Image.new('RGB',im.size,hx(c)),(0,0),q);d=ImageDraw.Draw(im)
def soft(mask_fn,c,alpha,blur):
 # a soft area of colour. mask_fn draws white on black
 global im,d
 m=Image.new('L',im.size,0);mask_fn(ImageDraw.Draw(m));m=m.filter(ImageFilter.GaussianBlur(blur*Z)).point(lambda v:int(v*alpha));im.paste(Image.new('RGB',im.size,hx(c)),(0,0),m);d=ImageDraw.Draw(im)
def from_tile(look,x,y,w,h):X,Y=TILE[look];return CROWD.crop((X+x,Y+y,X+x+w,Y+y+h))
def load(p):
 global im,d,W,H
 W,H=p.size;im=p.resize((W*Z,H*Z),Image.Resampling.LANCZOS);d=ImageDraw.Draw(im)

LOOK={
 'Coast':dict(tee=('f3e4c4','fff4d8'),teetrim='17a898',bottom=('e8503c','ff7a5c'),hem='ffd9a0',
  foam=('f26a10','ff9226'),foamln=('ffe9b8','fff4d8'),foamdk=('c84a08','e8620e'),pack=('16305a','2a4f86'),packdk=('0e2040','1c3a68'),packlt=('2f6fb0','4a94d8'),strap=('6a3a1c','9a5a2c'),
  vest=('0c8478','1fb8a4'),vestdk=('08665e','14998a'),band=('d89410','ffc23a'),hair=('2e1a14','54301f'),hairdk=('1e110e','38201a'),boot=('8a4a20','c07434'),bootdk=('3a2418','5a3a26'),sock=('e88a1c','ffb03a'),
  mat=('ffe9c4','fff6e0'),tent=('f0a80c','ffd23c'),tentdk=('c47a08','e89a14'),tie=('f26a10','ff9226'),hat=('e0b060','f6d48c'),hatdk=('a8743a','c89050')),
 'Desert':dict(tee=('e8ecec','ffffff'),teetrim='1c6fc4',bottom=('2c62a8','4c8ad4'),hem='a8d0f4',
  foam=('0aa8a4','2edcd0'),foamln=('ffffff','ffffff'),foamdk=('067a80','0ea0a0'),pack=('f0ead8','fffaf0'),packdk=('1a4a90','2a6cc0'),packlt=('2f6fb0','4a94d8'),strap=('16305a','2a4f86'),
  vest=('1a4a90','2f74cc'),vestdk=('123668','1f58a4'),band=('f0b41c','ffdc4c'),hair=('2e1a14','54301f'),hairdk=('1e110e','38201a'),boot=('e8dcc0','fff6e0'),bootdk=('16305a','2a4f86'),sock=('f0b41c','ffdc4c'),
  mat=('ffffff','ffffff'),tent=('f0b41c','ffdc4c'),tentdk=('b88408','e0a814'),tie=('f0b41c','ffdc4c'),hat=('f2ead2','fffdf2'),hatdk=('16305a','2a4f86')),
 'Dam':dict(tee=('dfe6e6','ffffff'),teetrim='1c6fc4',bottom=('24406c','3a5e94'),hem='8ab0d8',
  foam=('e4e8ea','ffffff'),foamln=('1c4f9c','2f74cc'),foamdk=('a8b4bc','ccd6dc'),pack=('6a3a1c','a0602e'),packdk=('4a2612','70401e'),packlt=('b87838','dca050'),strap=('3a1e10','5c3218'),
  vest=('f2b408','ffdc30'),vestdk=('c48c04','eab414'),band=('1c6fc4','3a9cf0'),hair=('2e1a14','54301f'),hairdk=('1e110e','38201a'),boot=('0c8478','1fb8a4'),bootdk=('08564e','0f7a70'),sock=('dfe6e6','ffffff'),
  mat=('dcecf4','f8fdff'),tent=('1c4f9c','3a86e0'),tentdk=('123668','1f58a4'),tie=('1c6fc4','3a9cf0'),hat=('f2b408','ffdc30'),hatdk=('c48c04','eab414'))}
SAME=dict(steel=('8494a2','e2ecf2',.24,.7),dark=('2a3542','5a6a7a',.4,.4),wood=('b06c30','e8ac64',.6,0),cup=('b8181c','f0403a',.3,0),croc=('2a8a2c','5cc23c',.8,0),crocbl=('d8cc6c','f4eca0',.85,0),crocdk=('14601e','2a8a30',.8,0),ink=('070d18','131e30',.12,0),tooth=('f0ead8','ffffff',.5,0),
 rope=('c89a5a','f4dcae',.8,0),cream=('e6cfa2','fff4d8',.55,0),glass=('6fd0f0','d8f8ff',.08,0),frame=('ff4a6a','ff7a8c',.3,0),bottle=('3aa8ec','a4e4ff',.1,0),cactus=('1f8a48','4cc46a',.6,0),duck=('f0a80c','ffdc38',.35,0),beak=('e2560f','ff8a2a',.35,0),eyew=('ffffff','ffffff',.2,0),pan=('1a222c','3a4652',.45,.4))
ROUGH=dict(foam=.8,foamln=.8,foamdk=.85,pack=.75,packdk=.75,packlt=.7,strap=.55,vest=.7,vestdk=.7,band=.7,hair=.55,hairdk=.6,boot=.55,bootdk=.7,sock=.85,mat=.8,tent=.6,tentdk=.65,tie=.4,hat=.75,hatdk=.7)

def face(P):
 """Sunburned, except where the sunglasses were. The crocodile has them now."""
 load(from_tile('finn',0,0,1024,512));cx,cy=512,215
 # his mouth goes, skin from the cheek takes its place
 patch=im.crop((int(300*Z),int(395*Z),int(724*Z),int(500*Z)));m=Image.new('L',im.size,0);ImageDraw.Draw(m).ellipse((392*Z,322*Z,632*Z,448*Z),255);m=m.filter(ImageFilter.GaussianBlur(10*Z));lay=Image.new('RGB',im.size,hx('ffc6a0'));im.paste(lay,(0,0),m)
 def burn(q):
  q.rectangle((0,0,W*Z,H*Z),255)
  for s in(-1,1):
   p=[(cx+s*x,cy+y) for x,y in((14,-44),(60,-58),(124,-54),(148,-30),(146,10),(122,52),(76,62),(36,44),(16,8))];p=smooth(p);q.polygon([(x*Z,y*Z) for x,y in p],0);q.polygon([((cx+s*x)*Z,(cy+y)*Z) for x,y in((140,-44),(330,-24),(330,-4),(140,-14))],0)
  q.rectangle(((cx-20)*Z,(cy-36)*Z,(cx+20)*Z,(cy-14)*Z),0)
 soft(burn,'f0442e',.60,2.2)
 # freckles
 random.seed(5)
 for s in(-1,1):
  for i in range(9):ell(cx+s*(118+random.uniform(-30,34)),cy+92+random.uniform(-14,14),2.6,2.4,'b84a2c')
 # a wide, hopeful grin
 X,Y,w,h=512,366,82,50;up=lambda t:Y-9*(1-(2*t-1)**2)*-1-16*abs(2*t-1)**2.2
 top=[(X-w+2*w*t,up(t)) for t in(i/40 for i in range(41))];bot=[(X-w+2*w*t,up(t)+h*(sin(pi*t)**.62)) for t in(i/40 for i in range(41))];mouth=top+bot[::-1]
 line(mouth+[mouth[0]],'8a2a20',10);poly(mouth,'4a0c1c')
 teeth=top+[(x,min(y+23*sin(pi*(i/40))**.5,b[1])) for i,((x,y),b) in enumerate(zip(top,bot))][::-1];poly(teeth,'fffaf0')
 for t in(.30,.50,.70):x=X-w+2*w*t;line([(x,up(t)+2),(x,up(t)+20)],'d8cbb8',1.6)
 lo=[(X-w*.52+1.04*w*t,up(.24+.52*t)+h*(sin(pi*(.24+.52*t))**.62)-15*sin(pi*t)) for t in(i/20 for i in range(21))];poly(lo+[(X-w*.52+1.04*w*t,up(.24+.52*t)+h*(sin(pi*(.24+.52*t))**.62)-1) for t in(1-i/20 for i in range(21))],'f0606c')
 for s in(-1,1):line([(X+s*(w-2),up(0)-6),(X+s*(w+7),up(0)-1),(X+s*(w+4),up(0)+7)],'8a2a20',4)
def smooth(p,k=8):
 n=len(p);o=[]
 for i in range(n):
  a,b,c,e=[np.array(p[(i+j)%n],float) for j in(-1,0,1,2)]
  for q in range(k):t=q/k;o.append(tuple(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-e)*t*t+(3*b-a-3*c+e)*t**3)))
 return o
def body(P,MAP):
 X,Y,_,_=R['body'];face(P);done((X,Y,1024,512),.52,0,1)
 # shirt: cream with a collar line, seams and a crumpled hem
 new(512,256,*P['tee']);rect(0,0,512,16,P['teetrim']);[line([(x,250),(x+random.uniform(-14,14),200)],mix(P['tee'][0],'8a7a60',.35),2) for x in range(10,512,34)]
 if MAP!='Coast':[rect(0,y,512,y+9,P['teetrim']) for y in range(52,256,38)]
 done((X,Y+512,512,256),.7)
 new(512,256,*P['bottom']);dash([(0,14),(512,14)],P['hem'],3);[dash([(x,14),(x,256)],P['hem'],2.5) for x in(8,136,264,392)];[rect(x,40,x+56,44,mix(P['bottom'][0],'000000',.3)) for x in(40,300)];rect(0,222,512,256,mix(P['bottom'][1],'ffffff',.35));done((X+512,Y+512,512,256),.75)
 new(256,256,*P['tee']);im.paste(from_tile('finn',256,768,256,150).resize((256*Z,150*Z)),(0,106*Z));soft(lambda q:q.rectangle((0,112*Z,256*Z,256*Z),255),'f0442e',.45,5);rect(0,92,256,108,P['teetrim'])
 if MAP=='Dam':new(256,256,*P['vest']);rect(0,196,256,204,P['vestdk'][0]);im.paste(from_tile('finn',256,768,256,50).resize((256*Z,50*Z)),(0,206*Z))
 done((X,Y+768,256,256),.6)
 load(from_tile('finn',256,768,256,256));soft(lambda q:q.rectangle((0,0,256*Z,256*Z),255),'f0442e',.16,1);done((X+256,Y+768,256,256),.49)
 new(256,256,*P['hair']);[line([(x+4*sin(i),0),(x+7*sin(i*2.1),256)],mix(P['hair'][0],P['hair'][1],random.random()),2) for i,x in enumerate(range(2,256,8))];done((X+512,Y+768,256,256),.4)
 load(from_tile('coco',768,768,256,256));done((X+768,Y+768,256,256),.23,0,1)
 # sixteen small colours: nose, brows, lashes ...
 X,Y,_,_=R['bodysw'];C=dict(blush='f2664c',brow=P['hairdk'][1],lash='1c0f16',white='fff8ec',root=P['hairdk'][0],gloss=P['hair'][1],trim=P['hem'],trim2=P['bottom'][0],sole='2a6cc0',strap='ffd23c',rail='fff1d8',fin='fff1d8',metal='d8a020',band=P['band'][0],flower='fff1d8',dark='16161e')
 for i,(k,c) in enumerate(C.items()):new(64,64,c);done((X+64*(i%4),Y+64*(i//4),64,64),.28 if k=='white' else .5,0,2)
def signs(MAP,P):
 def card(n,a,edge):
  x,y,w,h=R[n];new(w,h,a);[line([(0,v),(w,v+random.uniform(-3,3))],mix(a,'8a5a28',.35),2.5) for v in range(10,h,17)];[d.rectangle((i*Z,i*Z,(w-i)*Z,(h-i)*Z),outline=hx(edge),width=2*Z) for i in(2,)]
 card('card','dca868','b07c3e');txt(384,158,212,'YOUR','2a1610',1.5);txt(384,368,226,'CAR','2a1610',-1.5);done(R['card'],.9,0,4)
 card('tank','dca868','b07c3e');txt(384,72,82,'TO THE','2a1610');txt(384,192,178,'TANK','1c5fae',-1);txt(384,316,88,'PLEASE','c41a1a',1);done(R['tank'],.9,0,4)
 # sleeping mat with stripes, and its end rolled up like a cinnamon bun
 S=dict(Coast=('ff6a4c','17a898','f0a80c'),Desert=('1c6fc4','0aa8a4','f0b41c'),Dam=('c41a1a','1c6fc4','2a9a48'))[MAP];x,y,w,h=R['roll'];new(w,h,*P['mat']);[rect(0,v,w,v+14,S[i%3]) for i,v in enumerate(range(20,h,42))];done(R['roll'],.85)
 new(256,256,P['mat'][1]);q=[(128+120*(i/160)*cos(3.6*tau*i/160),128+120*(i/160)*sin(3.6*tau*i/160)) for i in range(161)];line(q,S[0],13);line(q,mix(S[0],'000000',.35),4);done(R['spiral'],.85)
 x,y,w,h=R['tentside'];new(w,h,*P['tent']);[rect(u,0,u+30,h,P['tentdk'][1]) for u in range(16,w,128)];[dash([(u+4,0),(u+4,h)],'fff4d8',2) for u in range(50,w,128)];done(R['tentside'],.6)
 new(256,256,P['cream'] if 'cream' in P else 'fff4d8')
 # badges: how far he has come
 ell(128,128,126,126,'0a55b4');ell(128,128,108,108,'ffd63c');txt(128,92,40,'2 KM','0b1b30');txt(128,150,34,'CLUB','c41a1a');done(R['patchA'],.7)
 new(256,256,'fff4d8');rect(0,0,256,256,'2a9a48');rect(14,14,242,242,'fff4d8');ell(128,104,54,54,'ffb03a');[poly([(14,242),(14,180),(70,130),(128,190),(180,140),(242,190),(242,242)],'1c6fc4')];txt(128,214,34,'SNACKS','ffffff');done(R['patchB'],.7)
 new(256,256,*SAME['croc'][:2]);[ell(u+(16 if (v//22)%2 else 0),v,11,8,mix(SAME['croc'][0],'0a3a10',.25)) for v in range(8,256,22) for u in range(8,270,32)];done(R['scales'],.85)
 A=dict(Coast=('ff6a4c','fff4d8'),Desert=('1c6fc4','ffffff'),Dam=('2a7a48','fff4d8'))[MAP];new(256,256,A[1]);[rect(u,0,u+32,256,mix(A[0],A[1],.4)) for u in range(0,256,64)];[rect(0,v,256,v+32,mix(A[0],A[1],.4)) for v in range(0,256,64)];[rect(u,v,u+32,v+32,A[0]) for u in range(0,256,64) for v in range(0,256,64)];done(R['plaid'],.85)
 x,y,w,h=R['case'];new(w,h,*P['packlt']);[line([(0,v),(w,v+random.uniform(-5,5))],mix(P['packlt'][0],P['packlt'][1],random.random()),2) for v in range(6,h,9)];rect(0,0,w,20,P['strap'][0]);rect(0,h-20,w,h,P['strap'][0]);[rect(u,0,u+40,h,P['strap'][1]) for u in(70,400)]
 ell(180,130,62,62,'c41a1a');txt(180,130,40,'BATH','ffffff',14);rect(250,190,380,290,'1c6fc4');rect(258,198,372,282,'fff4d8');txt(315,240,20,'NOT YET','1c6fc4',-6);done(R['case'],.6)
if __name__=='__main__':
 for MAP,P in LOOK.items():
  random.seed(5);rnd=np.random.default_rng(5);atlas=Image.new('RGB',(2048,2048),'#1c3a58');orm=Image.new('RGB',(2048,2048),(255,150,0));body(P,MAP);signs(MAP,P)
  for k in SW:
   a,b,r,m=(*P[k],ROUGH[k],0) if k in P else SAME[k];new(128,128,a,b)
   if k in('foam','foamdk'):[ell(random.uniform(0,128),random.uniform(0,128),q,q,mix(a,b,random.uniform(-.0,.45))) for q in(random.uniform(.8,2.6) for _ in range(170))]
   if k in('wood','rope','hat') and MAP!='Dam' or k in('wood','rope'):
    for i in range(30):y=random.uniform(0,128);line([(x,y+3*sin(x*.06+i)) for x in range(-2,132,6)],mix(a,b,random.random()),random.uniform(1,2.4))
   if k in('hair',):[line([(x,0),(x+4*sin(x),128)],mix(a,b,random.random()),2.2) for x in range(2,128,6)]
   if k in('pack','packdk','vest','tent'):[line([(x,y),(x+2.2,y)],mix(a,b,random.uniform(.2,1)),.8) for x in range(0,128,4) for y in range(0,128,4)]
   done(R[k],r,m,4)
  atlas.save('maps/Hitchhiker_%s.png'%MAP);orm.save('maps/Hitchhiker_ORM.png');atlas.save('../work/atlas_%s.png'%MAP);print(MAP)
