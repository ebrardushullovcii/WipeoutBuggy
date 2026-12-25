# The Big One: the Tsunami's round effect. One straight piece of a breaking wave that the game lays end to end across the whole map, and the foam where a giant Flo breaks through it.
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/tsunami.py',encoding='utf8').read())
BL=20.;BH=WH          # one piece is 20 m long and as high as the ring's water, so the game's sizes carry over
def big_profile():
 CU=[(-1.02,-1.1)]+CURL+[(1.35,-1.1)];VU=[max(.02,v) for v in [0]+VV+[0]];return CU,VU
RIB=.72     # how wide the streak of foam over a seam is, to each side
def ribk(j):return (.5+.5*sin(pi*(j-1)/15))*(1+.28*sin(2.3*j)+.12*sin(5.1*j))
FOAMS=((9,.62,6),(7,.52,5),(6,.56,5),(4,.34,4),(1,.34,4),(16,.40,4))     # where the foam runs along the cut, how thick, and how round
def big_wave():
 # Same cut as the ring's wave, but straight and open at both ends: no side walls, and whatever happens at one end happens at the other, so neighbours close up.
 root=empty('BigWave');b=B();CU,VU=big_profile();n=12
 per=lambda x:tau*x/BL
 H=lambda x:BH*(1+.07*cos(2*per(x))+.03*cos(5*per(x)));W=lambda x:1+.05*sin(3*per(x))
 def sec(x,j):cx,cz=CU[j];h=H(x);return V((x,cx*h*(W(x) if cz>0 else 1),cz*h))
 S=[-BL/2+BL*i/n for i in range(n+1)];b.mat='water';G=[[b.vt(sec(x,j)) for j in range(len(CU))] for x in S];U=lambda x:2*x/BL
 for i in range(n):
  for j in range(len(CU)-1):b.fc([G[i][j],G[i][j+1],G[i+1][j+1],G[i+1][j]],'WATER',[(U(S[i]),VU[j]),(U(S[i]),VU[j+1]),(U(S[i+1]),VU[j+1]),(U(S[i+1]),VU[j])])
 q=[b.v[k] for k in b.f[2]];nn=(q[1]-q[0]).cross(q[2]-q[0])     # the back slope looks back and up
 if nn.dot(V((0,-1,.8)))<0:b.f=[f[::-1] for f in b.f];b.uv=[[r,u[::-1]] for r,u in b.uv]
 WHITE=lambda u,v:(u*.5,.965+.02*v)
 # a streak of foam runs down the wave at both ends. The game lets neighbours overlap a little, and the two streaks lie over the seam
 for x in(S[0]+.04,S[-1]-.04):b.tube([sec(x,j) for j in range(1,len(CU)-1)],[(RIB*.45*ribk(j),RIB*ribk(j)) for j in range(1,len(CU)-1)],'WATER',5,up=X,uv=WHITE,cap=False)
 rig=armature('BigWave_Rig',bone_table({'root':(V((0,0,0)),None)}),root);b.bone='root';b.make('BigWave_Water',rig=rig,sharp=70)
 # the crest, for whoever rides it: on top, and a little behind the lip
 for i,x in enumerate((-7.5,-2.5,2.5,7.5)):empty('CrestSpot_%d'%(i+1),root,sec(x,6)+Z*.25,(0,0,0),.5,'SINGLE_ARROW')
 return root
QUARTERS=4
def big_wave_foam(q):
 # The foam on a quarter of that piece, around its own middle. The game puts four of them on every piece, and takes away the ones right in front of the camera.
 nm='BigWaveFoam_%d'%(q+1);root=empty(nm);b=B();b.mat='water';CU,VU=big_profile()
 per=lambda x:tau*x/BL
 H=lambda x:BH*(1+.07*cos(2*per(x))+.03*cos(5*per(x)));W=lambda x:1+.05*sin(3*per(x))
 def at(x,j):cx,cz=CU[j];h=H(x);return V((x,cx*h*(W(x) if cz>0 else 1),cz*h))
 L=BL/QUARTERS;x0=-BL/2+L*q;mid=x0+L/2;sec=lambda x,j:at(x,j)-X*mid;mine=lambda x:x0<=x<x0+L
 WHITE=lambda u,v:(u*.5,.965+.02*v)
 T_=[x0+L*i/6 for i in range(7)];SQ=2.2     # the game stretches a piece about this much more upwards than sideways, so the blobs are made wide
 # the foam crest runs through from end to end: fat on the lip and on top, thinner where the water meets the ground
 for j,r,m in FOAMS:b.tube([sec(x,j) for x in T_],[r*(1+.30*cos(4*per(x)+j)+.14*cos(7*per(x)+2*j)) for x in T_],'WATER',m,up=Z,uv=WHITE,cap=False)
 def blob(p,r,n=6,l=3):
  with b.on(Matrix.Translation(p)@Matrix.Diagonal((SQ,1,1,1))):b.ball((0,0,0),r,'WATER',n,l,uv=WHITE)
 for i in range(5):   # foam claws hang off the lip
  x=-BL/2+BL*(i+.5)/5;p=sec(x,9);k=1.0+.5*((i*5)%3)/2
  if not mine(x):continue
  with b.on(Matrix.Translation(p)@Matrix.Diagonal((SQ,1,1,1))):b.tube([Z*.1,Y*.40*k-Z*.05,Y*.50*k-Z*.6*k,Y*.18*k-Z*1.1*k],[.26,.38,.24,0],'WATER',5,sm=2,uv=WHITE)
 r_=random.Random(5)     # the same dice for every quarter, so together they are the foam the whole piece had
 for i in range(12):
  x=-BL/2+BL*(i+r_.uniform(.2,.8))/12;p=sec(x,(7,8,9,5,6)[i%5])+Z*r_.uniform(.05,.35)+Y*r_.uniform(-.2,.2);r=r_.uniform(.30,.52)
  if mine(x):blob(p,r)
 for i in range(5):
  x=-BL/2+BL*(i+r_.uniform(.2,.8))/5;p=sec(x,16)+Y*r_.uniform(0,.5)+Z*.1;r=r_.uniform(.24,.4)
  if mine(x):blob(p,r,5,3)
 rig=armature(nm+'_Rig',bone_table({'root':(V((0,0,0)),None)}),root);b.bone='root';b.make(nm+'_Mesh',rig=rig,sharp=70);return root
def big_end(side):
 # The two outer ends of the whole wave run out into a foamy point, so nobody looks into it from the side. side is 1 for the end at +X.
 nm='BigWaveEnd_'+('L' if side>0 else 'R');root=empty(nm);b=B();CU,VU=big_profile();n=7;E=9.
 K=lambda x:max(0.,cos(pi/2*x/E))**.7
 def sec(x,j):cx,cz=CU[j];k=K(x);return V((side*x,cx*BH*(.25+.75*k),cz*BH*k if cz>0 else cz*BH))
 S=[E*i/n for i in range(n+1)];b.mat='water';G=[[b.vt(sec(x,j)) for j in range(len(CU))] for x in S];U=lambda x:2*side*x/BL
 for i in range(n):
  for j in range(len(CU)-1):b.fc([G[i][j],G[i][j+1],G[i+1][j+1],G[i+1][j]],'WATER',[(U(S[i]),VU[j]),(U(S[i]),VU[j+1]),(U(S[i+1]),VU[j+1]),(U(S[i+1]),VU[j])])
 q=[b.v[k] for k in b.f[2]];nn=(q[1]-q[0]).cross(q[2]-q[0])
 if nn.dot(V((0,-1,.8)))<0:b.f=[f[::-1] for f in b.f];b.uv=[[r,u[::-1]] for r,u in b.uv]
 WHITE=lambda u,v:(u*.5,.965+.02*v);T_=[E*i/10 for i in range(11)]
 for j,r,m in FOAMS:b.tube([sec(x,j) for x in T_],[r*(1+.30*cos(j)+.14*cos(2*j))*(.35+.65*K(x)) for x in T_],'WATER',m,up=Z,uv=WHITE,cap=False)
 b.tube([sec(.04,j) for j in range(1,len(CU)-1)],[(RIB*.45*ribk(j),RIB*ribk(j)) for j in range(1,len(CU)-1)],'WATER',5,up=X,uv=WHITE,cap=False)     # the same streak where it meets the wave
 r_=random.Random(7)
 for i in range(7):x=E*(.55+.45*i/6);b.ball(sec(x,(6,9,7,16,1,6,9)[i])+Z*.1,r_.uniform(.35,.6),'WATER',6,3,uv=WHITE)
 rig=armature(nm+'_Rig',bone_table({'root':(V((0,0,0)),None)}),root);b.bone='root';b.make(nm+'_Water',rig=rig,sharp=70);return root
def big_foam():
 # Where a Flo breaks through. It sits in her own space, so the game gives it her place and size.
 root=empty('BigFoam');b=B();b.mat='water';WHITE=lambda u,v:(u*.5,.965+.02*v);r_=random.Random(3)
 CO_=[V((2.92*cos(a)*(1+.05*sin(5*a)),-1.45+1.5*sin(a)*(1+.05*cos(4*a)),2.78+.42*sin(a))) for a in [tau*i/26 for i in range(26)]]
 b.tube(CO_,[.46*(1+.34*sin(i*2.4)+.16*sin(i*1.1)) for i in range(26)],'WATER',7,uv=WHITE,closed=True)
 for i in range(20):a=tau*(i+r_.uniform(-.3,.3))/20;q=r_.uniform(1.0,1.18);b.ball((2.95*cos(a)*q,-1.45+1.5*sin(a)*q,2.72+.40*sin(a)+r_.uniform(-.25,.2)),r_.choice((.24,.34,.46)),'WATER',6,4,uv=WHITE)
 rig=armature('BigFoam_Rig',bone_table({'root':(V((0,0,0)),None)}),root);b.bone='root';b.make('BigFoam_Mesh',rig=rig,sharp=70);return root
def build_big_one(layout=True):
 out={}
 for n,fn,p in(('01 One piece of the wave',big_wave,(0,0,0)),('02 Its end at +X',lambda:big_end(1),(14,0,0)),('03 Its end at -X',lambda:big_end(-1),(-14,0,0)),('04 Foam around a Flo',big_foam,(0,-14,0)))+tuple(('05 Foam on a quarter of the piece',(lambda q=q:big_wave_foam(q)),(-7.5+5*q,14,0)) for q in range(QUARTERS)):
  collection(n);r=fn();out[r.name]=r
  if layout:r.location=p
 return out
LODS={'BigWave_Water':(99999,.5),'BigWaveEnd_L_Water':(99999,.6),'BigWaveEnd_R_Water':(99999,.6),'BigFoam_Mesh':(.6,.3),**{'BigWaveFoam_%d_Mesh'%(q+1):(99999,.5) for q in range(4)}}     # the wave's ends have to stay as they are, or neighbours gape
