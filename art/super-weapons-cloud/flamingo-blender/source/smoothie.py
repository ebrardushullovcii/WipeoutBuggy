# The round effect of the Flamingo blender: everybody it blends ends up in the boss's face. With run.py package.py smoothie
# Pieces: SmoothieJug on the car, SmoothieBlob in the air, SmoothieSplash on the boss, SmoothiePuddle under him and SmoothieHat, which makes a milkshake of him.
_K=open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/kit.py',encoding='utf8').read()
for _a,_b in(("ATLAS = 'Flamingo'","ATLAS = 'Smoothie'"),("ATLAS:'regions',","ATLAS:'smoothie_regions',")):
 assert _a in _K;_K=_K.replace(_a,_b)
exec(_K)
at=lambda c,M,o=(0,0,0):Matrix.Translation(V(c)+V(o))@M@Matrix.Translation(-V(c))
ev=lambda k:Matrix.Scale(max(.004,k),4)
def polar(a,r,z):return V((r*sin(a),-r*cos(a),z))
# ------------------------------------------------------------------ what people leave in a blender
def slice_(b,M,r,art='lemon',rind='yellow',n=18):
 with b.on(M):b.lathe([(r*.97,-r*.10),(r,-r*.06),(r,r*.06),(r*.97,r*.10)],rind,n,cap=False);b.disc((0,0,r*.10),Z,r*.97,art,n);b.disc((0,0,-r*.10),-Z,r*.97,art,n)
def flipflop(b,M,s):
 P_=[(.0,-.50),(.13,-.46),(.17,-.30),(.13,-.05),(.17,.20),(.19,.36),(.10,.50),(-.04,.52),(-.15,.42),(-.18,.20),(-.12,-.05),(-.14,-.30),(-.10,-.46)]
 with b.on(M@Matrix.Scale(s,4)):
  b.prism(P_,.09,'flop','coral',.02,art=('flop',-.2,-.52,.2,.52));[b.tube([(x,-.02,.03),(x*.75,.12,.17),(0,.28,.05)],[(.035,.022),(.045,.022),(.03,.022)],'navy',6,up=Z,sm=2) for x in(-.13,.14)]
def bottle(b,M,s):
 with b.on(M@Matrix.Scale(s,4)):
  b.loft([((0,0,z),X*x,Y*y) for z,x,y in((0,.18,.10),(.03,.21,.12),(.50,.21,.12),(.60,.15,.09),(.64,.09,.08))],'coral',14,k=.8);b.lathe([(.09,.64),(.10,.66),(.09,.82),(.0,.83)],'teal',10);[b.prism([(-.14,-.15),(.14,-.15),(.14,.15),(-.14,.15)],.02,'spf','cream',M=(FRONT if q<0 else BACK)((0,q*.118,.28)),art=('spf',-.14,-.15,.14,.15)) for q in(-1,1)]
def shades(b,M,s):
 with b.on(M@Matrix.Scale(s,4)):
  for q in(-1,1):b.prism([(q*.04,.09),(q*.38,.11),(q*.36,-.08),(q*.24,-.15),(q*.10,-.11)],.05,'ink','yellow',.012);b.tube([(q*.37,.08,0),(q*.40,.09,-.28),(q*.38,.0,-.42)],.022,'yellow',6)
  b.tube([(-.06,.05,0),(0,.075,0),(.06,.05,0)],.022,'yellow',6)
def cherry(b,p,r,stem=1):
 p=V(p);b.ball(p,(r,r,r*.92),'cherry',14,9)
 if stem:b.tube([p+Z*r*.8,p+V((r*.25,0,r*1.7)),p+V((r*.9,0,r*2.4))],[r*.09,r*.07,r*.10],'green',6,sm=2)
def sheet(b,rows,art,uv,out,W=None,close=True):
 # rings of points, one behind the other, that make one skin. rows[k][i] is a point, W(k,i) its weights
 v0,f0=len(b.v),len(b.f);n=len(rows[0]);G=[[b.vt(p,W(k,i) if W else None) for i,p in enumerate(r)] for k,r in enumerate(rows)]
 for k in range(len(G)-1):
  m=art(k) if callable(art) else art
  for i in range(n):j=(i+1)%n;b.fc([G[k][i],G[k+1][i],G[k+1][j],G[k][j]],m,[uv(i/n,k),uv(i/n,k+1),uv((i+1)/n,k+1),uv((i+1)/n,k)])
 b.close(v0,f0,out)
def drop(b,p,r,n=9):b.ball(p,(r,r,r*1.08),'pinklt',n,6)
# ------------------------------------------------------------------ 1. the jug. It slips over the blender's own glass and stays inside the room the dancer needs anyway
JR,Z0,Z1=.222,.314,.640
JUG={'root':((0,0,0),None),'jug':((0,0,.30),'root'),'fill':((0,0,Z0),'jug'),'top':((0,0,Z1),'jug'),'toy1':((.125,-.08,Z1),'top'),'toy2':((-.11,-.10,Z1),'top'),'toy3':((-.04,.14,Z1),'top'),'foam':((0,0,.665),'jug'),'sign':((0,-.235,.60),'jug')}
def jug():
 root=empty('SmoothieJug');rig=armature('SmoothieJug_Rig',bone_table(JUG),root);b=B();b.bone='jug'
 b.lathe([(.150,.296),(.226,.300),(.234,.306),(.234,.318),(.226,.324)],['mint','mint','teal','mint'],28,cap=False)
 b.mat='glass';b.lathe([(JR+.006,.318),(JR+.006,.640),(JR+.018,.664)],'glass',28,cap=False);b.mat='paint'
 b.ring((0,0,.666),JR+.018,.009,'white',28,5)
 # a spout that points at the audience, and a handle over the old one
 b.tube([polar(radians(q),JR+.018+.022*cos(radians(q*3)),.667+.004*cos(radians(q*3))) for q in(-30,-15,0,15,30)],.011,'white',6)
 b.tube([(-.232,0,.628),(-.292,0,.634),(-.318,0,.560),(-.306,0,.440),(-.270,0,.372),(-.228,0,.366)],(.022,.017),'teal',8,up=Y,sm=3)
 # twelve marks, one per glass, every third one longer. Next to the plate, on both sides
 for i in range(12):
  z=Z0+(Z1-Z0)*(i+1)/12
  for a0 in(62,-62):w=radians(13 if i%3==2 else 7);b.tube([polar(radians(a0)+w*q,JR+.010,z) for q in(-1,0,1)],(.0052,.0035),'navy' if i%3==2 else 'white',4,up=Z)
 # the plate, bent round the glass
 def plate(a,z0,z1,r,art,edge,n=10):
  v0,f0=len(b.v),len(b.f);G=[[b.vt(polar(radians(-a+2*a*i/n),r,z)) for i in range(n+1)] for z in(z0,z1)]
  for i in range(n):b.fc([G[0][i],G[0][i+1],G[1][i+1],G[1][i]],art,[(i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)])
  b.close(v0,f0,-Y);b.tube([polar(radians(-a+2*a*i/n),r,z0) for i in range(n+1)]+[polar(radians(a-2*a*i/n),r,z1) for i in range(n+1)],.006,edge,5,closed=True)
 plate(43,.356,.440,JR+.013,'brand','gold')
 b.bone='fill';b.lathe([(JR-.012,Z0),(JR,Z0+.02),(JR,Z1)],'goo',28,uv=lambda u,v:(u,v),cap=False)
 b.bone='top';b.disc((0,0,Z1),Z,JR,'swirl',28,bulge=.010);q=random.Random(4)
 for i in range(16):a=tau*i/16+q.uniform(-.1,.1);b.ball(polar(a,JR-.026,Z1+.002),q.uniform(.014,.027),'cream' if i%3 else 'pinklt',7,4)
 b.bone='toy1';slice_(b,T((.125,-.08,Z1+.018),(62,12,30)),.062,n=14)
 b.bone='toy2';flipflop(b,T((-.11,-.10,Z1+.012),(28,-24,35)),.17)
 b.bone='toy3';slice_(b,T((-.04,.14,Z1+.016),(-58,10,-15)),.056,'kiwi','green',14)
 # brim-full: froth over the edge
 b.bone='foam';q=random.Random(9)
 b.ring((0,0,.668),JR+.004,.030,'cream',26,7)
 for i in range(13):
  a=tau*i/13+q.uniform(-.12,.12);b.ball(polar(a,JR+q.uniform(-.016,.012),.678),q.uniform(.026,.040),'cream',8,5)
  if i%2:L=q.uniform(.05,.15);b.tube([polar(a,JR+.030,.676),polar(a,JR+.036,.650),polar(a,JR+.028,.660-L*.6),polar(a,JR+.024,.650-L)],[(.020,.012),(.024,.016),(.016,.014),(.021,.017)],'cream',7,up=polar(a,1,0),ends=True,sm=2)
 b.bone='sign';b.tube([(0,-.255,.640),(0,-.262,.52)],.006,'gold',5);b.prism([(-.115,-.054),(.115,-.054),(.115,.054),(-.115,.054)],.012,'full','navy',.003,FRONT((0,-.274,.545))@T(r=(0,0,7)),art=('full',-.115,-.054,.115,.054))
 b.make('SmoothieJug_Mesh',rig=rig,sharp=50)
 def level(k,a,foam,D=None,J=I4):
  D={'root':I4,'jug':J};k=max(.03,k);D['fill']=J@at((0,0,Z0),scl(1,1,k));dz=(Z1-Z0)*(k-1);w=.004*sin(a);tp=J@at((0,0,Z1),rot('Z',degrees(a)*.5)@rot('X',2*sin(a)),(0,0,dz+w));D['top']=tp
  for i,n in enumerate(('toy1','toy2','toy3')):c=JUG[n][0];D[n]=tp@at(c,rot('Z',18*sin(a+i*2))@rot('X',9*sin(a*2+i))@ev(min(1,.2+3*k)),(0,0,.006*sin(a*2+i*2.1)))
  D['foam']=J@at((0,0,.655),ev(foam) if foam<.05 else scl(foam,foam,foam*(1+.05*sin(a*2))));D['sign']=J@at(JUG['sign'][0],rot('Y',5*sin(a))@ev(foam));return D
 clip(rig,'SmoothieJug_Fill',31,lambda f:move(rig,level((f-1)/30,tau*2*(f-1)/30,keys(f,[(27.5,0),(31,1)]))),1)
 def pour(f):
  z=keys(f,[(1,1),(4,.80),(7,1.17),(11,.95),(15,1.03),(19,1)]);xy=1/sqrt(z);J=at((0,0,.30),scl(1+(xy-1)*.6,1+(xy-1)*.6,z)@rot('Y',3*sin(f*2.4)*max(0,1-f/16)));k=keys(f,[(5,1),(17,.03)]);return level(k,f*.55,keys(f,[(1,1),(4,1.12),(8,0)]),J=J)
 clip(rig,'SmoothieJug_Pour',25,lambda f:move(rig,pour(f)),1);rest(rig);return root
# ------------------------------------------------------------------ 2. all of it, in the air. Flies towards -Y
BL={'root':((0,0,0),None),'b1':((0,0,0),'root'),'b2':((0,.75,0),'root'),'b3':((0,1.5,0),'root'),'b4':((0,2.2,0),'root'),'t1':((.45,-.35,.40),'b1'),'t2':((-.50,.15,.42),'b1'),'t3':((.30,.95,.48),'b2'),'t4':((-.32,1.55,.30),'b3')}
def blob():
 root=empty('SmoothieBlob');rig=armature('SmoothieBlob_Rig',bone_table(BL),root);b=B();S_=[(-.92,.0),(-.88,.30),(-.68,.62),(-.32,.84),(.12,.88),(.55,.76),(.95,.60),(1.35,.50),(1.75,.38),(2.10,.29),(2.45,.17),(2.72,0)]
 W=lambda y:(lambda i,t:{'b%d'%(i+1):1-t,**({'b%d'%(i+2):t} if t>0 and i<3 else {})})(*(lambda q:(min(3,int(q)),(q-int(q)) if q<3 else 0))(max(0,min(3,y/.74))))
 b.loft([((0,y,.04*sin(y*4)),X*r,Z*r*.94) for y,r in S_],'goo',18,ws=[W(y) for y,_ in S_],uv=lambda u,v:(u,v),ring=lambda i,x,y:(x*(1+.05*sin(i*2.3+x*5)),y*(1+.05*cos(i*1.7+x*4))))
 q=random.Random(7)
 for i in range(11):y=q.uniform(-.1,2.5);a=q.uniform(0,tau);r=1.02*max(.25,.9-.27*y);b.bone=max(W(y),key=W(y).get);drop(b,(r*sin(a),y+.25,r*cos(a)),q.uniform(.07,.16),8)
 b.bone='t1';slice_(b,aim((.45,-.46,.42),(.5,-.8,.55)),.36);b.bone='t2';flipflop(b,aim((-.55,.05,.52),(-.7,-.35,.6),(0,-.4,1)),.95);b.bone='t3';bottle(b,T((.30,1.0,.42),(-24,30,20)),.75);b.bone='t4';slice_(b,aim((-.32,1.55,.34),(-.6,0,.8)),.26,'kiwi','green',14)
 b.make('SmoothieBlob_Mesh',rig=rig,sharp=50)
 def fly(f):
  a=tau*(f-1)/12;D={'root':I4}
  for i in range(4):k=.07*sin(a-i*1.5);D['b%d'%(i+1)]=at(BL['b%d'%(i+1)][0],scl(1+k,1-k*.8,1-k),(.05*i*sin(a-i),0,.05*i*cos(a-i)))
  for i,(n,p) in enumerate((('t1','b1'),('t2','b1'),('t3','b2'),('t4','b3'))):D[n]=D[p]@at(BL[n][0],rot('Y',9*sin(a+i*1.8))@rot('X',7*cos(a+i)))
  return D
 clip(rig,'SmoothieBlob_Fly',13,lambda f:move(rig,fly(f)),1);rest(rig);return root
# ------------------------------------------------------------------ 3. the hit. 4 m wide, bursts back towards -Y
NP=11
def splash():
 root=empty('SmoothieSplash');q=random.Random(21);J={'root':((0,0,0),None)};PT=[]
 for i in range(NP):a=tau*(i+q.uniform(-.18,.18))/NP;L=q.choice((1.40,1.8,2.0,1.6));J['p%d'%i]=((0,0,0),'root');PT.append((a,L))
 DR=[(tau*(i+.5)/10+q.uniform(-.25,.25),q.uniform(.10,.19),q.uniform(.8,1.25)) for i in range(10)]
 TY=[(.5,'lemon'),(1.65,'flop'),(2.7,'kiwi'),(3.75,'spf'),(4.7,'shades'),(5.7,'cherry')]
 for i in range(10):J['d%d'%i]=((.9*sin(DR[i][0]),-.5,.9*cos(DR[i][0])),'root')
 for i,(a,_) in enumerate(TY):J['t%d'%i]=((.95*sin(a),-.75,.95*cos(a)),'root')
 rig=armature('SmoothieSplash_Rig',bone_table(J),root);b=B();n=88
 def peak(a):   # how far the liquid reaches in this direction: round fingers with round valleys between them
  return max(1.02+.05*sin(a*5+1),*[1.0+(L-1.0)*max(0,1-(((a-c+pi)%tau-pi)/(.20+.38*(2.05-L)))**2)**1.25 for c,L in PT])
 def wt(k,i):
  a=tau*i/n;D_=sorted((abs((a-c+pi)%tau-pi),q_) for q_,(c,_) in enumerate(PT))[:2];(x,m),(y,o)=D_;t=smoothstep(0,1,y/(x+y));return {'p%d'%m:t,'p%d'%o:1-t}
 def pt(i,t,off):a=tau*i/n;r=peak(a)*t;return V((sin(a)*r,-(.10+.62*(r/1.5)**2.1)*1.0+off+.03*sin(a*7+t*9),cos(a)*r))
 T_=(.04,.22,.42,.62,.80,.92,1.0);RW=[[pt(i,t,-.02) for i in range(n)] for t in T_]+[[pt(i,t,.10+.05*(1-t)) for i in range(n)] for t in(.90,.60,.30,.04)];tt=[*T_,.90,.60,.30,.04]
 def look(u,k):r=peak(tau*u)*tt[k]/2.0;return (u,min(.98,.02+.95*r+.05*r*sin(tau*u*3+4*r)))   # the bands are rings around the middle, not copies of the outline
 sheet(b,RW,'goo',look,None,wt)
 b.bone='p0';b.ball((0,-.10,0),(.15,.08,.15),'pinklt',10,6)
 for i,(a,L) in enumerate(PT):   # a drop leaves every other point
  if i%2==0:b.bone='p%d'%i;y=-(.10+.62*(L/1.5)**2.1);drop(b,(sin(a)*(L+.10),y-.10,cos(a)*(L+.10)),q.uniform(.07,.12),8)
 for i,(a,r,_) in enumerate(DR):b.bone='d%d'%i;drop(b,J['d%d'%i][0],r)
 for i,(a,k) in enumerate(TY):
  b.bone='t%d'%i;p=J['t%d'%i][0]
  if k in('lemon','kiwi'):slice_(b,aim(p,(sin(a)*.5,-1,cos(a)*.5)),.34 if k=='lemon' else .27,k,'yellow' if k=='lemon' else 'green')
  elif k=='flop':flipflop(b,aim(p,(sin(a)*.4,-1,cos(a)*.4)),.95)
  elif k=='spf':bottle(b,T(p,(20,-50,0)),.80)
  elif k=='shades':shades(b,aim(p,(sin(a)*.3,-1,cos(a)*.2)),.95)
  else:cherry(b,p,.17)
 b.make('SmoothieSplash_Mesh',rig=rig,sharp=50)
 def burst(f):
  t=f-1;D={'root':I4};
  for i,(a,L) in enumerate(PT):
   s=keys(t,[(0,.16),(4+i%3*.6,1.10),(9,1.0),(15,.88),(27,.01)]);g=max(0,t-6)/23;op=keys(t,[(0,40),(6,0),(29,-20)]);ax=V((cos(a),0,-sin(a)));D['p%d'%i]=at((0,0,0),Matrix.Rotation(radians(-op),4,ax)@scl(s,s,s),(0,0,-1.5*g*g))
  for i,(a,r,v) in enumerate(DR):
   h=t/29;k=keys(t,[(0,.05),(3,1),(20,.85),(29,.01)]);p=V((sin(a),-.55,cos(a)))*(2.3*v*(1-(1-h)**2.2))+V((0,0,.9*h-2.9*h*h));c=V(J['d%d'%i][0]);D['d%d'%i]=at(c,scl(k,k,k*(1+.5*max(0,1-t/8))),p-c*.6)
  for i,(a,_) in enumerate(TY):
   h=t/29;k=keys(t,[(0,.05),(4,1.1),(22,1),(29,.01)]);p=V((sin(a),-.9,cos(a)))*(1.5*(1-(1-h)**2))+V((0,0,1.5*h-3.0*h*h));c=V(J['t%d'%i][0]);D['t%d'%i]=at(c,rot('Y',(1 if i%2 else -1)*300*h)@rot('X',160*h*(1 if i%3 else -1))@ev(k),p-c*.5)
  return D
 clip(rig,'SmoothieSplash_Burst',30,lambda f:move(rig,burst(f)),1);rest(rig);return root
# ------------------------------------------------------------------ 4. the puddle. Exactly 1 m from the middle to its farthest edge
def puddle():
 root=empty('SmoothiePuddle');b=B();n=36;R_=[.86+.07*sin(3*tau*i/n+.6)+.06*sin(5*tau*i/n)+.03*sin(8*tau*i/n+2) for i in range(n)];m=max(R_);R_=[r/m for r in R_];v0,f0=len(b.v),len(b.f);G=[b.vt((0,0,.030))]
 rows=[[b.vt((r*k*sin(tau*i/n),-r*k*cos(tau*i/n),z)) for i,r in enumerate(R_)] for k,z in((.5,.034),(.90,.040),(.975,.026),(1,.0))];uv=lambda i,k:(.5+.48*k*R_[i%n]*sin(tau*i/n),.5-.48*k*R_[i%n]*cos(tau*i/n))
 for i in range(n):
  j=(i+1)%n;b.fc([G[0],rows[0][i],rows[0][j]],'puddle',[(.5,.5),uv(i,.5),uv(i+1,.5)])
  for A_,B_,k,l in((0,1,.5,.9),(1,2,.9,.975),(2,3,.975,1)):b.fc([rows[A_][i],rows[B_][i],rows[B_][j],rows[A_][j]],'puddle',[uv(i,k),uv(i,l),uv(i+1,l),uv(i+1,k)])
 b.close(v0,f0,Z);q=random.Random(3)
 for i in range(6):a=q.uniform(0,tau);r=q.uniform(.45,.78);b.ball(polar(a,r,.034),(lambda s:(s,s,s*.5))(q.uniform(.03,.06)),'cream',8,4)
 slice_(b,T((.34,-.28,.055),(9,-7,20)),.15,n=16);flipflop(b,T((-.36,.16,.065),(4,8,-38)),.42)
 b.make('SmoothiePuddle_Mesh',root,sharp=50);return root
# ------------------------------------------------------------------ 5. what is left on his head: he is the milkshake now. Its opening is 1 m in radius
ND=9
def hat():
 root=empty('SmoothieHat');q=random.Random(12);DP=[(tau*(i+q.uniform(-.2,.2))/ND,q.choice((.22,.48,.70,.34,.58))) for i in range(ND)];J={'root':((0,0,0),None),'goo':((0,0,0),'root'),'cream':((0,0,.70),'goo'),'cherry':((0,-.02,1.42),'cream'),'straw':((.45,.22,.60),'goo'),'umbrella':((-.55,-.10,.55),'goo'),'lemon':((.86,-.34,.40),'goo')};J.update({'drip%d'%i:((1.08*sin(a),-1.08*cos(a),.02),'goo') for i,(a,_) in enumerate(DP)})
 rig=armature('SmoothieHat_Rig',bone_table(J),root);b=B();b.bone='goo'
 n=72;wd=lambda i:.22+.05*(i%3)
 def hang(a):   # (length, which drip) under the edge at this angle
  m=max(range(ND),key=lambda i:1-abs((a-DP[i][0]+pi)%tau-pi)/wd(i));x=abs((a-DP[m][0]+pi)%tau-pi)/wd(m);return .09+(DP[m][1]*sqrt(1-min(1,x)**2)**.8 if x<1 else 0),m
 dome=[(.03,.80),(.36,.775),(.68,.68),(.92,.53),(1.08,.33),(1.155,.13),(1.15,.02)];RW=[[V((r*sin(tau*i/n),-r*cos(tau*i/n),z)) for i in range(n)] for r,z in dome];H_=[hang(tau*i/n) for i in range(n)]
 low=lambda r,t:[V((r*sin(tau*i/n),-r*cos(tau*i/n),.02-H_[i][0]*t)) for i in range(n)]
 RW+=[low(1.12,.35),low(1.10,.7),low(1.115,.90),low(1.075,1.0),low(1.02,.88),low(1.00,.45),[V((.98*sin(tau*i/n),-.98*cos(tau*i/n),.10)) for i in range(n)]]
 def wh(k,i):
  if k<6 or k==len(RW)-1:return 'goo'
  h,m=H_[i];t=min(1,max(0,(h-.09)/.12));return {'drip%d'%m:t,'goo':1-t} if t>0 else 'goo'
 vv=[.98,.86,.72,.58,.44,.32,.26,.20,.13,.08,.04,.03,.02,.01];sheet(b,RW,'goo',lambda u,k:(u,vv[k]),None,wh);b.lathe([(.0,.62),(.55,.56),(.85,.36),(.98,.10)],'pinkdk',18,cap=False)
 b.bone='cream'
 # whipped cream: one long roll that winds up to a point
 N=40;b.tube([V((r*cos(t),r*sin(t),.70+.64*(i/N)**.9)) for i in range(N+1) for t,r in(((i/N)*tau*3.1,.56*(1-i/N)**.8+.02),)],[(.20*(1-i/N)**.7+.035,)*2 for i in range(N+1)],'cream',8,up=Z,ends=True);b.ball((0,0,.76),(.50,.50,.42),'cream',14,7)
 for i in range(14):a=q.uniform(0,tau);h=q.uniform(.1,.75);b.box((.022,.022,.10),('coral','teal','yellow','green')[i%4],0,T((.70*(1-h)*cos(a),.70*(1-h)*sin(a),.80+.60*h),(q.uniform(0,180),q.uniform(0,180),0)))
 b.bone='cherry';cherry(b,(0,-.02,1.48),.18)
 b.bone='straw';b.tube([(.40,.20,.55),(.66,.32,1.55),(.74,.36,1.72),(1.06,.48,1.88)],.075,'stripes',10,uv=lambda u,v:(u,v*1.0),sm=2)
 b.bone='umbrella';U=aim((-.98,-.26,1.35),(-.62,-.28,1));b.tube([(-.50,-.06,.50),(-.98,-.26,1.35)],.024,'gold',6)
 with b.on(U):
  v0,f0=len(b.v),len(b.f);c=b.vt((0,0,.16));e=[b.vt((.56*cos(tau*i/16),.56*sin(tau*i/16),-.10 if i%2==0 else -.06)) for i in range(16)];m_=[b.vt((.30*cos(tau*i/16),.30*sin(tau*i/16),.08)) for i in range(16)];un=b.vt((0,0,.06));u_=lambda i,k:(.5+.48*k*cos(tau*i/16),.5+.48*k*sin(tau*i/16))
  for i in range(16):j=(i+1)%16;b.fc([c,m_[i],m_[j]],'umbrella',[(.5,.5),u_(i,.54),u_(i+1,.54)]);b.fc([m_[i],e[i],e[j],m_[j]],'umbrella',[u_(i,.54),u_(i,1),u_(i+1,1),u_(i+1,.54)])
  for i in range(16):b.fc([un,e[(i+1)%16],e[i]],'teal')
  b.close(v0,f0);b.ball((0,0,.19),.035,'gold',7,5)
 b.bone='lemon';slice_(b,aim((.90,-.42,.42),(.55,-.75,.35)),.32,n=20)
 b.make('SmoothieHat_Mesh',rig=rig,sharp=50)
 def pose(G,L_,cr,ch,st,um,le,a=0,k=0):
  D={'root':I4,'goo':G}
  for i in range(ND):D['drip%d'%i]=G@at(J['drip%d'%i][0],scl(1,1,max(.05,L_[i])))
  D['cream']=G@at(J['cream'][0],rot('X',4*k*sin(a))@rot('Y',4*k*cos(a))@ev(cr));D['cherry']=D['cream']@at(J['cherry'][0],rot('Y',10*k*sin(a*2))@ev(ch),(0,0,.03*k*abs(sin(a*2))))
  D['straw']=G@at(J['straw'][0],rot('Y',4*k*sin(a+1))@ev(st));D['umbrella']=G@at(J['umbrella'][0],rot('X',5*k*sin(a+2))@ev(um));D['lemon']=G@at(J['lemon'][0],rot('Y',5*k*sin(a*2+1))@ev(le));return D
 pop=lambda f,s:keys(f,[(s,0),(s+4,1.22),(s+7,.94),(s+9,1)])
 def on(f):z=keys(f,[(1,.05),(4,1.25),(7,.82),(10,1.06),(13,1)]);x=keys(f,[(1,.3),(4,.92),(7,1.10),(10,.98),(13,1)]);return pose(at((0,0,0),scl(x,x,z)),[keys(f,[(3+i%4,.05),(15+i%5,1.12),(22,1)]) for i in range(ND)],pop(f,8),pop(f,16),pop(f,12),pop(f,14),pop(f,10))
 def idle(f):a=tau*(f-1)/48;return pose(at((0,0,0),scl(1+.012*sin(2*a),1+.012*sin(2*a),1-.02*sin(2*a))),[1+.13*sin(a+i*1.9) for i in range(ND)],1,1,1,1,1,a,1)
 def off(f):t=f-1;s=keys(t,[(0,1),(6,1.05),(29,.01)]);k=lambda s_:keys(t,[(s_,1),(s_+9,.0)]);return pose(at((0,0,-.1),scl(keys(t,[(0,1),(14,1.05),(30,.01)]),keys(t,[(0,1),(14,1.05),(30,.01)]),s),(0,0,-.35*(t/30)**2)),[keys(t,[(0,1),(14,1.6),(26,.8)]) for i in range(ND)],k(5),k(2),k(8),k(10),k(6))
 clip(rig,'SmoothieHat_On',25,lambda f:move(rig,on(f)),1);clip(rig,'SmoothieHat_Idle',49,lambda f:move(rig,idle(f)),2);clip(rig,'SmoothieHat_Off',31,lambda f:move(rig,off(f)),1);rest(rig);return root
LODS={'SmoothieJug_Mesh':(.40,.18),'SmoothieBlob_Mesh':(.40,.14),'SmoothieSplash_Mesh':(.40,.14),'SmoothiePuddle_Mesh':(.40,.20),'SmoothieHat_Mesh':(.40,.14)}
KEEP=('sign',)
def build_smoothie(layout=True):
 for n,fn,x in(('01 Jug',jug,0),('02 Blob',blob,3),('03 Splash',splash,8),('04 Puddle',puddle,12),('05 Milkshake hat',hat,15.5)):
  collection(n);r=fn()
  if layout:r.location=(x,0,0)
