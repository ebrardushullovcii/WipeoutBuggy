# The close-ups and the icon: sheets.py close|moves|icon. Draws with view.py, puts the pictures on one page in work/
import os,sys,subprocess
from PIL import Image,ImageDraw,ImageFilter
H=os.path.dirname(os.path.abspath(__file__));W=os.path.join(os.path.dirname(H),'work');os.makedirs(W,exist_ok=True)
def draw(out,where,cols,px,spp,*what):
 subprocess.run([sys.executable,os.path.join(H,'view.py'),out,where,str(cols),*what],env={**os.environ,'CLEAN':'1','PX':str(px),'SPP':str(spp)},check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);return Image.open(out)
def back(w,h,a=(255,214,140),b=(252,160,110)):
 g=Image.new('RGB',(1,h));[g.putpixel((0,y),tuple(int(p+(q-p)*y/h) for p,q in zip(a,b))) for y in range(h)];return g.resize((w,h))
def lay(page,im,xy,shade=None):
 if shade:
  s=Image.new('L',page.size,0);ImageDraw.Draw(s).ellipse(shade,fill=95);page.paste(Image.new('RGB',page.size,(90,40,30)),(0,0),s.filter(ImageFilter.GaussianBlur(14)))
 page.paste(im,xy,im)
def save(page,name):page.save(os.path.join(W,name+'.png'));print('RESULT',name,page.size)
job=sys.argv[1]
if job=='close':
 P=back(2400,1350)
 for i,(w,c,p) in enumerate((('Desert','Dad_Run:4','bkm'),('Coast','Dad_Aim:15','bkmhw'),('Dam','Dad_Throw:16','bkmh'))):
  n=(1240,1330,1300)[i];im=draw(W+'/_c%d.png'%i,w,1,n,20,'%s@%s@%s:4:0,.25,1.42:3.0'%(p,c,(28,-6,-14)[i]));m=(420,1190,2020)[i];y=(80,0,20)[i];lay(P,im,(m-n//2,y),(m-300,int(y+n*.90),m+330,int(y+n*.99)))
 save(P,'three-looks')
if job=='face':
 # five cards: three faces, the melon, the splat
 P=Image.new('RGB',(2400,1500),(255,244,222));C=((150,220,225),(255,206,120),(196,216,160),(255,190,150),(255,226,150))
 for i,(w,what,box) in enumerate((('Desert','bk@Dad_Run:1@20:0:0,-.1,1.60:1.28',(20,20,790,860)),('Coast','bkmh@Dad_Aim:47@12:0:0,-.1,1.72:1.42',(810,20,1590,860)),('Dam','bkm@Dad_Cheer:11@-18:0:0,-.1,1.62:1.28',(1610,20,2380,860)),('Coast','o@rest@20:14:0,0,.02:1.2',(20,880,790,1480)),('Coast','s@Splat:25@20:36:0,0,.2:3.7',(810,880,2380,1480)))):
  w_,h=box[2]-box[0],box[3]-box[1];n=max(w_,h);im=draw(W+'/_f%d.png'%i,w,1,n,20,what);card=back(w_,h,C[i],tuple(int(x*.86) for x in C[i]));card.paste(im,((w_-n)//2,(h-n)//2),im);P.paste(card,box[:2])
 save(P,'close-ups')
if job=='moves':
 T=['bkm@Dad_Run:%d'%f for f in(1,4,7,10)]+['bkm@Dad_Take:8','bkmh@Dad_Take:20','bkmhw@Dad_Aim:15','bkmh@Dad_Aim:50']+['bkmh@Dad_Throw:%d'%f for f in(10,20,27)]+['bkm@Dad_Throw:40']+['bkm@Dad_Cheer:%d'%f for f in(11,20,58,84)]
 A=['%s@%s:4:0,.15,1.42:3.0'%(t,55 if 'Run' in t or 'Throw' in t else 18) for t in T];D_=['bkf@Dad_Down:%d@25:12:0,.1,.95:4.2'%f for f in(9,17,28,66)]+['bkfs@Dad_Down:%d@25:12:0,.1,.95:4.2'%f for f in(82,88,106,125)]
 top=draw(W+'/_m0.png','Coast',8,300,16,*A);low=draw(W+'/_m1.png','Coast',4,600,16,*D_);P=back(2400,1660);P.paste(top,(0,20),top)
 for r in(0,1):s=low.crop((0,600*r+70,2400,600*r+560));P.paste(s,(0,650+500*r),s)
 save(P,'moves')
if job=='icon':
 draw(W+'/icon_melon-dad.png','Coast',1,1100,48,'bkmhw@Dad_Aim:8@-16:6:-.02,0,1.62:2.35')
 ROOT_=os.path.dirname(H);t=open(os.path.join(ROOT_,'../new-enemies/source/finish_icon.py'),encoding='utf8').read();sys.argv=['x','melon-dad'];exec(compile(t.replace('os.path.abspath(__file__)','%r'%os.path.join(H,'x')),'finish_icon','exec'),{'__file__':H+'/x','__name__':'icon'});print('RESULT icon')
