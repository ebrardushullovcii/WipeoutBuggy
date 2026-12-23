# Paints the seller's picture for the coast, the desert and the dam, and one roughness/metal picture each. Needs Pillow and NumPy. python paint_seller.py
# Face, skin and eyes use the drawing kit of the crowd (../../surfers/crowd/source/paint.py), so he looks like one of them.
import os,sys,random
from math import *
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__));sys.dont_write_bytecode=True;sys.path[:0]=[HERE,HERE+'/../../surfers/crowd/source']
import paint as C
from paint import Art,P,RECT,SWATCH,PAD,ROUGH,bez,mixc
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from regions import R,SW
FONT=HERE+'/../../screens/fonts/BowlbyOne-Regular.ttf';WHITE='#ffffff'
P['seller']=dict(P['finn'],skin='#ffc39c',light='#ffd9b8',blush='#ff6f56',lip='#c9543f',iris=('#0d3a5c','#4fb4ea'))
# ---------------------------------------------------------------- him
def face():
 # EEEK. All his teeth, corners pulled wide, and cheeks that have gone pale
 p=P['seller'];a=Art('face',mixc(p['skin'],p['lip'],.10),p['skin']);a.soft(.5,.5,.17,.5,p['light'],.95)
 for s in(-1,1):a.soft(.5+s*.12,.60,.034,.065,p['blush'],.50);a.soft(.5+s*.07,.42,.055,.075,p['lip'],.26)
 random.seed(4)
 for s in(-1,1):
  for _ in range(11):r=random.uniform(.0016,.0034);a.oval(.5+s*random.uniform(.088,.155),random.uniform(.545,.640),r,r*2,mixc(p['skin'],'#b2471f',.6))
 L,R_=(.402,.800),(.598,.800);up=bez([L,(.425,.705),(.470,.735),(.5,.738),(.530,.735),(.575,.705),R_]);dn=bez([L,(.418,.955),(.468,.915),(.5,.912),(.532,.915),(.582,.955),R_])
 a.poly([(x,y-.012) for x,y in up]+[(x,y+.016) for x,y in dn[::-1]],p['lip']);a.poly(up+dn[::-1],'#431424')
 g=lambda t:[(x,(1-t)*y+t*z) for (x,y),(_,z) in zip(up,dn)]
 for t0,t1 in((.10,.47),(.53,.90)):a.poly(g(t0)[2:-2]+g(t1)[2:-2][::-1],'#fff9e6')
 for i in range(1,8):
  x=.402+.196*i/8;k=min(range(len(up)),key=lambda q:abs(up[q][0]-x));y0,y1=up[k][1],dn[k][1];a.line([(x,y0+.10*(y1-y0)),(x,y1-.10*(y1-y0))],'#c9b8a0' if i!=4 else '#a89880',2.2)
 for s in(-1,1):a.line(bez([(.5+s*.112,.735),(.5+s*.123,.79),(.5+s*.114,.855)]),mixc(p['skin'],p['lip'],.50),4)
 return a.done(.8)
def eye():
 p=P['seller'];a=Art('eye',mixc(p['iris'][0],'#000000',.35),mixc(p['iris'][0],'#000000',.35));a.oval(.5,.5,.455,.455,p['iris'][1]);random.seed(5)
 for i in range(90):t=random.random()*tau;r=random.uniform(.33,.45);a.line([(.5+.2*cos(t),.5+.2*sin(t)),(.5+r*cos(t),.5+r*sin(t))],mixc(p['iris'][0],p['iris'][1],random.random()),1.5)
 a.oval(.5,.5,.25,.25,'#0f0a1c');a.oval(.35,.33,.115,.115,WHITE);a.oval(.65,.66,.05,.05,'#d9fbff');return a.done(.3)
def him(where):
 p=P['seller'];A={'face':face(),'skin':C.skin('seller','skin').done(.9),'eye':eye()};arm=C.skin('seller','arm')
 c0,c1=SHIRT[where][:2];n=8;arm.rect(0,0,1,.50,c0)
 for i in range(0,n):arm.rect(i/n,0,(i+.5)/n,.50,c1)
 arm.rect(0,.45,1,.53,SHIRT[where][2]);A['arm']=arm.done(.9)
 for k in SWATCH:A[k]=Art(k,{'white':'#fff8e9','lash':C.INK,'metal':'#ffbf44','dark':'#14101c','blush':'#f79a7c'}.get(k) or p[k]).done(.8)
 return A
SHIRT={'coast':('#fffaf0','#ef3d5c','#ffffff'),'desert':('#fff6e2','#2a9fb4','#fff6e2'),'dam':('#f4f8fa','#3f86d8','#ffffff')}
# ---------------------------------------------------------------- everything else
Z=2;hx=lambda c:tuple(int(c.lstrip('#')[i:i+2],16) for i in(0,2,4)) if type(c)==str else tuple(c)
def mix(a,b,t):return tuple(max(0,min(255,round(x*(1-t)+y*t))) for x,y in zip(hx(a),hx(b)))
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
def poly(p,c):d.polygon([(x*Z,y*Z) for x,y in p],hx(c))
def line(p,c,w):
 d.line([(x*Z,y*Z) for x,y in p],hx(c),max(1,int(w*Z)),joint='curve')
 for x,y in(p[0],p[-1]):ell(x,y,w/2,w/2,c)
def txt(x,y,s,t,c,o=0,oc='0b1b30',wide=0):
 f=ImageFont.truetype(FONT,int(s*Z))
 if wide:
  while f.getbbox(t,stroke_width=int(o*Z))[2]>wide*Z:s*=.97;f=ImageFont.truetype(FONT,int(s*Z))
 d.text((x*Z,y*Z),t,hx(c),font=f,anchor='mm',stroke_width=int(o*Z),stroke_fill=hx(oc))
def straw(dk,lt,rings):
 # plaited straw: rows around the hat, every row a rope of slanted stitches
 w,h=W/Z,H/Z;q=h/rings
 for j in range(rings):
  y=j*q;rect(0,y,w,y+q,mix(dk,lt,.55+.30*(j%2)))
  for i in range(-1,int(w/11)+2):x=i*11+(j%2)*5;line([(x,y+q-1.5),(x+8,y+1.5)],mix(dk,lt,random.uniform(.45,1)),2.8)
  line([(0,y),(w,y)],mix(dk,lt,.0),1.6)
# eight balloons. Colour, colour of the print, print. He has been going down with the price all day. Every colour twice, so the bunch stays colourful to the end
PINK,YEL,TUR,WHI=('e81e7c','ff6cb4'),('f5a800','ffe23c'),('02948e','28dccc'),('dfe6ea','ffffff')
BAL={'coast':[(PINK,'ffffff','-50%'),(TUR,'ffffff',''),(YEL,'c81a3c','-70%'),(WHI,'e81e7c','-90%'),(PINK,'ffffff',''),(YEL,'c81a3c',''),(TUR,'ffffff','FREE'),(WHI,'0a8f8a','')],
 'desert':[(YEL,0,0),(TUR,0,0),(PINK,0,0),(WHI,0,0),(('58b010','a8f03c'),0,0),(PINK,0,0),(TUR,0,0),(YEL,0,0)],
 'dam':[(('ec4a94','ff96c8'),0,0),(('f5b400','ffe650'),0,0),(('46a6ec','9cdcff'),0,0),(('f5b400','ffe650'),0,0),(('46a6ec','9cdcff'),0,0),(('ec4a94','ff96c8'),0,0),(('f5b400','ffe650'),0,0),(('ec4a94','ff96c8'),0,0)]}
def rubber(n,c,ink,print_,plain=False):
 # thin rubber: deep colour at the knot, light where the sun shines through. The picture goes twice around, so there is a print on both sides
 canvas(n,*c);w,h=R[n][2:]
 if plain:return
 g=np.asarray(im).astype(float);yy=np.linspace(1,0,g.shape[0])[:,None,None];g+=(np.array(hx(c[1]))-g)*.55*np.exp(-((yy-.72)/.20)**2);image(g)
 if print_:
  txt(w/2,h*.40,84,print_,ink,wide=w*.66)
 elif print_=='':
  for i in range(3):
   for j in range(3):star(w*(i+.5*(j%2)+.25)/3,h*(.20+.19*j),12,ink)
def image(g):
 global im,d
 im=Image.fromarray(np.uint8(g.clip(0,255)));d=ImageDraw.Draw(im)
def star(x,y,r,c):poly([(x+(r if i%2==0 else r*.45)*sin(i*pi/5),y-(r if i%2==0 else r*.45)*cos(i*pi/5)) for i in range(10)],c)
def main():
 global rnd,atlas,orm
 for K,MAP in enumerate(('coast','desert','dam')):
  rnd=np.random.default_rng(5);atlas=Image.new('RGB',(2048,2048),'#7a5a50');orm=Image.new('RGB',(2048,2048),(255,130,0));C_=lambda n,i=1:SW[n][K][i];c0,c1,c2=[c.lstrip('#') for c in SHIRT[MAP]]
  for n,(*cs,r,m) in SW.items():
   canvas(n,*cs[K])
   if n in('hair','hairlt'):[line([(x,0),(x+random.uniform(-6,6),128)],mix(*cs[K],random.uniform(.35,.75)),1.2) for x in range(0,128,9)]
   stamp(n,r,m)
  for k,b in him(MAP).items():
   x,y,w,h=RECT[k];e=np.pad(np.asarray(b),((PAD,PAD),(PAD,PAD),(0,0)),'edge');b=Image.fromarray(e);ro=round(255*ROUGH.get(k,.55))
   if x<1024:atlas.paste(b,(x,y));orm.paste((255,ro,0),(x,y,x+w,y+h))
   else:q=(1024+(x-1536)//2,(y-512)//2);atlas.paste(b.resize((w//2,h//2),Image.Resampling.LANCZOS),q);orm.paste((255,ro,164 if k=='metal' else 0),(*q,q[0]+w//2,q[1]+h//2))
  # the shirt, once around him. The middle of the picture is the front
  canvas('shirt',c0);w,h=R['shirt'][2:];n=22
  for i in range(n):rect((i+.25)*w/n,0,(i+.75)*w/n,h,c1)
  if MAP=='desert':       # a western yoke with piping
   poly([(0,0),(w,0),(w,h*.34),(w*.75,h*.22),(w*.62,h*.50),(w*.5,h*.30),(w*.38,h*.50),(w*.25,h*.22),(0,h*.34)],'1c7488');line([(0,h*.34),(w*.25,h*.22),(w*.38,h*.50),(w*.5,h*.30),(w*.62,h*.50),(w*.75,h*.22),(w,h*.34)],'ffffff',4)
  rect(w*.5-15,0,w*.5+15,h,c0);[line([(w*.5+s*15,0),(w*.5+s*15,h)],mix(c0,'000000',.22),2) for s in(-1,1)];stamp('shirt',.72)
  a,b=C_('cloth',0),C_('cloth');canvas('trouser',a,b);w,h=R['trouser'][2:]
  for x in(.5,.0,1.0):line([(w*x,30),(w*x,h)],mix(a,b,-.25),3)
  for s in(-1,1):line([(w*(.5+s*.115),34),(w*(.5+s*.20),110)],mix(a,b,-.35),4);line([(w*(.5+s*.105),34),(w*(.5+s*.19),112)],mix(a,b,1.2),2);line([(w*(.5+s*.25),34),(w*(.5+s*.25),h)],mix(a,b,-.15),2.5)
  rect(0,0,w,30,mix(a,b,.25));line([(0,30),(w,30)],mix(a,b,-.4),3);[line([(x,7),(x+7,7)],mix(a,b,1.3),2) for x in range(0,w,14)];[line([(x,24),(x+7,24)],mix(a,b,1.3),2) for x in range(0,w,14)]
  for s in(-1,1):       # creases where the braces pull
   for k in(-1,0,1):line([(w*(.5+s*.062)+k*7,34),(w*(.5+s*.066)+k*22,96-14*abs(k))],mix(a,b,-.10),2.5)
  stamp('trouser',.75)
  canvas('leg',a,b);w,h=R['leg'][2:];line([(w*.5,0),(w*.5,h)],mix(a,b,1.25),3);[line([(w*q,0),(w*q,h)],mix(a,b,-.2),2.5) for q in(.0,1.0)];stamp('leg',.75)
  s0,s1={'coast':('fffaf0','10a89e'),'desert':('fff6e2','e83c8c'),'dam':('fff0a0','ffd83c')}[MAP];canvas('sock',s0);w,h=R['sock'][2:];[rect(0,y,w,y+13,s1) for y in range(6,h,26)];stamp('sock',.85)
  # hats: straw boater, cowboy hat, washing-up bowl
  a,b={'coast':('d49a34','ffe08c'),'desert':('d8c8a4','fffaf0'),'dam':('3a8cd8','8cd0ff')}[MAP]
  for n in('straw','crown'):
   canvas(n,a,b)
   if MAP=='coast':straw(a,b,12)
   if MAP=='desert':[line([(random.uniform(0,512),random.uniform(0,256))]*2,mix(a,b,random.uniform(.1,.6)),3) for _ in range(240)]
   stamp(n,.72 if MAP!='dam' else .28)
  canvas('bandart',C_('band',0),C_('band'));w,h=R['bandart'][2:];rect(0,h*.36,w,h*.64,{'coast':'fffaf0','desert':'ffcf38','dam':'ffffff'}[MAP]);stamp('bandart',.5)
  # what he used to do for a living
  canvas('sign','c08a4c','e6b878');w,h=R['sign'][2:]
  for i in range(46):y=random.uniform(0,h);line(bez([(0,y),(w*.3,y+random.uniform(-9,9)),(w*.7,y+random.uniform(-9,9)),(w,y+random.uniform(-6,6))],20),mix('c08a4c','e6b878',random.uniform(-.2,1.2)),1.6)
  bg,ink,old={'coast':('fffaf0','c81a3c','1b8f8a'),'desert':('fffaf0','14305c','c8641e'),'dam':('fffaf0','1e5aa8','d02c60')}[MAP]
  rect(20,20,w-20,h-20,bg);rect(32,32,w-32,38,ink);rect(32,h-38,w-32,h-32,ink);rect(32,32,38,h-32,ink);rect(w-38,32,w-32,h-32,ink)
  txt(w*.5,100,76,{'coast':'BALLOONS $2','desert':'BALLOONS $2','dam':'GLOVES $2'}[MAP],mix(old,bg,.25),wide=w*.80);line([(w*.10,122),(w*.90,82)],ink,13);line([(w*.12,88),(w*.88,116)],ink,9)
  txt(w*.5,270,190,'NOT FOR SALE',ink,wide=w*.88);txt(w*.5,376,60,'I NEED THESE',mix('0b1b30',bg,.1),wide=w*.52);stamp('sign',.7)
  # the only thing in his money pouch
  canvas('mothart','e8d6ae','fff2d0');[ell(64,64,q,q,c) for q,c in((40,'b0905e'),(32,'fff2d0'),(20,'8a5a34'),(11,'2c1a14'))];[line([(64,64),(64+70*cos(t),64+70*sin(t))],'cdb384',1.6) for t in(tau*i/9 for i in range(9))];stamp('mothart',.85)
  canvas('apron','ffffff');w,h=R['apron'][2:]
  if MAP=='dam':
   [rect(x,0,x+16,h,'ffb4d4') for x in range(0,w,32)];txt(w*.40,h*.60,96,'DISHES','d02c60',12,'ffffff',wide=w*.62)
  stamp('apron',.7)
  for i,(c,ink,t) in enumerate(BAL[MAP]):rubber('bal%d'%(i+1),c,ink,t,MAP!='coast');stamp('bal%d'%(i+1),.13 if MAP!='dam' else .24,0,.6);canvas('pop%d'%(i+1),mix(c[0],'000000',.12),c[0]);stamp('pop%d'%(i+1),.35)
  atlas.save(HERE+'/maps/Seller_%s.png'%MAP.capitalize());orm.save(HERE+'/maps/Seller_%s_ORM.png'%MAP.capitalize());print(MAP,'painted')
if __name__=='__main__':main()
