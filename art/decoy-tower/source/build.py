# Big Phony and all his upgrade parts. blender -b --factory-startup -P build.py -- save
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));sys.dont_write_bytecode=True
from kit import *
from tiers import PARTS,visible,legal
if __name__=='__main__' and 'keep' not in sys.argv:bpy.ops.wm.read_factory_settings(use_empty=True)
scn=bpy.context.scene;scn.unit_settings.system='METRIC';bpy.context.preferences.filepaths.save_version=0
MATS=materials();P={};WM={};rng=random.Random
def link(name,me,parent,M):
 o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o);o.rotation_mode='QUATERNION'
 L=WM[parent].inverted()@M if parent else M
 if parent:o.parent=P[parent]
 o.location=L.to_translation();o.rotation_quaternion=L.to_quaternion();P[name]=o;WM[name]=M;return o
def done(name,parent=None,origin=O,angle=50):
 'the mesh was made in world space, origin is its pivot'
 origin=V(origin);G.vs=[V(p)-origin for p in G.vs];return link(name,finish(name,MATS,angle),parent,Matrix.Translation(origin))
def put(name,parent,M,angle=50):return link(name,finish(name,MATS,angle),parent,M)   # the mesh was made in its own space
def again(name,other,parent,M):return link(name,P[other].data,parent,M)

# ───────── the barrel ─────────
ZM=(Z0+Z1)/2
def br(z):return 3.05+.30*(1-((z-ZM)/(Z1-ZM))**2)
def bp(th,z,off=0):r=br(z)+off;return V((r*sin(th),-r*cos(th),z))     # th=0 is the front, + goes to +X
def bn(th):return V((sin(th),-cos(th),0))
def bt(th):return V((cos(th),sin(th),0))
def patch(t0,t1,z0,z1,off,m,nu=6,nv=2,uv=None):sheet_grid(lambda u,v:bp(t0+(t1-t0)*u,z0+(z1-z0)*v,off),nu,nv,m,uv or (lambda u,v:(u,v)))
def tape_(a,b,w=.34,off=.035,n=4):
 'a strip of duct tape between two (angle, height) points'
 (t0,z0),(t1,z1)=a,b;L=hypot((t1-t0)*3.3,z1-z0);nx,nz=-(z1-z0)/L*w/2/3.3,(t1-t0)*3.3/L*w/2
 sheet_grid(lambda u,v:bp(t0+(t1-t0)*u+nx*(2*v-1),z0+(z1-z0)*u+nz*(2*v-1),off),n,1,tape,lambda u,v:(u,.2+.6*v))
NP=28
def barrel(k=1.):
 r_=rng(14)
 for i in range(NP):
  a=tau*((i+.5)/NP-.5);h=pi/NP;zt=10.9+r_.uniform(-.16,.10);zb=3.0+r_.uniform(-.13,.12);jit=r_.uniform(-.035,.035);d,t=bn(a),bt(a);rows=[]
  if i%9==4:jit+=.05
  nz=6
  for j in range(nz+1):
   z=zb+(zt-zb)*j/nz;r=br(z)+jit;w=r*tan(h)-.022
   rows.append([d*(r-.16)-t*w+Z*z,d*(r-.03)-t*w+Z*z,d*r-t*(w-.05)+Z*z,d*r+t*(w-.05)+Z*z,d*(r-.03)+t*w+Z*z,d*(r-.16)+t*w+Z*z])
  b=len(G.vs);G.vs.extend(sum(rows,[]))
  for j in range(nz):
   for q in range(5):
    c=mural if q==2 else ply;ids=[b+j*6+q,b+j*6+q+1,b+j*6+q+7,b+j*6+q+6]
    if q in(1,2,3):
     u=[(i+f)/NP for f in((.0,.03),(.03,.97),(.97,1.))[q-1]];uv=lambda uu,jj:(uu,min(.9995,max(.0005,(rows[jj][0].z-Z0)/(Z1-Z0))))
     face(ids,mural,[uv(u[0],j),uv(u[1],j),uv(u[1],j+1),uv(u[0],j+1)],False,True)
    else:face(ids,ply,[(.1,j/nz),(.3,j/nz),(.3,(j+1)/nz),(.1,(j+1)/nz)],False)
  face([b+q for q in range(6)][::-1],ply,smooth=False);face([b+nz*6+q for q in range(6)],ply,smooth=False)
def leg(a,k,mid,c=wood):
 d=polar(a);u=Z.cross(d);foot=d*3.05+u*mid*.2;pt=[d*2.35+Z*3.25,d*2.62+u*mid*.35+Z*2.35,d*2.62-u*mid*.42+Z*1.25,foot+Z*k];r=[.27,.26,.26,.24]
 pipe(pt,r,c,9);w=(pt[1]-pt[0]).normalized()
 for p_ in pt[1:3]:rod(p_-Z*.17,p_+Z*.17,.31,tape,9,.02)
 for z in(.0,.1,.2):ring(pt[0].lerp(pt[1],.42+z),w,.26,.055,rope,10,5)
 return foot,d,u
# ───────── ground: what stays behind when he topples ─────────
start()
sheet_grid(lambda u,v:V((-3.3+6.5*u+.12*sin(v*9),-3.15+6.2*v+.10*sin(u*8),.07)),1,1,ply,lambda u,v:(u,v),False)
slab(V((-.05,-.05,.035)),X,Y,Z,[(-3.3,-3.1),(3.2,-3.0),(3.32,3.1),(-3.2,3.18)],.07,ply)
pts=[V((x*2.45,y*2.45-.2,.085)) for x,y in star(1,.42)]                                                  # his mark, in pink tape
for i in range(10):
 a,b_=pts[i],pts[(i+1)%10];t=(b_-a).normalized();u=Z.cross(t)*.12;b=len(G.vs);G.vs.extend([a-t*.08-u,b_+t*.08-u,b_+t*.08+u,a-t*.08+u]);face([b,b+1,b+2,b+3],pink,[(0,.3),(1,.3),(1,.7),(0,.7)],False)
PL=V((3.02,-3.50,0));t=radians(-4);U=(X*cos(t)+Z*sin(t));W=(Z*cos(t)-X*sin(t))                               # number plate
rod(PL+Y*.12,PL+Y*.12+Z*1.4,.085,wood,8);box(PL+Y*.1+Z*.09,(.9,.55,.18),blue,.04)
c=PL+Z*1.62;box(c,(1.86,1.86,.12),blue,.03,(U,W,F),.18)
b=len(G.vs);G.vs.extend([c+F*.066+U*x*1.8+W*y*1.8 for x,y in rect(1,1,.09,3)]);face(list(range(b,len(G.vs))),plate,[(x+.5,y+.5) for x,y in rect(1,1,.09,3)],False)
def can(p,c,h=.5,r=.3,drips=True):
 lat(p,Z,[(0,r),(h,r),(h,r*.86),(h-.08,r*.84),(h-.08,.02)],steel,14,False,lambda i,j:steel if j<2 else c);level(h*.5,r+.008,h*.5,c,0,14,p)
 if drips:
  for a in(-1.9,-1.1):pipe([p+polar(a)*(r+.0)+Z*(h+.01),p+polar(a)*(r+.02)+Z*(h*.55)],[.07,.05],c,5)
can(V((-3.25,-2.5,.07)),aqua);can(V((-3.4,-1.75,.07)),pink,.4,.26)
rod(V((-3.35,-2.62,.42)),V((-3.0,-2.35,1.12)),.045,wood,6);rod(V((-3.36,-2.63,.40)),V((-3.42,-2.67,.28)),.09,aqua,6)
ball(V((-2.75,-2.95,.075)),(.42,.26,.02),aqua,14,3)
done('BP_Ground')
# ───────── body ─────────
start();barrel()
lat(O,Z,[(3.12,2.92),(6.9,3.12),(10.6,2.92)],rub,28,False)          # dark inside
rod(Z*10.62,Z*10.74,2.95,ply,28);rod(Z*3.06,Z*3.2,2.92,ply,28)
# the ledge: planks that nearly line up
r_=rng(3)
for i in range(13):
 a0=tau*i/13+.018;a1=tau*(i+1)/13-.018;dz=r_.uniform(-.04,.04);tl=r_.uniform(-.05,.05)
 if i==1:tl=-.26;dz=-.06
 if cos((a0+a1)/2)<-.55:continue                                    # none left for the back
 def lf(u,v,a0=a0,a1=a1,dz=dz,tl=tl):
  q=[(.0,-.13),(.42,-.13),(.46,-.09),(.46,.09),(.42,.13),(.0,.13)][int(round(v*5))];p=bp(a0+(a1-a0)*u,6.38,q[0]);p.z=6.38+q[1]+dz+tl*(u-.5);return p
 sheet_grid(lf,4,5,orange,smooth=False)
 for e in(0,1):b=len(G.vs);G.vs.extend([lf(e,j/5) for j in range(6)]);face([b+j for j in range(6)][::1 if e else -1],card,smooth=False)
 for u in(.14,.86):p=lf(u,.5);bolt(p,bn(a0+(a1-a0)*u),.075,blue)
# tape holds nearly everything
for a,b,w in [((.80,5.9),(1.02,6.9),.36),((1.86,9.6),(2.2,9.2),.4),((1.9,9.1),(2.16,9.75),.4),((-1.85,4.4),(-2.2,4.0),.4),((-1.98,10.3),(-2.0,3.6),.3),((1.98,10.5),(2.02,3.5),.3),((-.86,3.4),(-1.12,3.9),.34),((2.7,7.2),(3.5,7.1),.42),((2.75,6.4),(3.45,7.7),.4)]:tape_(a,b,w)
# lower lids and the rims of the two holes
TE,EZ,ERAD=radians(26.4),8.75,1.12
EC={s:bp(s*TE,EZ,-.34) for s in(-1,1)}
for s in(-1,1):
 d=bn(s*TE);ring(EC[s]+d*.36,d,1.17,.075,ply,26,6)
 fr=Matrix.Translation(EC[s])@Matrix.Rotation(s*TE,4,'Z')
 def low(u,v):
  e=-(1.24-.62*v);a=pi*(1+u);r=ERAD+.05;return fr@V((r*cos(e)*cos(a),r*cos(e)*sin(a),r*sin(e)))
 sheet_grid(low,16,3,orange)
 pipe([low(u/14,1)+d*.01 for u in range(15)],.045,blue,5)
# nose: the wrench sign of the real tank, painted from memory
c=bp(0,6.56,.16);NS=.86
lat(c,F,[(-.3,NS*.96),(.12,NS),(.22,NS*.97)],blue,40,False);b=len(G.vs)
def dome(u,v):a=tau*u;r=NS*.965*(1-v);return c+X*r*cos(a)+Z*r*sin(a)+F*(.22+.36*(1-(1-v)**2))
sheet_grid(dome,40,6,badge,lambda u,v:(.5+.488*(1-v)*cos(tau*u),.5+.488*(1-v)*sin(tau*u)))
rod(bp(0,6.4,-.1),c,.2,wood,8)
# shoulders
SH={s:V((s*3.55,-.05,8.35)) for s in(-1,1)}
for s in(-1,1):rod(V((s*3.05,-.05,8.35)),SH[s]-X*s*.02,.74,blue,20,.05);rod(V((s*3.42,-.05,8.35)),V((s*3.62,-.05,8.35)),.6,ivory,20,.03);pins(V((s*3.5,-.05,8.35)),X*s,.66,8,.06,steel)
# one critic had good aim
q=bp(1.28,9.35,.05);n=bn(1.28);U=bt(1.28)
slab(q,U,Z,n,[((.40+.17*sin(i*2.4)+.12*(i%2))*cos(tau*i/14),(.36+.15*sin(i*3.1)+.1*(i%2))*sin(tau*i/14)) for i in range(14)],.07,red,.02,True);ball(q+n*.05,(.2,.2,.14),red,8,5,(U,Z,n));pipe([q-Z*.2,q-Z*.75+n*.02,q-Z*1.05+n*.03],[.08,.06,.07],red,6)

done('BP_Body','BP_Ground')
start()
for i,(a,k,m) in enumerate(((-pi*.27,.42,1),(-pi*.75,.42,-1),(pi*.26,.62,-1),(pi*.74,.42,1))):
 f,d,u=leg(a,k,m);
 if i==2:                                                            # one leg was cut too short
  for z,c,s in((.17,red,.52),(.36,ivory,.46),(.53,aqua,.42)):box(f+Z*z,(s*1.7,s*1.3,.17),c,.02,(d,u,Z))
 else:
  toe=F if a<0 else d;w=Z.cross(toe);q=f+Z*.09
  slab(q,w,toe,Z,[(-.3,-.32),(.3,-.32),(.36,.1),(.3,.62),(.12,.80),(-.12,.80),(-.3,.62),(-.36,.1)][::-1],.18,rub,.02,side=ivory);ball(q+toe*.22+Z*.18,(.33,.52,.26),blue,12,6,(w,toe,Z));lat(q+Z*.2,Z,[(0,.32),(.34,.34),(.40,.27)],blue,12)
for a in(-pi*.27,-pi*.75):                                            # cross braces, nailed on in a hurry
 pass
beam(V((-2.2,-1.75,2.9)),V((1.5,-2.0,1.7)),(.24,.1),ply);beam(V((-1.9,1.9,1.5)),V((2.0,1.85,2.85)),(.24,.1),ply)
done('BP_Legs','BP_Body')
start()
for s in(-1,1):
 a=V((s*2.1,3.72,.21));b=bp(pi-s*.32,8.3,.06);beam(a,b,(.34,.16),ply,.02);t=(b-a).normalized()
 for q in(.08,.93):w=a.lerp(b,q);box(w,(.42,.24,.4),tape,.03,frame(t))
 box(a-Z*.05,(.8,.5,.12),ply,.02);box(b-bn(pi-s*.32)*.02,(.8,.10,.6),ply,.02,(bt(pi-s*.32),bn(pi-s*.32),Z))
beam(V((-1.75,3.52,3.1)),V((1.7,3.45,3.35)),(.26,.1),ply,.01)
for x,y,a in((-2.55,3.62,.2),(-1.75,3.7,-.1),(1.75,3.66,.15),(2.55,3.6,-.2),(-2.15,3.62,.1),(2.15,3.64,0)):    # sandbags
 z=.18 if abs(abs(x)-2.15)>.1 else .5;q=polar(a);ball(V((x,y,z)),(.5,.3,.2),card,10,6,(q,Z.cross(q),Z));ball(V((x,y,z))+q*.5,(.09,.16,.1),card,6,4,(q,Z.cross(q),Z))
done('BP_Props','BP_Body')
start();SG=V((-.05,-2.86,2.98));t=radians(-3.5);U=X*cos(t)+Z*sin(t);W=Z*cos(t)-X*sin(t);c=SG-Z*.98
slab(c,U,W,F,[(-1.62,-.72),(-.4,-.76),(1.55,-.7),(1.62,.1),(1.56,.74),(-.2,.71),(-1.55,.76)],.08,card,0);b=len(G.vs);G.vs.extend([c+F*.045+U*x*3.0+W*y*1.4 for x,y in rect(1,1,0)]);face([b,b+1,b+2,b+3],real,[(0,0),(1,0),(1,1),(0,1)],False)
for x in(-1.2,1.15):rod(c+U*x+W*.66,SG+X*x*.95+Y*.0,.028,rub,5)
for x in(-1.5,1.48):box(c+U*x+W*.6+F*.05,(.5,.24,.02),tape,0,(U*.8+W*.6*(1 if x<0 else -1),W*.8-U*.6*(1 if x<0 else -1),F))
done('BP_Sign','BP_Body',SG)

# lifebuoy: pool noodles and tape
start();RZ=11.28;RR,Rr=3.36,.73;n=80;k=12;rows=[]
for i in range(n):
 a=tau*i/n;w=1+.03*sin(a*5+1);dz=.05*sin(a*3);rows.append([bn(a)*(RR+Rr*w*cos(tau*j/k))+Z*(RZ+dz+Rr*w*sin(tau*j/k)) for j in range(k)])
join(rows,red,k,True,False,True,lambda i,j:ivory if (j+14)%20<8 else red)
for i in range(4):
 for e in(6,14):a=tau*(i*20+e)/n;ring(bn(a)*RR+Z*RZ,bt(a),Rr+.02,.05,tape,20,4)
for i in range(4):
 a0=tau*(i*20+10)/n;pipe([bn(a0+tau/4*j/9)*(RR+Rr+.07)+Z*(RZ+.12-.42*sin(pi*j/9)) for j in range(10)],.055,rope,5);ring(bn(a0)*RR+Z*RZ,bt(a0),Rr+.05,.07,rope,14,5)
done('BP_Lifebuoy','BP_Body',Z*RZ)

def duck(o,k=1.,hat=False):
 'a duck cut out of plywood, facing his audience sideways'
 S=[(-1.0,.35),(-.72,.05),(-.2,-.05),(.42,-.03),(.78,.18),(.84,.5),(.62,.78),(.72,1.0),(.76,1.3),(.6,1.62),(.3,1.78),(-.02,1.7),(-.22,1.45),(-.2,1.12),(-.32,.92),(-.62,.86),(-.86,.92),(-1.08,1.12),(-1.12,.7)]
 S=[(a*k,b*k) for a,b in S];slab(o,X,Z,F,S,.13*k,yellow,.0,side=ply)
 i0=len(G.vs);slab(o+Y*.068*k,X,Z,F,S,.01,ply);f=lambda x,z,d=.08:o+V((x*k,-d*k,z*k))
 slab(f(.86,1.2),X,Z,F,[(-.2*k,-.17*k),(.2*k,-.1*k),(.32*k,.02*k),(.2*k,.1*k),(-.2*k,.2*k)],.09*k,orange,.01)
 slab(f(-.18,.45),X,Z,F,[(.4*k,.2*k),(0,.27*k),(-.42*k,.16*k),(-.3*k,-.12*k),(.1*k,-.2*k),(.36*k,-.06*k)],.05*k,orange,.01)
 slab(f(.36,1.36),X,Z,F,rect(.52*k,.28*k,.1*k),.08*k,rub,.01);slab(f(-.02,1.39),X,Z,F,rect(.4*k,.07*k,0),.05*k,rub,0)
 rod(o+Y*.07*k+Z*.9*k,o+V((.1*k,.75*k,.02)),.05*k,ply,5)
start();DP=V((.1,-.35,10.95));rod(DP-Z*.1,DP+Z*1.05,.08,wood,6);duck(DP+Z*1.05,1.08);done('BP_Duck','BP_Body',DP)

# ───────── face ─────────
TM=.55
def lip(f,n=22):return [bp(TM*(2*i/n-1),f(2*i/n-1),.10) for i in range(n+1)]
up=lambda t:4.70+.36*t*t+.09*t;lo=lambda t:3.62+(up(1 if t>0 else -1)-3.62)*abs(t)**2.7
def inside(u_,l_,off=.045,n=18):sheet_grid(lambda u,v:bp(TM*(2*u-1)*.985,l_(2*u-1)+(u_(2*u-1)-l_(2*u-1))*v,off+.03),n,3,mouth)
def toothrow(f,l_,k,w,h,tm,dn=True,goldn=None):
 for i in range(k):
  t=(i-(k-1)/2)/((k-1)/2)*tm;th=TM*t;z=f(t);g=min(h,abs(l_(t)-z)*.72);d=bn(th);u=bt(th);s=-1 if dn else 1
  sl=(f(t+.03)-f(t-.03))/(.06*TM*3.3);e=(u+Z*sl).normalized();v=d.cross(e)*1;v=v if v.z>0 else -v
  pl=[(-w/2,.05*-s),(w/2,.05*-s),(w*.47,g*.6*s),(w*.36,g*s),(-w*.36,g*s),(-w*.47,g*.6*s)]
  slab(bp(th,z,.11),e,v,d,pl if s>0 else pl[::-1],.10,gold if i==goldn else ivory,.025)
start();inside(up,lo)
toothrow(up,lo,8,.44,.52,.80,True,6)
ball(bp(0.05,3.98,.08),(.74,.10,.27),fur,14,6)                         # tongue
pipe(lip(up),[.07+.10*(1-abs(2*i/22-1)**3) for i in range(23)],red,12);pipe(lip(lo),[.07+.13*(1-abs(2*i/22-1)**3) for i in range(23)],red,12)
for s in(-1,1):e=bp(s*TM,up(s),.09);ball(e,.13,red,8,5);pipe([bp(s*(TM+.055),up(s)+.30,.05),bp(s*(TM+.095),up(s)+.06,.05),bp(s*(TM+.065),up(s)-.2,.05)],[.03,.06,.03],blue,6)
q=bp(TM*.62,up(.6)-.24,.22);slab(q,X,Z,F,star(.20,.05,4),.03,glow,0)      # it sparkles
done('BP_Mouth','BP_Body',bp(0,4.3))
start();wu=lambda t:4.55+.72*sqrt(max(0,1-t*t));wl=lambda t:4.55-1.02*sqrt(max(0,1-t*t))+.05*sin(t*11)*(1-t*t);TMs=TM;TM=.40
inside(wu,wl,n=20);toothrow(lambda t:wu(t)-.02,wl,6,.38,.34,.62,True,4);ball(bp(0,3.86,.09),(.6,.10,.3),fur,14,6);ball(bp(0,4.62,.10),(.10,.07,.2),red,8,5)
pipe(lip(wu),.14,red,8);pipe(lip(wl),[.13+.04*sin(i) for i in range(23)],red,12);TM=TMs
done('BP_Mouth_Wow','BP_Body',bp(0,4.3))
start();ball(O,ERAD,ivory,32,18)
def disc(r,m,off,cx=0,cz=0,n=30,k=(1,.72,.4,.02),R0=ERAD):
 b=len(G.vs)
 for q in k:
  for i in range(n):x,z=cx+r*q*cos(tau*i/n),cz+r*q*sin(tau*i/n);G.vs.append(V((x,-sqrt(max(.01,(R0+off)**2-x*x-z*z)),z)))
 for j in range(len(k)-1):
  for i in range(n):q=(i+1)%n;f=lambda jj,ii:(.5+.5*k[jj]*cos(tau*ii/n),.5+.5*k[jj]*sin(tau*ii/n));face([b+j*n+i,b+j*n+q,b+(j+1)*n+q,b+(j+1)*n+i],m,[f(j,i),f(j,i+1),f(j+1,i+1),f(j+1,i)])
disc(.60,iris,.015);disc(.35,rub,.03);disc(.14,ivory,.045,.17,.17,16,(1,.5,.02));disc(.07,ivory,.045,-.17,-.17,12,(1,.02))
E1=finish('BP_Eye',MATS)
for s,n in((-1,'L'),(1,'R')):link('BP_Eye_'+n,E1,'BP_Body',Matrix.Translation(EC[s])@turn(s*13-5,'Z')@turn(-5,'X'))
start()
def lidf(u,v):a=pi*(1+u);e=pi/2*v*.96;r=ERAD+.065;return V((r*cos(e)*cos(a),r*cos(e)*sin(a),r*sin(e)))
sheet_grid(lidf,28,8,orange);pipe([lidf(u/18,0)*1.01 for u in range(19)],.055,blue,6)
for u,l in((.30,.24),(.5,.30),(.70,.24)):                             # lashes, naturally
 for s in(0,):q=lidf(u,0);pipe([q,q*1.12-Z*.02,q*(1.12+l)+Z*.16],[.05,.04,.012],blue,5)
L1=finish('BP_Lid',MATS)
for s,n in((-1,'L'),(1,'R')):link('BP_Lid_'+n,L1,'BP_Body',Matrix.Translation(EC[s])@Matrix.Rotation(s*TE,4,'Z')@turn(-20 if s<0 else -30,'X'))
start();pts=[V((x*1.12,-.05-.16*(1-x*x),.30*(1-x*x)-.1)) for x in[-1+j/9 for j in range(19)]];pipe(pts,[.09+.23*(1-abs(j/9-1)**2.6) for j in range(19)],red,14);B1=finish('BP_Brow',MATS)
for s,n,h,t in((-1,'L',10.12,-7),(1,'R',10.42,-15)):link('BP_Brow_'+n,B1,'BP_Body',Matrix.Translation(bp(s*TE,h,.30))@Matrix.Rotation(s*TE,4,'Z')@turn(t,'Y'))

# ───────── arms: each part points down its own -Z ─────────
AL=2.7
def tube(c0=orange,l=AL,r=.40):
 lat(O,-Z,[(.1,r*.94),(l*.30,r),(l-.32,r*.97)],c0,24,True,rep=2)
 for z in(.34,l-.42):rod(-Z*(z-.12),-Z*(z+.12),r+.11,blue,24,.03);rod(-Z*(z-.03),-Z*(z+.03),r+.14,steel,24)
 for z in(.62,.80):rod(-Z*(z-.045),-Z*(z+.045),r+.025,ivory,24)
start();ball(O,.50,blue,14,9);tube();
for a in(.5,):   # the paint gives up, it is cardboard
 sheet_grid(lambda u,v:-Z*(1.15+.62*v+.1*sin(u*9))+polar(a+1.3*u)*(.415),5,1,card)
q=-Z*AL;ball(q,.47,orange,14,8)
UA=finish('BP_Upper',MATS)
start()
tube();sheet_grid(lambda u,v:-Z*(1.5+.34*v)+polar(tau*u)*.43,14,1,tape,lambda u,v:(u,.3+.3*v))
hub_=Y*.0
for d in(1,):                                                     # valve wheel on the elbow, like on the real pipes
 c=Y*.5;rod(Y*.3,Y*.62,.09,blue,8);ring(Y*.60,Y,.46,.065,red,18,6)
 for i in range(3):e=X*cos(tau*i/3)+Z*sin(tau*i/3);rod(Y*.6,Y*.6+e*.44,.05,red,5)
FA=finish('BP_Fore',MATS)
def hand(s):
 'a big cartoon glove. Fingers along -Z, palm to -Y, thumb on side s'
 start();lat(O,-Z,[(-.12,.40),(-.05,.50),(.10,.50),(.18,.40),(.30,.30)],pink,16,True)
 ball(-Z*.72,(.50,.27,.52),ivory,20,12)
 for i,x in enumerate((-.36,0,.36)):
  l=(.62,.74,.62)[i];d=V((x*.62,-.03,-1)).normalized();a=V((x*.86,0,-1.02));p=[a,a+d*l*.5,a+d*l*.95+F*.05,a+d*l*1.08+F*.07];pipe(p,[.18,.19,.17,.08],ivory,12)
  pipe([V((x*.6,.235,-.62)),V((x*.72,.20,-.98))],.03,blue,4)
 p=[V((s*.30,-.05,-.50)),V((s*.62,-.10,-.66)),V((s*.80,-.13,-.98)),V((s*.80,-.14,-1.10))];pipe(p,[.19,.19,.17,.08],ivory,12)
 return finish('BP_Hand_'+('L' if s<0 else 'R'),MATS)
HA={-1:hand(-1),1:hand(1)}
def aim(p,f,n):
 'matrix: origin p, local -Z along f, local -Y along n'
 z=-V(f).normalized();y=-V(n);y=(y-z*y.dot(z)).normalized();x=y.cross(z);M=Matrix((x,y,z)).transposed().to_4x4();M.translation=p;return M
def elbow(S,W,pole,a=AL,b=AL):
 d=W-S;L=min(d.length,a+b-.01);w=d.normalized();t=(a*a-b*b+L*L)/(2*L);h=sqrt(max(0,a*a-t*t));q=V(pole)-w*V(pole).dot(w);return S+w*t+q.normalized()*h
def arm(s,W,pole,fingers,palm):
 'world matrices of upper arm, forearm and hand'
 S=SH[s];E_=elbow(S,W,pole);u=(E_-S).normalized();w=(W-E_).normalized();W=E_+w*AL;d0=V((s*.8,0,-.6))
 # each part turns the short way from the one before it, so nothing ever flips around its own axis
 q=d0.rotation_difference(u);U=q.to_matrix().to_4x4()@aim(O,d0,F);L=u.rotation_difference(w).to_matrix().to_4x4()@U
 return Matrix.Translation(S)@U,Matrix.Translation(E_)@L,aim(W,fingers,palm)
REST={-1:arm(-1,V((-4.68,-1.35,4.9)),V((-1,1,.2)),V((.9,-.35,-.25)),V((.3,.9,0))),1:arm(1,V((5.75,-1.0,10.05)),V((1,.1,-.9)),V((.22,-.1,1)),V((.05,-1,.1)))}
UPA={s:arm(s,V((s*2.85,-.75,12.62)),V((s,-.1,.1)),V((-s*.35,-.1,.75)),V((-s*.7,-.1,1))) for s in(-1,1)}
LRN={-1:'L',1:'R'}
start();lat(O,-Z,[(-.05,.46),(.18,.46),(.24,.36)],blue,14);k=6*11;pipe([polar(tau*6*j/k)*.36-Z*(.2+(AL-.42)*j/k) for j in range(k+1)],.085,steel,6);rod(-Z*(AL-.26),-Z*(AL-.02),.44,blue,14,.03);SP=finish('S1_Spring',MATS)
start();lat(O,-Z,[(-.06,.46),(0,.56),(.52,.62),(.60,.58)],ivory,18);rod(-Z*.2,-Z*.34,.625,red,18);ball(V((0,.02,-1.30)),(.90,.78,.98),red,26,16)
ball(V((0,-.42,-1.62)),(.80,.52,.60),red,20,12);GLV=finish('S1_Glove_',MATS)
def glove(s):
 start();me=GLV;b=0;G.vs=[V(v.co) for v in me.vertices];G.fs=[list(p.vertices) for p in me.polygons];G.mi=[0]*len(G.fs);G.sm=[p.use_smooth for p in me.polygons];G.uvs=[tuple(d.uv) for d in me.uv_layers[0].data]
 pipe([V((s*.55,-.35,-.75)),V((s*.92,-.52,-1.05)),V((s*.86,-.68,-1.5)),V((s*.74,-.72,-1.66))],[.26,.31,.28,.12],red,10);return finish('S1_Glove_'+LRN[s],MATS)
GV={s:glove(s) for s in(-1,1)}
for s in(-1,1):
 n=LRN[s]
 for pre,MM in(('BP',REST[s]),('A6',UPA[s])):
  link(f'{pre}_Upper_{n}',UA,'BP_Body',MM[0]);link(f'{pre}_Fore_{n}',FA,f'{pre}_Upper_{n}',MM[1]);link(f'{pre}_Hand_{n}',HA[s],f'{pre}_Fore_{n}',MM[2])
  q='S1' if pre=='BP' else 'A6';link(f'{q}_Spring_{n}',SP,f'{pre}_Upper_{n}',MM[1]);link(f'{q}_Glove_{n}',GV[s],f'{pre}_Upper_{n}',MM[1]@Matrix.Translation(-Z*AL))
start()
for a,z,r in((-.98,9.5,.30),(1.02,9.0,.36),(-1.12,8.2,.24),(1.16,10.2,.26)):
 p=bp(a,z,.22);lat(p,Z,[(-r,.02),(-r*.9,r*.42),(-r*.5,r*.84),(0,r),(r*.5,r*.8),(r*1.2,r*.4),(r*2.1,.02)],water,10)
done('BP_FX_Sweat','BP_Body',Z*9)
exec(compile(open(os.path.join(SRC,'upgrades.py')).read(),'upgrades.py','exec'))
def tri(o):return sum(len(p.vertices)-2 for p in o.data.polygons)
def total(a,s):return sum(tri(P[n]) for n in visible(a,s))
assert set(P)=={n for n,_,_ in PARTS},set(P)^{n for n,_,_ in PARTS}
if __name__=='__main__':
 for n in P:print(f'{n:16} {tri(P[n]):6}')
 for a,s in((0,0),(3,0),(6,0),(6,2),(0,3),(0,6),(2,6),(5,2),(2,5)):print('TOTAL',a,s,total(a,s))
 if 'save' in sys.argv:
  from save import save;save(P,WM)
