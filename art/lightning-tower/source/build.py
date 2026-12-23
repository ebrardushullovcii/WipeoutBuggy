# Livewire 04 and every upgrade part. Run: blender -b -P build.py -- save
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode=True
from kit import *
from tiers import PARTS
if __name__=='__main__' or True:
 bpy.ops.wm.read_factory_settings(use_empty=True)
scn=bpy.context.scene;scn.unit_settings.system='METRIC';bpy.context.preferences.filepaths.save_version=0
MATS=materials();P={}
def done(name,origin=O,parent=None,angle=50):
 o=finish(name,V(origin),P.get(parent),MATS,angle);P[name]=o;return o
rng=random.Random
HZ=8.75;HP=Z*HZ                       # head pivot
A=2.66;HC=1.78
def Rh(h):                             # head radius at height h above the pivot
 q=(h-HC)/(2.28 if h>HC else 1.68);e=2.35
 return A*max(0,1-abs(q)**e)**(1/e)
def hp(th,h,off=0):                    # point on head, th=0 is the front (-Y), + is toward +X
 r=Rh(h)+off;return HP+V((r*sin(th),-r*cos(th),h))
TC=radians(66)
def lipu(t):t=min(1,abs(t)/TC);return 1.30+.80*t*t
def lipl(t):t=min(1,abs(t)/TC);return .50+1.56*t**2.3
def seam(t):                           # behind the mouth corners both edges share one seam
 k=(abs(t)-TC)/(pi-TC);return 2.1-.25*(1-(1-k)**2)
def up(t):return lipu(t) if abs(t)<TC else seam(t)
def lo(t):return lipl(t) if abs(t)<TC else seam(t)-.04

# ───────────────────────── base tower ─────────────────────────
start()
# giant buggy tyre: the rubber insulator
level(.13,2.75,.26,blue,.05,24)
prof=[(.2,2.35),(.12,2.62),(.2,2.86),(.42,2.98),(.98,2.98),(1.22,2.86),(1.34,2.62),(1.3,2.3)]
lat(O,Z,prof,rub,44,False)
for k in range(22):
 a=tau*k/22
 for s in(0,1):
  b=a+s*tau/44;d=polar(b);u=Z.cross(d);t=.30 if s else -.30
  ax=(u*cos(t)+Z*sin(t),Z*cos(t)-u*sin(t),d)
  z=.47 if s else .93
  slab(d*3.03+Z*z,*ax,[(-.27,-.25),(.27,-.25),(.32,.0),(.27,.25),(-.27,.25),(-.32,0)],.30,rub,.05)
  box(d*2.84+Z*(1.24 if not s else .14),(.36,.34,.14),rub,0,(u,d,Z))
lat(O,Z,[(1.325,2.66),(1.352,2.64),(1.352,2.5),(1.32,2.48)],ivory,44,False)
ring(Z*1.33,Z,2.34,.13,orange,40,8);level(1.3,2.3,.14,blue,.03,36);pins(Z*1.37,Z,2.18,20,.07,steel)
# transformer drum
lat(O,Z,[(1.3,1.86),(1.55,1.98),(3.72,1.98),(4.0,1.88),(4.2,1.62),(4.26,1.2)],violet,40,rep=4)
for z,r,h,c in[(1.52,2.05,.22,blue),(1.70,2.03,.13,gold),(1.94,2.0,.18,yellow),(3.52,2.0,.12,yellow),(3.74,2.05,.26,blue),(3.93,1.98,.10,gold)]:level(z,r,h,c,min(.035,h*.2),40)
level(4.29,1.62,.18,steel,.03,36);pins(Z*4.36,Z,1.47,14,.055,blue)
# four stubby mooring posts keep it in the dock family
for i in range(4):
 d=polar(pi/4+i*pi/2);q=d*2.33
 rod(q+Z*1.3,q+Z*4.04,.27,wood,12,.02,.27)
 for z,r,h,c in[(1.46,.33,.34,blue),(3.98,.33,.3,blue),(4.17,.27,.12,gold),(3.35,.292,.16,red)]:level(z,r,h,c,.028,12,q)
 for z in(1.76,1.86,1.96):ring(q+Z*z,Z,.275,.05,rope,12,6)
 for z in(1.46,3.98):bolt(q+d*.32+Z*z,d,.08);beam(q+Z*z,d*1.7+Z*z,(.26,.2),blue)
# name plate
p=F*2.13+Z*2.70
box(p-F*.05,(1.82,1.82,.24),blue,.05,(X,Z,F),.2);sticker(p+F*.075,F,1.76,1.76,sign)
for x in(-.55,.55):rod(p+X*x+Z*.9-F*.1,p+X*x+Z*1.16-F*.12,.07,steel,8)
# volt meter on +X
p=X*2.02+Z*2.68
rod(p-X*.3,p+X*.16,.9,blue,32,.04);rod(p+X*.1,p+X*.27,.8,orange,32,.04);rod(p+X*.2,p+X*.30,.70,blue,32,.02);sticker(p+X*.305,X,1.32,1.32,dial,True)
pins(p+X*.15,X,.845,10,.05,gold)
for y in(-.26,.26):rod(p+Y*y-Z*.8,p+Y*y-Z*1.2-X*.02,.085,copper,8)
# knife switch board on -X
p=-X*2.03+Z*2.62
box(p,(1.12,1.92,.26),blue,.05,(-Y,Z,-X),.14);box(p-X*.13,(.94,1.74,.06),ivory,.02,(-Y,Z,-X),.1)
for z in(-.62,.42):
 for y in(-.17,.17):box(p-X*.27+Y*y+Z*z,(.09,.3,.3),gold,.02,(Y,Z,-X))
 rod(p-X*.1+Z*z,p-X*.2+Z*z,.27,rub,12,.02)
# cooling fins and fuse box at the back
for i in range(9):
 x=(i-4)*.23;y=sqrt(1.98**2-x*x)
 box(Y*(y+.18)+X*x+Z*2.66,(.09,.62,1.5),aqua,.02)
for z in(2.1,3.2):beam(-X*1.05+Y*2.2+Z*z,X*1.05+Y*2.2+Z*z,(.12,.12),blue)
# hazard plate on the front-left post
d=polar(-pi*.75);u=Z.cross(d);p=d*2.68+Z*2.62
box(p,(.98,.98,.1),blue,.03,(u,Z,d));sticker(p+d*.052,d,.94,.94,danger)
# the coffee that started it all
p=polar(radians(-66))*2.66+Z*1.345
lat(p,Z,[(0,.24),(.04,.29),(.66,.33),(.7,.31),(.66,.275),(.52,.27),(.515,.02)],ivory,18,True);level(.2,.312,.12,red,.01,18,p);level(.5,.275,.03,wood,.0,18,p)
hd=polar(radians(-20));pipe([p+hd*(.30+.24*sin(pi*t))+Z*(.16+.4*t) for t in[j/8 for j in range(9)]],.05,ivory,8)
done('LW_Body')

start()
q=V((-2.42,0,2.02))
for y in(-.17,.17):box(q+Y*y+Z*.62,(.06,.16,1.4),gold,.015)
rod(q-Y*.27,q+Y*.27,.09,steel,10,.015);box(q+Z*1.3,(.14,.52,.14),blue,.03);rod(q+Z*1.3,q+Z*1.62,.07,blue,10);ball(q+Z*1.76,.2,red,14,9)
done('LW_Lever',q,'LW_Body')

def sheds(z,L):                        # ceramic insulator discs
 for r,h in L:
  lat(Z*z,Z,[(0,r*.74),(h*.08,r*.92),(h*.26,r*.985),(h*.46,r),(h*.66,r*.965),(h*.84,r*.86),(h*.96,r*.70)],ivory,32,rep=3);z+=h
def helix(z0,z1,R0,R1,turns,r,m,n=7,seg=22,ph=0):
 k=int(turns*seg);pipe([polar(ph+tau*turns*i/k)*(R0+(R1-R0)*i/k)+Z*(z0+(z1-z0)*i/k) for i in range(k+1)],r,m,n)
def hub():
 sheds(4.34,[(1.62,.36)]);level(4.85,1.06,.5,gold,.03,28);level(4.85,1.12,.1,blue,.02,28)
def collar():level(8.36,1.0,.26,blue,.04,28);level(8.54,1.22,.14,gold,.03,28);level(8.68,1.08,.16,steel,.03,28)
start();hub();sheds(5.08,[(1.52,.34),(1.36,.3)])
level(6.64,.86,1.96,rub,.03,24,);helix(5.86,7.42,1.0,.94,9,.118,copper)
for z in(5.76,7.52):level(z,1.12,.14,blue,.03,28)
sheds(7.6,[(1.34,.3),(1.18,.27)]);collar()
done('LW_Neck',O,'LW_Body')

# head
start()
n=60;ths=[-pi+tau*(i+.5)/n for i in range(n)]
top=3.86
def grid(f0,f1,k,c,off=0,ths=ths,wrap=True,colors=None,ease=1):
 join([[hp(t,f0(t)+(f1(t)-f0(t))*(j/k)**ease,off) for t in ths] for j in range(k+1)],c,len(ths),True,False,False,colors,wrap,4)
grid(up,lambda t:top,13,yellow,ease=.92)
# mouth cavity
join([[HP+V((r*sin(t),-r*cos(t),h)) for t in ths] for h,r in[(.55,1.2),(.8,1.75),(1.3,2.0),(2.0,2.12),(2.35,2.45)]],plum,n,True,True)
front=[radians(-66+132*i/30) for i in range(31)]
def inner(f,r0):                      # thickness of the lip
 join([[hp(t,f(t),0) for t in ths],[hp(t,f(t),-r0) for t in ths]],blue,n,True,False)
inner(up,.42)
pipe([hp(t,up(t)+.02,.035) for t in ths],.105,blue,8,True)
# upper teeth, one of them gold
def tooth(t,h,w,l,dn,c):
 q=hp(t,h,-.11);nrm=V((sin(t),-cos(t),0));u=V((cos(t),sin(t),0));s=-1 if dn else 1
 pl=[(-w/2,-.12*s),(w/2,-.12*s),(w*.46,l*.45*s),(w*.10,l*s),(-w*.10,l*s),(-w*.46,l*.45*s)]
 slab(q,u,Z,nrm,pl if s>0 else pl[::-1],.2,c,.03)
for i in range(7):
 t=radians((i-3)*16.2);g=lipu(t)-lipl(t);tooth(t,lipu(t)-.02,.66,max(.2,g*.60),True,gold if i==5 else ivory)
# racing stripe front to back
def strip(x0,x1,c,off,k=4,m=26):
 rows=[]
 for j in range(m+1):
  a=j/m;row=[]
  for i in range(k+1):
   x=x0+(x1-x0)*i/k
   if a<.5:h=lipu(asin(min(1,x/2.4)))+.12;h=h+(top-h)*(a*2);s=-1
   else:h=2.0+(top-2.0)*(2-a*2);s=1
   r=Rh(h)+off;row.append(HP+V((x,s*sqrt(max(0,r*r-x*x)),h)))
  rows.append(row[::-1])
 join(rows,c,k+1,True,False,False,None,False)
strip(-.30,.30,violet,.022);strip(-.40,-.31,ivory,.018,1);strip(.31,.40,ivory,.018,1)
# side vents and rear badge
for s in(-1,1):
 for j in range(3):
  t=s*radians(118+j*9.5);q=hp(t,2.95,-.03);nr=(q-HP-Z*1.9).normalized();u=Z.cross(nr).normalized();v=nr.cross(u)
  box(q+nr*.05,(.22,.86,.12),orange,.03,(u,v,nr),.1);box(q+nr*.11,(.12,.72,.06),blue,.02,(u,v,nr),.055)
q=hp(pi,2.95,-.02);nr=(V((0,.86,.5))).normalized();rod(q-nr*.2,q+nr*.14,.62,blue,28,.03);sticker(q+nr*.145,nr,1.16,1.16,badge,True)
for i in range(22):
 t=radians(74+i*(212/21));q=hp(t,seam(t if t<pi else tau-t)+.24,-.01);bolt(q,q-(HP+Z*1.9),.06,blue)
# crown collar
level(HZ+3.84,1.36,.2,blue,.05,32);level(HZ+3.98,1.24,.14,gold,.03,32);level(HZ+4.08,1.02,.12,steel,.03,28);pins(Z*(HZ+4.05),Z,1.13,12,.05,blue)
# turntable underside
level(HZ+.09,1.3,.18,blue,.04,28);level(HZ+.26,1.15,.2,rub,.03,24)
# eye sockets
EYES=[('L',-1,V((-1.06,-1.86,3.02)),V((-.20,-1,.20)).normalized(),.74),('R',1,V((.92,-1.80,3.22)),V((.16,-1,.24)).normalized(),.97)]
for _,s,c,nr,r in EYES:
 c=HP+c;rod(c-nr*r*.95,c+nr*.02,r*1.03,violet,30,.05);rod(c-nr*.18,c+nr*.10,r*1.13,blue,30,.05);ring(c+nr*.12,nr,r*1.0,.085,gold,30,8)
 pins(c+nr*.09,nr,r*1.07,9,.045,steel)
# hinge covers
for s in(-1,1):q=HP+V((s*2.28,.95,1.95));rod(q-X*s*.1,q+X*s*.42,.36,blue,20,.05);rod(q+X*s*.4,q+X*s*.48,.22,gold,6)
done('LW_Head',HP,'LW_Body')

start()
jb=.24
grid(lambda t:jb,lo,9,yellow,-.012,ease=.85)
inner(lo,.42)
pipe([hp(t,lo(t)-.03,.03) for t in ths if abs(t)<TC*1.02],.115,red,8)
for i in range(6):
 t=radians((i-2.5)*16.2);g=lipu(t)-lipl(t);tooth(t,lipl(t)+.02,.62,max(.17,g*.52),False,ivory)
level(HZ+.30,1.32,.16,orange,.03,28)
# chin plate
q=hp(0,.34,-.02);nr=V((0,-.8,-.55)).normalized()
JP=HP+V((0,.95,1.95));done('LW_Jaw',JP,'LW_Head')

# expressive bits
def eye(name,k,kind='base'):
 _,s,c,nr,r=EYES[k];c=HP+c;U=Z.cross(nr).normalized();W=nr.cross(U);ax=(U,W,nr);start()
 look=nr
 if kind=='base':
  ball(c,(r,r,r*.97),ivory,26,14,ax,4)
  look=(nr+U*(-.13*s)+W*(.10 if k else -.13)).normalized();u=Z.cross(look).normalized();w=look.cross(u);a2=(u,w,look);b=r*(.44 if k else .50)
  q=c+look*r*.90
  ball(q,(b,b,.13),violet,22,8,a2);ball(q+look*.045,(b*.68,b*.68,.13),rub,20,8,a2)
  ball(q+look*.13+u*b*.26+w*b*.30,b*.20,ivory,10,6);ball(q+look*.13-u*b*.30-w*b*.28,b*.1,ivory,8,5)
 else:
  ball(c,(r,r,r*.97),arc if kind=='storm' else glow,26,14,ax)
  q=c+nr*r*.93
  if kind=='storm':
   slab(q+nr*.05,U,W,nr,star(r*.72,r*.30,6),.2,spark,.03);ball(q+nr*.12,(r*.17,r*.17,.1),violet,14,6,ax)
  else:
   rod(q-nr*.12,q+nr*.03,r*.70,plum,24,.02);slab(q+nr*.07,U,W,nr,boltpoly(r*.56,r*.60)[::1],.14,spark,.02)
 done({'base':'LW_Eye_','storm':'S6_Eye_','over':'O6_Eye_'}[kind]+'LR'[k],c,'LW_Head')
for kind in('base','storm','over'):
 for k in(0,1):eye(None,k,kind)
for k in(0,1):
 _,s,c,nr,r=EYES[k];c=HP+c;U=Z.cross(nr).normalized();W=nr.cross(U);start()
 a=.42 if k==0 else -.16
 e=U*cos(a)+W*sin(a);g=W*cos(a)-U*sin(a);l=r*.92
 q=c+W*(r*(1.34 if k else 1.20))+nr*(.34*r)
 pts=[q+e*x*l+g*(.20*(1-x*x))*l-nr*(.40*l*x*x) for x in[-1+j/5 for j in range(11)]]
 pipe(pts,[l*(.03+.21*(1-(j/5-1)**4)**.7) for j in range(11)],plum,12)
 done('LW_Brow_'+'LR'[k],q,'LW_Head')

# ears
start()
EH=2.62
def ear(s,arm=False):
 b=HP+V((s*(Rh(EH)-.12),.15,EH));d=X*s
 rod(b-d*.1,b+d*.2,.66,blue,26,.05)
 for i,(r,c) in enumerate([(.54,ivory),(.46,ivory)]):lat(b+d*(.18+i*.2),d,[(0,r*.7),(.06,r),(.13,r*.92),(.2,r*.66)],c,24)
 rod(b+d*.55,b+d*.78,.2,steel,14,.02)
 return b+d*.78,d
for s in(-1,1):
 e,d=ear(s);ball(e+d*.14,.30,gold,18,11)
done('LW_Ears',HP,'LW_Head')

# hair standing on end
start();r_=rng(4)
CR=HP+Z*4.0
HAIR=[]
for i in range(9):
 a=tau*(i+.5)/9-pi/2;d=polar(a);u=Z.cross(d);k=1.16 if i%2 else 1.34
 if i in(0,8):k=.92
 base=CR+d*1.0-Z*.1;dd=(d*.80+Z*1.0).normalized()
 pt=[base,base+dd*.42*k,base+dd*.74*k+u*.17,base+dd*.98*k-u*.15,base+dd*1.30*k+u*.10,base+dd*1.66*k]
 rod(base-dd*.06,base+dd*.22,.22,blue,12,.03)
 pipe(pt,[.18,.175,.165,.145,.115,.07],copper,8);ball(pt[-1],.19,arc,12,8);HAIR.append(pt[-1])
done('LW_Hair',HP,'LW_Head')
start()
def stack(z,L,c=ivory):
 for r,h in L:lat(Z*z,Z,[(0,r*.62),(h*.2,r*.93),(h*.45,r),(h*.65,r*.92),(h*.95,r*.58)],c,26);z+=h
 return z
z=stack(HZ+4.1,[(.74,.27),(.64,.25),(.54,.23)]);level(z+.05,.36,.14,gold,.03,22)
BZ=z+.55;ball(Z*BZ,.50,arc,26,15);ring(Z*BZ,Z,.50,.055,gold,30,8);ring(Z*BZ,X,.50,.055,gold,30,8)
done('LW_Electrode',HP,'LW_Head')
start();r_=rng(12)
for a0 in(.4,2.5,4.45):
 c=Z*BZ;pts=[]
 for j in range(8):
  t=a0+j*.24;pts.append(c+polar(t)*(.76+.12*(-1)**j)+Z*((-.42+j*.13)+.1*(-1)**j))
 path(pts,.04,2.3)
for i in(2,5):
 zap(HAIR[i],HAIR[(i+1)%9],.045,4,.14,r_)
done('LW_FX_Idle',HP,'LW_Head')
start();r_=rng(3);pts=[]
for i in range(17):
 t=radians(-60+i*7.5);m=(lipu(t)+lipl(t))/2;g=(lipu(t)-lipl(t))*.16;pts.append(hp(t,m+g*(-1)**i,-.34))
path(pts,.05,2.2,taper=.2);done('LW_FX_Mouth',HP,'LW_Head')

# ───────────────────────── storm path ─────────────────────────
def bolthair(size,name):
 start();r_=rng(9);tips=[];N_=8
 for i in range(N_):
  a=tau*(i+.5)/N_-pi/2;d=polar(a);u=Z.cross(d);k=size*(1.12 if i%2 else 1.0)
  if i in(0,7):k*=.72
  dd=(d*.98+Z).normalized();s=1 if i%2 else -1;base=CR+d*1.0-Z*.05;w=size**.8
  rod(base-dd*.12,base+dd*.26,.30*w,blue,12,.04);rod(base+dd*.16,base+dd*.30,.32*w,red,12,.02)
  pt=[base+dd*.1,base+dd*.66*k-u*.20*s*k,base+dd*.74*k+u*.26*s*k,base+dd*1.24*k-u*.20*s*k,base+dd*1.32*k+u*.17*s*k,base+dd*2.12*k]
  pipe(pt,[q*w for q in(.21,.225,.235,.175,.165,.012)],yellow,4);tips.append(pt[-1])
 for i in(1,3,5):zap(tips[i],(tips[i]+tips[i+1])/2+Z*.3*size,.06*w,3,.2,r_);zap(tips[i+1],(tips[i]+tips[i+1])/2+Z*.3*size,.06*w,3,.2,r_)
 done(name,HP,'LW_Head')
bolthair(1.55,'S1_Hair')
bolthair(.92,'S3_Hair')
S2=[(3.95,-.25,EH+.35,.52),(4.10,-.6,EH+1.85,.46),(2.92,-.9,EH+2.92,.40)]
start()
for s in(-1,1):
 e,d=ear(s);b=[HP+V((s*x,y,h)) for x,y,h,r in S2]
 pipe(curve(e-d*.05,e+d*.3,b[0]-Z*.4+d*.0,b[0],7),.17,blue,10)
 for j,(q,(x,y,h,r)) in enumerate(zip(b,S2)):
  ball(q,r,gold,16,9);ring(q,Z,r*1.0,.06,violet,18,5)
  if j<2:
   n_=b[j+1];dv=(n_-q).normalized();rod(q+dv*r*.8,n_-dv*S2[j+1][3]*.8,.09,steel,8)
   for t in(.36,.5,.64):lat(q.lerp(n_,t)-dv*.05,dv,[(0,.16),(.04,.28),(.10,.28),(.14,.16)],ivory,10)
done('S2_Arms',HP,'LW_Head')
start();r_=rng(5)
for s in(-1,1):
 b=[HP+V((s*x,y,h)) for x,y,h,r in S2]
 for j in(0,1):
  for f in(-1,1):
   n_=b[j+1];q=b[j]+Y*f*.42+X*s*.2;m=(q+n_)/2+Y*f*.45+X*s*.25
   zap(q,m,.075,3,.18,r_);zap(m,n_+Y*f*.3,.075,3,.18,r_)
 zap(b[2]+Z*.3,b[2]+V((-s*.75,-.1,1.1)),.08,4,.22,r_)
done('S2_FX_Jumps',HP,'LW_Head')

# inside-out beach umbrella
UZ=13.98;UR=3.92
def ub(r):return UZ+2.15*(r/UR)**1.55
start()
stack(HZ+4.1,[(.74,.27),(.64,.25),(.54,.23)]);level(HZ+4.92,.3,.16,gold,.03,18);rod(Z*(HZ+4.9),Z*(UZ+.75),.12,wood,12)
lat(O,Z,[(UZ-.32,.2),(UZ-.2,.44),(UZ+.0,.40),(UZ+.12,.2)],blue,20)
N8=8;K=5;n=N8*K
def rimr(i):return 1-.10*sin(pi*(i%K)/K)
rows=[]
for off,rs in((0,[.25,.8,1.5,2.3,3.0,3.5,UR]),(-.07,[UR,3.0,1.5,.25])):
 for r in rs:
  row=[]
  for i in range(n):
   q=polar(tau*i/n+pi/8)*r*(1-(1-rimr(i))*(r/UR)**2);sag=.16*sin(pi*(i%K)/K)*(r/UR)
   row.append(q+Z*(ub(r)+off-sag))
  rows.append(row)
G.flip=False
join(rows[::1],red,n,True,False,False,lambda i,j:(red if (i//K)%2 else ivory))
for i in range(N8):
 d=polar(tau*i/N8+pi/8);pipe([d*r+Z*(ub(r)-.12) for r in(.3,1.2,2.1,3.0,UR+.06)],[.075,.07,.06,.055,.05],gold,8);ball(d*(UR+.08)+Z*(ub(UR)-.08),.11,gold,10,7)
 rod(d*.2+Z*(UZ-.7),d*1.35+Z*(ub(1.35)-.16),.045,steel,6)
level(UZ-.72,.24,.16,blue,.03,14)
WR=3.35;wz=ub(WR)-.10
w=36;rows=[[polar(tau*i/w)*r*(1+(.02*sin(i*5) if r>2 else 0))+Z*(wz+h) for i in range(w)] for r,h in[(WR+.05,-.03),(3.0,.06),(2.2,.02),(1.3,.09),(.8,.05),(.35,.12),(.02,.12)]]
join(rows,water,w,True,False)
for r,a0,a1 in[(2.4,.3,1.7),(1.8,2.4,4.2),(2.7,4.3,5.7),(.9,.2,1.8)]:pipe([polar(a0+(a1-a0)*j/12)*r+Z*(wz+.09) for j in range(13)],.035,ivory,6)
for i in range(8):                     # it spills between the ribs
 a=tau*(i+.5)/8+pi/8;d=polar(a);q=d*UR*.93+Z*(ub(UR)-.22)
 if i%2:continue
 pipe([d*3.2+Z*(wz+.04),q+Z*.06,q+d*.14-Z*.16,q+d*.16-Z*.62],[.20,.17,.15,.10],water,10);ball(q+d*.16-Z*.68,(.15,.15,.2),water,10,7)
done('S3_Umbrella',HP,'LW_Head')
def drop(p,r,m=water):
 lat(p,Z,[(-r,.02),(-r*.92,r*.40),(-r*.6,r*.80),(-r*.1,r*1.0),(r*.4,r*.85),(r*1.0,r*.45),(r*1.7,r*.12),(r*2.0,.015)],m,16)
start();dp=[]
for i in range(8):
 d=polar(tau*i/8+pi/8);r=.50 if i%2 else .38;z=ub(UR)-(1.40 if i%2 else 1.05);q=d*(UR+.08)+Z*z;dp.append(q)
 drop(q,r);ball(q+d*r*.72+Z*r*.3-Z.cross(d)*r*.3,r*.2,ivory,8,5);rod(q+Z*r*1.8,Z*(ub(UR)-.12)+d*(UR+.08),.022,steel,6)
done('S3_Drops',Z*UZ,'LW_Head')
start()
lat(O,Z,[(0,3.24),(.16,3.24),(.16,3.96),(.10,4.0),(0,4.0)],blue,64,False)
wn=80;pr=[(3.24,.0),(3.26,.45),(3.33,.80),(3.45,1.0),(3.62,1.03),(3.80,.95),(3.93,.78),(3.95,.62),(3.84,.70),(3.70,.72),(3.60,.58),(3.62,.34),(3.80,.10),(3.96,.02)]
rows=[]
for r,h in pr:
 row=[]
 for i in range(wn):
  a=tau*i/wn;f=(a*8/tau)%1;pk=(1-abs(2*f-1))**1.35;H_=1.05+1.15*pk;sh=.16*h*pk
  row.append(polar(a+sh)*r+Z*(.12+h*H_))
 rows.append(row)
join(rows,water,wn,True,False,False,lambda i,j:ivory if 3<=j<=7 else water,True,4)
for i in range(16):
 a=tau*(i+.5)/16;q=polar(a+.1)*(3.56+.1*(i%3))+Z*(1.35+.5*(i%2)+.12*(i%3));ball(q,.13 if i%3 else .19,ivory if i%2 else water,8,5)
for s in(-1,1):                        # downspouts carry water from the drum to the moat
 d=X*s;pipe([d*1.95+Y*s*.98+Z*3.2,d*2.5+Y*s*.98+Z*3.2,d*3.0+Y*s*.98+Z*3.0,d*3.42+Y*s*.98+Z*2.4,d*3.5+Y*s*.98+Z*1.0],.17,aqua,12)
 for z in(2.2,1.3):level(z,.22,.14,gold,.02,14,d*(3.44 if z>2 else 3.49)+Y*s*.98)
 drop(d*3.5+Y*s*.98+Z*.72,.16)
done('S3_Moat',O,'LW_Body')
start();r_=rng(31)
for i in range(8):
 a,b=dp[i],dp[(i+1)%8]
 zap(a,(a+b)/2-Z*(.45 if i%2 else .1),.055,3,.2,r_);zap(b,(a+b)/2-Z*(.45 if i%2 else .1),.055,3,.2,r_)
for i in range(5):a=tau*i/5+.3;zap(polar(a)*2.6+Z*(wz+.05),polar(a+.6)*1.9+Z*(wz+1.0),.05,5,.2,r_)
done('S3_FX_Shock',Z*UZ,'LW_Head')
start()
for i in range(10):
 a=tau*i/10+.2;d=polar(a)
 if d.y<-.85:continue
 zap(d*3.70+Z*1.0,polar(a+.25)*3.78+Z*(3.1 if i%2 else 2.5),.085,4,.26,r_)
S3G=done('S3_FX_Moat',O,'LW_Body')
start();hub();sheds(5.08,[(1.6,.26)])
jr=[(5.36,1.25),(5.48,1.62),(5.75,1.98),(6.15,2.20),(6.6,2.27),(7.05,2.18),(7.45,1.93),(7.75,1.58),(7.88,1.28)]
lat(O,Z,jr,glass+ivory,32,False)
lat(O,Z,[(z,r-.12) for z,r in jr[:6]]+[(7.12,1.95),(7.18,1.2),(7.13,.1)],water,32,True,rep=3)
for z,r in((5.36,1.42),(7.9,1.42)):level(z,r,.22,blue,.05,32);level(z+(.13 if z<6 else -.13),r-.02,.08,gold,.02,32)
for i in range(4):d=polar(tau*i/4+pi/4);pipe([d*(r+.05)+Z*z for z,r in jr],.085,gold,8)
r_=rng(77)
for i in range(11):a=r_.uniform(0,tau);z=r_.uniform(5.9,7.0);ball(polar(a)*(2.10-.08*abs(z-6.6))+Z*z,r_.uniform(.05,.13),ivory,8,5)
for i in range(4):
 a0=tau*i/4;pts=[polar(a0+.12*j+.07*(-1)**j)*(2.36-.10*abs(j-3.5)**1.2*.5)+Z*(5.85+.2*j) for j in range(8)];path(pts,.055,2.1,taper=.5)
sheds(8.0,[(1.22,.24)]);collar();done('S3_Neck',O,'LW_Body')

# clouds
CZ=18.0;CK=1.32
start();CL=[((0,0,0),1.25),((1.15,.1,-.18),.98),((-1.2,-.05,-.14),1.02),((.45,-.85,-.22),.92),((-.5,-.8,-.1),.88),((.3,.9,-.1),.95),((-.55,.8,-.2),.86),((1.95,-.05,-.42),.56),((-2.0,.1,-.4),.58),((-.1,-.1,.72),.86)]
puffs([(V(p_)*CK+Z*CZ,r*CK) for p_,r in CL])
done('S4_Cloud',Z*CZ,'LW_Head',80)
def rain(c,R,k,r_,l=.42):
 for i in range(k):
  a=r_.uniform(0,tau);q=c+polar(a)*R*sqrt(r_.random())-Z*r_.uniform(0,.55);pipe([q,q-Z*l],[.012,.034],water,5);
start();r_=rng(44);rain(Z*(CZ-1.3),2.2,26,r_,.55)
for x,y,z in[(-.95,-.5,-1.75),(.75,-.62,-1.6),(.1,.7,-1.7)]:zap(V((x*1.3,y*1.3,CZ-.9)),V((x*1.7,y*1.7,CZ+z-.25)),.17,4,.36,r_)
done('S4_FX_Rain',Z*CZ,'LW_Head')
start();r_=rng(52);S5C=[];S5Z=17.55;HR=4.05
puffs([(V(p_)*1.05+Z*(S5Z+2.15),r*1.05) for p_,r in CL],n=12,k=8)
for i in range(4):
 a=tau*i/4+pi/4;c=polar(a)*HR+Z*(S5Z+(.2 if i%2 else -.1));u=Z.cross(polar(a));d=polar(a);k=1.22
 puffs([(c+q*k,r*k) for q,r in((O,.85),(u*.80-Z*.14,.62),(-u*.82-Z*.12,.64),(d*.3-Z*.18+u*.2,.62),(Z*.48-u*.12,.6),(-d*.4-Z*.1,.62),(u*1.3-Z*.26,.36),(-u*1.32-Z*.24,.38))],n=12,k=8)
 pipe(curve(c+Z*.8,c+Z*1.5-d*.5,d*2.0+Z*(S5Z+1.75),d*.8+Z*(S5Z+1.75),7),.075,gold,8)
 S5C.append((c,d))
rod(Z*(UZ+.6),Z*(S5Z+1.9),.10,gold,10)
done('S5_Clouds',Z*S5Z,'LW_Head',80)
start()
for c,d in S5C:zap(c-Z*.65+d*.05,c-Z*6.2+d*.3,.19,8,.42,r_);rain(c-Z*.95,1.1,12,r_,.5)
done('S5_FX_Bolts',Z*S5Z,'S5_Clouds')

# Big Bang
GZ=17.75;L=[]
start()
for a in range(3):
 for i in range(10):
  t=i/9;ph=a*tau/3+t*3.3;r=.85+t*3.05;L.append((polar(ph)*r+Z*(GZ-.30*t+.12*sin(i*2)),1.22-.62*t))
for i in range(7):a=tau*i/7+.3;L.append((polar(a)*(2.0+.5*(i%2))+Z*(GZ-.62),.80))
puts=puffs(L,n=12,k=7)
for a in range(3):
 pts=[]
 for i in range(24):t=i/23;ph=a*tau/3+t*3.3+.60;r=.95+t*3.1;pts.append(polar(ph)*r+Z*(GZ+.74-.70*t+.09*(-1)**i))
 path(pts,.11,2.0,taper=.7)
done('S6_Storm',Z*GZ,'LW_Head',80)
SZ=21.45;C=Z*SZ;start()
ball(C,1.12,spark,26,15)
G.flip=True;ball(C,1.24,arc,26,15);G.flip=False
gold_=(1+sqrt(5))/2
dirs=[V(v).normalized() for a in(-1,1) for b in(-1,1) for v in((0,a,b*gold_),(a,b*gold_,0),(b*gold_,0,a))]
for i,d in enumerate(dirs):lat(C+d*.8,d,[(0,.46),(.5,.2),(1.05,.01)],yellow,8)
dirs=[V((a,b,c)).normalized() for a in(-1,1) for b in(-1,1) for c in(-1,1)]
for d in dirs:lat(C+d*1.0,d,[(0,.24),(.3,.10),(.6,.01)],arc,6)
done('S6_Core',C,'LW_Head')
start();r_=rng(66)
for i in range(6):a=tau*i/6+.2;q=polar(a)*(1.5+.5*(i%2))+Z*(GZ+.7);zap(q,C-Z*.7+polar(a)*.55,.12,4,.28,r_)
done('S6_FX_Core',C,'LW_Head')
for nm,R,ax,c in(('S6_Ring_A',2.36,(V((.35,-.35,1))),gold),('S6_Ring_B',2.02,V((-.5,-.75,.5)),violet)):
 start();ring(C,ax,R,.10,c,40,6);u,v,wv=frame(ax)
 for i in range(4):
  t=tau*i/4;d=u*cos(t)+v*sin(t);ball(C+d*R,.24 if c==gold else .19,arc if c==gold else glow,10,7);
  for s in(-1,1):e=u*cos(t+s*.14)+v*sin(t+s*.14);q=C+e*R;g=e.cross(wv);rod(q-g*.06,q+g*.06,.16,blue,12,.02)
 done(nm,C,'LW_Head')
start();r_=rng(61)
for a in(-.62,.18,.95,1.62,2.35,3.0,3.5):   # open at the front so the face stays clear
 d=polar(a);u=Z.cross(d);p0=d*3.5+Z*(GZ-.8);p2=d*3.72+Z*1.2;pts=[p0];s=1;hs=[.10,.17,.36,.42,.63,.70,.88]
 for t in hs:pts.append(p0.lerp(p2,t+r_.uniform(-.03,.03))+d*sin(pi*t)*.45+u*s*r_.uniform(.34,.62));s=-s
 pts.append(p2);path(pts,.15,1.9,taper=.55)
 for k,g in((2,1),(4,-1)):zap(pts[k],pts[k]-Z*1.7+u*.95*g+d*.2,.085,4,.22,r_)
done('S6_FX_Strikes',O,'LW_Body')

# ───────────────────────── overcharge path ─────────────────────────
FZ=4.85;start()
level(FZ,1.36,.34,blue,.04,32)
m=32
lat(Z*FZ,Z,[(-.30,2.52),(-.36,2.60),(-.36,3.0),(-.28,3.10),(.28,3.10),(.36,3.0),(.36,2.60),(.30,2.52),(-.30,2.52)],red,56,False,rep=5)
for z in(-.30,.30):level(FZ+z,3.115,.07,blue,.015,56)if 0 else ring(Z*(FZ+z),Z,3.07,.06,blue,56,6)
for i in range(6):d=polar(tau*i/6);beam(d*1.3+Z*FZ,d*2.56+Z*FZ,(.30,.22),gold,.04)
for i in range(11):
 a=tau*i/11;d=polar(a);u=Z.cross(d);pl=[(-.44,-.20),(-.06,-.20),(.36,0),(-.06,.20),(-.44,.20),(-.06,0)];slab(d*3.09+Z*FZ,u,Z,d,pl,.12,ivory,.02)
r_=rng(71);Q=[]
for i in range(6):
 d=polar(tau*i/6+.26);q=d*2.8+Z*(FZ+.34);lat(q,Z,[(0,.24),(.12,.18),(.18,.24),(.32,.18)],ivory,14);ball(q+Z*.50,.24,arc,14,9);Q.append(q+Z*.55)
for i in range(6):
 m=(Q[i]+Q[(i+1)%6])/2;m=V((m.x*1.12,m.y*1.12,m.z+.22))
 if i%2==0:zap(Q[i],m,.065,3,.16,r_);zap(Q[(i+1)%6],m,.065,3,.16,r_)
done('O1_Flywheel',Z*FZ,'LW_Body')
start();TZ=7.0;tilt=Matrix.Rotation(radians(-11),3,'X')@Matrix.Rotation(radians(5),3,'Y');SR=2.95
level(8.24,1.16,.14,violet,.03,28)
for i in range(3):
 a=tau*i/3+.5;d=polar(a);e=tilt@(d*SR)+Z*TZ;pipe(curve(d*1.1+Z*8.24,d*2.7+Z*8.42,e+Z*.9,e,9),.055,blue,8)
pipe([tilt@(polar(tau*i/56)*SR)+Z*TZ for i in range(56)],.075,gold,8,True)
for i in range(5):
 a=tau*i/5-pi/2+.12;d=tilt@polar(a);w=d.normalized();u=(tilt@Z).cross(w).normalized();v=w.cross(u);q=tilt@(polar(a)*(SR+.1))+Z*TZ;R=1.0 if i%2==0 else .82
 t=.25*(-1)**i;U=u*cos(t)+v*sin(t);W=v*cos(t)-u*sin(t)
 slab(q,U,W,w,star(R,R*.47),.36,yellow,.06,side=orange);slab(q+w*.17,U,W,w,star(R*.60,R*.29),.06,ivory,.0)
done('O2_Stars',Z*TZ,'LW_Body')

start();hub();sheds(5.08,[(1.75,.28)])
level(6.6,1.5,2.2,rub,.03,30);helix(5.86,7.34,1.80,1.80,4,.27,copper,9,30);helix(5.86+.185,7.34+.185,1.98,1.98,4,.12,arc,7,30)
for z in(5.50,7.74):level(z,2.12,.24,blue,.05,40);level(z+(.15 if z<6 else -.15),2.0,.09,gold,.02,40);pins(Z*(z+.12),Z,1.9,12,.07,steel)
for i in range(6):d=polar(tau*i/6+pi/6);rod(d*2.02+Z*5.5,d*2.02+Z*7.74,.10,red,8)
sheds(7.86,[(1.45,.34)]);collar();done('O3_Neck',O,'LW_Body')
start()                                # horned helmet
hel=lambda t:2.36+.10*cos(t)+.22*max(0,cos(t))**8
grid(hel,lambda t:3.88,10,red,.085)
pipe([hp(t,hel(t)+.02,.09) for t in ths],.12,ivory,8,True)
for i in range(16):
 t=radians(78+i*(204/15));tt=t if t<pi else t-tau;q=hp(tt,2.60,.09);bolt(q,q-(HP+Z*1.9),.085,gold)
def crest(y0,y1,w,h_,c):
 k=14;rows=[]
 for j in range(k+1):
  y=y0+(y1-y0)*j/k;hh=next((h for h in[3.88-.02*q for q in range(140)] if Rh(h)>=abs(y)),2)
  o=.09;e=h_*sin(pi*min(1,j/k*.9+.08))**.6;n_=V((0,y*.5,1)).normalized();rows.append([HP+V((-w,y,hh+.02)),HP+V((-w*.8,y,hh))+n_*e,HP+V((w*.8,y,hh))+n_*e,HP+V((w,y,hh+.02))])
 join([r[::-1] for r in rows],c,4,False,True)
crest(1.3,2.45,.2,.42,ivory)
HB=[HP+V((s*2.18,.15,3.42)) for s in(-1,1)]
for s,q in zip((-1,1),HB):
 d=V((s*.86,0,.5)).normalized();rod(q-d*.35,q+d*.14,.56,blue,24,.05);rod(q+d*.10,q+d*.24,.44,gold,24,.04)
level(HZ+4.0,1.42,.16,gold,.03,32)
done('O3_Helmet',HP,'LW_Head')
start()                                # crab legs brace the tower for the recoil
for a in(30,150,210,330):
 d=polar(radians(a));u=Z.cross(d);pt=[d*1.9+Z*3.35,d*2.5+Z*3.95,d*3.2+Z*3.9,d*3.62+Z*3.0,d*3.68+Z*1.7,d*3.60+Z*.42]
 pts=curve(pt[0],pt[1]+d*.2,pt[2]+Z*.1,pt[3],5)[:-1]+curve(pt[3],pt[3]+d*.12-Z*.5,pt[4]+Z*.2,pt[5],5)
 pipe(pts,[.40,.40,.42,.42,.40,.37,.33,.29,.26,.23,.21],red,14)
 for j,c in((2,ivory),(4,blue),(7,ivory)):t=(pts[j+1]-pts[j-1]).normalized();r=[.40,.40,.42,.42,.40,.37,.33,.29][j]+.05;rod(pts[j]-t*.10,pts[j]+t*.10,r,c,16,.03)
 ball(pts[5]+d*.02,.43,gold,14,8);bolt(pts[5]+u*.36,u,.2,blue);bolt(pts[5]-u*.36,-u,.2,blue)
 lat(d*3.60,Z,[(0,.40),(.10,.42),(.24,.38),(.42,.24)],blue,16)
done('O3_Legs',O,'LW_Body')

def crown(z0,scale,horns,name):
 start();z=stack(z0,[(.92,.3),(.8,.28),(.7,.26)],ivory);level(z+.08,.72,.22,blue,.04,24);level(z+.22,.6,.12,gold,.03,24)
 L=2.35*scale;c=Z*(z+.22+L*.98)
 slab(c,X,Z,F,boltpoly(1.62*scale,L),.62*scale,yellow,.08,side=glow)
 for s in(-1,1):slab(c+F*s*.335*scale,X*s,Z,F*s,[(a*s,b) for a,b in(boltpoly(.80*scale,L*.70)[::s])],.06,spark,0)
 tips=[]
 if horns:
  for s,q in zip((-1,1),HB):
   d=V((s*.86,0,.5)).normalized();a_=q+d*.1
   pts=curve(a_,a_+V((s*2.15,0,.25)),V((s*3.75,.15,a_.z+2.6)),V((s*2.05,.15,a_.z+4.7)),14);rr=[.44*(1-.80*(j/14)**1.2) for j in range(15)]
   pipe(pts,rr,ivory,16)
   for j,cc in((2,red),(5,blue),(8,red)):t=(pts[j+1]-pts[j-1]).normalized();rod(pts[j]-t*.14,pts[j]+t*.14,rr[j]+.06,cc,18,.03)
   ball(pts[-1],.30,arc,16,10);tips.append(pts[-1])
 done(name,HP,'LW_Head');return c,L,tips
c3,L3,t3=crown(HZ+4.1,1.34,2,'O3_Crown')
start();r_=rng(83)
for q in t3:
 s=1 if q.x>0 else -1
 zap(q,c3+V((s*.5,0,L3*.45)),.11,4,.28,r_);zap(q,c3+V((s*.6,0,-.3)),.09,5,.28,r_)
done('O3_FX_Horns',HP,'LW_Head')

# baby coils
start();r_=rng(91);bt=[]
BK=1.25
v0=0
for i,c in enumerate((orange,violet,aqua,yellow)):
 v0=len(G.vs);d=polar(pi/4+i*pi/2);q=d*4.19;f=(F if q.y<0 else Y);ff=(f*1.0+X*(.45 if q.x>0 else -.45)).normalized();u=Z.cross(ff).normalized()
 lat(q,Z,[(0,.50),(.05,.56),(.26,.56),(.32,.48)],rub,18);level(.36,.4,.1,orange,.02,18,q)
 level(.78,.34,.8,c,.04,18,q);level(1.12,.38,.1,blue,.02,18,q);level(.55,.37,.08,ivory,.015,18,q)
 pl=[(-.2,-.14),(.02,-.14),(.2,0),(.02,.14),(-.2,.14),(-.03,0)]
 for k in(-.13,.13):slab(q+ff*.345+Z*.82+Z*k*1.2,Z,-u,ff,[(x*.8,y) for x,y in pl],.06,yellow,0)
 lat(q+Z*1.18,Z,[(0,.22),(.05,.33),(.12,.3),(.18,.2),(.23,.3),(.3,.27),(.36,.18)],ivory,18)
 k=5*9;pipe([q+polar(tau*5*j/k)*.2+Z*(1.56+.72*j/k) for j in range(k+1)],.068,copper,6)
 lat(q+Z*2.3,Z,[(0,.2),(.06,.42),(.24,.60),(.46,.60),(.68,.46),(.8,.2)],c,22);ring(q+Z*2.64,Z,.6,.06,blue,22,6)
 for s,r in((-1,.20),(1,.26)):
  e=q+ff*.50+u*s*.24+Z*2.82;ball(e,r,ivory,14,9);ball(e+ff*r*.86,(r*.42,r*.42,.05),rub,12,6,(u,Z,ff))
 rod(q+Z*3.06,q+Z*3.36,.07,gold,8)
 for s in(-1,1):pipe([q+Z*3.1,q+Z*3.3+u*s*.25,q+Z*3.38+u*s*.18,q+Z*3.62+u*s*.42],[.05,.045,.04,.025],gold,6)
 ball(q+Z*3.5,.2,arc,14,9);bt.append(q+Z*3.5*BK)
 for iv in range(v0,len(G.vs)):G.vs[iv]=q+(G.vs[iv]-q)*BK
 a=d*2.6+Z*1.5;pipe(curve(q-d*.4+Z*.8,q-d*.9+Z*.3,d*3.35+Z*1.9,d*2.55+Z*1.75,9),.085,blue,8)
done('O4_Relays',O,'LW_Body')
start()
for q in bt:
 d=V((q.x,q.y,0)).normalized();zap(q+Z*.15,d*2.33+Z*4.25,.075,5,.22,r_);zap(q+Z*.2,q+d*.4+Z*1.2,.075,4,.2,r_)
done('O4_FX_Links',O,'LW_Body')

# drive-by charger
start();m0=V((3.62,-.35,0))
box(m0+Z*.16,(.68,.9,.32),blue,.05);rod(m0+Z*.3,m0+Z*7.35,.15,wood,12,.02);level(.52,.24,.36,blue,.03,12,m0);level(7.25,.2,.4,blue,.03,14,m0)
for z in(.86,.96,1.06,4.0,4.1,4.2):ring(m0+Z*z,Z,.15,.045,rope,12,6)
p=m0+X*1.0+Z*6.3
for z in(5.7,6.9):rod(m0+Z*z,p+X*.5+Z*(z-6.3),.05,steel,8)
box(p+F*.08,(1.72,1.72,.16),blue,.04,(X,Z,F),.16);sticker(p+F*.165,F,1.66,1.66,carsign);sticker(p-F*.005,Y,1.66,1.66,carsign)
beam(m0+Z*1.6,X*1.95+F*.7+Z*1.6,(.14,.14),blue)
pipe(curve(m0+Z*3.6+Y*.15,m0+Z*2.6+Y*.9,m0+Y*.9+Z*1.4,X*2.0+Y*.75+Z*1.45,12),.09,red,8)
done('O5_Charger',O,'LW_Body')
start();a0=m0+Z*7.6
level(7.55,.26,.26,gold,.04,16,m0);tip=m0+V((2.72,0,7.85));dv=(tip-a0).normalized()
rod(a0-dv*.22,tip+dv*.12,.21,yellow,14,.03,.17);rod(a0+Z*.1,a0+Z*.95,.08,steel,8);ball(a0+Z*1.0,.13,gold,10,7)
rod(a0+Z*.92,a0.lerp(tip,.72),.035,steel,6)
for t in(.16,.36,.56,.76,.96):q=a0.lerp(tip,t);rod(q-dv*.12,q+dv*.12,.235,blue,14,.02)
rod(tip-Z*.1,tip-Z*.45,.06,steel,8);q=tip-Z*.45
pipe([q+polar(tau*7*j/84)*.20-Z*(2.3*j/84) for j in range(85)],.06,red,6);rod(q,q-Z*2.35,.05,rub,8)
q=q-Z*2.3;lat(q,-Z,[(0,.2),(.07,.42),(.55,.60),(.85,.66),(.95,.58)],yellow,22);rod(q-Z*.74,q-Z*.92,.685,blue,22,.02)
for i in range(3):d=polar(tau*i/3+pi/2);box(q+d*.32-Z*1.22,(.14,.24,.62),steel,.02,(Z.cross(d),d,Z))
r_=rng(96);zap(q-Z*1.5+X*.25,q-Z*2.7+X*.6,.085,4,.22,r_);zap(q-Z*1.5-X*.25,q-Z*2.7-X*.5,.085,4,.22,r_)
done('O5_Arm',a0,'O5_Charger')

# Mega Battery
B0,B1=5.62,7.94;BR=2.22
start();hub();sheds(5.08,[(1.7,.2)])
for z0,z1 in((5.2,5.64),(7.92,8.36)):
 lat(O,Z,[(z0,1.5),(z0+.04,2.30),(z0+.1,2.38),(z1-.1,2.38),(z1-.04,2.30),(z1,1.4)],blue,44,rep=3);level((z0+z1)/2,2.42,.12,gold,.02,44)
lat(O,Z,[(B0,BR),(B1,BR)],glass+ivory,44,False)
for i in range(6):
 d=polar(tau*i/6);beam(d*2.32+Z*5.55,d*2.32+Z*8.02,(.17,.1),gold,.02)
 for z in(5.42,8.14):bolt(d*2.42+Z*z,d,.1,steel)
for i in range(6):
 a=tau*i/6+.14
 for z in(6.1,6.5,6.9,7.3,7.7):pipe([polar(a+t*(.05 if int(z*10)%2 else .08))*(BR+.015)+Z*z for t in range(4)],.024,ivory,5)
k=12
for a0 in(-pi/2,pi/2):
 for hw,r,z0,z1,c in((.53,2.325,6.06,7.52,blue),(.49,2.345,6.11,7.47,cell)):
  rows=[[polar(a0-hw+2*hw*i/k)*r+Z*z for i in range(k+1)] for z in(z0,z1)];join(rows,c,k+1,True,False,False,None,False)
rod(Z*B0,Z*B1,.34,rub,14)
collar();done('O6_Battery',O,'LW_Body')
start();lat(Z*B0,Z,[(0,1.98),(.06,2.04),(2.04,2.04),(2.12,1.94),(2.14,.36)],arc,36,True)
done('O6_Charge',Z*B0,'O6_Battery')
c6,L6,_=crown(HZ+4.1,1.52,0,'O6_Crown')
start();KZ=15.85;KR=2.6;CELLS=[]
level(KZ-1.38,.86,.2,blue,.04,24)
for i in range(4):d=polar(tau*i/4+pi/4);pipe(curve(d*.8+Z*(KZ-1.38),d*1.5+Z*(KZ-1.3),d*1.8+Z*(KZ-.2),d*KR+Z*(KZ-.1),7),.12,gold,8)
lat(O,Z,[(KZ-.15,KR-.42),(KZ-.18,KR-.36),(KZ-.18,KR+.36),(KZ-.12,KR+.42),(KZ+.08,KR+.42),(KZ+.13,KR+.36),(KZ+.13,KR-.36),(KZ+.08,KR-.42),(KZ-.15,KR-.42)],violet,48,False,rep=5)
for i in range(8):
 d=polar(tau*i/8);q=d*KR;h=1.75 if i%2 else 1.45;r=.44;a,cc=(yellow,blue) if i%2 else(red,ivory)
 lat(q+Z*(KZ+.1),Z,[(0,r+.05),(.12,r+.05),(.13,r),(h*.52,r)],blue,20);lat(q+Z*(KZ+.1),Z,[(h*.52,r),(h-.06,r),(h,r-.06),(h,.2),(h+.16,.2),(h+.2,.15)],a,20,colors=lambda i_,j:gold if j>2 else a)
 rod(q+Z*(KZ+.1+h*.50),q+Z*(KZ+.1+h*.56),r+.015,cc,20)
 u=Z.cross(d);p=q+d*(r+.01)+Z*(KZ+.1+h*.77)
 for sz in((.32,.09),(.09,.32)):box(p,(*sz,.05),ivory if a==red else blue,0,(u,Z,d))
 p=q+d*(r+.01)+Z*(KZ+.1+h*.3);box(p,(.32,.09,.05),ivory,0,(u,Z,d));CELLS.append(q+Z*(KZ+.3+h))
done('O6_Cells',Z*KZ,'LW_Head')
start();r_=rng(103);tp=c6+Z*L6*.98-X*.2
for i,q in enumerate(CELLS):zap(q,V((c6.x+(q.x-c6.x)*.16,0,c6.z+(.4+.5*(i%3)))),.08,5,.26,r_)
for i in range(7):
 a=tau*i/7;d=polar(a);zap(tp,tp+d*1.5+Z*r_.uniform(.1,1.3),.10,4,.28,r_)
done('O6_FX_Discharge',HP,'LW_Head')
start()
for i in range(3):
 pts=[]
 for j in range(12):t=j/11;pts.append(polar(i*tau/3+t*1.9+.2)*(2.60+.13*(-1)**j)+Z*(5.75+2.0*t+.12*(-1)**j))
 path(pts,.06,2.1,taper=.5)
done('O6_FX_Battery',O,'LW_Body')

for o in P.values():
 o['tris']=len(o.data.loop_triangles) if o.data.loop_triangles else sum(len(p.vertices)-2 for p in o.data.polygons)
def tri(o):return sum(len(p.vertices)-2 for p in o.data.polygons)
if 'save' in sys.argv:
 from tiers import visible
 groups={'Base tower':'LW_','Storm path':'S','Overcharge path':'O'};info={n:d for n,_,d in PARTS}
 for g,pre in groups.items():
  c=bpy.data.collections.new(g);scn.collection.children.link(c)
  for n,o in P.items():
   if n.startswith(pre):scn.collection.objects.unlink(o);c.objects.link(o);o['part']=info[n]
 bpy.ops.object.select_all(action='SELECT');bpy.context.view_layer.objects.active=P['LW_Body']
 bpy.ops.export_scene.gltf(filepath=D+'/lightning-tower.glb',use_selection=True,export_yup=True,export_extras=True)
 bpy.ops.object.select_all(action='DESELECT')
 # the file opens on the base tower; run the embedded text to look at any tier
 t=bpy.data.texts.new('show_tier.py');src=open('tiers.py').read()
 t.write("# Set the two tiers and press Run (Alt+P)\nSTORM,OVERCHARGE=0,0\nimport bpy\n"+src+"\nif not legal(STORM,OVERCHARGE):print('Not a legal mix in the game')\nfor n,rule,_ in PARTS:\n o=bpy.data.objects[n];on=rule(STORM,OVERCHARGE);o.hide_viewport=o.hide_render=not on\n")
 show=set(visible(0,0))
 for n,o in P.items():o.hide_viewport=o.hide_render=n not in show
 for sc in bpy.data.screens:
  for a in sc.areas:
   if a.type=='VIEW_3D':
    v=a.spaces.active;v.shading.type='MATERIAL';v.overlay.show_relationship_lines=False;v.region_3d.view_distance=30;v.region_3d.view_location=Z*7.4;v.region_3d.view_rotation=V((-9,-22,5)).to_track_quat('Z','Y')
 bpy.ops.wm.save_as_mainfile(filepath=D+'/lightning-tower.blend',compress=True)
