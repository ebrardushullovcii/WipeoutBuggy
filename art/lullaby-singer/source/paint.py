# Paints one colour picture and one roughness/metal picture for each of the three looks. Needs Pillow and NumPy, and works on any computer.
# Face and skin come from Bo in the crowd's own picture. His grin is painted over with his own skin, and he gets a singing mouth.
import os,random
from math import *
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)))
from regions import *
Z=2;ART='../../';FONT=ART+'screens/fonts/BowlbyOne-Regular.ttf'
CROWD=Image.open(ART+'surfers/crowd/source/maps/surfer-crowd-color.png').convert('RGB').crop((2048,3072,4096,4096))
hx=lambda c:tuple(int(c[i:i+2],16) for i in(0,2,4)) if type(c)==str else tuple(c)
def mix(a,b,t):return tuple(round(x*(1-t)+y*t) for x,y in zip(hx(a),hx(b)))
def canvas(n,a,b=None):
 global im,d,W,H
 random.seed(n);W,H=R[n][2]*Z,R[n][3]*Z;im=Image.new('RGB',(W,H),hx(a));d=ImageDraw.Draw(im)
 if b:
  for y in range(H):d.line((0,y,W,y),mix(a,b,1-y/H))
def take(n,box):
 # a piece of the crowd's picture
 global im,d,W,H
 random.seed(n);W,H=R[n][2]*Z,R[n][3]*Z;im=CROWD.crop((box[0],box[1],box[0]+box[2],box[1]+box[3])).resize((W,H),Image.Resampling.BICUBIC);d=ImageDraw.Draw(im)
def field(w,h,k):return np.asarray(Image.fromarray(rnd.normal(0,1,(max(2,h//k),max(2,w//k))).astype('f')).resize((w,h),Image.Resampling.BICUBIC))
def stamp(n,rough=.35,metal=0,noise=3.0):
 x,y,w,h=R[n];a=np.asarray(im.resize((w,h),Image.Resampling.LANCZOS)).astype(np.float32);f=field(w,h,2)*.45+field(w,h,14)*.7+field(w,h,46)*.8
 a*=1+.0075*noise*f[:,:,None];atlas.paste(Image.fromarray(np.uint8(a.clip(0,255))),(x,y))
 r=(rough+.022*field(w,h,9)+.03*field(w,h,40)).clip(.04,1);o=np.zeros((h,w,3),np.uint8);o[...,0]=255;o[...,1]=np.uint8(r*255);o[...,2]=round(metal*255);orm.paste(Image.fromarray(o),(x,y))
def txt(x,y,s,t,c,o=0,oc='0b1b30',rot=0):
 f=ImageFont.truetype(FONT,int(s*Z))
 if not rot:d.text((x*Z,y*Z),t,hx(c),font=f,anchor='mm',stroke_width=int(o*Z),stroke_fill=hx(oc))
def ell(x,y,a,b,c):d.ellipse(((x-a)*Z,(y-b)*Z,(x+a)*Z,(y+b)*Z),hx(c))
def rect(x,y,u,v,c):d.rectangle((x*Z,y*Z,u*Z,v*Z),hx(c))
def poly(p,c):d.polygon([(x*Z,y*Z) for x,y in p],hx(c))
def line(p,c,w):
 d.line([(x*Z,y*Z) for x,y in p],hx(c),max(1,int(w*Z)),joint='curve')
 for x,y in(p[0],p[-1]):ell(x,y,w/2,w/2,c)
def star(x,y,r,c,rot=0,q=.45):poly([(x+(r if i%2==0 else r*q)*sin(i*pi/5+rot),y-(r if i%2==0 else r*q)*cos(i*pi/5+rot)) for i in range(10)],c)
def crescent(x,y,r,c,bg):ell(x,y,r,r,c);ell(x+r*.42,y-r*.12,r*.80,r*.80,bg)
def arc(cx,cy,rx,ry,a0,a1,n=24):return [(cx+rx*cos(radians(a0+(a1-a0)*i/n)),cy+ry*sin(radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def soften(box,blur=14):
 # paint his own skin over what is in the box: the edge flows inwards
 global im,d
 a=np.asarray(im).astype(np.float32);x0,y0,x1,y1=[int(v*Z) for v in box];q=a[y0:y1,x0:x1].copy();h,w=q.shape[:2];L=Image.fromarray(np.uint8(q));k=(48,24);u=np.linspace(0,1,w)[None,:,None];v=np.linspace(0,1,h)[:,None,None]
 left,right,top,bot=q[:,:8].mean(1,keepdims=True),q[:,-8:].mean(1,keepdims=True),q[:8].mean(0,keepdims=True),q[-8:].mean(0,keepdims=True)
 sm=lambda z,ax:np.asarray(Image.fromarray(np.uint8(np.repeat(z,8,ax))).filter(ImageFilter.GaussianBlur(blur))).astype(np.float32).mean(ax,keepdims=True)
 left,right,top,bot=sm(left,1),sm(right,1),sm(top,0),sm(bot,0);wl,wr,wt,wb=1/(u+.02)**2,1/(1.02-u)**2,1/(v+.02)**2,1/(1.02-v)**2;f=(left*wl+right*wr+top*wt+bot*wb)/(wl+wr+wt+wb)
 f*=1+.012*field(w,h,24)[:,:,None]+.008*field(w,h,60)[:,:,None];a[y0:y1,x0:x1]=f;im=Image.fromarray(np.uint8(a.clip(0,255)));d=ImageDraw.Draw(im)
def sequins(cols,step=15,glint=('ffffff',),dark='46525e'):
 # overlapping round scales, every one catches the light in its own way. The sparkle is in the colour, because the crowd's material has no mirror
 r=step*.62;rows=int(H/Z/(step*.82))+2
 for j in range(rows):
  for i in range(int(W/Z/step)+2):
   x=i*step+(j%2)*step/2;y=j*step*.82;c=random.choice(cols);k=random.random()
   ell(x,y+1.2,r,r,mix(c,dark,.75));ell(x,y,r*.93,r*.93,c)
   if k<.17:ell(x,y,r*.80,r*.80,random.choice(glint))
   elif k<.55:ell(x-r*.25,y-r*.28,r*.36,r*.30,mix(c,'ffffff',.75))
   else:ell(x+r*.2,y+r*.25,r*.4,r*.35,mix(c,dark,.22))
def patch_word(rows,c,oc):
 # letters sewn on top of the sequins, with a few sparkles of their own
 for t,x,y,s in rows:txt(x,y,s,t,c,7,oc)
 for i in range(26):t,x,y,s=random.choice(rows);u,v=x+random.uniform(-.5,.5)*s*len(t)*.72,y+random.uniform(-.32,.32)*s;ell(u,v,2.2,2.2,'ffffff')
def swat(look):
 for n,(*c,r,m) in SW.items():
  a,b=c[look] if len(c)==3 else c[0];canvas(n,a,b)
  if n in('wood','wooddk','cork'):
   for i in range(30):y=random.uniform(0,128);d.line([(x*Z,(y+3*sin(x*.06+i))*Z) for x in range(-2,132,6)],mix(a,b,random.random()),int(random.uniform(1,3)*Z))
  stamp(n,r,m,1.2 if n in('tear','lid','satin') else 3)
os.makedirs('maps',exist_ok=True)
for LOOK,NAME in enumerate(('Coast','Desert','Dam')):
 rnd=np.random.default_rng(5);atlas=Image.new('RGB',(2048,2048),'#1c3a58');orm=Image.new('RGB',(2048,2048),(255,110,0));swat(LOOK)
 # ---- the face, singing
 take('face',(0,0,1024,512));soften((392,338,632,470))
 for s in(-1,1):   # cheeks, rosy with feeling
  g=Image.new('L',im.size,0);ImageDraw.Draw(g).ellipse(((512+s*128-52)*Z,(322-38)*Z,(512+s*128+52)*Z,(322+38)*Z),150);im.paste(Image.new('RGB',im.size,hx('e8583c')),(0,0),g.filter(ImageFilter.GaussianBlur(26)));d=ImageDraw.Draw(im)
 M=(512,413);ell(M[0],M[1]+3,62,50,'7c2c1e');ell(*M,57,45,'2a0716');ell(M[0],M[1]+27,33,17,'e2506a');ell(M[0]-4,M[1]+22,20,7,'ff8a92')
 t=[(M[0]+49*cos(radians(a)),M[1]+37*sin(radians(a))) for a in range(205,336,5)];poly(t,'fffaf0')
 m=Image.new('L',im.size,0);ImageDraw.Draw(m).ellipse(((M[0]-57)*Z,(M[1]-45)*Z,(M[0]+57)*Z,(M[1]+45)*Z),255);stamp('face',.5,0,1)
 take('skin',(256,768,256,256));stamp('skin',.5,0,0)
 # ---- bare chest: his skin, a heart of chest hair and a tan
 sk=CROWD.crop((264,776,504,1016));canvas('torso','b8693c');im.paste(sk.resize((W//2,H),Image.Resampling.BICUBIC),(0,0));im.paste(sk.transpose(Image.Transpose.FLIP_LEFT_RIGHT).resize((W-W//2,H),Image.Resampling.BICUBIC),(W//2,0));d=ImageDraw.Draw(im)
 for i in range(70):
  a=random.uniform(0,tau);q=sqrt(random.random());hxx=16*sin(a)**3;hy=-(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a));x,y=256+hxx*1.9*q,78+hy*1.9*q;line(arc(x,y,4,4,random.uniform(0,360),random.uniform(400,620),10),'2a1420',1.6)
 stamp('torso',.5,0,1)
 # ---- swimming shorts
 bg=('16305e','0a6f6c','3a5a86')[LOOK];canvas('bottom',mix(bg,'000000',.12),mix(bg,'ffffff',.10))
 for i in range(8):
  for j in range(4):
   x,y=(i+.5+(j%2)*.5)*64,18+j*62
   if LOOK==0:
    if (i+j)%2:crescent(x,y,19,'ffe45a',mix(bg,'ffffff',.10*(1-y/256)))
    else:star(x,y,14,'ffffff',.2*i)
   elif LOOK==1:   # horseshoes
    line(arc(x,y-2,13,16,150,390),'fff4d8',7);[ell(x+13*cos(radians(a)),y-2+16*sin(radians(a)),1.6,1.6,bg) for a in(170,220,270,320,370)]
   else:           # little sheep, to count
    [ell(x+a,y+b,8,8,'fffaf0') for a,b in((-9,0),(0,-6),(9,0),(-4,5),(5,5))];ell(x+15,y-3,6,5,'2a3542');[rect(x+a,y+9,x+a+3,y+17,'2a3542') for a in(-7,5)]
 stamp('bottom',.6,0,3)
 # ---- the jacket. Left quarter for the sleeves, the rest goes once around him, his back at 645
 if LOOK==0:
  canvas('seq','66727e');sequins(('b9c6d2','d6e0ea','eef4fa','98a6b4','c6d2de','dfe8f0','aab8c6'),15,('ffffff','ffffff','fff2c0','c8f4ff','ffd8ea'));patch_word([('SHHH!',643,190,78)],'ff3f86','6a0f3c');stamp('seq',.24,.55,.5)
 elif LOOK==1:
  canvas('seq','e6dccb','fffdf6')
  for i in range(260):x,y=random.uniform(0,1024),random.uniform(0,512);line([(x,y),(x+random.uniform(-14,14),y+random.uniform(5,16))],random.choice(('efe6d6','fffef9','e8decd')),1.6)
  # embroidery: a sleepy moon between two cactuses, and what he wants from everybody
  txt(643,292,62,'HUSH,',"1f7fd0",5,'0b1b30');txt(643,366,62,"Y'ALL",'1f7fd0',5,'0b1b30')
  for s in(-1,1):
   x=643+s*150;line([(x,405),(x,262)],'0a7f80',20);line([(x-28,305),(x-28,340),(x,347)],'0a7f80',13);line([(x+28,285),(x+28,320),(x,328)],'0a7f80',13)
  for i in range(34):star(268+i*23,96,8,('ffc21c','1f7fd0')[i%2])
  for i in range(11):star(12+i*23,70,8,('ffc21c','1f7fd0')[i%2]);star(12+i*23,300,8,('1f7fd0','ffc21c')[i%2])
  stamp('seq',.7,0,2)
 else:
  canvas('seq','8a3a5c');sequins(('e8789c','f49ab8','ffb8cc','d8628a','f088aa','ffc8d8'),17,('ffffff','ffe8f0','fff2c0'),dark='7a2a4e');patch_word([('5 MORE',643,145,50),('MINUTES',643,203,50)],'fffdf4','7a2a4e');stamp('seq',.3,.25,.5)
 # ---- hair like a breaking wave
 canvas('hair','070a18','1d2c5c')
 for i in range(120):x=random.uniform(0,256);w=random.uniform(.8,3.2);c=mix('070a18','34509a',random.random()**2.8);d.line([((x+4*sin(y*.02+i))*Z,y*Z) for y in range(-4,262,8)],c,int(w*Z))
 stamp('hair',.26,0,1)
 # ---- the moon, seen from the front. 512 px are 1.70 m
 canvas('moon','ffc21c','ffe978');px=512/1.70
 for x,y,r in((150,60,17),(250,40,11),(205,455,19),(300,478,10),(84,372,13),(330,60,9),(128,418,8)):ell(x,y,r,r*.9,'f2b41c');ell(x-1.5,y+2,r*.78,r*.68,'ffdc5c')
 FX,FY=MOONFACE;ink='2a1f3c'
 for s in(-1,1):
  g=Image.new('L',im.size,0);ImageDraw.Draw(g).ellipse(((FX+s*54-24)*Z,(FY+34-15)*Z,(FX+s*54+24)*Z,(FY+34+15)*Z),190);im.paste(Image.new('RGB',im.size,hx('ff8a5a')),(0,0),g.filter(ImageFilter.GaussianBlur(14)));d=ImageDraw.Draw(im)
  ex=FX+s*34;line(arc(ex,FY-14,23,17,8,172),ink,8);[line([(ex+23*cos(radians(a)),FY-14+17*sin(radians(a))),(ex+34*cos(radians(a)),FY-14+28*sin(radians(a)))],ink,5) for a in(35,90,145)]
  line([(ex-s*17,FY-50),(ex+s*3,FY-55),(ex+s*20,FY-46)],'c88a1c',7)
 line(arc(FX,FY+44,19,12,10,170),ink,7);stamp('moon',.55,0,1.5)
 # ---- ukulele: strings, sound hole, and a sticker
 canvas('uke','c87a2c','f2b45c')
 for i in range(60):y=random.uniform(0,256);d.line([(x*Z,(y+4*sin(x*.02+i))*Z) for x in range(-4,520,12)],mix('c87a2c','ffcf80',random.random()),int(random.uniform(1,3)*Z))
 ell(300,128,44,44,'fff4d8');ell(300,128,38,38,'2a1408');rect(118,86,140,170,'4a2412');[rect(118,y-1,512,y+1.4,'fffaf0') for y in(100,118,137,155)];star(60,60,20,'ff5a94');crescent(70,200,20,'ffe45a','d89040');stamp('uke',.35,0,1.5)
 canvas('hatband','2a4a70');[star(16+i*32,64,12,'ffd64a') for i in range(8)];stamp('hatband',.5,0,2)
 canvas('fluff',*(('dfe8ee','ffffff'),('e6dccb','fffdf6'),('efe2cc','fffcf2'))[LOOK])
 for i in range(520):x,y=random.uniform(0,256),random.uniform(0,256);line(arc(x,y,7,7,random.uniform(0,360),random.uniform(380,560),7),random.choice(('ffffff','fff8ea','e6dcc8') if LOOK else ('ffffff','e4ecf2','f4f8fa')),1.8)
 stamp('fluff',.9,0,2)
 atlas.save('maps/Lullaby_%s.png'%NAME);orm.save('maps/Lullaby_%s_ORM.png'%NAME)
