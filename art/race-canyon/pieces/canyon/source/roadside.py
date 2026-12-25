"""What stands along the canyon road: ramps, the walls under them, flags, boards, and the Pool Roofs deck.

  python source/roadside.py          writes roadside.blend

It follows the race's route, so run it again when that has moved. World coordinates, unless it says otherwise.
 Kick 1 to 3 • deck       the ramps you drive on. Exactly the plain ones' shape, painted as planks
 Pool Roofs • boardwalk   the shortcut over the roofs. Exactly the plain one's shape, painted finer
 Kick • trim              arrows and edges on the ramps, 3 cm high
 Timber face 0 to 2       piles, beams and a sign in the gaps
 Pool Roofs • bents       legs and beams under the deck
 Pool Roofs • trim        its edges and underside, lanes, ladders
 Sail 0                   the flag at the jumps. Origin at its foot, one mesh for all
 Course sign              LEAP, LONG WAY DOWN, LEAK AHEAD, LAST JUMP. Origin at the foot
Only the ramps and the deck stop a car."""
from common import *
from open_pipe import board
PLANK=['e0a468','d4935a','c98450','deaa74']
yaw=lambda p:heading(p)-pi/2
# ---- Ramps
def kick(i):
 p=Part(71+i);b=p.cedar;q=R.J[i];rows=np.linspace(q-20,q,41);U=np.linspace(-15,15,31);r=Random(5+i);z=lambda a,u:V((*[float(k) for k in R.cross(a,u)[:2]],float(R.ramp_z(i,a,u))))
 for j,(a0,a1) in enumerate(zip(rows,rows[1:])):
  seams=sorted(r.sample(range(5,26),2));tone=[mix(r.choice(PLANK),'f3b36e' if i<2 else 'cfa142',r.uniform(0,.3)) for _ in range(3)]
  for n,(u0,u1) in enumerate(zip(U,U[1:])):b.add([z(a0,u0),z(a0,u1),z(a1,u1),z(a1,u0)],[[0,1,2,3]],tone[sum(n>=s for s in seams)] if abs((u0+u1)/2)<14 else CORAL if j//4%2 else FOAM,False,None,.03)
 return p
def kick_trim():
 p=Part(75);b=p.enamel
 for i in range(3):
  q=R.J[i];z=lambda a,u,h=.03:V((*[float(k) for k in R.cross(a,u)[:2]],float(R.ramp_z(i,a,u))+h))
  for k,a in enumerate((q-18.2,q-12.2,q-6.2)):                         # three arrows that get bigger towards the edge
   w=6.+1.5*k;t=2.5
   for s in (-1,1):
    us=np.linspace(0,w,11);nose=lambda u:a+3.6-abs(u)*.5
    sheetof(b,lambda u,v:z(nose(u)+v*t-(.0),s*u),list(us) if s>0 else list(us[::-1]),[0,.12,.88,1],lambda u,v:'fff0cf' if v<.1 or v>.9 else 'ffb52e')
  for j in range(20):                                                  # dark joints between the planks, and nails
   a=q-20+j*1.;us=np.linspace(-14,14,29);sheetof(b,lambda u,v:z(a+v,u,.014),us,[-.035,.035],lambda u,v:'7a4a2c')
  P=[z(q-.02,u,.0) for u in np.linspace(-15,15,16)]                      # an iron edge at the lip
  p.brass.tube([V((v.x,v.y,v.z-.1)) for v in P],.13,6,BRASS[0],None,False)
 return p
SIGNS=[('MIND THE GAP',RED,9.6),('TOO LATE NOW',DEEP,9.6),('SPLASH ZONE',DEEP,9.4)]
def face(i):
 """Both sides of a gap. The far one has a sign, for drivers who come up short."""
 p=Part(81+i);w=p.cedar;q,gap=R.J[i],R.jumps[i][4];t=yaw(q)
 for a,sg in ((q,1),(q+gap,-1)):
  f=V((cos(t+pi/2),sin(t+pi/2),0))*sg;rt=V((cos(t),sin(t),0));top=[]
  for n,j in enumerate(range(-7,8)):
   e=road(a,j*2.1,-.35)+f*3.1;g=ground(e.x,e.y);d=min(11.,max(e.z-g+1.5,3.));top.append(e);w.tube([e-Z*d,e+Z*.02],[.42,.36],9,WOOD[n%3]);
   p.brass.lathe([(.4,-.12),(.44,-.06),(.44,.06),(.4,.12)],9,[BRASS[2],BRASS[1],BRASS[2]],Matrix.Translation(e-Z*1.0),False,(False,False))
   if n%2 and n<14:p.enamel.lathe([(.37,0),(.4,.42)],9,FOAM if n%4==1 else RED,Matrix.Translation(e-Z*3.4),False,(False,False))
  mid=road(a,0,-.75)+f*3.4;M=Matrix.Translation(mid)@Matrix.Rotation(t,4,'Z');w.box((0,0,0),(31.4,.62,.72),WOOD[1] if sg>0 else DARK,M,.09)
  for h in (-2.6,-5.2):w.box((0,.12*sg,h),(30.2,.34,.46),WOOD[2],M,.06)
  for k in range(-3,3):timber(w,M@V((k*5.+.3,.1*sg,-2.7)),M@V((k*5.+4.7,.1*sg,-5.1)),.34,.24,WOOD[(k+3)%3],.04)
  for s in (-1,1):                                                     # old tyres so that boats don't scratch. No boat has come yet
   for u in (6.,11.):hoop(p.enamel,.62,.24,M@at(s*u,.5*sg,-1.45)@F,['2b2a33'],14,6)
 word,c,k=SIGNS[i];S=Matrix.Translation(road(q+gap,0,-2.75)-V((-sin(t),cos(t),0))*4.0)@Matrix.Rotation(t,4,'Z');board(p.enamel,S,11.4,2.2,[(word,FOAM,k,0)],c)
 return p
# ---- The deck over the roofs
D0=R.cut_end(0);TOWN=R.town                                                # it ends in a jump, at the edge of the last roof
def S0(l,u,h=0.):x,y,z=R.short(0,l,u);return V((float(x),float(y),float(z)+h))
wide=lambda l:float(R.shortcut_width(0,l));T0=heading(R.cuts[0][0])
def pools(l,u,w,r):
 """The plain one's plan, with tiles, darker water at the rims and planks that differ."""
 if l>D0-1:return CORAL if int(u+20)%2 else FOAM                          # the edge you jump off
 e=abs(u)>w-.8
 if not TOWN[0]<l<TOWN[1]:return (CORAL if int(l/2)%2 else FOAM) if e else r
 k=(l-TOWN[0])%12;n=int((l-TOWN[0])//12)
 if n%4==3:return ((CORAL,GOLD)[int(u>0)] if int(k)%2 else FOAM) if abs(abs(u)-3)<2.2 and .5<k<11.5 else mix('f0b682','ffe2ae',.25*(int(k*2+u)%2))
 if k<1.5 or k>10.5 or abs(u)>5.2:return FOAM if int(k*2+u)%2 else 'f0b682'
 deep=min(k-1.5,10.5-k,5.2-abs(u));c=mix(('56c6c4','2f9fb8')[n%2],'1c6f92',.3 if deep<.8 else 0.);return mix(c,'d8fbff',.16*(sin(l*1.9+u*2.3)*sin(u*1.1-l*.7)>.45))
def deck():
 """Same corners as the plain one, each square cut in halves along the road."""
 p=Part(85);L_=np.linspace(0,D0,ceil(D0)+1);T=np.linspace(-1,1,17);r=Random(9)
 for a,c in zip(L_,L_[1:]):
  A=[S0(a,t*wide(a)) for t in T];C=[S0(c,t*wide(c)) for t in T];tone=[[mix(r.choice(PLANK),'c07a48',r.uniform(0,.3)) for _ in range(3)] for _ in (0,1)];sm=sorted(r.sample(range(3,14),2))
  for i in range(16):
   u=(T[i]+T[i+1])/2;mid=[(A[j]+C[j])/2 for j in (i,i+1)]
   for h,(q,l) in enumerate((([A[i],A[i+1],mid[1],mid[0]],a+(c-a)*.25),([mid[0],mid[1],C[i+1],C[i]],a+(c-a)*.75))):
    town=TOWN[0]<l<TOWN[1];(p.enamel if town else p.cedar).add(q,[[0,1,2,3]],pools(l,u*wide(l),wide(l),tone[h][sum(i>=s for s in sm)]),False,None,.025)
 return p
def free(l,u):q=S0(l,u);return q.z-ground(q.x,q.y)
def deck_legs():
 p=Part(86);w=p.cedar
 for l in np.arange(16,D0-8,8.):
  if TOWN[0]-1<l<TOWN[1]+1:continue
  W=wide(l);M=Matrix.Translation(S0(l,0))@Matrix.Rotation(T0-pi/2,4,'Z')
  if max(free(l,-W),free(l,0),free(l,W))<1.2:continue
  w.box((0,0,-.78),(2*W-.5,.6,.56),DARK,M,.07)
  for n,u in enumerate(np.linspace(-W+1.2,W-1.2,4)):
   h=free(l,u)
   if h>1.1:
    timber(w,M@V((u,0,-h-1.2)),M@V((u,0,-.95)),.6,.6,WOOD[n%3],.07);p.stone.box((u,0,-h+.1),(1.1,1.1,.7),ROCK[0],M,.1)
    if h>2.4 and n<3 and free(l,u+(2*W-2.4)/3)>2.4:timber(w,M@V((u,.3,-h+.6)),M@V((u+(2*W-2.4)/3,.3,-1.2)),.3,.2,WOOD[(n+1)%3],.04)
 return p
def deck_trim():
 p=Part(87);b=p.enamel;w=p.cedar
 for l0 in np.arange(1.5,D0,3.):                                     # a thick edge on both sides, and boards below, so that it isn't paper
  l1=min(l0+2.94,D0);W0,W1=wide(l0),wide(l1)
  for s in (-1,1):
   for (h0,h1,o),c in ((((-.42,-.015,.2)),WOOD[int(l0)%3]),(((-.72,-.42,.08)),DARK)):
    P=[S0(l,s*(q+x),h) for l,q in ((l0,W0),(l1,W1)) for x,h in ((-.12,h1),(o,h1-.05),(o,h0),(-.12,h0))];F_=[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[0,1,2,3],[4,5,6,7]];m=sum(P,V())/8;w.add(P,F_,[mix(c,'ffffff',.12),c,mix(c,NIGHT,.3),c,c,c],False,None,.05,m)
  if not TOWN[0]<l0<TOWN[1]:
   P=[S0(l,x*q,-.3) for l,q in ((l0,W0),(l0+3,wide(min(l0+3,D0)))) for x in (-1,-.33,.33,1)];w.add(P,[[a,a+1,a+5,a+4] for a in range(3)],[WOOD[(int(l0)+a)%3] for a in range(3)],False,None,.05,sum(P,V())/8+Z*9)
 w.box((0,0,0),(2*wide(D0)+.3,.24,.66),WOOD[1],Matrix.Translation(S0(D0,0,-.36))@Matrix.Rotation(T0-pi/2,4,'Z'),.05)      # and one across the end
 n=0
 for l in np.arange(TOWN[0]+6,TOWN[1],12.):
  if n%4!=3 and n not in (0,2,5):                                                           # lines on the bottom, ladders, starting blocks
   for u in (-1.75,1.75):sheetof(b,lambda x,y:S0(l+y,u+x,.02),[-.13,.13],np.linspace(-4.2,4.2,7),lambda x,y:FOAM)
   for s in (-1,1):
    q=[S0(l+s*2.2,s*(wide(l)+k),h) for k,h in ((-.42,.0),(-.3,.6),(.12,.66),(.3,.3),(.3,-.7))]
    for d in (-.38,.38):p.brass.tube([v+(S0(l+1,0)-S0(l,0)).normalized()*d for v in q],.06,6,BRASS[1])
  n+=1
 for l,t in ((TOWN[0]+6,'DEPTH 0.0 m'),(TOWN[0]+30,'NO DIVING'),(TOWN[0]+66,'DEEP END')):                                # painted at the edge of the pools
  cap=[1.];f=lambda q:S0(l+q.y*cap[0],q.x,.025);h=letters(Batch(1),t,1,FOAM,Matrix(),None,8.4);cap[0]=2.9/h;letters(b,t,1,FOAM,Matrix(),f,8.4,.014)
 return p
# ---- Flag and boards
def flag():
 """Same height and reach as the plain one."""
 with bpy.data.libraries.load(os.path.join(RACE,'race-canyon.blend')) as (a,c):c.meshes=['Sail 0']
 me=c.meshes[0];P=np.array([v.co for v in me.vertices]);bpy.data.meshes.remove(me);lo,hi=P.min(0),P.max(0);print('plain flag',lo.round(2),hi.round(2));top=float(hi[2]);side=1 if hi[0]>-lo[0] else -1;reach=float(max(hi[0],-lo[0]));p=Part(90)
 p.cedar.tube([(0,0,-.6),(0,0,top)],[.13,.09],8,WOOD[1]);p.enamel.tube([(0,0,.35),(0,0,.8)],.15,8,FOAM);p.brass.lathe([(.02,0),(.17,.08),(.2,.2),(.13,.34),(.02,.4)],9,BRASS[1],at(0,0,top-.02),True)
 b=p.enamel;n=9;wave=lambda x:.16*sin(x*3.4)*min(1,x*1.4)
 for s in (-1,1):
  us=np.linspace(.08,reach,n);f=lambda x,v:V((side*x,wave(x)+s*.015,top-.2-v*(1.9-.35*x/reach)-.12*x*(1-v)*0));cut=lambda x,v:x-(.5*(1-abs(2*v-1)) if x>reach-.01 else 0)
  g=lambda x,v:f(cut(x,v),v);vs=[0,.3,.5,.7,1]
  sheetof(b,g,list(us) if s*side<0 else list(us[::-1]),vs,lambda x,v:FOAM if .3<v<.7 else mix(RED,NIGHT,.06*(sin(x*3.4)>0)))
 return p
BOARDS=[('LEAP','LOOK FIRST',0,34,17,7.2,4.0),('LONG WAY DOWN','ENJOY THE VIEW',1,34,17,11,7.4),('LEAK AHEAD','BRING A TOWEL',2,32,17,9.4,6.6),('LAST JUMP','WE PROMISE',3,34,-17,9.4,5.2)]
def sign(word,sub,w,k2,h):
 p=Part(92);up=4.5
 for s in (-1,1):timber(p.cedar,(s*w*.36,.3,-2),(s*w*.36,.3,up+1.1),.42,.36,WOOD[s>0],.06);p.stone.box((s*w*.36,.3,.05),(.95,.9,.6),ROCK[0],None,.1)
 board(p.enamel,at(0,0,up),w,3.0,[(word,FOAM,w*.84,.42),(sub,GOLD,k2,-.88)],RED)
 for s in (-1,1):
  for z in (-1.1,1.1):bolt(p.brass,s*(w/2-.32),-.12,up+z,.12)
 return p
if __name__=='__main__':
 M=fresh('Roadside');o=[]
 for i in range(3):kick(i).save('Kick %d • deck'%(i+1),M,1,collection='02');o.append(face(i).save('Timber face %d'%i,M,0,collection='07'))
 kick_trim().save('Kick • trim',M,0,collection='08');deck().save('Pool Roofs • boardwalk',M,1,collection='02')
 o+=[deck_legs().save('Pool Roofs • bents',M,0,collection='07'),deck_trim().save('Pool Roofs • trim',M,0,collection='07')];flag().save('Sail 0',M,0,collection='08')
 for word,sub,i,back,u,w,k2 in BOARDS:
  a=road(R.J[i]-back,u);a.z=ground(a.x,a.y);sign(word,sub,w,k2,0).save('Course sign • '+word,M,0,Matrix(),Matrix.Translation(a)@Matrix.Rotation(yaw(R.J[i]-back),4,'Z'),collection='08',takes='Course sign')
 [lighter(q,.4) for q in o];store('roadside.blend')
