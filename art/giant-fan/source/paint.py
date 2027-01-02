"""Paint Gusto's atlases. Swatches 0-10 come straight from the approved water cannon so the towers match;
11-15 and the whole sign atlas are Gusto's own. Fonts: Archivo Black and Barlow, see ../../lettering.py."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np,random,os
import sys,os;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'));from lettering import face
from math import *
os.chdir(os.path.dirname(os.path.abspath(__file__)))
R=random.Random(3);np.random.seed(303);S=1024
aqua,orange,red,ivory,navy,black,steel,gold,wood,rope,deep='#109d9e #ff9324 #f04b26 #fff0c6 #203648 #101c29 #9fb7b9 #d89340 #ab5830 #e4b977 #155668'.split()
yellow,sky,pale='#ffbc31','#8fdcea','#e9fbf6'
F={'black':'Archivo Black','din':'Barlow'}
yy,xx=np.indices((S,S))/S
def noise(w,h):
    return np.array(Image.fromarray(np.random.normal(size=(h,w)).astype('f')).resize((S,S),Image.Resampling.BICUBIC))
def new(c):
    global im,d
    im=Image.new('RGB',(S,S),c);d=ImageDraw.Draw(im);return im
def text(x,y,t,w,h,c,ft='black',rot=0):
    f=face(F[ft],260)
    l,tp,r,b=f.getbbox(t);g=Image.new('L',(r-l,b-tp));ImageDraw.Draw(g).text((-l,-tp),t,font=f,fill=255)
    g=g.resize((int(w),int(h)),Image.Resampling.LANCZOS)
    if rot:g=g.rotate(rot,expand=True,resample=Image.Resampling.BICUBIC)
    im.paste(c,(int(x-g.width/2),int(y-g.height/2)),g)
def oval(x,y,r,c):d.ellipse((x-r,y-r,x+r,y+r),c)
def plate(rim,edge,fill,r=100):
    for a,c in [(8,rim),(26,edge),(46,fill)]:d.rounded_rectangle((a,a,S-a,S-a),r-a,fill=c)
def screws():
    for x in (92,932):
        for y in (92,932):oval(x,y,21,navy);oval(x,y,14,steel)
def gust(x,y,k,c,w):
    """a cartoon wind curl: long tail that rolls over at the end"""
    p=[(x-k*1.5+k*1.5*t,y+k*.05*sin(t*6)) for t in [i/20 for i in range(21)]]
    p+=[(x+k*.46*(1-t*.62)*sin(t*5.2),y-k*.46+k*.46*(1-t*.62)*cos(t*5.2)) for t in [i/30 for i in range(31)]]
    d.line(p,c,int(w),joint='curve')
    for q in (p[0],p[-1]):oval(*q,w/2,c)
def swirl(cx,cy,r,c,arms=2,w=.34):
    """hurricane symbol"""
    oval(cx,cy,r*.62,c)
    for k in range(arms):
        a0=tau*k/arms;o=[];i=[]
        for j in range(25):
            t=j/24;a=a0+t*2.2;rr=r*(.56+.62*t);o.append((cx+rr*cos(a),cy+rr*sin(a)));q=r*(.56+.62*t-w*(1-t)*1.1);i.append((cx+q*cos(a),cy+q*sin(a)))
        d.polygon(o+i[::-1],c)
def age(im,amount=1.,rust=1.):
    n=noise(9,9);f=noise(70,70);g=noise(420,420);fine=noise(S,S);s=noise(225,8)
    e=np.minimum(np.minimum(yy,1-yy),np.minimum(xx,1-xx));edge=np.exp(-e*30)
    a=np.array(im).astype('f')*(1+amount*(n*.03+f*.026+g*.03+fine*.024+.02*s-.16*edge))[:,:,None]
    wear=g*.46+fine*.18+f*.36+n*.15
    ru=(np.clip((wear+edge*1.1-1.9)*2,0,1)*rust)[:,:,None];ch=(np.clip((wear+edge*.8-1.9)*4,0,1)*rust)[:,:,None]
    a+=(np.array([154,65,30])-a)*ru;a+=(np.array([202,195,158])-a)*ch
    return Image.fromarray(np.clip(a,0,255).astype('uint8')),n,f,fine
atlas=Image.open('work/ref_Enamel.png').convert('RGB');orm=Image.open('work/ref_Salt.png').convert('RGB').resize((4096,4096),Image.Resampling.BICUBIC)
def put(i,rough,metal,amount=1,rust=1):
    a,n,f,fine=age(im,amount,rust);p=(i%4*S,i//4*S);atlas.paste(a,p)
    o=np.stack([255+0*n,rough+14*f+8*n+6*fine,metal+0*n],2)
    orm.paste(Image.fromarray(np.clip(o,0,255).astype('uint8')),p)
# 11 wind: pale streaks, vertical in V so they wrap round a twister
new('#a9e2e8')
for k in range(150):
    y=R.uniform(-60,1080);h=R.uniform(4,34);x=R.uniform(-300,900);w=R.uniform(260,900)
    d.rounded_rectangle((x,y,x+w,y+h),h/2,fill=R.choice(['#d8f6f2','#f4fffa','#83cfdb','#bcebec','#f4fffa']))
put(11,120,0,.6,0)
# 12 gust crest
new(yellow)
for r,c in [(510,navy),(478,ivory),(430,red)]:oval(512,512,r,c)
gust(610,420,300,ivory,58);gust(700,590,330,ivory,58);gust(520,740,220,ivory,58)
put(12,92,40)
# 13 number badge
new(navy);plate(ivory,navy,red)
text(512,392,'03',720,520,ivory);d.rounded_rectangle((120,690,904,912),50,fill=navy);text(512,801,'GUSTO',690,140,yellow)
screws();put(13,95,40)
# 14 wind gauge
new(navy)
for r,c in [(510,navy),(475,ivory),(440,'#fff6de')]:oval(512,512,r,c)
for a,b,c in [(135,200,aqua),(204,270,yellow),(274,340,orange),(344,405,red)]:d.arc((150,150,874,874),a,b,c,62)
for j in range(17):
    a=radians(135+270*j/16);d.line([(512+r*cos(a),512+r*sin(a)) for r in (395,440)],navy,13)
text(512,690,'BREEZY',330,64,navy,'din');text(512,790,'to YIKES',300,60,red,'din')
d.polygon([(455,560),(478,455),(800,300),(560,560)],red);oval(512,512,64,navy);oval(512,512,28,gold)
put(14,80,30,1,.1)
# 15 placard
new(navy)
for y,h in [(62,84),(878,84)]:
    for x in range(-250,1192,156):d.polygon([(x,y),(x+h,y+h),(x+h+87,y+h),(x+87,y)],yellow)
text(512,300,'HOLD ON TO',860,180,ivory,'din');text(512,520,'YOUR',620,190,yellow);text(512,742,'HAT!',620,200,yellow)
put(15,110,8,1,.1)
atlas.save('work/Gusto_Enamel.png');orm.resize((2048,2048),Image.Resampling.BILINEAR).save('work/Gusto_ORM.png')
# --- signs
signs=Image.new('RGB',(2048,2048))
def sign(i,amount=1,rust=.5):signs.paste(age(im,amount,rust)[0].resize((512,512),Image.Resampling.LANCZOS),(i%4*512,i//4*512))
def chevrons(c,n=3,up=1):
    for k in range(n):
        y=250+k*235
        p=[(150,y+150),(512,y-150),(874,y+150),(874,y+275),(512,y-25),(150,y+275)]
        d.polygon([(x,q if up>0 else S-q) for x,q in p],c)
new(navy);plate(yellow,navy,navy);chevrons(yellow);sign(0)                                             # up
new(navy);plate(ivory,navy,aqua);d.polygon([(590,70),(270,500),(480,500),(400,720),(760,330),(540,330)],yellow);text(512,840,'BOOST',800,190,ivory);sign(1)
new(ivory)
for r,c in [(510,navy),(470,ivory)]:oval(512,512,r,c)
swirl(512,512,370,red);oval(512,512,95,ivory);sign(2)                                                 # hurricane symbol
new(navy);plate(yellow,navy,red)
text(512,250,'CATEGORY',800,150,ivory);text(512,640,'6',420,560,yellow);screws();sign(3)
new(red)                                                                                             # kite cloth
for k,c in enumerate([red,orange,yellow,ivory,aqua,deep]):d.rectangle((0,k*171,S,k*171+172),c)
sign(4,.7,0)
new(ivory)                                                                                           # circus cloth
for k in range(4):d.rectangle((k*256,0,k*256+128,S),red)
sign(5,.7,0)
new(navy);plate(yellow,navy,navy);chevrons(yellow,3,-1);sign(6)                                       # down
new(yellow)
for x in range(-1100,1200,256):d.polygon([(x,S),(x+S,0),(x+S+128,0),(x+128,S)],navy)
sign(7)                                                                                              # hazard
new(ivory)
for r,c in [(510,navy),(478,aqua),(345,ivory),(200,red)]:oval(512,512,r,c)
sign(8)                                                                                              # ace roundel
new(navy);d.rectangle((0,0,S,S),yellow);d.rectangle((24,60,S-24,S-60),red)
text(512,330,'FLYING',820,300,ivory);text(512,700,'CIRCUS',860,300,yellow);sign(9)
new(pale)                                                                                            # storm cloud, V=0 bottom
a=np.array(im).astype('f');t=np.clip(1-yy,0,1)[:,:,None]
c0,c1,c2=np.array([38,52,86.]),np.array([112,142,172.]),np.array([255,250,236.])
u=(1-yy)[:,:,None];a=np.where(u<.5,c0+(c1-c0)*u*2,c1+(c2-c1)*(u*2-1));im=Image.fromarray(a.astype('uint8'));sign(10,.5,0)
new('#fff3cf');sign(11,.4,0)                                                                          # clean enamel for teeth/eyes
new(navy);plate(ivory,navy,orange);text(512,360,'JUMP',780,260,ivory);text(512,690,'HIGHER',840,240,navy);sign(12)
new(aqua)                                                                                            # knitted scarf
for k in range(0,S,64):
    for x in range(-32,S,64):d.polygon([(x,k),(x+32,k+34),(x+64,k),(x+64,k+30),(x+32,k+64),(x,k+30)],'#1db0ae')
sign(13,.8,0)
new(yellow);sign(14,1,.5)                                                            # plain yellow enamel
new('#3b4f66');sign(15,1,0)                                                                           # storm steel
signs.save('work/Gusto_Signs.png')
