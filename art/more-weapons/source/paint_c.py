# Paints the third atlas. Helpers, swatches, eyes and the 05 come from paint.py
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)));exec(open('paint.py').read().split('# ---- tornado:')[0].replace('from regions import *','from regions4 import *'))
# the drain from above: wet sand, foam, blue, then nothing but stars
canvas('vortex','c78d55');yy,xx=np.mgrid[0:H,0:W]/Z;dx,dy=(xx-256)/250,(yy-256)/250;r=np.hypot(dx,dy);th=np.arctan2(dy,dx)
s=(th/tau*5+1.55*np.log(r+.05))%1.0;w=np.abs(s-.5)*2;C_=np.array([hx(c) for c in('05071a','0b1440','124a8c','1590c8','58d4ea','e8c08a','c78d55')],float);q=np.interp(r+.05*(w-.5),[0,.18,.36,.58,.80,.92,1.0],[0,.6,1.5,2.8,4,5,6]);i0=np.clip(q.astype(int),0,5);f_=(q-i0)[...,None];im_=C_[i0]*(1-f_)+C_[i0+1]*f_
k=np.clip((w-(.70+.22*(1-r)))/.05,0,1)*np.clip((r-.20)/.12,0,1)*np.clip((.93-r)/.05,0,1);im_=im_*(1-k[...,None])+np.array([232,250,255.])*k[...,None]
im=Image.fromarray(np.uint8(im_.clip(0,255)));d=ImageDraw.Draw(im)
for i in range(120):
 a,b=random.uniform(0,tau),random.uniform(.06,.42);x,y=256+250*b*cos(a),256+250*b*sin(a);e=random.uniform(.6,2.3);ell(x,y,e,e,random.choice(['ffffff','ffe9a0','9fe8ff']))
for x,y,e in((200,226,9),(300,300,7),(312,214,8),(218,312,6)):poly([(x,y-e*1.6),(x+e*.3,y-e*.3),(x+e*1.6,y),(x+e*.3,y+e*.3),(x,y+e*1.6),(x-e*.3,y+e*.3),(x-e*1.6,y),(x-e*.3,y-e*.3)],'fff2b0')
stamp('vortex',.22,0,1)
canvas('fries','f8413a')
for i in range(8):rect(i*64,0,i*64+32,512,'fff4d8')
d.rounded_rectangle((36*Z,110*Z,476*Z,440*Z),36*Z,hx('fff4d8'),hx('0b1b30'),9*Z);txt(256,172,62,'DO NOT FEED','b5161d');txt(256,372,92,'THE GULLS','0b1b30')
ell(256,268,60,34,'dfe8ee');ell(300,248,27,25,'ffffff');poly([(320,240),(366,254),(320,262)],'ffb020');ell(306,244,5,5,'0b1b30');line(bez((210,262),(180,200),(120,214)),'8ea2b2',15);line(bez((250,250),(270,196),(330,190)),'8ea2b2',13)
d.ellipse((186*Z,198*Z,326*Z,338*Z),outline=hx('e23a2c'),width=13*Z);line([(207,317),(305,219)],'e23a2c',13);stamp('fries',.5,0,4)
canvas('arcade','18265a','0b1230')
for i in range(26):ell(random.uniform(14,498),random.uniform(14,242),2.2,2.2,'fff2b0')
txt(256,92,96,'GRAB-A-SURFER','ffd63c',o=8,oc='e23a2c') if 0 else None
txt(256,86,86,'GRAB A','ffd63c',o=8,oc='b5161d');txt(256,176,100,'SURFER','fff4d8',o=8,oc='b5161d');d.rectangle((0,0,W,H),outline=hx('ffc21c'),width=9*Z);stamp('arcade',.35,0,2)
canvas('coin','12a99b');d.rounded_rectangle((16*Z,16*Z,496*Z,240*Z),26*Z,outline=hx('fff4d8'),width=7*Z);txt(176,84,58,'1 COIN','fff4d8');txt(176,172,58,'1 TRY','ffd63c');d.rounded_rectangle((336*Z,48*Z,456*Z,208*Z),14*Z,hx('0b1b30'));d.rounded_rectangle((388*Z,72*Z,404*Z,152*Z),6*Z,hx('ffc21c'));ell(396,182,13,13,'e23a2c');stamp('coin',.4,0,4)
canvas('tool','b5161d','e8382e');rect(0,96,512,164,'fff4d8');txt(256,129,74,'PIT CREW','0b1b30')
for x in(52,460):ell(x,129,44,44,'0b1b30');ell(x,129,36,36,'ffc21c');poly([(x+7,102),(x-15,134),(x-2,134),(x-9,157),(x+16,123),(x+3,123)],'0b1b30')
stamp('tool',.34,.1,4)
canvas('cap','ffc21c');[rect(i*64,0,i*64+32,256,'ffd85a') for i in range(8)];stamp('cap',.6,0,4)
canvas('checks','fff4d8')
for i in range(6):
 for j in range(6):
  if i%2 and j%2:c='d8241c'
  elif i%2 or j%2:c='f59a90'
  else:continue
  rect(i*64,j*64,i*64+64,j*64+64,c)
for x,y in((120,250),(262,150),(210,300)):ell(x,y,15,12,'a8100e')
stamp('checks',.8,0,4)
canvas('flag','fff4d8');[rect(i*64,j*64,i*64+64,j*64+64,'0b1b30') for i in range(6) for j in range(6) if (i+j)%2];stamp('flag',.75,0,4)
canvas('shell','ff8c34')
for y in range(H):v=1-y/H;d.line((0,y,W,y),mix(mix('ffe2b0','ff9a44',min(1,v/.40)),mix('f0641c','c23c0c',max(0,(v-.5)/.5)),min(1,max(0,(v-.36)/.2))))
for i in range(90):x,y=random.uniform(0,512),random.uniform(6,190);r_=random.uniform(2.5,9);[ell(x+k,y,r_,r_*.8,random.choice(['ffb060','a83208','ffc88a'])) for k in(-512,0,512)]
stamp('shell',.34,0,2)
canvas('wing','8ea4b4')
for x in range(0,W,2):u=x/W;d.line((x,0,x,H),mix('f4f8fa','8ea4b4',min(1,u*2.2)) if u<.62 else hx('e23a2c' if u<.76 else 'fff4d8' if u<.80 else '1c3a58'),2)
for i in range(7):line([(560+i*4,i*56+26),(766,i*56+30)],'0b1b30',4)
for i in range(6):line(bez((250+i*18,20+i*62),(330+i*14,40+i*62),(430,34+i*62)),'6d8496',4)
stamp('wing',.55,0,2)
canvas('grin','3a0a1c');poly(bez((0,60),(256,150),(512,60))+[(512,320),(0,320)],'4a0c22')
top=bez((0,0),(256,80),(512,0));poly([(0,0),(512,0)]+[(x,y+44) for x,y in top[::-1]],'fffdf0')
for x in range(70,500,74):line([(x,0),(x,40+80*2*(x/512)*(1-x/512)-2)],'d8c9a4',3)
ell(256,300,150,70,'d53a55');stamp('grin',.25,0,1)
canvas('hazard','ffc21c');[poly([(i*64,320),(i*64+32,320),(i*64+190,0),(i*64+158,0)],'0b1b30') for i in range(-3,5)];stamp('hazard',.4,0,5)
canvas('dots','ff7fa8')
for j in range(5):
 for i in range(5):x,y=26+51*i+(25 if j%2 else 0),26+51*j;[ell(x+k,y,12,12,'fff6fa') for k in(0,-256)]
stamp('dots',.35,0,1)
canvas('tile','e8f6f6');[d.rectangle((i*64*Z,j*64*Z,(i*64+60)*Z,(j*64+60)*Z),hx('bfeae6' if (i+j)%2 else 'ffffff')) for i in range(4) for j in range(4)];stamp('tile',.15,0,1)
atlas.save('maps/Weapons4_Paint.png');orm.save('maps/Weapons4_ORM.png')
