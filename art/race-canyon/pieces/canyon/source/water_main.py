"""The water main beside the road, and its broken end with the waterfall at the third jump.

  python source/water_main.py          writes burst-pipe.blend and water-main.blend

It follows the race's route and stands on the ground of race-canyon.blend, so run it again when either has moved.
 Water main 1 to 8          pipe on posts beside the road, along the same points as in the race's build.py. World coordinates
 Water main • broken end    the face. Origin in the middle of its mouth, local +Z is where it spits, +Y is up
 Leak • falls 1, Leak • splash   the water. World coordinates; the falls have UVs: U around, V down the stream, 1 = 4 m
None of it is solid."""
from common import *
J=R.J[2];LEAK=float(R.grade(J))+6.5;POOL=float(R.grade(J+16))-7.2;E1=R.bridges
MAIN={1:[(18,-44,10),(60,-42,9),(150,-105,9),(300,-46,9),(360,-33,9),(422,-40,9)],2:[(500,-40,10),(552,-34,9.5),(E1[0],-29,9.7)],3:[(E1[0],29,9.7),(600,33,12),(640,34,12),(700,46,12),(762,40,12),(800,48,8)],
 4:[(985,-42,12),(1040,-38,12),(E1[1],-29,9.7)],5:[(E1[1],29,9.7),(1130,20.5,17)],7:[(1800,-40,10),(1860,-36,12),(E1[2],-29,9.7)],8:[(E1[2],29,9.7),(1950,34,10),(2010,40,9),(2060,46,8),(2130,58,14),(2200,70,12)]}
S0=1.3                                                                  # the face is this much bigger than the pipe
t_=heading(J);AHEAD=V((cos(t_),sin(t_),0));RIGHT=V((sin(t_),-cos(t_),0))
OUT=(RIGHT*.80-AHEAD*.60+Z*.06).normalized()                            # it looks at the cars that arrive and spits towards the road
MOUTH=road(J+9,-31);MOUTH.z=LEAK+.6
HEAD=along(MOUTH,MOUTH+OUT)
def post_points(pts):
 P=[]
 for p,u,h in pts:q=road(p,u);P.append(V((q.x,q.y,ground(q.x,q.y)+h)) if h<=25 else V((q.x,q.y,h)))
 return P
def rounded(P,r=5.,step=1.6):
 """The line through P with round corners."""
 o=[P[0]]
 for a,b,c in zip(P,P[1:],P[2:]):
  d=min(r,(b-a).length*.4,(c-b).length*.4);p,q=b+(a-b).normalized()*d,b+(c-b).normalized()*d;o+=[p*(1-t)**2+b*2*t*(1-t)+q*t*t for t in np.linspace(0,1,7)]
 o.append(P[-1]);L_=[o[0]]
 for a,b in zip(o,o[1:]):
  n=max(1,round((b-a).length/step));L_+=[a.lerp(b,(i+1)/n) for i in range(n)]
 return L_
def pipe(p,P,posts=True,ends=(1,1),r=1.72):
 L_=rounded(P);s=[0.]
 for a,b in zip(L_,L_[1:]):s.append(s[-1]+(b-a).length)
 p.enamel.tube(L_,r,16,[[PIPE_A,PIPE_B][int(q/4.5)%2] for q in s[:-1]],None,True,False)
 def here(d):
  d=min(max(d,0),s[-1]);i=min(int(np.searchsorted(s,d,side='right'))-1,len(L_)-2);k=(d-s[i])/(s[i+1]-s[i]);return along(L_[i].lerp(L_[i+1],k),L_[i].lerp(L_[i+1],k)+(L_[i+1]-L_[i]))
 n=max(1,round(s[-1]/9));
 for i in range(n+1):
  if i in(0,n) and not ends[0 if i==0 else 1]:continue
  M=here(s[-1]*i/n);w=.42 if i%2==0 else .24;q=2.03 if i%2==0 else 1.88;o=.0 if 0<i<n else (w if i==0 else -w)
  p.brass.lathe([(r-.02,-w),(q-.06,-w),(q,-w+.06),(q,w-.06),(q-.06,w),(r-.02,w)],16,[BRASS[0],BRASS[1],BRASS[1],BRASS[1],BRASS[0]],M@at(0,0,o),False,(False,False))
  if i%2==0 and 0<i<n:
   p.brass.lathe([(q+.02,-.05),(q+.02,.05)],16,BRASS[2],M,False,(False,False))
 for i,M in ((0,here(0)),(1,here(s[-1]))):
  if ends[i]:p.enamel.add([M@V((r*.99*cos(tau*k/16),r*.99*sin(tau*k/16),.0)) for k in range(16)],[list(range(16))[::1 if i else -1]],INSIDE,False,None,0)
 if not posts:return here
 k=max(1,round(s[-1]/22))
 for j in range(k):
  mid=s[-1]*(j+.5)/k;tries=[mid+x for q in range(0,10) for x in ((q,-q) if q else (0,)) if 1<mid+x<s[-1]-1];ok=[x for x in tries if room(here(x).translation)[0]>4.]
  if not ok:                                                           # only just inside a wide landing zone: the best place there is will do
   best=max(tries,key=lambda x:room(here(x).translation)[0]);ok=[best] if room(here(best).translation)[0]>1. else []
  if not ok:
   m=here(mid).translation;gate(p,m,m.z-r-.05,room(m)[1]);continue
  M=here(ok[0]);m=M.translation;d=M.to_3x3()@Z;side=Z.cross(d).normalized();u=V((d.x,d.y,0)).normalized();top=m.z-r-.05;g=ground(m.x,m.y)
  if top-g<1.:continue
  h=top-g;sp=min(1.3+h*.16,3.2);pt=lambda s_,z:V((m.x,m.y,0))+side*s_*(1.15+(sp-1.15)*(top-z)/h)+Z*z
  for s_ in (-1,1):
   e=pt(s_,g);e.z=ground(e.x,e.y)-1.2;timber(p.cedar,e,pt(s_,top),.62,.62,WOOD[(j+(s_>0))%3],.07);R_=Matrix((side,u,Z)).transposed().to_4x4();R_.translation=V((e.x,e.y,e.z+1.35));p.stone.box((0,0,0),(1.15,1.15,1.1),ROCK[0],R_,.13)
  R_=Matrix((side,u,Z)).transposed().to_4x4();R_.translation=V((m.x,m.y,top-.2));p.cedar.box((0,0,0),(3.9,1.05,.55),DARK,R_,.07)
  for s_ in (-1,1):p.cedar.add([R_@V(q) for q in ((s_*.75,-.42,.25),(s_*.75,.42,.25),(s_*1.75,.42,.25),(s_*1.75,-.42,.25),(s_*1.75,-.42,1.15),(s_*1.75,.42,1.15))],[[0,1,2,3],[0,1,5,4],[3,2,5,4],[0,3,4],[1,2,5]],WOOD[1],False,None,.03,R_@V((s_*1.45,0,.5)))
  z0=g+1.2
  while top-z0>3.2:
   z1=min(z0+4.4,top-.6);timber(p.cedar,pt(-1,z0),pt(1,z1),.36,.22,WOOD[j%3],.04);timber(p.cedar,pt(1,z0)+u*.24,pt(-1,z1)+u*.24,.36,.22,WOOD[(j+1)%3],.04);z0=z1+.1
 return here
_S=np.arange(-40,R.L+40,1.);_X,_Y,_T=R.line(_S)
def room(q):
 """How far a point stands outside the nearest road or shortcut, and the station of that road. Negative: a car could meet it."""
 d=np.hypot(_X-q.x,_Y-q.y)-R.shoulder(_S);i=int(d.argmin());o=float(d[i])
 for k in (0,1):
  x,y,h=(float(v) for v in R.line(R.cuts[k][0]));l=(q.x-x)*cos(h)+(q.y-y)*sin(h);u=(q.x-x)*sin(h)-(q.y-y)*cos(h)
  if -5<l<R.cutlen(k)+5:o=min(o,abs(u)-float(R.shortcut_width(k,min(max(l,0),R.cutlen(k)))))
 return o,float(_S[i])
def gate(p,m,top,station):
 """Where the pipe crosses the road: a wide frame over the whole road, with its posts behind the kerb posts."""
 w=float(R.shoulder(station))+1.6;l,q=road(station,-w),road(station,w)
 if min(room(l)[0],room(q)[0])<.5:return False
 d=(q-l);d.z=0;d.normalize();a,b=V((l.x,l.y,top-.35)),V((q.x,q.y,top-.35));timber(p.cedar,a-d*1.4,b+d*1.4,.95,.8,DARK,.09)
 for e,s_ in ((a,1),(b,-1)):
  g=ground(e.x,e.y);timber(p.cedar,V((e.x,e.y,g-1.2))-d*s_*.5,e-Z*.3,.85,.85,WOOD[s_>0],.08);timber(p.cedar,e-Z*4.2,e+d*s_*4.6-Z*.3,.5,.5,WOOD[1],.05);p.stone.box((0,0,0),(1.5,1.5,1.2),ROCK[0],Matrix.Translation(V((e.x,e.y,g+.15))-d*s_*.5)@Matrix.Rotation(heading(station),4,'Z'),.14)
 return True
# ---- The face
def crack(b,f,pts,w,col):
 """A jagged split. f puts (x,y) on the skin."""
 up=[];dn=[]
 for i,(x,y) in enumerate(pts):k=w*sin(pi*(i+.15)/(len(pts)-.7));up.append(f(x,y+k));dn.append(f(x,y-k))
 n=len(pts);b.add(dn+up,[[i,i+1,n+i+1,n+i] for i in range(n-1)],col,False,None,0)
def face():
 """Head, lips, eyes. Origin in the middle of the mouth, +Z out of it."""
 p=Part(21);b=p.enamel;g=p.brass;sk=CORAL
 # the neck comes from behind, the head is a fat valve housing, the snout a flange that blew off
 prof=[(1.72/S0,-6.2),(1.72/S0,-4.3),(2.0,-3.75),(2.42,-3.0),(2.6,-2.1),(2.46,-1.25),(2.02,-.6),(1.8,-.25),(1.78,.35),(1.95,.72)]
 b.lathe(prof,24,[PIPE_A,PIPE_B]+[CORAL,CORAL,CORAL2,CORAL2,CORAL,CORAL,CORAL],None,True,(False,False))
 g.lathe([(1.35,-4.55),(1.75,-4.5),(1.75,-4.05),(1.6,-3.95)],24,[BRASS[0],BRASS[1],BRASS[0]],None,False,(False,False))
 for i in range(12):a=tau*i/12;g.lathe([(.14,0),(.14,.1),(.07,.16)],6,BRASS[2],rot('Z',degrees(a))@at(2.56,0,-2.1)@rot('Y',90),False,(False,True))
 g.lathe([(2.58,-2.28),(2.66,-2.24),(2.66,-1.96),(2.58,-1.92)],24,[BRASS[1]],None,False,(False,False))
 hoop(b,1.92,.33,at(0,0,.82),[mix(CORAL2,'ffb09a',.35)],24,8)            # lips, pushed forward
 b.lathe([(1.62,.8),(1.55,.1),(1.5,-1.)],24,['5a1f33','3a1626'],None,True,(False,False))
 for s in (-1,1):
  # eyes go wide: so much water, after all these years
  E_=at(s*1.24,3.5,-1.55)@rot('X',4)@rot('Y',s*7);b.lathe([(.95,-1.2),(1.12,.1)],14,[CORAL],at(s*1.2,2.6,-1.75)@rot('X',-90)@at(0,0,-.4),True)
  eye(p,E_,1.16,(-s*9,-16),52,CORAL2,'2aa6a8',100.,None,-s*8,True)
  q=[V((s*x,y,-1.0-.12*abs(x-1.3))) for x,y in ((.5,4.5),(1.05,4.86),(1.75,4.82),(2.35,4.42))];b.tube(q,[.15,.2,.19,.1],8,mix(CORAL,NIGHT,.62),None,True)
  ball(b,at(s*2.02,.35,-.9)@rot('Y',s*50),.78,[(60,'f59a80'),(95,CORAL2)],14,6)      # cheeks
 ball(b,at(0,2.35,-1.35),1.02,[(70,CORAL2),(130,CORAL)],16,8)            # skin between nose and lip
 N=at(0,3.12,-.62);g.lathe([(.32,-.5),(.32,.3)],10,BRASS[2],N);wheel(p,N@at(0,0,.42),.44,.13,GOLD,5)
 # splits in the head, mended with whatever there was
 def skin_(x,y,h=.03,z=-2.9):                                         # x along the axis, y around
  r=np.interp(z+x,[-4.3,-3.75,-3.0,-2.1,-1.25,-.6],[1.33,2.,2.42,2.6,2.46,2.02])+h;return V((r*cos(y),r*sin(y),z+x))
 for a0,f in ((radians(158),1),(radians(18),-1)):
  crack(b,lambda x,y:skin_(x,a0+y),[(-.5,-.1),(-.2,.08),(.1,-.06),(.45,.1),(.8,-.04),(1.15,.1),(1.5,.0)][::f],.07,'2a1020')
 plaster(b,lambda x,y,h:skin_(x+.9,radians(22)+y/2.5,h),0,0,68,1.);plaster(b,lambda x,y,h:skin_(x+.9,radians(158)+y/2.5,h),0,0,110,1.)
 # a bucket on a string, for the leak
 g.tube([V((2.15,-.2,.75)),V((2.3,-1.4,.75)),V((2.3,-2.3,.75))],.05,5,BRASS[2]);Q=Matrix((X,-Z,Y)).transposed().to_4x4();Q=at(2.3,-4.35,.75)@rot('X',-90)
 bucket(b,g,Q,.8,SEA,FOAM);g.tube([Q@V((.87*cos(radians(a)),0,1.+1.05*sin(radians(a)))) for a in range(0,181,20)],.05,5,BRASS[2])
 return p
# ---- The water
def fall_line(n=30):
 """Middle line of the stream: out of the mouth, then down. Points and how far along each one is."""
 v=9.;d=OUT.copy();top=MOUTH+d*.4;T=sqrt(2*(top.z-POOL)/9.8*1.0)*1.02;P=[]
 for t in np.linspace(0,1,n):q=T*t;P.append(V((top.x+d.x*v*q*.62,top.y+d.y*v*q*.62,top.z+(POOL-.3-top.z)*t*t)))
 s=[0.]
 for a,b in zip(P,P[1:]):s.append(s[-1]+(b-a).length)
 return P,s
def falls(mats):
 P,s=fall_line();n=20;b=Batch(31);side=Z.cross(OUT).normalized();pts=[];uv=[];r=Random(5);ph=[r.uniform(0,6) for _ in range(n)]
 for i,(p,d) in enumerate(zip(P,s)):
  t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();up=side.cross(t).normalized();k=i/(len(P)-1);a_=1.5*S0*(1+.55*k);b_=1.42*S0*(1-.42*k**.6)
  for j in range(n+1):
   a=tau*j/n;w=1+(.03+.10*k)*sin(ph[j%n]+d*.55)+.05*sin(a*5+d*.4);pts.append(p+side*cos(a)*a_*w-up*sin(a)*b_*w);uv.append((j/n*2,d/4))
 F=[];C=[];m=n+1
 for i in range(len(P)-1):
  for j in range(n):
   F.append([i*m+j,i*m+j+1,i*m+m+j+1,i*m+m+j]);C.append(None)
 look={}
 for i,d in enumerate(s):
  for j in range(m):k=i/(len(P)-1);q=.5+.5*sin(j%n*2.4+.5*sin(d*.5+j%n));c=mix('2fa8dc','7fdcf2',q);look[tuple(pts[i*m+j])]=mix(c,'f4feff',min(1,max(0,(q-.5)*1.7)*(.45+.55*k)+max(0,k-.8)*3.2))
 b.add(pts,F,lambda q:look[tuple(q)],True,None,0);b.add([pts[j] for j in range(n)],[list(range(n))],'d8fbff',False,None,0)
 p=Part(31);p.drop=b;o=p.save('Leak • falls 1',mats,0,collection='03');me=o.data;l=me.uv_layers.new(name='Flow').data
 for f in me.polygons:
  for q in f.loop_indices:v=me.loops[q].vertex_index;l[q].uv=uv[v] if v<len(uv) else (0,0)
 # where it lands: foam in lumps, and rings that run out
 p=Part(32);b=p.drop;e=P[-1];r=Random(8)
 for i in range(30):
  a=tau*i/30*2+r.uniform(-.2,.2);k=r.uniform(.4,1.) if i<14 else r.uniform(1.,1.5);x=r.uniform(.45,1.15)*(1.25 if i<14 else .8);M=Matrix.Translation(V((e.x+cos(a)*3.1*k,e.y+sin(a)*3.1*k,POOL-.05)))@rot('Z',r.uniform(0,360))@Matrix.Diagonal((1.15,1,.62+.5*(i<14),1));b.lathe([(x*cos(radians(q)),x*sin(radians(q))) for q in (-15,15,42,66,89)],10,lambda q:mix('a9e8f6','ffffff',min(1,.35+.9*max(0,(q.z)/1.2))),M,True)
 for k0,w in ((5.4,.5),(7.6,.38),(9.8,.26)):
  n=36;pts=[(e.x+(k0+q*w+.25*sin(i*1.3+k0))*cos(tau*i/n),e.y+(k0+q*w+.25*sin(i*1.3+k0))*sin(tau*i/n),POOL+.06) for q in (0,1) for i in range(n)];b.add(pts,[[i,(i+1)%n,n+(i+1)%n,n+i][::-1] for i in range(n)],'d8f6fb',True,None,0,(e.x,e.y,POOL-50))
 for i in range(16):                                                   # drops in the air
  a=r.uniform(0,tau);k=r.uniform(3,5.2);h=r.uniform(.8,4.4);b.lathe([(.01,-.2),(.13,-.1),(.17,.05),(.09,.3),(.01,.48)],7,'9fe4f7',Matrix.Translation(V((e.x+cos(a)*k,e.y+sin(a)*k,POOL+h)))@Matrix.Scale(r.uniform(.9,1.9),4),True)
 return o,p.save('Leak • splash',mats,0,collection='03')
if __name__=='__main__':
 M=fresh('Burst pipe');neck=HEAD@V((0,0,-6.0*S0));p=Part(20)
 a=road(1672,-44);a=V((a.x,a.y,ground(a.x,a.y)+12));c=road(1708,-42);c.z=LEAK+4;d=neck-OUT*4.5;d.z=neck.z+.2
 pipe(p,[a,c,road(J-6,-42)*1.0+Z*(LEAK+1.6-road(J-6,-42).z),d,neck],True,(1,0))
 q=road(J-17,-28);h=ground(q.x,q.y);W=Matrix.Translation(V((q.x,q.y,h)))@Matrix.Rotation(t_-pi/2+.42,4,'Z')    # a sign that arrived too late
 for s in (-1,1):timber(p.cedar,W@V((s*2.7,.2,-1.5)),W@V((s*2.7,.2,5.2)),.36,.36,WOOD[s>0],.05)
 B_=W@at(0,0,4.1)@rot('Y',-3);p.enamel.box((0,0,0),(7.6,.22,2.7),FOAM,B_,.07);K=B_@at(0,-.12,0)@F;flat(p.enamel,rect(3.65,1.2),DEEP,K);letters(p.enamel,'LEAK?',1,FOAM,K@at(0,.55,.02),None,3.7,.014);letters(p.enamel,'WHAT LEAK?',1,GOLD,K@at(0,-.55,.02),None,6.4,.014)
 o=[p.save('Water main 6',M,0,collection='07'),face().save('Water main • broken end',M,0,Matrix.Scale(S0,4),HEAD,collection='07')];falls(M)
 [lighter(q,.35) for q in o];store('burst-pipe.blend')
 M=fresh('Water main')
 for k,pts in MAIN.items():p=Part(40+k);pipe(p,post_points(pts));lighter(p.save('Water main %d'%k,M,0,collection='07'),.35)
 store('water-main.blend')
