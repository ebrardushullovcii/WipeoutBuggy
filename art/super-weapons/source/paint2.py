# Paints the second shared atlas. Helpers and swatches come from paint.py. python paint2.py
import os
D_=os.path.dirname(os.path.abspath(__file__));t=open(D_+'/paint.py',encoding='utf8').read();exec(t[:t.index("def eye(n,iris=")].replace('from regions import *','from regions2 import *'))
def wavy(n,k,ph):return n*sin(k+ph)
# giant dachshund: u runs round the body, belly at 0 and 1, back in the middle. v from tail to nose
canvas('coat2','d9843a',k=2)
for x in range(0,W,2):
 u=abs(x/W-.5)*2;c=mix('6a2c10','b8602a',min(1,u*2.1)) if u<.48 else mix('b8602a','ffd49a',min(1,(u-.48)/.24));d.line((x,0,x,H),c,2)
random.seed(3)
for i in range(2600):
 x,y=random.uniform(0,512),random.uniform(0,256);u=abs(x/512-.5)*2;l=random.uniform(4,13);b_=mix('5a240c','a2501a',min(1,u*2)) if u<.5 else mix('d08a48','ffe0b0',random.random());line([(x,y),(x+random.uniform(-1.5,1.5),y+l)],mix(b_,'ffffff',random.uniform(0,.16)),random.uniform(.5,1.3))
stamp('coat2',.5,0,2.5)
# kraken arm: v goes up and down the arm, so both ends match
canvas('spots2','e0384a',k=2)
for x in range(0,W,2):
 u=abs(x/W-.5)*2;d.line((x,0,x,H),mix('a81b3c','f2525a',min(1,u*1.5)) if u<.70 else mix('f2525a','ffc9a0',min(1,(u-.70)/.16)),2)
random.seed(11)
for i in range(46):
 x,y,r=random.uniform(110,402),random.uniform(0,256),random.uniform(5,21);g=random.uniform(.75,1.3)
 for k in(-256,0,256):ell(x,y+k,r*g+3.2,r+3.2,'b3203c');ell(x,y+k,r*g,r,'ffb23e');ell(x-r*.2,y+k-r*.2,r*g*.55,r*.55,'ffd26e')
stamp('spots2',.34,0,2.5)
# giant bass: belly at 0 and 1, back in the middle, v from mouth to tail
canvas('scales2','8fc65a',k=2)
for x in range(0,W,2):
 u=abs(x/W-.5)*2;c=mix('1d5a38','4f9a48',min(1,u/.42)) if u<.42 else mix('4f9a48','b9d468',(u-.42)/.24) if u<.66 else mix('dfe9a0','fff6dc',min(1,(u-.66)/.14));d.line((x,0,x,H),c,2)
for j in range(17):
 for i in range(33):
  x,y=i*16+(8 if j%2 else 0),j*16;u=abs(x/512-.5)*2
  if u<.70:d.arc(((x-9)*Z,(y-10)*Z,(x+9)*Z,(y+8)*Z),20,160,mix('174a30','86b850',u),int(1.7*Z))
random.seed(4)
for s in(0,1):
 for i in range(15):y=6+i*17.5;x=(118 if s==0 else 394)+random.uniform(-5,5);poly([(x+(9+3*random.random())*sin(k*pi/5+.3)*(1.25 if k%2 else .7),y+(8+3*random.random())*cos(k*pi/5+.3)*(1.2 if k%2 else .75)) for k in range(10)],'17402e')
stamp('scales2',.26,0,2)
canvas('goldmirror','8a5a10');random.seed(6);C_=['fff6c8','ffe07a','ffc832','f0a81c','ffffff','ffd0dc','c8f4e8','e89a14']
for j in range(16):
 for i in range(16):
  x,y=i*32,j*32;a,b_=random.choice(C_),random.choice(C_[:4])
  for k in range(28):line([(x+2,y+2+k),(x+30,y+2+k)],mix(a,b_,k/28),1)
  if random.random()<.3:poly([(x+4,y+26),(x+26,y+4),(x+29,y+4),(x+4,y+29)],'ffffff')
stamp('goldmirror',.14,.6,.6)
# the paper he reads this time
canvas('news2','f4ead0');txt(256,46,44,'THE DAILY SPLASH','0b1b30');line([(20,84),(492,84)],'0b1b30',5);txt(256,122,40,'KRAKEN SEEN','b5161d');txt(256,162,19,'"NOTHING UNUSUAL," SAYS OCTOPUS','0b1b30');line([(20,190),(492,190)],'0b1b30',3)
d.rectangle((28*Z,206*Z,280*Z,400*Z),hx('8fd0e0'));d.rectangle((28*Z,350*Z,280*Z,400*Z),hx('1597cf'))
for x,k in((70,1),(120,1.35),(180,1.2),(235,.9)):line(bez((x,352),(x-26*k,300-20*k),(x+34*k,280-20*k),(x+4,262-34*k)),'e0384a',17);line(bez((x,352),(x-26*k,300-20*k),(x+34*k,280-20*k),(x+4,262-34*k)),'ff8a6a',6)
random.seed(2)
for i in range(18):line([(302,214+i*15.5),(302+random.uniform(150,182),214+i*15.5)],'8a8272',5)
for i in range(6):line([(30,418+i*15),(30+random.uniform(200,250),418+i*15)],'8a8272',5)
stamp('news2',.8,0,3)
for n,t_,c,sz in(('walkies','WALKIES!','f8413a',38),('dropit','DROP THE BASS','12305a',23)):
 canvas(n,c,k=2);d.rectangle((3*Z,3*Z,W-3*Z,H-3*Z),outline=hx('ffd63c'),width=int(3*Z));txt(128,30,sz,t_,'fff4d8',5);stamp(n,.35)
canvas('record','0b1b30');[ell(128,128,124-k*2.1,124-k*2.1,mix('10182a','2c3a56',(k%5)/5)) for k in range(38)];ell(128,128,44,44,'f8413a');ell(128,128,38,38,'ffc21c');poly(starpts(128,130,28),'fff4d8');ell(128,128,6,6,'0b1b30');stamp('record',.2)
canvas('face05','0b1b30');ell(128,128,125,125,'fff4d8');ell(128,128,112,112,'0b1b30');ell(128,128,104,104,'ff9a1f');txt(128,123,106,'05','fff4d8',8);stamp('face05',.36)
for i,(a,b_) in enumerate((('ff3a1c','ffd0b8'),('ffb400','fff6c0'),('00b8a4','c8fff4'),('ff2f86','ffd2e6'),('5fc814','eaffb4'))):
 canvas('tile%d'%i,a)
 for k in range(60):q=k/60;d.rectangle((q*W/2,q*H/2,W-q*W/2,H-q*H/2),mix(a,b_,min(1,q*1.5)**1.3))
 stamp('tile%d'%i,.25,0,.4)
AR=os.path.join(D_,'..','..')
for n,(x,y) in(('Weapons3',(2048,0)),('Weapons4',(0,2048))):atlas.paste(Image.open(AR+'/more-weapons/source/maps/%s_Paint.png'%n).convert('RGB'),(x,y));orm.paste(Image.open(AR+'/more-weapons/source/maps/%s_ORM.png'%n).convert('RGB'),(x,y))
atlas.save(D_+'/maps/Super2_Paint.png');orm.save(D_+'/maps/Super2_ORM.png')
