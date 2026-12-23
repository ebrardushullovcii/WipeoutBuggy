"""The Open Pipe shortcut: an old water main that somebody cut open lengthways.

  python source/open_pipe.py          writes open-pipe.blend

It follows source/route.py of the race, so run it again when the route has moved. World coordinates, origin at 0.
 Open Pipe • boardwalk   what you drive on. Exactly the plain one's shape, only painted
 Open Pipe • quay        the walls. The plain one's outline
 Open Pipe • bents       hoops and legs, only to look at. 7 m free under every hoop
 Open Pipe • trim        eyes, teeth, signs, shower heads, bolts, words on the floor. Only to look at"""
from common import *
I=1;D=R.cutlen(I);X0_,Y0_,T0=(float(q) for q in R.line(R.cuts[I][0]));G0,G1=52.,D-52.;HOOPS=[float(l) for l in np.arange(70,D-60,17.5)]
def P(l,u,h=0.,z=None):
 """Metres along, metres to the right, height above the floor there (or z itself)."""
 x,y,q=R.short(I,l,u);return V((float(x),float(y),float(q)+h if z is None else z))
def local(l,h=0.):
 """X to the right, Y ahead, Z up. Origin over the middle of the floor."""
 return Matrix.Translation(P(l,0,h))@Matrix.Rotation(T0-pi/2,4,'Z')
O=P(0,0);AHEAD=(P(D,0,0,O.z)-O).normalized();RIGHT=AHEAD.cross(Z)
wide=lambda l:float(R.shortcut_width(I,l));floor_=lambda l:float(R.deck(I,l,0))
# ---- The floor. Same corners as the plain one, each square cut into halves along the road so that paint gets finer. No point leaves its plane
def paint(l,u,w):
 v=abs(u)/w
 if l<44 or l>D-44:                                                    # wooden ramps in and out
  if v>1-.8/w:return CORAL if int(l/2)%2 else FOAM
  if (l+abs(u)*.8)%14<1.6 and abs(u)<5:return GOLD
  return mix(WOOD[int(l*1.0)%3],'f0b682',.35)
 if l<46.5 or l>D-46.5:return BRASS[1 if int(l*2)%2 else 0]
 k=int((l-46.5)/6);f=(l-46.5)%6                                         # sheets of 6 m
 c=mix(PIPE_B,PIPE_A,.5+.5*sin(k*2.1))
 if f<.5:return mix(c,NIGHT,.38)
 if f<1.:return mix(c,'d8fbff',.2)
 if abs(u)<.45 and int(l/3)%2 and l>84:return FOAM
 return c
def floor():
 p=Part(11);n=ceil(D)+1;L_=np.linspace(0,D,n);T=np.linspace(-1,1,17);b=p.enamel;w=p.cedar
 for a,c in zip(L_,L_[1:]):
  wa,wc=wide(a),wide(c);A=[P(a,t*wa) for t in T];C_=[P(c,t*wc) for t in T];m=(a+c)/2
  for i in range(16):
   u=(T[i]+T[i+1])/2;mid=[(A[j]+C_[j])/2 for j in (i,i+1)]
   for q,l in (([A[i],A[i+1],mid[1],mid[0]],a+(c-a)*.25),([mid[0],mid[1],C_[i+1],C_[i]],a+(c-a)*.75)):
    x=u*wide(l);col=paint(l,x,wide(l))
    if 46.5<l<D-46.5:                                                  # soft shade up the sides, and rust that ran down from the seams
     def tone(q,col=rgb(col),l=l):
      d=(q-O);s=d.dot(RIGHT);t_=d.dot(AHEAD);v=min(abs(s)/wide(l),1);k=(l-46.5)%6;r=max(0,sin(s*2.3+int((l-46.5)/6)*5.3)*sin(s*.9+int((l-46.5)/6)*2.1)-.25)*max(0,1-k/4.5);return mix(mix(col,'0d4a58',.6*v**2.2),'b85f3a',min(.75*r,.6))
     col=tone
    (w if (l<44 or l>D-44) else b).add(q,[[0,1,2,3]],col,False,None,.012)
 return p
def shell(l):
 """The outline of a wall, taken over from the race's build.py."""
 w=wide(l);k=float(R.ease(G0,G0+22,l)*R.ease(G1,G1-22,l));base=floor_(l);edge=float(R.deck(I,l,w))
 return [(w-.05,edge-.03),(w+.45+.35*k,edge+.1+1.3*k),(w+.55+.5*k,edge+.15+2.9*k),(w+1.15+.5*k,edge+.1+2.9*k),(w+1.6,edge-.4),(w-.6,base-1.3)]
def walls():
 p=Part(12);LL=np.linspace(G0,G1,44)
 for i,(a,c) in enumerate(zip(LL,LL[1:])):
  S=[a,a+(c-a)*.06,a+(c-a)*.94,c]
  for m,(l0,l1) in enumerate(zip(S,S[1:])):
   # cut points on the straight line between the plain one's corners
   A=[];
   for l in (l0,l1):
    t=(l-a)/(c-a);A.append([(x0+(x1-x0)*t,z0+(z1-z0)*t) for (x0,z0),(x1,z1) in zip(shell(a),shell(c))])
   for k in (-1,1):
    for j in range(5):
     q=[P(l,k*u,0,z) for l,(u,z) in ((l0,A[0][j]),(l1,A[1][j]),(l1,A[1][j+1]),(l0,A[0][j+1]))]
     c0=(mix(PIPE_A,'0f5563',.35),mix(PIPE_B,'56c6c4',.25+.2*(i%2)),BRASS[1],PIPE_A if i%2 else PIPE_B,mix(PIPE_A,NIGHT,.35))[j];col=mix(c0,NIGHT,.35) if m!=1 and j!=2 else BRASS[2] if m!=1 else c0
     (p.brass if j==2 else p.enamel).add(q if k>0 else q[::-1],[[0,1,2,3]],col,False,None,.02)
 for l,s in ((G0,1),(G1,-1)):                                          # the plain walls are open at both ends
  for k in (-1,1):
   q=[P(l,k*u,0,z) for u,z in shell(l)];p.enamel.add(q if k*s<0 else q[::-1],[list(range(6))],DEEP,False,None,0)
 return p
def hoop_path(l,r=8.,n=24,a0=0,a1=180):return [P(l,r*cos(radians(a0+(a1-a0)*k/n)),0,floor_(l)+1.8+6.8*sin(radians(a0+(a1-a0)*k/n))) for k in range(n+1)]
def bents():
 p=Part(13)
 for i,l in enumerate(HOOPS):
  c=[CORAL,CORAL2] if i in (0,) else [PIPE_A,PIPE_B] if i%2==0 else [BRASS[0],BRASS[0],BRASS[1]]
  (p.enamel if i%2==0 else p.brass).tube(hoop_path(l,8.,20,20,160),.62 if i==0 else .42,10,c)
  M=local(l)
  for a in (28,60,120,152):
   q=hoop_path(l,8.,2,a-1.7,a+1.7);p.brass.tube(q,.84 if i==0 else .6,10,BRASS[1])
  s_=shell(l);u,z=(s_[2][0]+s_[3][0])/2-.1,s_[2][1]-floor_(l)
  for s in (-1,1):p.brass.box((s*u,0,z+.12),(1.9,1.7,.42),BRASS[2],M,.08);p.brass.box((s*(u-.05),0,z+.5),(1.5,1.3,.5),BRASS[0],M,.12);[p.brass.lathe([(.15,0),(.15,.1),(.08,.15)],6,BRASS[1],M@at(s*u+e,f_,z+.32),False,(False,True)) for e in (-.75,.75) for f_ in (-.65,.65)]
 for k in range(9):                                                    # legs, down to the ground under them
  l=30+k*(D-60)/8
  if not G0<l<G1:continue
  M=local(l);z=floor_(l);p.cedar.box((0,0,-1.75),(13.6,1.,.8),DARK,M,.09)
  for s in (-1,1):
   e=P(l,s*6.6);g=ground(e.x,e.y)-z-1.6
   if g<-2.6:
    timber(p.cedar,M@V((s*5.2,0,-2.)),M@V((s*6.6,0,g)),.75,.75,WOOD[k%3],.08);p.stone.box((s*6.55,0,max(g+1.7,-60)),(1.5,1.5,1.),ROCK[0],M,.14)
    if g<-6:timber(p.cedar,M@V((s*5.3,.42,-2.6)),M@V((-s*6.3,.42,g+3)),.42,.3,WOOD[(k+1)%3],.05)
  for s in (-1,1):timber(p.cedar,M@V((s*6.,0,-2.)),M@V((s*(wide(l)+1.),0,-.35)),.5,.5,WOOD[(k+2)%3],.05)
 return p
def words(b,l,text,width,col,length=5.):
 """Large flat words on the floor, stretched so that a driver can read them. They follow the round floor."""
 cap=[1.]
 def f(q):return P(l+q.y*cap[0],q.x,.035)
 h=letters(Batch(1),text,1,col,Matrix(),None,width);cap[0]=length/h;letters(b,text,1,col,Matrix(),f,width,.014)
def board(b,M,w,h,lines,back=DEEP):
 """A sign that faces the cars that arrive. lines: (text, colour, width, height above the middle)."""
 b.box((0,0,0),(w,.22,h),FOAM,M,.07);K=M@at(0,-.115,0)@F;flat(b,rect(w/2-.13,h/2-.13),back,K)
 for t,c,k,y in lines:letters(b,t,1,c,K@at(0,y,.02),None,k,.013)
def shower(p,M,drop=False):
 """A shower head that hangs down from a hoop. Dry since 1911."""
 g=p.brass;g.tube([M@V((0,0,.1)),M@V((0,0,-.55))],.14,8,BRASS[2]);g.lathe([(.62,-.95),(.62,-.86),(.42,-.68),(.16,-.5)],14,[BRASS[1],BRASS[1],BRASS[0]],M,False,(False,False));p.enamel.lathe([(.01,-.93),(.6,-.93)],14,SOOT,M@rot('X',0),False,(False,False))
 p.enamel.add([M@V((.5*cos(tau*i/12),.5*sin(tau*i/12),-.955)) for i in range(12)],[list(range(12))[::-1]],INSIDE,False,None,0)
 if drop:p.drop.lathe([(.01,-1.95),(.17,-1.88),(.26,-1.68),(.2,-1.42),(.08,-1.15),(.01,-.98)],10,'58c4ea',M,True)
def trim():
 p=Part(14);b=p.enamel;g=p.brass
 # the mouth: the first hoop is its upper lip
 l=HOOPS[0];M=local(l);top=8.6;SK=CORAL
 for s in (-1,1):
  E_=M@at(s*2.35,-.35,top+1.45)@rot('X',90)@rot('Y',-s*3);eye(p,E_,1.62,(-s*6,-17),22,CORAL2,'2aa6a8',100.,None,s*7,True)
  b.lathe([(1.05,-.35),(.95,.6)],12,[CORAL],M@at(s*2.3,-.05,top+.1),True)
  q=[M@V((s*x,-.95+.12*abs(x-2.3),top+z)) for x,z in ((.95,2.95),(1.7,3.3),(2.6,3.38),(3.6,3.02))];b.tube(q,[.2,.27,.26,.14],8,mix(CORAL,NIGHT,.62),None,True)
 b.lathe([(1.0,-1.3),(1.18,-.6),(1.0,.35)],14,[CORAL,CORAL2],M@at(0,.15,top+.6)@rot('X',90)@at(0,0,-.1),True)
 N=M@at(0,-.95,top+.62)@rot('X',90);g.lathe([(.34,-.2),(.34,.25)],10,BRASS[2],N);wheel(p,N@at(0,0,.35),.62,.17,GOLD,5)
 for k in range(9):                                                    # teeth, well above every car
  a=90+(k-4)*11;r=7.35;x=r*cos(radians(a));z=1.8+(6.8-.65)*sin(radians(a));h=.95 if k in(4,) else .85;Q=M@at(x,0,z)@rot('Y',-(a-90));b.box((0,0,-.36),(1.12,.34,h),'fff6e6',Q,.09)
 # the rest of the visit
 M=local(HOOPS[1]);board(b,M@at(0,-.1,7.35),7.4,1.75,[('SAY AAAH',FOAM,6.5,0)],CORAL)
 for s in (-1,1):g.tube([M@V((s*2.6,0,7.9)),M@V((s*2.6,0,8.45))],.09,6,BRASS[2])
 for i,l in enumerate(HOOPS[2:-1],2):
  M=local(l)
  for a in ((62,90,118) if i!=3 else (46,134)):shower(p,M@at(8*cos(radians(a)),0,1.8+6.8*sin(radians(a))-.3),drop=(i==len(HOOPS)-3 and a==90))
 if len(HOOPS)>3:
  M=local(HOOPS[3]);board(b,M@at(0,-.1,7.25),8.2,1.95,[('CAR WASH',FOAM,6.2,.4),('BRING YOUR OWN WATER',GOLD,7.2,-.52)])
  for s in (-1,1):g.tube([M@V((s*2.9,0,7.9)),M@V((s*2.9,0,8.45))],.09,6,BRASS[2])
 M=local(HOOPS[-1]);board(b,M@at(0,-.1,7.35),8.,1.75,[('PLEASE RINSE',FOAM,6.9,0)],CORAL)
 for s in (-1,1):g.tube([M@V((s*2.9,0,7.9)),M@V((s*2.9,0,8.45))],.09,6,BRASS[2])
 for l,t,w in ((94,'WATER',7.6),(111.5,'COMING',8.),(129,'SOON',6.6),(144,'SINCE 1911',8.4)):
  if l<D-50:words(b,l,t,w,FOAM,5.4)
 # its tongue, all the way out
 cols=lambda u,v:'a83a48' if abs(u)<.16 else mix('d9605c','ef7d78',.5+.5*(1-abs(u)))
 half=lambda v:2.7*(sqrt(max(0,1-((v-79.5)/4.5)**2)) if v>79.5 else sqrt(max(0,1-((60-v)/1.5)**2)) if v<60 else 1)
 for a,c in ((58.5,71.5),(71.5,84)):sheetof(b,lambda u,v:P(v,u*half(v),.03+.05*(1-u*u)),[-1,-.7,-.4,-.16,0,.16,.4,.7,1],(list(np.linspace(58.5,60,7))+list(np.linspace(61,71.5,8)) if a<60 else list(np.linspace(71.5,79.5,6))+list(np.linspace(80.2,84,9))),cols,True)
 # bolts along the rim, ribs outside, sand that blew in
 for l in np.arange(G0+3,G1-2,3.5):
  s_=shell(l)
  for k in (-1,1):
   u=(s_[2][0]+s_[3][0])/2;Q=Matrix.Translation(P(l,k*u,0,(s_[2][1]+s_[3][1])/2));g.lathe([(.17,-.03),(.17,.08),(.09,.13)],6,[BRASS[2],BRASS[0]],Q,False,(False,True))
 for l in np.arange(G0+5,G1-3,7.):
  s_=shell(l)
  for k in (-1,1):
   q=[P(l,k*(u+.1),0,z) for u,z in (s_[3],s_[4])]+[P(l,k*(s_[5][0]+.2),0,s_[5][1]-.1)];g.tube(q,.2,6,BRASS[0])
 for l,k,r in ((60,1,1.5),(88,-1,1.3),(121,1,1.7),(152,-1,1.4)):
  if G0<l<G1:
   w=wide(l);us=np.linspace(w-2.7,w-.25,7);vs=np.linspace(-3.6*r,3.6*r,9)
   hh=lambda u,v:.02+.42*max(0,1-(v/(3.6*r))**2)*((u-(w-2.7))/2.45)
   sheetof(b,lambda u,v:P(l+v,k*(w-.25-(w-.25-u)*sqrt(max(0,1-(v/(3.6*r))**2)))*wide(l+v)/w,hh(u,v)),list(us) if k>0 else list(us[::-1]),vs,lambda u,v:mix(SAND2,SAND,.35+.65*(hh(u,v)/.45)),True)
 # a towel and a lifebuoy, because one never knows
 l=HOOPS[1]+6;s_=shell(l);Q=Matrix.Translation(P(l,-(s_[2][0]+.3),0,s_[2][1]))@Matrix.Rotation(T0-pi/2,4,'Z')
 for j in range(8):b.box((.0,(j-3.5)*.32,.09),(.95,.32,.1),RED if j%2 else FOAM,Q,.02);b.box((.5,(j-3.5)*.32,-.62),(.1,.32,1.4),RED if j%2 else FOAM,Q@rot('Y',6),.02)
 return p
if __name__=='__main__':
 M=fresh('Open Pipe')
 o=[floor().save('Open Pipe • boardwalk',M,1,collection='02'),walls().save('Open Pipe • quay',M,1,collection='07'),bents().save('Open Pipe • bents',M,0,collection='07'),trim().save('Open Pipe • trim',M,0,collection='07')]
 [lighter(q,.4) for q in o[2:]];store('open-pipe.blend')
