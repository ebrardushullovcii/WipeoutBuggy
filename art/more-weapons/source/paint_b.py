# Paints the second atlas. Helpers, swatches, eyes and the 05 come from paint.py
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)));exec(open('paint.py').read().split('# ---- tornado:')[0].replace('from regions import *','from regions3 import *'))
canvas('mirror','8fb0c4')
C_=['e8f6fb','c4e2ee','9cc8dc','7fb0cc','ffffff','f7c6d8','b6f0e6','ffe9a8','6f9cbc']
for j in range(16):
 for i in range(16):
  x,y=i*32,j*32;rect(x,y,x+32,y+32,'34506a');a=random.choice(C_);b_=random.choice(C_[:4])
  for k in range(28):line([(x+2,y+2+k),(x+30,y+2+k)],mix(a,b_,k/28),1)
  if random.random()<.3:poly([(x+4,y+26),(x+26,y+4),(x+29,y+4),(x+4,y+29)],'ffffff')
stamp('mirror',.10,.55,.6)
canvas('floor','0b1b30');F_=['ff5a48','ffc21c','12b8a6','2f8cf0','fff4d8','ff8a1e']
for j in range(4):
 for i in range(4):
  c=F_[(i*2+j*3+(i*j)%2)%6]
  for k in range(24):q=k*2;rect(i*128+6+q,j*128+6+q,i*128+122-q,j*128+122-q,mix(c,'ffffff',.55*(k/24)**1.5))
stamp('floor',.2,0,1)
canvas('news','f4ead0');txt(256,54,66,'THE DAILY SPLASH','0b1b30');rect(20,96,492,101,'0b1b30');txt(256,136,40,'TANK STILL FULL','b5161d');rect(20,164,492,167,'0b1b30')
rect(28,182,250,350,'8fd0e0');poly([(28,350),(28,300),(90,262),(150,300),(250,250),(250,350)],'1597cf');ell(140,238,30,30,'ffc21c');rect(110,238,170,268,'8fd0e0');poly([(112,268),(170,268),(160,290),(122,290)],'e23a2c')
for x in(272,388):
 for i in range(20):
  y=186+i*15;line([(x,y),(x+random.uniform(70,102),y)],'8a8272',5)
for i in range(9):line([(30,370+i*15),(30+random.uniform(170,218),370+i*15)],'8a8272',5)
stamp('news',.8,0,3)
canvas('canvas','fff4d8')
for i in range(8):rect(i*64,0,i*64+32,512,'12a99b' if i%2 else 'ff6a4a')
stamp('canvas',.8,0,5)
canvas('cone','0b1b30')
for k in range(60):t=1-k/60;ell(192,192,186*t,186*t,mix('2b3440','0d1622',abs(sin(t*22))*.8 if t>.72 else .25+.5*t))
ell(192,192,66,66,'e08a08')
for k in range(30):t=1-k/30;ell(192-12*(1-t),192-12*(1-t),60*t,60*t,mix('f59a06','ffe98a',k/30))
stamp('cone',.55,0,2)
canvas('grille','131e30')
for j in range(24):
 for i in range(24):ell(i*16+8+(8 if j%2 else 0),j*16+8,5.2,5.2,'3a4a5c')
stamp('grille',.5,.3,2)
canvas('knob','fff4d8');ell(192,192,190,190,'0b1b30');ell(192,192,176,176,'fff4d8')
for i in range(12):
 a=radians(225-i*24.5);x,y=192+cos(a)*140,192-sin(a)*140;ell(x,y,27 if i>10 else 0.1,27 if i>10 else 0.1,'f8413a');txt(x,y,40 if i<11 else 46,str(i),'0b1b30' if i<11 else 'fff4d8')
stamp('knob',.35,0,2)
canvas('bass','3f8f4a')
for x in range(0,512,2):
 u=x/512;h=.5-.5*cos(tau*u)   # 0 belly, 1 back
 c=mix('fff6d6','c6d66a',min(1,h/.35)) if h<.35 else mix('8fbf4a','1f5a3a',min(1,(h-.35)/.5));rect(x,0,x+2,384,c)
for s in(.31,.69):
 for i in range(15):y=384*(i+.5)/15;ell(512*s+random.uniform(-6,6),y,random.uniform(12,22),random.uniform(9,16),'1c4a30')
for j in range(26):
 for i in range(18):
  x,y=i*28+(14 if j%2 else 0),j*13;h=.5-.5*cos(tau*x/512)
  if h>.3 and y<300:d.arc(((x-13)*Z,(y-10)*Z,(x+13)*Z,(y+12)*Z),20,160,hx('2c6a3a'),2*Z)
stamp('bass',.28,0,2)
canvas('plate','0f9d92');d.rounded_rectangle((14*Z,14*Z,370*Z,370*Z),40*Z,outline=hx('fff4d8'),width=8*Z);txt(192,120,92,'DROP','fff4d8');txt(192,204,54,'THE','ffc21c');txt(192,292,100,'BASS','fff4d8');stamp('plate',.4,0,4)
canvas('sign','fff4d8');d.rectangle((0,0,W,H),outline=hx('b5161d'),width=16*Z);txt(256,78,66,'BEWARE','b5161d');txt(256,146,44,'OF THE DOG','0b1b30')
# a very long dog, drawn as a warning
line([(110,232),(400,232)],'0b1b30',44);ell(420,214,34,26,'0b1b30');poly([(440,204),(480,214),(478,226),(440,234)],'0b1b30');poly([(396,196),(384,244),(412,240)],'0b1b30');line([(96,222),(62,190)],'0b1b30',11)
for x in(120,150,370,396):line([(x,244),(x,278)],'0b1b30',14)
stamp('sign',.5,0,4)
canvas('grin','4a0c22');poly([(0,0),(256,0),(256,70),(0,70)],'fffdf0');[line([(x,0),(x,64)],'d8c9a4',3) for x in range(32,256,32)];ell(128,270,90,60,'ff7f8a');stamp('grin',.25,0,1)
canvas('coat','a2501a')
for x in range(0,512,2):h=.5-.5*cos(tau*x/512);rect(x,0,x+2,256,mix('ffd79a','c87830',min(1,h/.22)) if h<.22 else mix('c87830','74300f',min(1,(h-.22)/.6)))
for i in range(260):x,y=random.uniform(0,512),random.uniform(0,256);line([(x,y),(x+random.uniform(-2,2),y+random.uniform(5,12))],mix('74300f','e8a050',random.random()*.6),1.2)
stamp('coat',.5,0,2)
canvas('ospots','e0384a')
for x in range(0,512,2):h=.5-.5*cos(tau*x/512);rect(x,0,x+2,256,mix('ffd9bc','f05a58',min(1,h/.2)) if h<.2 else mix('f05a58','d02a46',min(1,(h-.2)/.7)))
for i in range(30):
 x,y=random.uniform(150,362),random.uniform(0,256);r=random.uniform(6,17);[ell(x,y+q,r,r,'ffb04a') for q in(-256,0,256)]
stamp('ospots',.35,0,2)
canvas('hazard','ffc21c');[poly([(i*64,256),(i*64+32,256),(i*64+160,0),(i*64+128,0)],'0b1b30') for i in range(-3,5)];stamp('hazard',.4,0,5)
canvas('cover','2f8cf0');stamp('cover')
canvas('spot','fff0a0');stamp('spot',.4,0,.5)
canvas('towel','fff4d8');[rect(0,i*64,256,i*64+32,'2f8cf0' if i%2 else 'ffc21c') for i in range(4)];stamp('towel',.85,0,5)
atlas.save('maps/Weapons3_Paint.png');orm.save('maps/Weapons3_ORM.png')
