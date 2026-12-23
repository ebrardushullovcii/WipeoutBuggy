# Paints the third shared atlas. Helpers and swatches come from paint.py. python paint3.py
import os
D_=os.path.dirname(os.path.abspath(__file__));t=open(D_+'/paint.py',encoding='utf8').read();exec(t[:t.index("def eye(n,iris=")].replace('from regions import *','from regions3 import *'))
# ---- six blankies. u runs round the baby, v from the hem to the top. Drawn in 256 units, everything repeats at the sides
def each(p):
 for dx in(-256,0,256):p(dx)
def stitches(c,y):
 for i in range(22):line([(i*11.7+2,y),(i*11.7+8,y)],c,1.5)
def hem(c,c2):d.rectangle((0,226*Z,W,H),hx(c));stitches(c2,231);stitches(c2,250)
random.seed(21)
def folds(a):
 for i in range(9):x=random.uniform(0,256);line([(x,0),(x+random.uniform(-6,6),256)],a,random.uniform(1,2.4))
canvas('bl1','fbf8f0',k=2);folds('ece7dc');hem('9cc8ea','ffffff')
for x,y,r,c,c2 in((60,150,17,'f8b13c','c97a10'),(190,186,14,'ff8a78','c23a2c'),(128,90,12,'8fd6c8','2a8a7a')):
 poly([(x-r,y-r),(x+r,y-r+2),(x+r-1,y+r),(x-r+2,y+r-1)],c)
 for k in range(5):q=-r+r*2*k/4;[line([(x+q,y+s*(r-3)),(x+q,y+s*(r+3))],c2,1.5) for s in(-1,1)];[line([(x+s*(r-3),y+q),(x+s*(r+3),y+q)],c2,1.5) for s in(-1,1)]
stamp('bl1',.85)
canvas('bl2','fff1ea',k=2);folds('f6ddd6')
for j in range(5):
 for i in range(5):
  x,y=i*51.2+(25 if j%2 else 0),22+j*46
  def rose(dx):
   for a in(.6,2.6,4.4):ell(x+dx+13*cos(a),y+13*sin(a),7,4.5,'5fa86a')
   ell(x+dx,y,11,11,'f0567c');ell(x+dx-1,y-1,8,8,'ff86a0');ell(x+dx+1,y,5,5,'e03a66');ell(x+dx,y-1,2.6,2.6,'ffc0cc')
  each(rose)
hem('ff9ab0','ffffff');stamp('bl2',.85)
canvas('bl3','fff6ea',k=2)
for i in range(8):
 d.rectangle((i*32*Z,0,(i*32+16)*Z,H),hx('ff9a8c'))
for j in range(8):
 for i in range(16):d.rectangle((i*16*Z,j*32*Z,(i+1)*16*Z,(j*32+16)*Z),hx('e8382e' if i%2==0 else 'ff9a8c'))
hem('e8382e','fff6ea');stamp('bl3',.85)
canvas('bl4','cfeaf8',k=2);folds('bcdcee')
for j in range(4):
 for i in range(4):
  x,y=i*64+(32 if j%2 else 0),30+j*56
  def duck(dx):
   X_=x+dx;ell(X_,y+4,15,10,'ffc928');poly([(X_-13,y),(X_-23,y-8),(X_-12,y+8)],'ffc928');ell(X_+10,y-8,8.5,8.5,'ffd84a');poly([(X_+17,y-9),(X_+27,y-6),(X_+17,y-3)],'ff8a1c');ell(X_+12,y-10,1.8,1.8,'0b1b30');ell(X_-2,y+4,7,4.5,'f0ae10')
  each(duck)
hem('ffc928','ffffff');stamp('bl4',.85)
canvas('bl5','cfc2f2',k=2);folds('bfb0ea')
for j in range(5):
 for i in range(5):
  x,y=i*51.2+(25 if j%2 else 0),22+j*46
  def night(dx):
   if (i+j)%2:poly(starpts(x+dx,y,13),'fff0a0')
   else:ell(x+dx,y,11,11,'fffbe0');ell(x+dx+5,y-3,9,9,'cfc2f2')
  each(night)
hem('6a4fc0','fff0a0');stamp('bl5',.85)
canvas('bl6','fbfaf0',k=2)
for i in range(8):d.rectangle(((i*32+4)*Z,0,(i*32+18)*Z,H),hx('7fdcc4'));d.rectangle(((i*32+23)*Z,0,(i*32+26)*Z,H),hx('ff8f6e'))
hem('ff8f6e','ffffff');stamp('bl6',.85)
# ---- fur of a thundercloud, ice with skate tracks
canvas('cloud','8b9cba',k=2)
for y in range(0,H,2):d.line((0,y,W,y),mix('dfe8f6','4c5a7c',min(1,(y/H)**.8*1.15)),2)
random.seed(8)
for i in range(120):
 x,y,r=random.uniform(0,256),random.uniform(0,256),random.uniform(8,26);c=mix('eef4ff','56658a',min(1,(y/256)*1.1))
 each(lambda dx:(ell(x+dx,y,r,r*.8,mix(c,'2a3654',.12)),ell(x+dx-r*.12,y-r*.14,r*.86,r*.68,c)))
stamp('cloud',.85)
canvas('ice','c4ecfa',k=2);random.seed(9)
for i in range(60):
 x,y=random.uniform(0,256),random.uniform(0,256);r=random.uniform(12,44);c=random.choice(('d6f3fc','b2e2f6','e6f9ff'));[ell(x+a,y+b,r,r*.6,c) for a in(-256,0,256) for b in(-256,0,256)]
for i in range(26):
 x,y=random.uniform(0,256),random.uniform(-40,200);k_=random.uniform(-40,40);p=bez((x,y),(x+k_,y+50),(x-k_*.6,y+120),(x+k_*.2,y+random.uniform(130,190)));[line([(a+dx,b+dy) for a,b in p],'ffffff',1.6) for dx in(-256,0,256) for dy in(-256,0,256)]
stamp('ice',.10,0,1)
# ---- words, signs, cards
canvas('hoo','ffd63c',k=2)
for i in range(22):a=tau*i/22;poly([(128,64),(128+300*cos(a),64+300*sin(a)),(128+300*cos(a+tau/44),64+300*sin(a+tau/44))],'ffc21c')
txt(128,60,72,'HOO!','2f8cf0',7,'0b1b30');stamp('hoo',.35)
canvas('shh','fff4d8',k=1);d.rectangle((8*Z,8*Z,W-8*Z,H-8*Z),outline=hx('2a5fb8'),width=int(8*Z));txt(128,62,66,'SHH!','f8413a',0);txt(128,132,40,'ARMY','0b1b30',0);txt(128,182,30,'SLEEPING','0b1b30',0);poly(starpts(40,222,14),'ffc21c');poly(starpts(216,222,14),'ffc21c');line([(74,222),(182,222)],'2a5fb8',5);stamp('shh',.45)
canvas('lidwood','5a1f2c',k=2);random.seed(4)
for i in range(70):
 y=random.uniform(0,128);x=random.uniform(-20,220);line(bez((x,y),(x+40,y+random.uniform(-3,3)),(x+70,y+random.uniform(-3,3)),(x+random.uniform(80,150),y)),random.choice(('7a2c3a','4a1622','8c3a46')),random.uniform(.8,2))
stamp('lidwood',.35)
for n,s_,c,z_ in(('c13','13','b5161d',62),('c10','10','0e7a5a',62),('c99','9.9','2a5fb8',48),('c666','6.66','6a2a9a',38),('c1','1','f8413a',74)):canvas(n,'fff8e6',k=1);d.rectangle((5*Z,5*Z,W-5*Z,H-5*Z),outline=hx('0b1b30'),width=int(5*Z));txt(64,60,z_,s_,c);stamp(n,.5)
canvas('cold','12305a',k=1);d.rectangle((5*Z,5*Z,W-5*Z,H-5*Z),outline=hx('bdeaff'),width=int(5*Z));txt(128,40,34,'WINTER','ffffff');txt(128,86,34,'GAMES','ffd63c');stamp('cold',.4)
canvas('grr','ffd63c',k=1);txt(128,62,60,'GRRR!','0b1b30');stamp('grr',.4)
AR=os.path.join(D_,'..','..')
for p,n,(x,y) in(('last-weapons','Weapons6',(2048,0)),('more-weapons','Weapons5',(0,2048))):atlas.paste(Image.open(AR+'/%s/source/maps/%s_Paint.png'%(p,n)).convert('RGB'),(x,y));orm.paste(Image.open(AR+'/%s/source/maps/%s_ORM.png'%(p,n)).convert('RGB'),(x,y))
atlas.save(D_+'/maps/Super3_Paint.png');orm.save(D_+'/maps/Super3_ORM.png');atlas.crop((0,0,2048,2048)).resize((1024,1024)).save(D_+'/../work/atlas3.png')
