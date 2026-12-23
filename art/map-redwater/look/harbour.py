"""Everything a harbour needs, except water: the giant tap called The Drip, a pier into the dunes, boats, buckets and signs."""
from brush import *
from town import SEA,SEA2,DEEP,FOAM,WOOD,NIGHT,ring
BRASS=['d9973a','f3bd55','b8742c'];RED='e0553c';GOLD='ffc14d'
def arc(c,r,a0,a1,n):return [(0,c[0]+r*cos(radians(a0+(a1-a0)*i/n)),c[1]+r*sin(radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def drip():
 """A brass tap as tall as a lighthouse. Origin at its foot; the spout hangs 15 m out along -Y, 13 m up."""
 b=Batch(2);r=1.75
 b.lathe([(3.6,-3),(3.6,.5),(3.35,.95),(3.1,1.)],20,['8b3036','c9583a','e98a50'],None,False)
 b.lathe([(3.1,.95),(3.1,1.5),(2.95,1.65)],20,[BRASS[0],BRASS[1]],None,False)
 for i in range(10):t=tau*i/10;b.lathe([(.27,1.6),(.27,1.95),(.18,2.03)],6,BRASS[2],at(2.55*cos(t),2.55*sin(t)),False)
 path=[(0,0,1.),(0,0,4.),(0,0,8.),(0,0,12.5)]+arc((-7.5,15.5),7.5,0,180,16)+[(0,-15,14.3)]
 b.tube(path,r,18,[BRASS[0]]*30)
 for z,q in ((4.2,2.15),(12.2,2.1)):b.lathe([(r,z-.55),(q,z-.4),(q+.08,z),(q,z+.4),(r,z+.55)],18,[BRASS[1]])
 for a in (52,128):                                                    # joints round the bend
  p=arc((-7.5,15.5),7.5,a-3,a+3,2);b.tube(p,[2.02,2.1,2.02],18,BRASS[1])
 S=at(0,-15,0);b.lathe([(1.95,13.0),(2.3,13.1),(2.35,13.6),(2.05,14.1),(1.78,14.5)],18,[BRASS[1],BRASS[1],BRASS[0]],S);b.lathe([(1.95,13.),(1.6,13.05),(1.5,14.)],18,['5b2f22'],S,True,(False,True))
 # the valve and its wheel, facing the town and the dunes
 b.lathe([(2.25,6.4),(2.45,6.9),(2.55,8.),(2.45,9.1),(2.25,9.6)],18,[BRASS[0],BRASS[1],BRASS[1],BRASS[0]])
 M=at(0,0,8.)@rot('Z',0)@rot('X',90);b.lathe([(1.3,1.5),(1.3,3.3),(1.55,3.4),(1.55,3.9),(.7,4.),(.7,5.2)],14,[BRASS[0],BRASS[1],BRASS[1],BRASS[2],BRASS[2]],M,False)
 W=M@at(0,0,5.2);n=30;ringp=[(3.3*cos(tau*i/n),3.3*sin(tau*i/n)) for i in range(n+1)];b.tube([(x,y,0) for x,y in ringp],.42,8,[RED]*n,W,True,False)
 for i in range(5):t=tau*i/5+.3;b.tube([(.6*cos(t),.6*sin(t),0),(3.1*cos(t),3.1*sin(t),0)],.27,7,mix(RED,'5b2233',.15),W)
 b.lathe([(1.15,-.45),(1.2,.35),(.9,.62)],14,[RED,mix(RED,'ffffff',.2)],W,False);b.lathe([(.8,.6),(.78,.72)],14,FOAM,W,False)
 b.text('H2O?',.62,DEEP,W@at(0,0,.74)@rot('Z',0),.05)
 b.shade(-1,6,.72);return b
def drop():
 """One fat drop. It has been about to fall since 1911."""
 b=Batch(3);prof=[(0,0),(.75,.12),(1.35,.5),(1.68,1.1),(1.7,1.75),(1.42,2.5),(.95,3.3),(.55,4.),(.28,4.6),(.16,5.1)]
 b.lathe(prof,20,lambda p:mix(mix('1a78c8','35c3e6',min(max((p.z-.3)/2.4,0),1)),'d8fbff',max(0,min(1,1.25-((p.x+.75)**2+(p.y+1.2)**2*.8+(p.z-1.9)**2*.9)*1.6))));return b
def bucket(b,x,y,z,s,c,tilt=0,full=False):
 M=at(x,y,z)@rot('X',tilt);b.lathe([(.32*s,0),(.45*s,.78*s),(.5*s,.8*s),(.5*s,.88*s)],12,[c,mix(c,'ffffff',.3),mix(c,'ffffff',.3)],M,False,(True,False))
 b.lathe([(.5*s,.88*s),(.43*s,.8*s),(.29*s,.06*s),(.01,.05*s)],12,[mix(c,'ffffff',.2),mix(c,'3a1a2a',.4),mix(c,'3a1a2a',.6)],M,False,(False,False))
 t=[(.5*s*cos(radians(a)),.12*s*sin(radians(a)),.8*s-.42*s*sin(radians(a))) for a in range(0,181,20)];b.tube(t,.03*s,5,'e9d9bd',M,True,False)
COLS=[SEA,RED,GOLD,FOAM]
def pail(k):b=Batch(4+k);bucket(b,0,0,0,1.5,COLS[k]);return b
def tub():
 """The biggest optimist brought a bathtub."""
 b=Batch(4)
 M=at(0,0);n=22
 P=lambda k,z:[(1.75*k*cos(tau*i/n),.95*k*sin(tau*i/n),z) for i in range(n)]
 rows=P(.66,.28)+P(.92,.8)+P(1.,1.15)+P(1.09,1.2)+P(1.09,1.28)+P(.95,1.27)+P(.84,.8)+P(.55,.42);F=[];C=[]
 for m in range(7):
  for i in range(n):j=(i+1)%n;F.append([m*n+i,m*n+j,m*n+n+j,m*n+n+i]);C.append((FOAM,FOAM,'ffffff','ffffff','ffffff','e6d8c0','cdbfae')[m])
 F+=[list(range(n))[::-1],list(range(7*n,8*n))];C+=[FOAM,'cdbfae'];b.add(rows,F,C,True,M)
 for x in (-1.,1.):
  for y in (-.45,.45):b.lathe([(.16,0),(.1,.16),(.14,.4)],7,BRASS[1],M@at(x,y))
 return b
def pier(posts=False,L=34.,W=8.,drop_=.9,kick=1.1):
 """Planks along +X, 8 m wide, top at 0 where it starts. It dips a little and lifts at the end, for a launch out over the dunes."""
 b=Batch(7);n=int(L/.6);z=lambda x:-drop_*min(x/(L-8.),1)+kick*max(0,(x-(L-8.))/8.)**2 if x>0 else 0.
 for i in range(0 if posts else n):
  x=(i+.5)*L/n;a=atan2(z(x+.2)-z(x-.2),.4);off=(.0,.12,-.1,.05,-.14)[i%5];M=at(x,off,z(x)-.15)@Matrix.Rotation(-a,4,'Y');b.box((0,0,0),(L/n*1.0,W,.3),mix(WOOD[(i*7)%3],FOAM if i>n-5 and i%2 else WOOD[(i*7)%3],.75),M,.035)
 xs=[L*i/12 for i in range(13)]
 for y in ((-W/2+.55,W/2-.55) if posts else ()):b.tube([(x,y,z(x)-.52) for x in xs],.24,6,mix(WOOD[2],'5b2233',.25),None,False)
 for x in (9.,17.,25.,L-.8) if posts else ():
  for y in (-W/2+.5,W/2-.5):
   b.tube([(x,y*1.05,-14),(x,y,z(x)-.35)],.33,9,WOOD[(int(x)+int(y>0))%3]);b.lathe([(.4,-.0),(.42,.55)],9,FOAM,at(x,y*1.02,z(x)-3.2));b.lathe([(.4,-.0),(.42,.5)],9,SEA,at(x,y*1.02,z(x)-3.75))
  b.box((x,0,z(x)-.75),(.34,W-.6,.34),mix(WOOD[2],'5b2233',.2),None,.04)
  if x<26:b.tube([(x,-W/2+.6,z(x)-1),(x,W/2-.6,z(x)-4.4)],.13,6,WOOD[1])
 return b
def rowboat(k):
 """Clinker rowing boat, 4.6 m long, keel on the sand, bow along +X."""
 b=Batch(k+20);hull,rim,inside=[(RED,FOAM,'f0b46a'),(SEA,GOLD,'f0c890'),(GOLD,SEA,'f3d3a0')][k];st=[-1,-.86,-.55,-.2,.15,.5,.8,1.]
 half=lambda t:.93*(1-abs(max(t,-.72 if t<0 else t))**2.5)**.7 if t>0 else .93*(1-.32*abs(t)**2.2);keel=lambda t:.42*max(t,0)**3;top=lambda t:.92+.38*max(t,0)**2+.12*max(-t,0)**2
 def sec(t,k_=1.,lift=0.):
  w,z0,z1=half(t)*k_,keel(t)+lift,top(t);return [(2.3*t,y*w,z0+(z1-z0)*q) for y,q in ((-1,1),(-.93,.62),(-.74,.28),(-.36,.05),(0,0),(.36,.05),(.74,.28),(.93,.62),(1,1))]
 A=[sec(t) for t in st];B=[[(x+.07*(t<-.9),y,z) for x,y,z in sec(t,.9,.1)] for t in st];m=9;P=[p for q in A for p in q];F=[[i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j][::-1] for i in range(len(st)-1) for j in range(m-1)]
 bands=[mix(hull,'ffffff',.12),hull,mix(hull,'3a1a2a',.12),FOAM,FOAM,mix(hull,'3a1a2a',.12),hull,mix(hull,'ffffff',.12)];b.add(P,F,[bands[j] for i in range(len(st)-1) for j in range(m-1)],False,None,.02,(0,0,.9))
 Q=[p for q in B for p in q];b.add(Q,F,[mix(inside,'8b4a3a',.25*(j%2)) for i in range(len(st)-1) for j in range(m-1)],False)
 b.add(A[0],[list(range(m))],hull,False,None,0,(9,0,.5));b.add(B[0],[list(range(m))],inside,False,None,0,(-9,0,.5))
 for s in (0,m-1):b.tube([V(q[s])+V((0,0,.03)) for q in A],.07,6,rim)
 b.tube([A[0][0],A[0][-1]],.07,6,rim)
 for x in (-1.25,.15):b.box((x,0,.66),(.36,1.62,.08),WOOD[1],None,.02)
 for y in (-.3,.34):b.tube([(-1.6,y,.76),(1.35,y*1.25,.8)],.045,6,'f3d3a0');b.box((1.62,y*1.25,.8),(.75,.24,.05),rim,None,.02)
 b.shade(0,.7,.8);return b
def trawler():
 """HOPE, a fishing boat that ran out of sea. 11 m long, bow along +X, set it on a dune with a list."""
 b=Batch(31);st=[-1,-.8,-.5,-.15,.2,.5,.75,.92,1.];hw=lambda t:2.05*(1-max(t,0)**2.7)**.62*(1-.18*max(-t,0)**2);top=lambda t:2.35+1.35*max(t,0)**2.2+.35*max(-t,0)**2;kl=lambda t:.75*max(t,0)**2.6
 def sec(t,s=1.):
  w=hw(t)*s;z0,z1=kl(t),top(t);return [(5.5*t+(.5*max(t,0)**2)*q,y*w,z0+(z1-z0)*q) for y,q in ((-1,1),(-1,.82),(-.93,.55),(-.7,.24),(-.12,0),(.12,0),(.7,.24),(.93,.55),(1,.82),(1,1))]
 A=[sec(t) for t in st];m=10;P=[p for q in A for p in q];ban=[FOAM,DEEP,SEA,RED,RED,RED,SEA,DEEP,FOAM];n=len(st)
 b.add(P,[[i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j] for i in range(n-1) for j in range(m-1)],[ban[j] for i in range(n-1) for j in range(m-1)],False,None,.02,(0,0,1.8));b.add(A[0],[list(range(m))],SEA,False,None,0,(9,0,1))
 dk=[(5.45*t,y*hw(t)*.93,top(t)-.5) for t in st for y in (-1,1)];b.add(dk,[[2*i,2*i+2,2*i+3,2*i+1] for i in range(n-1)],[WOOD[i%3] for i in range(n-1)],False)
 for s in (-1,1):q=[(5.45*t,s*hw(t)*.93,top(t)-.5) for t in st];g=[(5.5*t+.5*max(t,0)**2,s*hw(t),top(t)) for t in st];b.add(q+g,[[i,i+1,n+i+1,n+i][::s] for i in range(n-1)],'f0dcb8',False);b.tube([V(p)+V((0,0,.05)) for p in g],.13,6,GOLD)
 b.tube([A[0][0],A[0][-1]],.13,6,GOLD);b.box((-1.9,0,3.1),(3.,2.5,2.4),FOAM,None,.12);b.box((-1.8,0,4.45),(3.7,3.1,.3),RED,None,.1);b.box((-1.9,0,2.35),(3.04,2.54,.35),SEA,None,.03)
 for y in (-1.27,1.27):
  for x in (-2.6,-1.4):b.lathe([(.42,0),(.42,.06)],14,NIGHT,at(x,y,3.4)@rot('X',90 if y<0 else -90),False);ring(b,(0,0,.05),.45,.09,at(x,y,3.4)@rot('X',90 if y<0 else -90),(GOLD,GOLD))
 b.box((-.38,0,3.55),(.06,1.9,.85),NIGHT,None,.02);b.lathe([(.36,0),(.36,1.1),(.44,1.15),(.44,1.4)],12,[SEA,FOAM,FOAM],at(-2.7,0,4.6),False)
 b.tube([(1.1,0,1.9),(1.1,0,8.2)],[.16,.1],8,WOOD[1]);b.tube([(1.1,0,3.),(4.6,0,5.6)],.09,7,WOOD[1]);b.tube([(1.1,0,8.),(5.9,0,3.85)],.03,4,'f0dcb8');b.tube([(1.1,0,8.),(-5.3,0,2.9)],.03,4,'f0dcb8')
 for i in range(9):t=(i+.6)/10;p=V((1.1,0,8)).lerp(V((5.9,0,3.85)),t);b.add([p+V((-.16,0,0)),p+V((.2,0,-.14)),p+V((-.05,0,-.6))]+[p+V((-.16,.02,0)),p+V((.2,.02,-.14)),p+V((-.05,.02,-.6))],[[0,2,1],[3,4,5]],[RED,FOAM,SEA,GOLD][i%4],False)
 for s in (-1,1):b.text('HOPE',.62,NIGHT,at(3.05,s*1.88,2.55)@rot('Z',(0 if s<0 else 180)+s*-12)@rot('X',90-4),.05)
 ring(b,(0,0,0),.42,.1,at(-3.45,0,3.3)@rot('Z',90)@rot('X',90)@rot('Y',180));b.shade(0,1.5,.78);return b
def post(b,x,y,h,c=WOOD[1],r=.13):b.lathe([(r*1.1,-.8),(r,h),(r*.5,h+.12)],8,[c,FOAM],at(x,y))
def sign(kind):
 b=Batch(40);F=rot('X',90)
 if kind=='gate':                                                      # over the street, wide enough for a jump
  for y in (-5.3,5.3):
   b.tube([(0,y,-1.5),(0,y,8.2)],[.42,.34],9,WOOD[1]);b.lathe([(.5,0),(.5,.7)],10,FOAM,at(0,y,2.));b.lathe([(.5,0),(.5,.7)],10,SEA,at(0,y,2.7));b.lathe([(.0,.9),(.45,.55),(.5,.1),(.3,0)][::-1],10,GOLD,at(0,y,8.2))
  b.box((0,0,7.5),(.35,11.6,.35),WOOD[2],None,.05);b.box((0,0,8.4),(.3,9.7,1.75),SEA,None,.1);b.box((0,0,8.4),(.24,10.05,2.05),FOAM,None,.1)
  for s in (-1,1):b.text('REDWATER HARBOUR',.76,FOAM,at(s*.17,0,8.55)@rot('Z',90*s)@F,.06);b.text('sea level: soon',.5,GOLD,at(s*.17,0,7.86)@rot('Z',90*s)@F,.05)
 elif kind=='diving':
  for x in (-1.1,1.1):post(b,x,.2,2.9)
  b.box((0,0,2.5),(3.5,.14,1.75),FOAM,None,.05);b.box((0,-.02,2.5),(3.2,.14,1.45),RED,None,.03);b.text('NO DIVING',.55,FOAM,at(0,-.1,2.82)@F,.04);b.text('(sand)',.42,FOAM,at(0,-.1,2.22)@F,.04)
 elif kind=='tide':
  post(b,0,0,4.6,FOAM,.2)
  for i in range(8):b.lathe([(.225,0),(.225,.28)],8,RED if i%2 else FOAM,at(0,0,.2+.5*i),False)
  for z,w,t,c,s in ((4.2,2.5,'HIGH TIDE',SEA,1),(3.35,2.3,'LOW TIDE',GOLD,1),(2.5,2.9,'NO TIDE  <',RED,1)):b.box((s*w*.42,-.24,z),(w,.12,.62),c,None,.04);b.text(t,.38,FOAM if c!=GOLD else NIGHT,at(s*w*.42,-.31,z)@F,.03)
 elif kind=='drop':
  for x in (-1.5,1.5):post(b,x,.2,3.1)
  b.box((0,0,2.7),(4.5,.16,2.1),FOAM,None,.05);b.box((0,-.02,2.7),(4.2,.16,1.8),DEEP,None,.03);b.text('NEXT DROP',.6,FOAM,at(0,-.11,3.1)@F,.04);b.text('TOMORROW',.62,GOLD,at(0,-.11,2.3)@F,.04)
 elif kind=='hire':
  b.box((0,0,0),(5.2,.16,1.25),SEA,None,.05);b.text('BOAT HIRE',.78,FOAM,at(0,-.09,.02)@F,.05)
 elif kind=='ice':
  b.box((0,0,0),(5.6,.16,1.25),GOLD,None,.05);b.text('SURF SCHOOL',.68,'b0402c',at(0,-.09,.02)@F,.05)
 b.shade(-.5,1.2,.8);return b
def lifeguard():
 """Watches the dunes. So far nobody has drowned."""
 b=Batch(50)
 for x in (-1,1):
  for y in (-1,1):b.tube([(x*1.35,y*1.2,-.6),(x*.85,y*.8,3.1)],.13,7,FOAM)
 for z in (.7,1.5,2.3):k=1.35-.5*(z+.6)/3.7;b.box((0,-1.2*k/1.35-.05,z),(2.1*k,.1,.16),RED,None,.02)
 b.box((0,0,3.15),(2.3,2.1,.18),WOOD[1],None,.03);b.box((0,.1,3.7),(1.3,1.1,.16),RED,None,.04);b.box((0,.68,4.35),(1.3,.14,1.3),RED,None,.04)
 for x in (-.72,.72):b.box((x,.1,4.),(.12,1.1,.12),FOAM,None,.02);b.box((x,-.35,3.6),(.12,.12,.8),FOAM,None,.02)
 b.tube([(1.02,.95,3.1),(1.02,.95,6.6)],.07,7,WOOD[0]);umbrella(b,at(1.02,.95,6.5)@rot('X',10),2.1);ring(b,(0,0,0),.52,.13,at(0,-1.0,2.6)@rot('X',84));return b
def umbrella(b,M,r,cols=(RED,FOAM)):
 n=16;A=[(0,0,.62)]+[(r*.55*cos(tau*i/n),r*.55*sin(tau*i/n),.42) for i in range(n)]+[(r*cos(tau*i/n),r*sin(tau*i/n),-.05-.07*(i%2)) for i in range(n)];F=[];C=[]
 for i in range(n):j=(i+1)%n;c=cols[(i//2)%2];F+=[[0,1+i,1+j],[1+i,1+n+i,1+n+j,1+j]];C+=[mix(c,'ffffff',.12),c]
 b.add(A,F,C,False,M);b.add([(x,y,z-.03) for x,y,z in A],[f[::-1] for f in F],[mix(c,'5b2233',.35) for c in C],False,M);b.lathe([(.1,.55),(.12,.7),(.0,.85)],7,GOLD,M)
def beach():
 """Two deck chairs, a parasol, a cool box: the best view of the sea, once it arrives."""
 b=Batch(60);b.tube([(0,0,-.6),(.12,0,3.0)],.08,7,FOAM);umbrella(b,at(.12,0,2.85)@rot('Y',8),2.5,(SEA,FOAM))
 for x,t,c in ((-1.5,8,RED),(1.6,-12,GOLD)):
  M=at(x,-.5)@rot('Z',t);S=[(0,-1.05,.42),(0,-.5,.3),(0,.05,.33),(0,.5,.72),(0,.95,1.3)]
  for i in range(4):
   a,d=V(S[i]),V(S[i+1])
   for q in range(4):u,v=-.42+.21*q,-.21+.21*q;col=c if q%2 else FOAM;P=[(u,a.y,a.z),(v,a.y,a.z),(v,d.y,d.z),(u,d.y,d.z)];b.add(P,[[0,1,2,3]],col,False,M);b.add([(i_,j_,k_-.03) for i_,j_,k_ in P],[[3,2,1,0]],mix(col,'5b2233',.3),False,M)
  for s in (-.47,.47):b.tube([(s,-1.1,.43),(s,.7,.0)],.045,6,WOOD[1],M);b.tube([(s,-.75,.0),(s,1.,1.36)],.045,6,WOOD[1],M)
 b.box((0,-1.1,.27),(.85,.5,.5),SEA,None,.06);b.box((0,-1.1,.58),(.9,.55,.14),FOAM,None,.05);return b
def barrels():
 b=Batch(70)
 for x,y,z,s,M in ((0,0,0,1,None),(1.35,.25,0,.95,None),(.62,1.25,0,1.05,None),(.62,.45,1.5,.9,None)):
  T=at(x,y,z);b.lathe([(.5*s,0),(.6*s,.35*s),(.66*s,.75*s),(.6*s,1.15*s),(.5*s,1.5*s)],14,[WOOD[0],WOOD[1],WOOD[1],WOOD[0]],T,False)
  for q in (.32,1.12):b.lathe([(.62*s,q*s),(.63*s,(q+.12)*s)],14,SEA if z else '6d5560',T,False)
 b.text('RAIN',.42,FOAM,at(.02,-.66,.75)@rot('X',90),.04);b.shade(0,1,.8);return b
def make(paint,wood,brass,wet):
 out={}
 def add(n,b,m):out[n]=b.save(n,m)
 add('The Drip',drip(),brass);add('The Drip • drop',drop(),wet);add('Bathtub',tub(),paint);[add('Drum bucket %d'%k,pail(k),paint) for k in range(4)];add('Harbour pier',pier(),wood);add('Pier posts',pier(True),wood);add('Fishing boat Hope',trawler(),paint)
 for k in range(3):add('Rowing boat %d'%k,rowboat(k),paint)
 for k,n in (('gate','Harbour gate'),('diving','Sign • no diving'),('tide','Sign • tide'),('drop','Sign • next drop'),('hire','Sign • boat hire'),('ice','Sign • surf school')):add(n,sign(k),paint)
 add('Lifeguard chair',lifeguard(),paint);add('Deck chairs',beach(),paint);add('Rain barrels',barrels(),wood);return out
