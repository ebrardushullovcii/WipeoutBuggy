# Paints the fourth atlas. Helpers, swatches, eyes and the 05 come from paint.py
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)));exec(open('paint.py').read().split('# ---- tornado:')[0].replace('from regions import *','from regions5 import *'))
def panel(n,bg,edge,rows):
 canvas(n,bg);d.rounded_rectangle((12*Z,12*Z,500*Z,(R[n][3]-12)*Z),26*Z,outline=hx(edge),width=9*Z)
 for x,y,s,t,c in rows:txt(x,y,s,t,c)
panel('cantswim','fff4d8','b5161d',[(256,90,82,"CAN'T",'0b1b30'),(256,176,92,'SWIM','e23a2c')]);[line(bez((40+i*150,226),(70+i*150,212),(90+i*150,226),(130+i*150,234)),'1597cf',7) for i in range(3)];stamp('cantswim',.4,0,4)
panel('achoo','5fe0f4','fff4d8',[(256,96,104,'ACHOO!','0b1b30'),(256,190,46,'SOFT TISSUES','fff4d8')]);stamp('achoo',.4,0,3)
panel('remember','ffc21c','0b1b30',[(256,84,64,'THE ANTS','0b1b30'),(256,170,84,'REMEMBER','b5161d')]);stamp('remember',.4,0,4)
canvas('knit','e23a2c')
for i in range(8):rect(i*64,0,i*64+32,256,'fff4d8')
for j in range(22):
 for i in range(43):x,y=i*12+3,j*12+4;c=mix('e23a2c' if (x//32)%2 else 'fff4d8','0b1b30',.16);line([(x-3,y-3),(x,y+3),(x+3,y-3)],c,1.5)
stamp('knit',.85,0,4)
canvas('fishskin','62c3c9')
for y in range(H):v=1-y/H;d.line((0,y,W,y),mix(mix('f4fff6','62c3c9',max(0,min(1,(v-.26)/.10))),'1b5a6c',max(0,min(1,(v-.52)/.42))))
for i in range(70):
 x,y=random.uniform(0,512),random.uniform(10,190);r=random.uniform(3,8);[ell(x+k,y,r,r*.7,random.choice(['8fe0dc','154a5a'])) for k in(-512,0,512)]
stamp('fishskin',.3,0,2)
canvas('feather','ff7fb0')
for j in range(7):
 for i in range(-1,8):x,y=i*73+(36 if j%2 else 0)+36,j*60;ell(x,y,40,46,mix('f0337c','ffb7d2',j/6.5));ell(x,y-7,40,46,mix('ff5c98','ffd6e6',j/6.5))
stamp('feather',.18,0,1)
yy,xx=np.mgrid[0:768,0:768]/2.0;q=np.hypot(xx-192,yy-192)/185;an=np.arctan2(yy-192,xx-192);e=q+.05*np.sin(an*7+1)+.035*np.sin(an*13);canvas('burn','c78d55')
st=[(0,'fff2a0'),(.16,'ffb52a'),(.32,'f04a12'),(.48,'5a1a10'),(.62,'1a1210'),(.84,'3a2a20'),(1,'c78d55')];A_=np.zeros((768,768,3))
for k in range(3):A_[...,k]=np.interp(e,[a for a,_ in st],[hx(c)[k] for _,c in st])
im=Image.fromarray(np.uint8(A_));d=ImageDraw.Draw(im);stamp('burn',.8,0,3)
def flake(cx,cy,r,c,w):
 for k in range(6):
  a=tau*k/6;p=lambda t,b=0:(cx+r*t*cos(a+b),cy+r*t*sin(a+b));line([(cx,cy),p(1)],c,w)
  for t in(.5,.76):line([p(t),(p(t)[0]+r*.26*cos(a+.9),p(t)[1]+r*.26*sin(a+.9))],c,w*.8);line([p(t),(p(t)[0]+r*.26*cos(a-.9),p(t)[1]+r*.26*sin(a-.9))],c,w*.8)
canvas('flake','2f9af0');flake(160,160,140,'ffffff',15);stamp('flake',.2,0,1)
canvas('germ','a6f2dc');ell(160,160,150,150,'7fe3cf');[ell(160+s*52,140,27,33,'fffdf4') or ell(160+s*46,146,14,18,'0a0a18') for s in(-1,1)];line([(84,94),(134,112)],'0b1b30',12);line([(236,94),(186,112)],'0b1b30',12);poly(bez((92,196),(160,214),(228,196))+bez((228,196),(160,290),(92,196)),'4a0c22');[poly([(x,200),(x+22,203),(x+11,224)],'fffdf0') for x in(112,148,184)];stamp('germ',.4,0,1)
canvas('sick','fffdf4')
for k in range(16):
 a=random.uniform(0,tau);p=[(160+r*cos(a+.13*sin(r*.08+k)),160+r*sin(a+.13*sin(r*.08+k))) for r in range(84,160,8)];line(p,'ff7a78',3.2)
for k in range(40):t=1-k/40;ell(160,170,76*t,76*t,mix('075a62','2fe6cc',(k/40)**.7))
d.ellipse((84*Z,94*Z,236*Z,246*Z),outline=hx('052b38'),width=7*Z);ell(160,170,47,50,'0a0a18');ell(134,141,20,20,'ffffff');ell(183,196,9,9,'c8f6ff');stamp('sick',.12,0,.6)
canvas('lens','d8fbff')
for k in range(60):t=1-k/60;ell(160,160,158*t,158*t,mix('8fe4ff','fffbe0',(k/60)**1.4))
line(bez((62,130),(80,66),(142,50)),'ffffff',18);ell(172,46,10,8,'ffffff');stamp('lens',.05,0,.5)
canvas('grin','3a0a1c');top=bez((0,0),(256,80),(512,0));poly([(0,0),(512,0)]+[(x,y+48) for x,y in top[::-1]],'fffdf0');[line([(x,0),(x,44+150*(x/512)*(1-x/512))],'d8c9a4',3) for x in range(70,500,74)];ell(256,300,150,70,'d53a55');stamp('grin',.25,0,1)
canvas('hazard','ffc21c');[poly([(i*64,320),(i*64+32,320),(i*64+190,0),(i*64+158,0)],'0b1b30') for i in range(-3,5)];stamp('hazard',.4,0,5)
canvas('board','fff4d8');rect(0,0,512,70,'17b8a6');rect(0,250,512,320,'17b8a6');rect(0,142,512,178,'e23a2c');hibiscus(120,160,62,'ff9a1f','fff4d8',.3);hibiscus(392,160,62,'ff9a1f','fff4d8',1.0);stamp('board',.25,0,3)
canvas('plaster','eab98a');rect(100,0,220,160,'f8dcba');[ell(x,y,4,4,'c08a5c') for x in(22,46,70,250,274,298) for y in(36,80,124)];stamp('plaster',.7,0,3)
atlas.save('maps/Weapons5_Paint.png');orm.save('maps/Weapons5_ORM.png')
