# Paints the mum's picture for the coast, the desert and the dam, and one roughness/metal picture each. Needs Pillow and NumPy. python mum_paint.py
# Face, skin and eyes use the drawing kit of the crowd (../../surfers/crowd/source/paint.py), so she looks like one of them.
import os,sys,random
from math import *
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.dont_write_bytecode=True;sys.path[:0]=[HERE,HERE+'/../../surfers/crowd/source']
import paint as C
from paint import Art,P,RECT,SWATCH,PAD,ROUGH,bez,mixc
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from regions import R,SW
FONT=HERE+'/../../screens/fonts/BowlbyOne-Regular.ttf';WHITE='#ffffff'
P['mum']=dict(skin='#efb088',light='#fccaa6',blush='#f08672',lip='#c8283c',hair='#7a3a1c',root='#4a1e10',gloss='#b4622e',brow='#4a2012',iris=('#2c1408','#b4743a'),sole='#c01436',strap='#ffd0d8',rail=WHITE,fin=WHITE,trim=WHITE,trim2=WHITE,band=WHITE,flower='#ffd23c')
LOOK={'coast':dict(suit='#e02444',low='#c81a3c',dot=WHITE,sole='#c01436',strap='#ffd0d8'),'desert':dict(suit='#20407a',low='#183064',dot=WHITE,sole='#183064',strap='#86e6e0'),'dam':dict(suit='#f0487a',low='#e03a6c',dot=WHITE,sole='#e8ecec',strap='#ffffff')}
def dots(a,nx,ny,rx,ry,c,y0=0,y1=1):
 for j in range(ny):
  for i in range(nx+1):a.oval((i+.5*(j%2))/nx,y0+(j+.5)/ny*(y1-y0),rx,ry,c)
def face(where):
 p=P['mum'];a=Art('face',mixc(p['skin'],p['lip'],.10),p['skin']);a.soft(.5,.5,.17,.5,p['light'],.9)
 for s in(-1,1):a.soft(.5+s*.118,.635,.040,.080,p['blush'],.72);a.soft(.5+s*.07,.42,.055,.075,'#e88a78',.30)
 # she is in the middle of a sentence. She always is
 L,R_,top,bot=(.418,.728),(.582,.728),.765,.905
 lipu=bez([L,(.452,.700),(.482,.722),(.5,.742),(.518,.722),(.548,.700),R_]);lipd=bez([L,(.425,.985),(.575,.985),R_]);a.poly(lipu+lipd[::-1],p['lip'])
 hi=bez([(.462,.918),(.48,.934),(.52,.934),(.538,.918)]);a.line(hi,'#f08088',5)
 up=bez([(.432,.744),(.47,.752),(.53,.752),(.568,.744)]);dn=bez([(.432,.744),(.445,.925),(.555,.925),(.568,.744)]);a.poly(up+dn[::-1],'#431424')
 tg=[(x,max(y,.846)) for x,y in dn];a.poly([(x,y) for x,y in tg if .448<x<.552],'#ff6d72')
 a.poly([(x,y+.004) for x,y in up[4:-4]]+[(x,y+.030) for x,y in up[4:-4]][::-1],'#fff9e6')
 for s in(-1,1):
  a.line(bez([(.5+s*.103,.672),(.5+s*.116,.705),(.5+s*.113,.755)]),mixc(p['skin'],p['lip'],.42),4)                      # the lines of somebody who smiles a lot
  for k in(0,1):a.line(bez([(.5+s*(.166+.006*k),.500+.036*k),(.5+s*(.180+.004*k),.494+.050*k)]),mixc(p['skin'],p['lip'],.34),3)
 a.oval(.5+.075,.690,.0034,.0066,'#5a2414')
 if where=='desert':       # sun cream, rubbed in the way she does it to everybody
  for s in(-1,1):a.line(bez([(.5+s*.092,.600),(.5+s*.118,.612),(.5+s*.146,.590)]),'#ffffff',15);a.line(bez([(.5+s*.100,.645),(.5+s*.120,.655),(.5+s*.142,.636)]),'#fff8ee',12)
 return a.done(.8)
def suit(l):
 c=l['suit'];a=C.suit('mum',c,strap=.05);b=C.suit('mum','#00ff00',strap=.05);m=Image.fromarray(np.uint8((np.abs(np.asarray(b.im).astype(int)-np.array([0,255,0])).sum(-1)<60)*255));t=Art('torso',c);dots(t,8,4,.027,.060,l['dot'],.02,1.02)
 a.im.paste(t.im,(0,0),m);a.d=ImageDraw.Draw(a.im);return a
def her(where):
 p=P['mum'];l=LOOK[where];A={'face':face(where),'skin':C.skin('mum','skin').done(.9)}
 A['torso']=(suit(l) if where!='dam' else Art('torso',l['suit'])).done(1.2);low=Art('bottom',l['suit'],l['low']);dots(low,9,3,.022,.055,l['dot']) if where!='dam' else 0;A['bottom']=low.done(1.2);A['arm']=C.skin('mum','arm').done(.9)
 h=Art('hair',p['gloss'],p['root']);h.soft(.5,.55,1,.5,p['hair'],.95);random.seed(3)
 for i in range(46):x=random.random();h.line(bez([(x,0),(x+.04,.33),(x-.05,.6),(x,1)],12),mixc(p['hair'],random.choice([p['gloss'],p['root']]),.45),random.choice([1,2,3]))
 A['hair']=h.done(.8);e=Art('eye',p['iris'][0],p['iris'][1]);random.seed(5)
 for i in range(90):t=random.random()*tau;r=random.uniform(.31,.46);e.line([(.5+.2*cos(t),.5+.2*sin(t)),(.5+r*cos(t),.5+r*sin(t))],mixc(p['iris'][0],p['iris'][1],random.random()),1.5)
 e.oval(.5,.47,.31,.34,'#0f0a1c');e.oval(.32,.265,.12,.12,WHITE);e.oval(.645,.67,.047,.047,'#fff0dc');A['eye']=e.done(.3)
 for k in SWATCH:A[k]=Art(k,{'white':'#fff8e9','lash':C.INK,'metal':'#ffbf44','dark':'#14101c','sole':l['sole'],'strap':l['strap']}.get(k) or p[k]).done(.8)
 return A
# ---------------------------------------------------------------- everything else
Z=2;hx=lambda c:tuple(int(c.lstrip('#')[i:i+2],16) for i in(0,2,4)) if type(c)==str else tuple(c)
def mix(a,b,t):return tuple(round(x*(1-t)+y*t) for x,y in zip(hx(a),hx(b)))
def canvas(n,a,b=None):
 global im,d,W,H
 random.seed(n);W,H=R[n][2]*Z,R[n][3]*Z;im=Image.new('RGB',(W,H),hx(a));d=ImageDraw.Draw(im)
 if b:
  for y in range(H):d.line((0,y,W,y),mix(a,b,1-y/H))
def field(w,h,k):a=rnd.normal(0,1,(max(2,h//k),max(2,w//k))).astype('f');return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))
def stamp(n,rough=.35,metal=0,noise=2.5):
 x,y,w,h=R[n];a=np.asarray(im.resize((w,h),Image.Resampling.LANCZOS)).astype(float);f=field(w,h,2)*.45+field(w,h,14)*.7+field(w,h,46)*.8;atlas.paste(Image.fromarray(np.uint8((a*(1+.0075*noise*f[:,:,None])).clip(0,255))),(x,y))
 r=(rough+.022*field(w,h,9)+.03*field(w,h,40)).clip(.04,1);o=np.zeros((h,w,3),np.uint8);o[...,0]=255;o[...,1]=np.uint8(r*255);o[...,2]=round(metal*255);orm.paste(Image.fromarray(o),(x,y))
def ell(x,y,a,b,c):d.ellipse(((x-a)*Z,(y-b)*Z,(x+a)*Z,(y+b)*Z),hx(c))
def rect(x,y,u,v,c):d.rectangle((x*Z,y*Z,u*Z,v*Z),hx(c))
def line(p,c,w):
 d.line([(x*Z,y*Z) for x,y in p],hx(c),int(w*Z),joint='curve')
 for x,y in(p[0],p[-1]):ell(x,y,w/2,w/2,c)
def txt(x,y,s,t,c,o=0,oc='0b1b30',wide=0):
 f=ImageFont.truetype(FONT,int(s*Z))
 if wide:
  while f.getbbox(t,stroke_width=int(o*Z))[2]>wide*Z:s*=.97;f=ImageFont.truetype(FONT,int(s*Z))
 d.text((x*Z,y*Z),t,hx(c),font=f,anchor='mm',stroke_width=int(o*Z),stroke_fill=hx(oc))
def straw(dk,lt,rings):
 # plaited straw: rows around the hat, every row a rope of slanted stitches
 h=R['brim'][3];w=R['brim'][2];q=h/rings
 for j in range(rings):
  y=j*q;rect(0,y,w,y+q,mix(dk,lt,.55+.30*(j%2)))
  for i in range(-1,int(w/13)+2):x=i*13+(j%2)*6;line([(x,y+q-1.5),(x+9,y+1.5)],mix(dk,lt,random.uniform(.55,1)),3.2)
  line([(0,y),(w,y)],mix(dk,lt,.05),1.7)
for K,MAP in enumerate(('coast','desert','dam')):
 rnd=np.random.default_rng(5);atlas=Image.new('RGB',(2048,2048),'#7a5a50');orm=Image.new('RGB',(2048,2048),(255,130,0));C_=lambda n,i=1:SW[n][K][i]
 for n,(*cs,r,m) in SW.items():
  canvas(n,*cs[K])
  if n in('towel','slipper'):
   for i in range(500):x,y=random.uniform(0,128),random.uniform(0,128);ell(x,y,1.5,1.5,mix(*cs[K],random.uniform(.2,1.3)) if 0 else mix(cs[K][1],cs[K][0],random.uniform(0,.8)))
  if n=='rope':[line([(x,128),(x+20,0)],mix(*cs[K],random.random()),3) for x in range(-24,128,7)]
  if n in('hair','hairlt'):[line([(x,0),(x+random.uniform(-6,6),128)],mix(*cs[K],random.uniform(.35,.75)),1.2) for x in range(0,128,9)]
  stamp(n,r,m)
 for k,b in her(MAP).items():
  x,y,w,h=RECT[k];e=np.pad(np.asarray(b),((PAD,PAD),(PAD,PAD),(0,0)),'edge');b=Image.fromarray(e);ro=round(255*ROUGH.get(k,.55))
  if x<1024:atlas.paste(b,(x,y));orm.paste((255,ro,0),(x,y,x+w,y+h))
  else:q=(1024+(x-1536)//2,(y-512)//2);atlas.paste(b.resize((w//2,h//2),Image.Resampling.LANCZOS),q);orm.paste((255,ro,164 if k=='metal' else 0),(*q,q[0]+w//2,q[1]+h//2))
 # the brim: around the hat from left to right, from the middle (bottom) to the rim (top)
 if MAP=='dam':       # oilskin with seams
  canvas('brim',C_('hat',0),C_('hat'));w,h=R['brim'][2:]
  for i in range(16):x=i*w/16;line([(x,0),(x,h)],C_('hatdk'),4);line([(x+7,0),(x+7,h)],'d8f0ff',1.6)
  for y in(80,150,226,300):line([(0,y),(w,y)],mix(C_('hatdk'),C_('hat'),.35),2.5)
 else:canvas('brim',C_('hat'));w,h=R['brim'][2:];straw(C_('hat',0),C_('hat'),18)
 rect(0,0,w,46,'ffffff');[line([(x,46),(x+16,2)],'dfe6e8',2.5) for x in range(0,w,24)];line([(0,47),(w,47)],mix(C_('hatdk',0),C_('hatdk'),.4),4);stamp('brim',.36 if MAP=='dam' else .75)
 # the bag. Whatever happens, she has something for it in there
 a,b,t={'coast':('0fa39c','fff6e2','c81a3c'),'desert':('fff6e2','20407a','20407a'),'dam':('fff6e2','2a7fd4','2a5fae')}[MAP];canvas('bagA',b);w,h=R['bagA'][2:];n=16
 for i in range(0,n,2):rect(i*w/n,0,(i+1)*w/n,h,a)
 for y in range(0,h,7):line([(0,y),(w,y)],mix(a,'000000',.35),.0) if 0 else None
 for q in range(4):       # a label in the middle of each side, two around the whole bag
  if q%2:continue
  x=w*(q*.25+.25);d.rounded_rectangle(((x-198)*Z,(h*.55-128)*Z,(x+198)*Z,(h*.55+128)*Z),26*Z,fill=hx('fffaf0'),outline=hx(t),width=9*Z);[ell(x+sx*178,h*.55+sy*108,6,6,t) for sx in(-1,1) for sy in(-1,1)]
  txt(x,h*.55-52,100,'JUST IN',t,wide=340);txt(x,h*.55+52,122,'CASE',t,wide=340)
 rect(0,0,w,52,t);[line([(x,14),(x+10,14)],'ffffff',2.5) for x in range(0,w,20)];[line([(x,38),(x+10,38)],'ffffff',2.5) for x in range(0,w,20)];rect(0,h-40,w,h,t)
 g=np.asarray(im).copy();yy=np.arange(g.shape[0]//1)[:,None,None];g=(g*(.965+.035*np.sin(yy*pi/5.0))).clip(0,255).astype(np.uint8);im=Image.fromarray(g);d=ImageDraw.Draw(im);stamp('bagA',.85,0,4)
 w,h=R['skirt'][2:];canvas('skirt',LOOK[MAP]['low'],LOOK[MAP]['suit']);[ell((i+.5*(j%2))*w/12,28+j*62,22,22,WHITE) for j in range(4) for i in range(13)];rect(0,h-18,w,h,'ffffff');stamp('skirt',.6)
 w,h=R['coatart'][2:];canvas('coatart','e03a6c','ff6a92');[ell((i+.5*(j%2))*w/12,30+j*72,20,20,WHITE) for j in range(5) for i in range(13)];rect(0,h-20,w,h,'ffffff');stamp('coatart',.33)
 w,h=R['sleeve'][2:];canvas('sleeve','e03a6c','ff6a92');[ell((i+.5*(j%2))*w/4,30+j*52,18,18,WHITE) for j in range(5) for i in range(5)];rect(0,0,w,26,'ffffff');stamp('sleeve',.33)
 w,h=R['towelart'][2:];canvas('towelart','f4f8fa','ffffff');q={'coast':'ff7a93','desert':'3fb8bc','dam':'2f9a58'}[MAP];[rect(0,y,w,y+v,q) for y,v in((18,34),(66,10),(180,10),(204,34))]
 for i in range(1500):x,y=random.uniform(0,w),random.uniform(0,h);r_,g_,b_=im.getpixel((int(x*Z),int(y*Z)));ell(x,y,1.7,1.7,mix((r_,g_,b_),'9ab0bc',random.uniform(0,.22)))
 stamp('towelart',.95,0,3)
 w,h=R['label'][2:];canvas('label','fffaf0');rect(0,0,w,86,'ff8a1c');rect(0,h-60,w,h,'ff8a1c');ell(w/2,86,58,58,'ffd23c');[line([(w/2+68*cos(t),86+68*sin(t)),(w/2+90*cos(t),86+90*sin(t))],'ffd23c',9) for t in(tau*i/16 for i in range(16))];txt(w/2,206,80,'SPF',"20407a",wide=200);txt(w/2,282,100,'5000','c81a3c',wide=236);stamp('label',.4)
 w,h=R['tartan'][2:];canvas('tartan','c8243c');[rect(x,0,x+26,h,'8c1430') for x in range(6,w,64)];[rect(0,y,w,y+26,'8c1430') for y in range(10,h,64)];[rect(x+42,0,x+47,h,'ffe08a') for x in range(6,w,64)];[rect(0,y+42,w,y+47,'ffe08a') for y in range(10,h,64)];stamp('tartan',.45)
 canvas('lenslight','eaf8ff');stamp('lenslight',.05);w,h=R['thumbs'][2:];canvas('thumbs','fffaf0');txt(w/2,h/2,70,'MUM KNOWS BEST',"c81a3c",wide=w-30);stamp('thumbs',.8)
 atlas.save(HERE+'/maps/Mum_%s.png'%MAP.capitalize());orm.save(HERE+'/maps/Mum_%s_ORM.png'%MAP.capitalize());print(MAP,'painted')
