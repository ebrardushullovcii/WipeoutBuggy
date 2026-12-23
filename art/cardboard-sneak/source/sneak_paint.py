# Paints the sneak's pictures for the coast, the desert and the dam, and one roughness/metal picture each. Needs Pillow and NumPy. python sneak_paint.py
# Face, skin and eyes use the drawing kit of the crowd (../../surfers/crowd/source/paint.py), so he looks like one of them. The cardboard is painted the way he would: fast, too bright, and over the line.
import os,sys,random
from math import *
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.dont_write_bytecode=True;sys.path[:0]=[HERE,HERE+'/../../surfers/crowd/source']
import paint as C
from paint import Art,P,RECT,SWATCH,PAD,ROUGH,bez,mixc
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from regions import R,SW
import card
FONT=HERE+'/../../screens/fonts/BowlbyOne-Regular.ttf';WHITE='#ffffff'
P['sneak']=dict(skin='#f2b48c',light='#ffcda8',blush='#f0785e',lip='#b8483c',hair='#54351d',root='#3a2415',gloss='#8c5f36',brow='#3d2616',iris=('#10321c','#6cc04c'),sole='#54351d',strap=WHITE,rail=WHITE,fin=WHITE,trim=WHITE,trim2=WHITE,band=WHITE,flower='#ffd23c')
LOOK={'coast':dict(war=('#2fa53c','#1c7a30','#6fd850'),cloth=(WHITE,'#eef2f6'),heart='#f0344e'),'desert':dict(war=('#929ca6','#6d7680','#c0c8ce'),cloth=('#fff7dc','#f6e8bf'),heart='#1f9fb4'),'dam':dict(war=('#2f8644','#1a5a30','#5cb452'),cloth=('#8ec4f4','#72aee6'),heart='#ffffff')}
def heart(a,x,y,r,c,t=0,asp=2.0):
 q=[(r*.062*16*sin(u)**3,-r*.062*(13*cos(u)-5*cos(2*u)-2*cos(3*u)-cos(4*u))) for u in(tau*i/40 for i in range(40))];a.poly([(x+(p*cos(t)-s*sin(t)),y+asp*(p*sin(t)+s*cos(t))) for p,s in q],c)
def face(l):
 p=P['sneak'];a=Art('face',mixc(p['skin'],p['lip'],.10),p['skin']);a.soft(.5,.5,.17,.5,p['light'],.85)
 for s in(-1,1):a.soft(.5+s*.12,.63,.038,.075,p['blush'],.65);a.soft(.5+s*.07,.42,.055,.075,p['lip'],.25)
 # half painted. Then the paint was gone, because the tree needed it more
 g,dk,lt=l['war'];random.seed(4);edge=[(.497+.012*sin(i*1.9)+random.uniform(-.006,.006),i/26) for i in range(27)];a.poly([(0,0)]+edge+[(0,1)],g)
 for i in range(70):
  x=random.uniform(.22,.485);y=random.uniform(.0,1);h=random.uniform(.03,.10);a.line([(x,y),(x+random.uniform(-.006,.006),y+h)],mixc(g,random.choice((dk,lt)),random.uniform(.15,.55)),random.uniform(4,11))
 for y,k in((.12,.045),(.30,.030),(.56,.036),(.93,.05)):a.line([(.495,y),(.495+k,y+.012)],g,13)       # where the brush slipped
 for k in(0,1,2):a.line(bez([(.592+.004*k,.585+.050*k),(.620,.600+.050*k),(.652-.006*k,.580+.050*k)]),g,10)        # and three fingers on the other cheek
 # the grin of somebody who is not here
 L,R_=(.408,.728),(.592,.728);up=bez([L,(.45,.772),(.55,.772),R_]);dn=bez([L,(.418,.905),(.582,.905),R_]);ou=[(.5+(x-.5)*1.07,.815+(y-.815)*1.30) for x,y in up+dn[::-1]]
 a.poly(ou,mixc(p['lip'],p['skin'],.25));a.poly(up+dn[::-1],'#fff9e6');[a.line([(.5+x,np.interp(.5+x,*zip(*up))+.006),(.5+x,np.interp(.5+x,*zip(*dn))-.010)],'#c9b9a4',3) for x in(-.062,-.040,-.0165,.0075,.031,.054)];mid=bez([(.412,.752),(.45,.836),(.55,.836),(.588,.752)]);a.line(mid,'#8a5a4c',4.5);a.line(up+dn[::-1]+up[:1],'#6a2a26',5)
 for s in(-1,1):a.line(bez([(.5+s*.098,.690),(.5+s*.108,.725),(.5+s*.098,.765)]),mixc(p['skin'],p['lip'],.55) if s>0 else dk,5)
 return a.done(.8)
def him(where):
 p=P['sneak'];l=LOOK[where];A={'face':face(l),'skin':C.skin('sneak','skin').done(.9)};t=C.skin('sneak','torso');sh=mixc(p['skin'],p['blush'],.45)
 for s in(-1,1):       # you can count his ribs
  for k in range(4):t.line(bez([(.5+s*.030,.50+.085*k),(.5+s*.080,.485+.085*k),(.5+s*.125,.535+.085*k)]),sh,5)
  t.oval(.5+s*.075,.40,.0105,.021,mixc(p['skin'],p['blush'],.75))
 t.line([(.5,.36),(.5,.80)],mixc(p['skin'],p['blush'],.25),5);t.oval(.5,.915,.006,.013,mixc(p['skin'],p['lip'],.6));A['torso']=t.done(1)
 b=Art('bottom',*l['cloth']);[heart(b,(i+.5*(j%2))/8+.03,.13+.25*j,.036,l['heart'],(-.25,.2,.0,.3)[(i+j)%4]) for j in range(4) for i in range(9)];b.rect(0,.955,1,1,l['heart']);A['bottom']=b.done(1.4);A['arm']=C.skin('sneak','arm').done(.9)
 h=Art('hair',p['gloss'],p['root']);h.soft(.5,.55,1,.5,p['hair'],.95);A['hair']=h.done(.8);e=Art('eye',p['iris'][0],p['iris'][1]);random.seed(5)
 for i in range(90):t=random.random()*tau;r=random.uniform(.31,.46);e.line([(.5+.2*cos(t),.5+.2*sin(t)),(.5+r*cos(t),.5+r*sin(t))],mixc(p['iris'][0],p['iris'][1],random.random()),1.5)
 e.oval(.5,.47,.29,.32,'#0f0a1c');e.oval(.32,.265,.12,.12,WHITE);e.oval(.645,.67,.047,.047,'#eaffdc');A['eye']=e.done(.3)
 for k in SWATCH:A[k]=Art(k,{'white':'#fff8e9','lash':C.INK,'metal':'#ffbf44','dark':'#14101c'}.get(k) or p[k]).done(.8)
 return A
# ---------------------------------------------------------------- everything else
Z=2;hx=lambda c:tuple(int(c.lstrip('#')[i:i+2],16) for i in(0,2,4)) if type(c)==str else tuple(c)
def mix(a,b,t):return tuple(round(max(0,min(255,x*(1-t)+y*t))) for x,y in zip(hx(a),hx(b)))
def canvas(n,a,b=None):
 global im,d,W,H
 random.seed(n);W,H=R[n][2]*Z,R[n][3]*Z;im=Image.new('RGB',(W,H),hx(a));d=ImageDraw.Draw(im)
 if b:
  for y in range(H):d.line((0,y,W,y),mix(a,b,1-y/H))
def field(w,h,k,k2=None):a=rnd.normal(0,1,(max(2,h//(k2 or k)),max(2,w//k))).astype('f');return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))
def stamp(n,rough=.35,metal=0,noise=2.5):
 x,y,w,h=R[n];a=np.asarray(im.resize((w,h),Image.Resampling.LANCZOS)).astype(float);f=field(w,h,2)*.45+field(w,h,14)*.7+field(w,h,46)*.8;atlas.paste(Image.fromarray(np.uint8((a*(1+.0075*noise*f[:,:,None])).clip(0,255))),(x,y))
 r=(rough+.022*field(w,h,9)+.03*field(w,h,40)).clip(.04,1);o=np.zeros((h,w,3),np.uint8);o[...,0]=255;o[...,1]=np.uint8(r*255);o[...,2]=round(metal*255);orm.paste(Image.fromarray(o),(x,y))
def ell(x,y,a,b,c):d.ellipse(((x-a)*Z,(y-b)*Z,(x+a)*Z,(y+b)*Z),hx(c))
def rect(x,y,u,v,c):d.rectangle((x*Z,y*Z,u*Z,v*Z),hx(c))
def line(p,c,w):
 d.line([(x*Z,y*Z) for x,y in p],hx(c),max(1,int(w*Z)),joint='curve')
 for x,y in(p[0],p[-1]):ell(x,y,w/2,w/2,c)
def words(x,y,s,t,c,turn=0,wob=0,wide=0,alpha=1,to=None):
 # letters one by one, each a little crooked, like somebody in a hurry
 global im,d
 f=ImageFont.truetype(FONT,int(s*Z))
 while wide and f.getlength(t)>wide*Z:s*=.98;f=ImageFont.truetype(FONT,int(s*Z))
 L=f.getlength(t);w,h=int(L+4*s*Z),int(4*s*Z);m=Image.new('L',(w,h),0);q=2*s*Z
 for ch in t:
  k=Image.new('L',(w,h),0);ImageDraw.Draw(k).text((q,h/2+random.uniform(-wob,wob)*s*Z*.5),ch,255,font=f,anchor='lm');k=k.rotate(random.uniform(-wob,wob)*40,Image.Resampling.BICUBIC,center=(q+f.getlength(ch)/2,h/2));m.paste(255,(0,0),k);q+=f.getlength(ch)
 m=m.rotate(turn,Image.Resampling.BICUBIC,expand=True)
 if alpha<1:m=Image.fromarray(np.uint8(np.asarray(m)*alpha*(np.asarray(Image.fromarray(np.random.default_rng(3).normal(.92,.16,(m.height//5,m.width//5)).astype('f')).resize(m.size,Image.Resampling.BICUBIC)).clip(.3,1))))
 im.paste(hx(c),(round(x*Z-m.width/2),round(y*Z-m.height/2)),m);d=ImageDraw.Draw(im)
def bare(n):
 # corrugated cardboard: faint lines, a few flecks and stains
 global im,d
 canvas(n,'c9975e');w,h=R[n][2:];a=np.asarray(im).astype(float);yy=np.arange(H)[:,None,None];a*=1+.022*np.sin(yy*tau/(9.0*Z/2))+.030*field(W,H,150)[...,None]+.016*field(W,H,120,5)[...,None];im=Image.fromarray(np.uint8(a.clip(0,255)));d=ImageDraw.Draw(im)
 for i in range(420):x,y=random.uniform(0,w),random.uniform(0,h);line([(x,y),(x+random.uniform(2,8),y+random.uniform(-.6,.6))],mix('c9975e',random.choice(('8a5f34','efd2a4')),random.uniform(.2,.5)),random.uniform(.6,1.3))
Q=lambda p:tuple(4+v*(1016/1024) for v in card.px(p,1024,1024))      # metres to the pixels of front and back, with the rim of 4 the builder leaves
def daub(p,base,cols,n,ln,wd,ang,k=(.25,.8)):
 # fills an outline with paint and visible strokes of the brush. ang(x,z): direction in degrees
 global im,d
 q=[Q(a) for a in p];m=Image.new('L',(W,H),0);ImageDraw.Draw(m).polygon([(x*Z,y*Z) for x,y in q],255);keep=im;im=im.copy();d=ImageDraw.Draw(im);d.polygon([(x*Z,y*Z) for x,y in q],hx(base));xs=[a[0] for a in p];zs=[a[1] for a in p]
 for i in range(n):
  x,z=random.uniform(min(xs),max(xs)),random.uniform(min(zs),max(zs));t=radians(ang(x,z)+random.uniform(-9,9));l=ln*random.uniform(.6,1.4);b=random.uniform(-.25,.25);a=[Q((x+l*(u-.5)*cos(t)-b*l*(u-u*u)*sin(t),z+l*(u-.5)*sin(t)+b*l*(u-u*u)*cos(t))) for u in(0,.25,.5,.75,1)];line(a,mix(base,random.choice(cols),random.uniform(*k)),wd*random.uniform(.5,1.3))
 keep.paste(im,(0,0),m);im=keep;d=ImageDraw.Draw(im)
def wobbly(p,c,w,closed=True,j=1.2):
 q=[Q(a) for a in p];q=q+q[:1] if closed else q;o=[]
 for a,b in zip(q,q[1:]):
  n=max(1,int(hypot(b[0]-a[0],b[1]-a[1])/22))
  for i in range(n):o.append((a[0]+(b[0]-a[0])*i/n+random.uniform(-j,j),a[1]+(b[1]-a[1])*i/n+random.uniform(-j,j)))
 o.append(q[-1])
 for i,(a,b) in enumerate(zip(o,o[1:])):line([a,b],c,w*(1+.22*sin(i*.9)))
def tapes(L):
 for x,z,l,t in L:
  c=Q((x,z));a=radians(t);u=(cos(a),-sin(a));v=(sin(a),cos(a));l*=462/2;w=19;E=[(c[0]+u[0]*p*l+v[0]*q*w,c[1]+u[1]*p*l+v[1]*q*w) for p,q in [(-1,-1),(1,-1)]+[(1+.05*(k%2),-1+k/4) for k in range(1,8)]+[(1,1),(-1,1)]+[(-1-.05*(k%2),1-k/4) for k in range(1,8)]]
  d.polygon([((x+2)*Z,(y+4)*Z) for x,y in E],mix('8a5f34','5a3a20',.4));d.polygon([(x*Z,y*Z) for x,y in E],hx('b4bfc7'))
  for k in(-.55,-.1,.4,.72):line([(c[0]-u[0]*l*.95+v[0]*k*w,c[1]-u[1]*l*.95+v[1]*k*w),(c[0]+u[0]*l*.95+v[0]*k*w,c[1]+u[1]*l*.95+v[1]*k*w)],('d9e0e5','98a4ad')[k>0],2.2)
  for k in(-.6,-.15,.35):line([(c[0]+u[0]*k*l-v[0]*w*.8,c[1]+u[1]*k*l-v[1]*w*.8),(c[0]+u[0]*(k+.08)*l+v[0]*w*.8,c[1]+u[1]*(k+.08)*l+v[1]*w*.8)],'dfe6ea',1.4)
def painted_eyes():
 # for the versions far away, which have no holes
 for s in(-1,1):x,y=Q((s*card.EYE[0],card.EYE[1]));a,b=card.EYER[0]*462,card.EYER[1]*450;ell(x,y,a*1.02,b*1.02,'2a1a12');ell(x,y+2,a*.90,b*.90,'fff8e9');ell(x-s*3,y+4,a*.62,b*.62,'4f9a3c');ell(x-s*3,y+4,a*.40,b*.42,'0f0a1c');ell(x-s*3-10,y-10,8,9,'ffffff')
def front(where):
 bare('front');sh=card.shapes(where)
 if where=='coast':
  for n,p in sh:
   if n=='frond':
    a,t=p[0],p[len(p)//2-1];g=degrees(atan2(t[1]-a[1],t[0]-a[0]));daub(p,'2fc046',('8cf05a','1b9a3a','c8ff78'),90,.20,9,lambda x,z:g+ (70 if (x*7+z*5)%1<.5 else -70)*.35);wobbly(p,'12652e',9);h=len(p)//2;wobbly([((p[i][0]+p[-1-i][0])/2,(p[i][1]+p[-1-i][1])/2) for i in range(1,h-1)],'12652e',5,False)
   if n=='trunk':
    daub(p,'a8622c',('d98d48','7c421a','efae66'),240,.22,12,lambda x,z:90);wobbly(p,'5a2c12',10)
    for i,z in enumerate((.66,.90,1.14,1.37,1.60,1.80)):hw=np.interp(z,[.43,1.05,1.68,1.98],[.505,.462,.355,.285]);wobbly([(hw*u,z-.055*(1-u*u)+.012*sin(5*u+i)) for u in np.linspace(-1,1,12)],'5a2c12',8,False)
   if n=='nut':daub(p,'ff9a2e',('ffc05a','e87410'),40,.12,9,lambda x,z:30);wobbly(p,'7a3608',9);x,z=np.mean(p,0);wobbly([(x-.055,z+.05),(x-.02,z+.075)],'fff0c8',9,False)
  tapes(((-.44,.56,.22,12),(.44,.53,.22,-8),(-.36,1.79,.20,-14)))
 if where=='desert':
  n,p=sh[0];daub(p,'9aa6b2',('c4ced8','7b8794','dfe6ec'),420,.24,15,lambda x,z:38)
  F=[('c8d2dc',[(-.31,2.06),(-.12,2.36),(.17,2.43),(.10,2.08),(-.12,1.86)]),('b2bdc8',[(.17,2.43),(.44,2.24),(.56,1.98),(.34,1.86),(.10,2.08)]),('6f7b88',[(.80,1.72),(.90,1.36),(1.04,.92),(1.0,.43),(.70,.43),(.62,1.05)]),('808c99',[(.56,1.98),(.80,1.72),(.62,1.05),(.40,1.34),(.34,1.86)]),('b8c2cc',[(-.955,.66),(-.80,.93),(-.565,1.15),(-.44,.92),(-.62,.60)]),('75818e',[(-.90,.43),(-.955,.66),(-.62,.60),(-.44,.43)])]
  for c,q in F:daub(q,c,('d6dee6','6a7684'),70,.20,13,lambda x,z:52,(.12,.45));wobbly(q,'56616d',4,True)
  wobbly(p,'38424e',11)
  for q in([(-.30,1.36),(-.18,1.27),(-.22,1.17),(-.10,1.10)],[(.44,1.62),(.52,1.50),(.47,1.40),(.56,1.30)],[(.02,2.30),(.05,2.18),(-.03,2.10)]):wobbly(q,'38424e',6,False)
  # one flower, so that nobody gets suspicious
  for k in range(6):a=tau*k/6;x,z=-.70+.055*cos(a),.80+.055*sin(a);q=Q((x,z));ell(*q,16,16,'ffe14a')
  ell(*Q((-.70,.80)),11,11,'ffffff');wobbly([(-.70,.74),(-.69,.60),(-.71,.47)],'3f9a48',7,False);tapes(((.86,1.60,.24,-52),(-.74,.52,.22,14),(.86,.56,.22,-10)))
 if where=='dam':
  for n,p in sh:
   daub(p,'23803a',('3fae48','155a2a','6cd052'),150,.10,10,lambda x,z:(x*190+z*140)%180,(.2,.75))
   x,z=np.mean(p,0);r=max(a[0] for a in p)-x
   for k in range(16):
    a=random.uniform(0,tau);q=r*sqrt(random.random())*.82;u,v=x+q*cos(a),z+q*sin(a);t=random.uniform(0,tau);wobbly([(u-.035*cos(t),v-.035*sin(t)),(u+.035*cos(t),v+.035*sin(t))],random.choice(('58c04c','8ae060','3a9a44')),11,False,.5)
   wobbly([q for q in p],'0f4420',8)
  for x,z in((-.72,.92),(-.62,1.10),(.70,1.45),(.86,.98),(.42,1.93),(.05,2.24),(-.16,2.04),(.72,.62),(-.60,.62)):
   q=Q((x,z));[ell(q[0]+u,q[1]+v,11,11,'0f4420') or ell(q[0]+u,q[1]+v,8.5,8.5,'ff5a78') or ell(q[0]+u-3,q[1]+v-3,2.6,2.6,'ffe0e6') for u,v in((-9,0),(9,-3),(1,12))]
  tapes(((-.74,.52,.22,14),(.82,.55,.22,-10),(.72,1.60,.20,-60)))
 painted_eyes();stamp('front',.72)
def back(where):
 # the side nobody is supposed to see. It used to be a box for a fridge
 global im,d
 bare('back');w=card.WORD[where];M=lambda x,z:(1024-Q((x,z))[0],Q((x,z))[1])      # seen from behind, left and right are swapped
 T={'coast':((-.09,2.10),.62),'desert':((-.02,2.10),.52),'dam':((-.05,2.06),.52)}[where];x,y=M(*T[0]);words(x,y-36,60,'BACK OF','2b1d16',0,.10,T[1]*440);words(x,y+34,88,w,'2b1d16',0,.10,T[1]*440)
 # the old print, upside down of course
 x,y=M(-.13,.72);ink='8a4a24'
 words(x,y-10,74,'FRIDGE',ink,180,0,232,.8);words(x,y-66,30,'THIS WAY UP',ink,180,0,190,.8)
 for s in(-1,1):a=x+s*132;d.polygon([(u*Z,v*Z) for u,v in((a-9,y-70),(a+9,y-70),(a+9,y+4),(a+24,y+4),(a,y+36),(a-24,y+4),(a-9,y+4))],mix('c9975e',ink,.78))
 for s in(-1,1):          # paint that ran around the edge, and where he tested the brush
  x,y=M(s*.40,1.36);[line([(x+k*13,y+random.uniform(-6,6)),(x+k*13+random.uniform(-5,5),y+random.uniform(28,60))],mix('c9975e',{'coast':'2fc046','desert':'9aa6b2','dam':'23803a'}[where],.85),9) for k in range(3)]
 stamp('back',.9)
for K,MAP in enumerate(('coast','desert','dam')):
 if len(sys.argv)>1 and MAP not in sys.argv[1:]:continue
 rnd=np.random.default_rng(5);atlas=Image.new('RGB',(2048,2048),'#7a5a50');orm=Image.new('RGB',(2048,2048),(255,130,0))
 for n,(*cs,r,m) in SW.items():
  canvas(n,*cs[K])
  if n in('hair','hairlt'):[line([(x,0),(x+random.uniform(-6,6),128)],mix(im.getpixel((5,128)),mix(*cs[K],random.random()),.16),2.6) for x in range(0,128,8)]
  if n in('wood','twig'):[line([(x,0),(x+random.uniform(-6,6),128)],mix(*cs[K],random.uniform(.2,.95)),1.6) for x in range(0,128,6)]
  if n=='rope':[line([(x,128),(x+20,0)],mix(*cs[K],random.random()),3) for x in range(-24,128,7)]
  if n=='tape':[line([(0,y),(128,y)],mix(*cs[K],random.uniform(.1,1)),2) for y in range(0,128,9)]
  if n in('leaf','leaf2'):line([(64,0),(64,128)],mix(cs[K][0],'000000',.2),5);[line([(64,y),(64+s*60,y-26)],mix(cs[K][0],'000000',.1),2.4) for y in range(14,150,17) for s in(-1,1)]
  if n=='rock':[ell(random.uniform(0,128),random.uniform(0,128),random.uniform(1,4),random.uniform(1,3),mix(*cs[K],random.uniform(-.2,1.2))) for _ in range(90)]
  stamp(n,r,m)
 for k,b in him(MAP).items():
  x,y,w,h=RECT[k];e=np.pad(np.asarray(b),((PAD,PAD),(PAD,PAD),(0,0)),'edge');b=Image.fromarray(e);ro=round(255*ROUGH.get(k,.55))
  if x<1024:atlas.paste(b,(x,y));orm.paste((255,ro,0),(x,y,x+w,y+h))
  else:q=(1024+(x-1536)//2,(y-512)//2);atlas.paste(b.resize((w//2,h//2),Image.Resampling.LANCZOS),q);orm.paste((255,ro,164 if k=='metal' else 0),(*q,q[0]+w//2,q[1]+h//2))
 # the edge of the cardboard, one metre long
 canvas('edge','dcb27a');w,h=R['edge'][2:];rect(0,0,w,h,'8a5f34')
 for i in range(0,w,10):line([(i-2,h-10),(i+5,10),(i+12,h-10)],'d8ac74',3)
 rect(0,0,w,10,'d9ae76');rect(0,h-10,w,h,'d9ae76');stamp('edge',.92)
 # the sign, on a nicer piece of the box
 canvas('sign','e3bd86');w,h=R['sign'][2:];[line([(0,y),(w,y)],mix('e3bd86','b98650',.28),1) for y in range(3,h,6)];wobble=[(x,y) for x,y in((9,9),(w-9,11),(w-10,h-10),(11,h-8),(9,9))];line(wobble,'5a3018',7);words(w/2,72,86,'JUST A','4a2412',0,.09,w-120);words(w/2,168,150,card.WORD[MAP],'4a2412',0,.08,w-70);stamp('sign',.85)
 canvas('scarf','fff6e2');w,h=R['scarf'][2:];[rect(x,0,x+32,h,'3f86d8') for x in range(0,w,64)];[line([(x,y),(x+4,y+5),(x+8,y)],mix('fff6e2' if (x//32)%2 else '3f86d8','1c3a58',.18),1.4) for y in range(2,h,8) for x in range(0,w,8)];stamp('scarf',.95,0,3)
 front(MAP);back(MAP);atlas.save(HERE+'/maps/Sneak_%s.png'%MAP.capitalize());orm.save(HERE+'/maps/Sneak_%s_ORM.png'%MAP.capitalize());print(MAP,'painted',[len(card.outline(MAP,t)) for t in(.006,.014,.035,.075)])
