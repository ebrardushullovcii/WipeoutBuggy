"""What the start arch, the finish and the spillway share. Builds on the dam pieces' kit.py: same paint, same letters, same way of making lighter versions.

Metres, Z up. Everything that says LOST at the start is FOUND at the finish, so both use the same duck, the same counter and the same taps."""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.dont_write_bytecode=True;sys.path.insert(0,os.path.join(HERE,'../../map-dam/pieces'))
import kit
from kit import *
NAVY,CORAL,GOLD,SEA,BRASS,PLUM='17314a','e4513a','ffbc31','138995','c98b2c','5b2233'
SAND=['8b3036','c9583a','a8443a','d8794a']                              # Redwater's rock, from the ground up
AUTUMN=['ee7a12','dc4519','f5a91e','bd2f1f','fcbf2c']
KINDS.update(paint=('Redwater enamel',.98,.42,0,.014),cedar=('Redwater cedar',1.5,.66,0,.024),brass=('Redwater brass',.7,.27,0,.01),stone=('Redwater stone',.43,.82,0,.05),river=('Lagoon • ripples',0,.3,.12),falls=('Ice • backlit',0,.22,.25))
def quad(b,M,x0,x1,y0,y1,d,col):b.add([(x0,y0,d),(x1,y0,d),(x1,y1,d),(x0,y1,d)],[[0,1,2,3]],col,False,M,.01)
def cloth(b,put,nu,nv,col):
 """Something thin that you can see from both sides. put(u, v), both 0 to 1. col: a colour, or a function of u and v (then every square has one)."""
 nu,nv=max(2,seg(nu,2)),max(1,seg(nv,1));P=[put(i/nu,j/nv) for j in range(nv+1) for i in range(nu+1)];n=nu+1;k=len(P)
 F=[[j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i] for j in range(nv) for i in range(nu)];C=[col((i+.5)/nu,(j+.5)/nv) if callable(col) else col for j in range(nv) for i in range(nu)]
 b.add(P,F,C,False,None,.02);N=[V() for _ in P]
 for f in F:
  m=(V(P[f[1]])-V(P[f[0]])).cross(V(P[f[3]])-V(P[f[0]]))
  for i in f:N[i]+=m
 b.add([V(p)-m.normalized()*.03 for p,m in zip(P,N)],[f[::-1] for f in F],[dark(c,.12) for c in C],False,None,.02)
def wheel(b,M,R,col=CORAL,hub=GOLD,r=.11):
 """A valve wheel in the plane of M, looking along its +Z."""
 b.torus(R,r,22,8,col,M)
 for i in range(5 if level()<3 else 3):
  a=tau*i/(5 if level()<3 else 3)+.3;b.tube([M@V((.1*cos(a),.1*sin(a),.03)),M@V((R*cos(a),R*sin(a),0))],r*.62,6,col,None,True,False)
 b.lathe([(R*.24,-.12),(R*.26,.1),(R*.16,.17)],12,hub,M,False,(True,True))
def flange(b,M,r,R,h,col,bolts=10):
 """A ring around a pipe with bolts on it."""
 b.lathe([(r,-h/2),(R-.05,-h/2),(R,-h/2+.06),(R,h/2-.06),(R-.05,h/2),(r,h/2)],24,[col,light(col,.2),col,light(col,.2),col],M,False,(False,False))
 if level()<2:
  for i in range(bolts if level()==0 else bolts//2):
   a=tau*i/(bolts if level()==0 else bolts//2);
   for s in (-1,1):b.lathe([(.085,0),(.085,.07),(.05,.1)],6,dark(col,.3),M@at((r+R)/2*cos(a),(r+R)/2*sin(a),s*h/2)@(rot('X',180) if s<0 else rot('X',0)),False,(False,True))
YOLK='ffc52e'
def duck(b,M,up=0.,cap_=None,crown=False,open_=0.,wing=0.):
 """The duck that has been waiting. Sits on z = 0, looks along -Y, two metres tall. up: how far the head leans back, wing: how far the wings are lifted."""
 fl=lambda p:mix(YOLK,'f0932a',.5*step(.5,-.1,((M.inverted()@V(p)).z)));sm=lambda s,c,r,n,m,col,T:s.egg(c,r,n,m,col,T)
 sm(b,(0,.1,.58),(.78,.98,.6),18,9,fl,M);sm(b,(0,.95,.95),(.34,.42,.2),9,5,fl,M@at(0,0,0))
 for s in (-1,1):W=M@at(s*.7,.1,.75)@rot('Y',-s*wing);sm(b,(s*.1,.12,-.02),(.17,.6,.34),10,6,mix(YOLK,'e88f2a',.35),W)
 H=M@at(0,-.42,1.5)@rot('X',-up);sm(b,(0,.0,0),(.56,.54,.54),18,9,YOLK,H);sm(b,(0,.12,-.42),(.42,.42,.4),12,5,YOLK,H)
 sm(b,(0,-.66,-.06),(.36,.34,.1),12,5,'f2622e',H@at(0,0,0)@rot('X',-open_*.35));sm(b,(0,-.6,-.17),(.3,.3,.08),10,4,'cf4a22',H@at(0,-.3,-.15)@rot('X',open_)@at(0,.3,.15))
 if level()<3:
  for s in (-1,1):sm(b,(s*.3,-.4,.14),(.18,.17,.2),10,6,WHITE,H);sm(b,(s*.31,-.54,.13),(.09,.07,.12),8,5,NIGHT,H);sm(b,(s*.42,-.32,-.12),(.13,.12,.09),7,4,'ff9a4a',H)
 if cap_:                                                               # a shower cap
  n=seg(14,8);b.egg((0,.16,.26),(.6,.56,.46),16,7,cap_,H);b.torus(.55,.09,18,6,[light(cap_,.45),cap_]*6,H@at(0,.13,.3)@rot('X',24))
 if crown:
  K=H@at(0,.05,.46);b.lathe([(.36,-.06),(.4,.12)],15,GOLD,K,False,(False,False));b.lathe([(.34,-.06),(.38,.12)][::-1],15,dark(GOLD,.3),K,False,(False,False))
  for i in range(5):a=tau*i/5;b.add([(.4*cos(a-.6),.4*sin(a-.6),.1),(.4*cos(a+.6),.4*sin(a+.6),.1),(.48*cos(a),.48*sin(a),.5),(.3*cos(a),.3*sin(a),.1)],[[0,1,2],[1,3,2],[3,0,2]],GOLD,False,K,0,(.33*cos(a),.33*sin(a),.2));b.egg((.48*cos(a),.48*sin(a),.52),(.07,.07,.07),6,4,CORAL,K)
def counter(b,lamp,M,digits,w=6.6,h=2.5,face_col=NAVY,rim=GOLD):
 """DRIPS SO FAR. The start says 000."""
 b.box((0,0,.1),(w-.02,h-.02,.26),dark(face_col,.2),M,.04);T=panel(b,M,w,h,.34,face_col,rim,.13);f=flat(T)
 if level()<3:words(b,f,'DRIPS SO FAR',w-.8,.62,CREAM,0,h/2-.58,.05,True,.012)
 n=len(digits);c=1.12
 for i,q in enumerate(digits):
  x=(i-(n-1)/2)*(c+.14);b.box((x,-h/2+.95,.05),(c,1.3,.16),'fff6e2',T,.04)
  if level()<3:words(b,f,q,.78,.98,CORAL,x,-h/2+.95,.15,tol=.01)
  if level()<2:quad(b,T,x-c/2,x+c/2,-h/2+.93,-h/2+.965,.158,'b9a98a')
def leaf(b,M,s,col):
 """One big maple leaf, from both sides."""
 P=[(0,-.5),(.12,-.14),(.42,-.24),(.36,.02),(.55,.16),(.24,.22),(.2,.36),(0,.62),(-.2,.36),(-.24,.22),(-.55,.16),(-.36,.02),(-.42,-.24),(-.12,-.14)]
 if level()>1:P=[(0,-.5),(.5,-.1),(0,.6),(-.5,-.1)]
 n=len(P);V_=[(0,0,.1*s)]+[(x*s,y*s,0) for x,y in P];b.add(V_,[[0,1+i,1+(i+1)%n] for i in range(n)],col,False,M,.08);b.add([(x,y,z-.02) for x,y,z in V_],[[0,1+(i+1)%n,1+i] for i in range(n)],dark(col,.15),False,M,.05)
def drift(b,place,n,seed,s=(.35,.6)):
 """Loose leaves. place(random) gives the spot, lying on a flat top."""
 q=Random(seed);n=int(n*(1,.6,.35,0)[level()])
 for i in range(n):leaf(b,Matrix.Translation(place(q))@rot('Z',q.uniform(0,360))@rot('X',q.uniform(-16,16)),q.uniform(*s),q.choice(AUTUMN))
def crown_(b,c,r,seed,cols=AUTUMN,n=7):
 """The top of a small maple: a few chunky balls of leaves that touch each other, with leaves standing out of them."""
 q=Random(seed);B=[(V(c),r)]+[(V(c)+V((cos(a)*r*.85,sin(a)*r*.7,q.uniform(-.35,.35)*r)),r*q.uniform(.55,.72)) for a in np.linspace(0,tau,n)[:-1]]+[(V(c)+V((0,0,r*.75)),r*.62)]
 for k,(p,k_) in enumerate(B):
  col=cols[k%3];shade=lambda p_,p=p,k_=k_,col=col:mix(mix(col,'8a2f1c',.4),light(col,.04),step(-k_,k_,p_[2]-p.z+.25*k_*(noise3(p_,2.2)-.5)))
  m,h=seg(11,6),seg(7,4);P=[];rr=Random(seed+k)
  for j in range(h+1):
   for i in range(m):a=tau*(i+.5*(j%2))/m;t=pi*j/h;w=1+(rr.uniform(-.1,.1) if 0<j<h else 0);P.append(p+V((k_*w*sin(t)*cos(a),k_*w*sin(t)*sin(a),k_*.92*w*cos(t))))
  b.add(P,[[j*m+i,j*m+m+i,j*m+m+(i+1)%m,j*m+(i+1)%m] for j in range(h) for i in range(m)],shade,False,None,.05,p)
  if level()==0:
   for i in range(9):
    d=V((rr.gauss(0,1),rr.gauss(0,1),rr.gauss(.3,1))).normalized();leaf(b,Matrix.Translation(p+d*k_*1.02)@d.to_track_quat('Z','Y').to_matrix().to_4x4()@rot('Z',rr.uniform(0,360))@rot('X',24),k_*.62,rr.choice(cols))
def save(folder,file,models,solids=(),after=None,hidden={}):
 """Like kit.deliver(), with the race's own names. solids: the names a car hits, they are marked with solid = 1. after(name, mesh): last touches.
 hidden: simple shapes that only stop cars. Pictures leave them out, and they get no lighter versions."""
 fresh();count={}
 def make(name,f,solid):
  o=put_in(name,mesh(name,f()),solid);g=o.data.materials
  if after:after(name,o.data)
  for m in g:
   if m.name=='Redwater brass':m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.35
  return o
 for n,f in models.items():LEVEL[0]=0;count[n]=[tris(make(n,f,n in solids).data)]
 for n,f in hidden.items():o=make(n,f,True);o.hide_render=True;o.display_type='WIRE';print('TRIANGLES',n,tris(o.data))
 write(os.path.join(folder,file+'.blend'));fresh()
 for n,f in models.items():
  for l in (1,2,3):LEVEL[0]=l;count[n].append(tris(make('%s_LOD%d'%(n,l),f,n in solids).data))
 LEVEL[0]=0;write(os.path.join(folder,file+'-lods.blend'))
 for n,c in count.items():print('TRIANGLES',n,c)
 return count
