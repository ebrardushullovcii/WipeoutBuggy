"""The Gift Shop: lake in a jar, last one! The jars hold small waves, and one holds a surfer.

  python build.py        writes gift-shop.blend and gift-shop-lods.blend next to this file

Metres, Z up, front is -Y, where the counter is. The origin is on the ground in the middle."""
import os,sys
FOLDER=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(FOLDER,'..'))
from kit import *
W,FRONT,BACK,WALL,ROOF=4.6,-2.9,3.5,3.15,3.5                            # half the width, the counter, the back wall, height of the walls, top of the roof
RED='d9361f';WATER='2aa7b8';DEEP='14566f';GLASS='def3f4';SUN=('f2bf4e','ecb443','f6ca63','e9ad3d')

# ---- A lake in a jar. There is no glass on this map, so the back of the jar is pale and its front is only rims and shine
def arc(b,prof,a0,a1,n,col,out):
 """A piece of a round wall from angle a0 to a1. prof: (radius, height)."""
 A=np.linspace(radians(a0),radians(a1),n+1);k=len(prof);P=[(r*cos(a),r*sin(a),z) for a in A for r,z in prof];F=[[i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1] for i in range(n) for j in range(k-1)];return P,[f if out else f[::-1] for f in F],col
def jar(b,l,M,R,H,lid=ORANGE,seed=0,surfer=False,big=False):
 q=Random(seed);S=M@Matrix.Diagonal((R,R,H,1));top=lambda x:.3+.05*sin(3*x+seed);turn=M@rot('Z',q.choice((0,0,180)) if not big else 0)@Matrix.Diagonal((R,R,H,1))
 wat=lambda p:(lambda z:mix(DEEP,WATER,step(.0,.42,z)))((M.inverted()@V(p)).z/H)
 n=(12,8,6,4)[level()] if not big else (24,16,10,6)[level()];a=[tau*i/n for i in range(n)];E=.93
 b.add([(E*cos(t),E*sin(t),z) for z in (.03,.34) for t in a],[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)],wat,True,S,0,(0,0,.2));b.add([(E*cos(t),E*sin(t),.34) for t in a],[list(range(n))],light(WATER,.22),False,S,0,(0,0,0))
 # the wave: a hook of water that breaks to one side
 w=[(-.68,.3),(.7,.3),(.68,.42),(.52,.56),(.2,.68),(-.1,.735),(-.36,.71),(-.52,.62),(-.55,.52),(-.46,.535),(-.34,.59),(-.16,.6),(-.08,.52),(-.14,.42),(-.36,.355)];w=w if level()<(2 if big else 1) else [w[i] for i in (0,1,3,5,7,8,11,13)]
 if level()>2 and not big:b.lathe([(.86*R,.62*H),(.86*R,H)],18,lid,M,False,(False,True));b.lathe([(R,.3*H),(R,.7*H)],18,GLASS,M,False,(False,False));return
 d=(.42 if not big else .5);hook=lambda p:(lambda z:mix(light(WATER,.08),light(WATER,.55),step(.42,.74,z)))((M.inverted()@V(p)).z/H)
 b.slab([(x,z) for x,z in w],-d,d,hook,turn@Matrix(((1,0,0,0),(0,0,-1,.12),(0,1,0,0),(0,0,0,1))),light(WATER,.3))
 if level()<2:
  for x,z,r in ((-.55,.53,.11),(-.5,.64,.12),(-.3,.735,.12),(-.02,.755,.1),(-.62,.36,.12),(-.42,.35,.1)) if big or level()==0 else ((-.52,.6,.15),(-.2,.75,.14)):
   for y in ((-.42,.02,.42) if big else (-.2,)):b.egg((x+q.uniform(-.06,.06),y+.12+q.uniform(-.06,.06)*big,z+q.uniform(-.035,.035)*big),(r*(1.25 if big else 1.),r*(2.3 if big else 3.),r*R/H*(1.15 if big else 1.)),7 if big else 5,4 if big else 3,WHITE,turn)
 # glass
 shell=[(1,0),(1,.74),(.78,.86),(.78,.92)];k=(7,5,3,2)[level()] if not big else (16,10,6,4)[level()]
 P,F,c=arc(b,shell,18,162,k,GLASS,True);b.add(P,F,light(GLASS,.1),True,S,0);P,F,c=arc(b,[(r*.985,z) for r,z in shell],18,162,k,GLASS,False);b.add(P,F,GLASS,True,S,0)
 for g in (18,162):t=radians(g);b.add([(r*f*cos(t),r*f*sin(t),z) for r,z in shell for f in (.94,1.02)],[[2*i,2*i+1,2*i+3,2*i+2] for i in range(3)],WHITE,False,S,0,(0,1,.4))
 if level()<3:
  for z,f in (((.02,1.),(.88,.8)) if big and level()<2 else ((.02,1.),) if big or level()<1 else ()):b.torus(f*R,.03*R,11 if not big else 26,4,WHITE,M@at(0,0,z*H))
  for a0,a1,z0,z1 in ((226,231,.1,.7),(234,236,.3,.62)) if level()<2 else ():P,F,c=arc(b,[(1.01,z0),(1.01,z1)],a0,a1,1,WHITE,True);b.add(P,F,WHITE,False,S,0);P,F,c=arc(b,[(1.0,z0),(1.0,z1)],a0,a1,1,WHITE,False);b.add(P,F,WHITE,False,S,0)
 b.lathe([(.84*R,.9*H),(.86*R,.91*H),(.86*R,.985*H),(.8*R,H)] if big else [(.86*R,.9*H),(.86*R,.985*H),(.78*R,H)],12 if not big else 26,worn(lid,.1,2.,.1),M,False,(True,True))
 if surfer and (big or level()<2):
  k=LEVEL[0];LEVEL[0]=k if big else 1                                    # the small one is simpler
  crab(b,turn@at(.02,-.52 if big else -.5,.47)@Matrix.Diagonal((1/R,1/R,1/H,1))@rot('Y',-14)@Matrix.Diagonal((R*.62,)*3+(1,)));LEVEL[0]=k
def crab(b,M):
 """The only one who still has a lake. About 1 m wide; it stands on its board and looks along -Y."""
 C='f0562c';board=[(-1.0,0),(-.8,-.14),(-.3,-.23),(.4,-.23),(.95,-.14),(1.2,0),(.95,.14),(.4,.23),(-.3,.23),(-.8,.14)];b.slab(board,-.04,.04,YELLOW,M,CREAM)
 if level()<2:b.add([(-.75,-.05,.046),(.9,-.05,.046),(.9,.05,.046),(-.75,.05,.046)],[[0,1,2,3]],TEAL,False,M,0,(0,0,0))
 b.egg((0,0,.38),(.4,.27,.23),12,7,lambda p:C,M);b.egg((0,-.07,.3),(.3,.23,.14),10,5,'ffb08a',M)
 if level()>2:return
 for s in (-1,1):
  for x,w in ((.14,.3),(.26,.46),(.34,.62)) if level()<2 else ((.3,.5),):b.tube([M@V((s*x,.0,.32)),M@V((s*(x+w)/1.75,-.02,.4)),M@V((s*w,-.03,.05))],[.05,.045,.03],4,dark(C,.12))
  b.tube([M@V((s*.33,-.05,.45)),M@V((s*.56,-.08,.56)),M@V((s*.6,-.1,.8))],.055,5,C);K=M@at(s*.62,-.1,.92)@rot('Y',s*14)
  b.slab([(-.12,-.13),(.12,-.13),(.2,.06),(.15,.26),(.05,.1),(-.0,.05),(-.06,.1),(-.13,.24),(-.19,.05)],-.06,.06,light(C,.08),K@rot('X',90),C)
  b.tube([M@V((s*.13,-.1,.55)),M@V((s*.15,-.13,.74))],.03,4,C);b.egg((s*.15,-.13,.8),(.095,.09,.1),8,5,WHITE,M);b.egg((s*.15+.02,-.205,.8),(.045,.03,.055),6,3,NIGHT,M)
 if level()<2:b.tube([M@V((.17*x,-.285+.03*x*x,.36+.06*x*x)) for x in np.linspace(-1,1,5)],.018,4,NIGHT)

# ---- The shop
def shell(b,t,l):
 h=WALL;cx=0;cy=(FRONT+1.6+BACK)/2
 boards(b,face((0,BACK,h/2),-X,Z)@at(0,-.3,0),2*W,h+.6,16,SUN,base='a87c2c')
 for s in (-1,1):boards(b,face((s*W,(FRONT+BACK)/2,h/2),Y*s,Z)@at(0,-.3,0),BACK-FRONT,h+.6,11,SUN,base='a87c2c')
 for x in (-W,W):
  for y in (FRONT,BACK):t.box((x,y,h/2-.3),(.28,.28,h+.6),TEAL,None,.04)
 b.box((0,BACK+.02,.14),(2*W+.1,.1,.5),STEEL,None,.03)
 for s in (-1,1):b.box((s*(W+.02),(FRONT+BACK)/2,.14),(.1,BACK-FRONT-.2,.5),STEEL,None,.03)
 # the roof is flat and has a thick rim
 y0,y1=FRONT-.15,BACK+.22;b.box((0,(y0+y1)/2,h+.17),(2*W+.7,y1-y0,.36),worn(CREAM,.25,.7,.14),None,.05)
 n=(22,18,10,6)[level()];w=(2*W+.6)/n
 for i in range(n):                                                     # the awning
  a,c=-W-.3+i*w,-W-.3+(i+1)*w;k=TEAL if i%2 else CREAM;P=[(a,y0+.02,h+.02),(c,y0+.02,h+.02),(c,y0-1.05,h-.36),(a,y0-1.05,h-.36),(a,y0-1.07,h-.53),(c,y0-1.07,h-.53)]
  b.add(P,[[0,1,2,3]],k,False,None,.02,(0,y0-.3,0));b.add(P,[[3,2,5,4]],dark(k,.06),False,None,.02,(0,0,h-.6));b.add([(x,y+.03,z-.02) for x,y,z in P],[[0,1,2,3],[3,2,5,4]],dark(k,.35),False,None,.02,(0,y0-1.4,h+1))
 for s in (-1,1):t.tube([V((s*W,FRONT-.1,1.95)),V((s*W,y0-1.0,h-.4))],.045,5,STEEL)
 # inside
 D=FRONT+1.75;dk='2a5b66';P=[V((x,y,z)) for y in (FRONT,D) for x in (-W+.1,W-.1) for z in (.0,h)]
 b.add(P,[[4,5,7,6]],lambda p:mix('2a5f6c','4a8b94',step(.6,3.,p[2])),False,None,0,(0,9,1));b.add(P,[[0,1,5,4]],dk,False,None,0,(-9,0,1));b.add(P,[[2,3,7,6]],dk,False,None,0,(9,0,1));b.add(P,[[1,3,7,5]],dk,False,None,0,(0,0,9));b.add(P,[[0,2,6,4]],'7d6242',False,None,0,(0,0,-9))
def counter(b,t,l):
 F=face((0,FRONT,0),X,Z);boards(b,F@at(0,.3,.0),2*W-.2,1.5,15,(TEAL,'2a817d','37999a'),base='17494a');t.box((0,FRONT+.18,1.08),(2*W+.1,.95,.14),light(WOOD,.12),None,.035)
 b.add([(-W,FRONT+.6,1.0),(W,FRONT+.6,1.0),(W,FRONT+.6,0),(-W,FRONT+.6,0)],[[0,1,2,3]],'17494a',False,None,0,(0,FRONT,.5))
 lids=(ORANGE,YELLOW,RED,TEAL,CREAM)
 for i,(x,k) in enumerate(((-1.55,1.),(-.6,.8),(.28,1.05),(2.3,.95),(3.2,.78),(4.0,1.))):jar(b,l,at(x,FRONT+.14,1.15)@rot('Z',(-9,12,-5,8,-14,6)[i]),.36*k,.86*k,lids[i%5],i)
 for i,x in enumerate((-1.1,-.15,2.75,3.62)):jar(b,l,at(x,FRONT+.95,1.02)@rot('Z',(8,-6,15,0)[i]),.36,1.1,lids[(i+2)%5],i+9)      # tall ones behind
 jar(b,l,at(1.3,FRONT+.1,1.15),.46,1.02,RED,3,True)                    # it has company
 for x,w,s,a in ((-1.62,1.1,'LAST ONE',3),(-.12,1.62,'ALSO THE LAST ONE',-2),(3.3,1.85,'REALLY THE LAST ONE',2)):
  S=panel(b,F@at(x,.66,.04)@rot('Z',a),w,.36,.04,CREAM,ORANGE,.035)
  if level()<2:words(b,flat(S),s,w-.2,.17,NIGHT,0,0,.012,tol=.03)
 S=panel(b,F@at(-3.42,.55,.04),1.55,.62,.05,NIGHT,YELLOW,.05)
 if level()<3:words(b,flat(S),'NO REFUNDS',1.3,.2,CREAM,0,.1,.02,tol=.016);words(b,flat(S),'NO REFILLS',1.3,.2,YELLOW,0,-.15,.02,tol=.016)
 pelican(b,l,at(-3.35,FRONT+.62,.98)@rot('Z',46)@Matrix.Diagonal((.95,.95,.9,1)))
def pelican(b,l,M):
 """Runs the shop. Keeps the stock in its beak."""
 K='f4efe4';feather=lambda p:mix(K,'c9d3d6',.5*noise3(p,2.4));b.egg((0,.12,.12),(.5,.42,.58),14,8,feather,M)
 b.tube([M@V(p) for p in ((0,.02,.45),(0,.16,.78),(0,.1,1.05),(0,-.02,1.2))],[.25,.16,.14,.15],9,K);H=M@at(0,-.06,1.24)@Matrix.Diagonal((1.32,1.2,1.32,1));b.egg((0,0,0),(.23,.25,.21),12,7,K,H)
 n=(9,7,5,3)[level()];ts=np.linspace(0,1,n);up=[];lo=[]
 for u in ts:y=-.16-.82*u;w=.15*(1-u)**.6*.9+.045;z=-.02-.2*u;sag=.42*sin(pi*min(1,u*1.05+.08))**1.0*(1-.35*u);up.append((w,y,z));lo.append((w,y,z,sag))
 b.add([(s*w*f,y,z+dz) for w,y,z in up for s,f,dz in ((-1,1,0),(-1,.55,.06),(1,.55,.06),(1,1,0))],[[i*4+j,i*4+j+1,i*4+4+j+1,i*4+4+j] for i in range(n-1) for j in range(3)]+[[4*n-4,4*n-3,4*n-2,4*n-1]],'ffab3a',False,H,.02,(0,-.5,-.6))
 m=6;Q=[(w*1.05*cos(a),y,z-.0-g*sin(a)) for w,y,z,g in lo for a in np.linspace(pi,0,m)]
 b.add(Q,[[i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j] for i in range(n-1) for j in range(m-1)],lambda p:mix(ORANGE,WATER,.55*step(1.02,.86,(H.inverted()@V(p)).z+1.15)),True,H,0,(0,-.5,0));b.add([Q[(n-1)*m+j] for j in range(m)],[list(range(m))],ORANGE,False,H,0,(0,-.5,-.2))
 for s in (-1,1):
  E=H@at(s*.165,-.13,.05)@rot('Z',s*52);b.egg((0,0,0),(.095,.06,.1),9,6,WHITE,E);b.egg((0,-.045,-.018),(.042,.026,.046),6,3,NIGHT,E)
  if level()<2:b.egg((0,.004,.05),(.103,.068,.062),8,4,dark(K,.16),E)
  b.egg((s*.47,.1,.16),(.12,.36,.42),8,5,'dfe5e4',M@rot('Z',s*-6))
  if level()<2:b.tube([M@V((s*.5,-.05,.3)),M@V((s*.52,-.36,.17)),M@V((s*.3,-.5,.13))],[.1,.08,.03],6,'dfe5e4')
 K_=H@at(0,.04,.1)@rot('X',-10);b.lathe([(.2,.0),(.19,.08),(.1,.13)],12,RED,K_,True,(False,True));P=[(.2*k*cos(a),-.2*k*sin(a)-(k>1)*.06,.02-.03*(k>1)) for k in (.95,1.5) for a in np.linspace(.3,pi-.3,6)];G=[[i,i+1,7+i,6+i] for i in range(5)];b.add(P,G,RED,False,K_,0,(0,0,-2));b.add([(x,y,z-.015) for x,y,z in P],G,dark(RED,.4),False,K_,0,(0,0,2))
 if level()<2:words(b,flat(M@at(0,-.3,.28)@rot('X',72)),'STAFF',.34,.11,RED,0,0,.03,tol=.04)
def roof(b,t,l):
 # the sign
 S=panel(b,face((-1.75,FRONT-.05,4.43),X,Z)@at(0,0,-.12),6.0,1.72,.22,worn(STEEL,.12,.8,.12),YELLOW,.13);f=flat(S);b.add([(-3.0,-.86,-.105),(3.0,-.86,-.105),(3.0,.86,-.105),(-3.0,.86,-.105)],[[0,1,2,3]],STEEL,False,S,0,(0,0,1))
 if level()<3:words(b,f,'LAKE IN A JAR',4.45,.95,CREAM,.5,.2,.09,True,.007);words(b,f,'GIFTS, HATS AND ONE LAKE',4.45,.27,'8fd0c8',.5,-.5,.03,tol=.014)
 for x in (-4.1,-1.7,.6):t.box((x,FRONT+.42,4.1),(.16,.16,1.4),STEEL,None,.03);t.tube([V((x,FRONT+.16,4.6)),V((x,FRONT+1.2,ROOF))],.045,5,STEEL)
 if level()<2:words(b,lambda u,v,d:V((-.6-u,1.35-v,ROOF+.006+d)),'NO DIVING',6.2,1.2,mix(TEAL,CREAM,.25),0,0,.0,tol=.01)
 m=16;star=[((.86 if i%2 else .66)*cos(tau*i/(2*m)),(.86 if i%2 else .66)*sin(tau*i/(2*m))) for i in range(2*m)][::1 if level()<2 else 2];T=face((-4.36,FRONT-.3,5.02),X,Z)@rot('Z',13);star=star if level()<2 else [(.8*cos(tau*i/10),.8*sin(tau*i/10)) for i in range(10)]
 b.slab(star,-.05,.05,RED,T,dark(RED,.3))
 if level()<3:words(b,flat(T@at(0,0,.05)),'LAST',.95,.36,YELLOW,0,.2,.03,tol=.012);words(b,flat(T@at(0,0,.05)),'ONE!',.95,.36,YELLOW,0,-.2,.03,tol=.012)
 b.lathe([(1.3,ROOF-.02),(1.3,ROOF+.12),(1.2,ROOF+.16)],24,TEAL,at(2.95,-1.5),False,(False,True));jar(b,l,at(2.95,-1.5,ROOF+.14)@rot('Z',4),1.12,2.32,ORANGE,1,True,True)
 M=face((2.95,-1.5+1.14,ROOF+1.0),-X,Z);S=panel(b,M,1.5,.8,.04,CREAM,RED,.05)
 if level()<2:words(b,flat(S),'DO NOT',1.1,.24,NIGHT,0,.17,.015,tol=.016);words(b,flat(S),'SHAKE',1.1,.27,RED,0,-.17,.015,tol=.016)
 n=(12,9,0,0)[level()]                                                 # bulbs along the awning
 for i in range(n):x=-W+.0+2*W*i/(n-1);l.egg((x,FRONT-1.26,WALL-.45),(.075,.075,.1),5,3,'ffd98a')
def sides(b,t,l):
 # a shirt says it all
 F=face((-W,.35,1.78),-Y,Z);t.tube([V((-W-.12,-1.85,2.92)),V((-W-.12,2.55,2.92))],.04,5,WOOD);sh=[(-.95,-1.3),(.95,-1.3),(.98,.35),(1.45,.02),(1.86,.52),(1.12,1.12),(.45,1.2),(.2,1.02),(-.2,1.02),(-.45,1.2),(-1.12,1.12),(-1.86,.52),(-1.45,.02),(-.98,.35)]
 b.slab(sh,.06,.15,worn(CREAM,.0,1.,.08),F,dark(CREAM,.18))
 if level()<3:
  f=flat(F@at(0,0,.15))
  for v,s,h,k in ((.62,'THE KING',.29,RED),(.24,'TOOK THE LAKE',.29,RED),(-.2,'AND ALL I GOT',.22,NIGHT),(-.5,'WAS THIS',.22,NIGHT),(-.88,'SHIRT',.36,NIGHT)):
   if level()<2 or h>.25:words(b,f,s,1.72,h,k,0,v,.015,tol=.016)
  for s in (-1,1):t.box((s*.9,1.12,.13),(.09,.3,.12),RED,F,.02)
 # the door
 F=face((W,.9,0),Y,Z);t.box((0,1.12,.05),(1.5,2.3,.1),STEEL,F,.03);b.box((0,1.1,.1),(1.26,2.1,.06),ORANGE,F,.02);b.add([(-.45,1.3,.137),(.45,1.3,.137),(.45,1.95,.137),(-.45,1.95,.137)],[[0,1,2,3]],lambda p:mix('2c5468','7fb6bd',step(1.3,2.,p[2])),False,F,0,(0,0,-1));b.egg((.5,1.0,.18),(.05,.05,.05),6,4,YELLOW,F)
 S=panel(b,F@at(0,.86,.13)@rot('Z',-4),.92,.42,.04,CREAM,NIGHT,.03);f=flat(S)
 if level()<2:words(b,f,'COME IN',.62,.13,NIGHT,0,.08,.01,tol=.025);words(b,f,"WE ARE DRY",.76,.14,RED,0,-.09,.01,tol=.025)
 S=panel(b,F@at(-2.35,1.75,.02),2.3,1.7,.08,WHITE,WOOD,.07);f=flat(S);k=(-1.08,1.08,-.78,.78)                      # the postcard
 b.add([(k[0],k[2],.005),(k[1],k[2],.005),(k[1],-.12,.005),(k[0],-.12,.005)],[[0,1,2,3]],'d9b06a',False,S,0,(0,0,-1));b.add([(k[0],-.12,.005),(k[1],-.12,.005),(k[1],k[3],.005),(k[0],k[3],.005)],[[0,1,2,3]],'8fd3e6',False,S,0,(0,0,-1))
 b.add([(x,y,.01) for x,y in ((-1.08,-.12),(-.55,.3),(-.1,-.12),(.2,-.12),(.7,.42),(1.08,.05),(1.08,-.12))],[[0,2,1],[3,6,5,4]],'7a9aa8',False,S,0,(0,0,-1))
 if level()<3:words(b,f,'WISH YOU',1.8,.27,RED,0,.55,.02,tol=.014);words(b,f,'WERE WATER',1.95,.3,RED,0,-.5,.02,tol=.014)
 # what you see when you come from behind
 S=panel(b,face((0,BACK,1.75),-X,Z)@at(0,0,.02),6.4,1.9,.12,worn(CREAM,.1,.8,.1),ORANGE,.11);f=flat(S)
 if level()<3:words(b,f,'GIFT SHOP',5.2,.86,RED,0,.32,.06,True,.007);words(b,f,'LAST CHANCE TO TURN AROUND',5.7,.34,NIGHT,0,-.5,.03,tol=.012)
def shop():
 b,t,l=Batch(1),Batch(2),Batch(3)
 for f in (shell,counter,roof,sides):f(b,t,l)
 return {'enamel':b,'timber':t,'lamp':l}
def solid():
 b=Batch();LEVEL[0]=3;y0,y1=FRONT-.12,BACK+.12;b.box((0,(y0+y1)/2,(ROOF-1.5)/2),(2*W+.2,y1-y0,ROOF+1.5),CONCRETE);b.box((-1.75,FRONT+.1,4.43),(6.,.5,1.84),CONCRETE)
 n=10;P=[(2.95+1.2*cos(tau*i/n),-1.5+1.2*sin(tau*i/n),z) for z in (ROOF+.01,5.95) for i in range(n)];b.add(P,[[i,(i+1)%n,n+(i+1)%n,n+i] for i in range(n)]+[list(range(n,2*n)),list(range(n))[::-1]],CONCRETE,False,None,0,(2.95,-1.5,4.7));LEVEL[0]=0;return b
if __name__=='__main__':deliver(FOLDER,'gift-shop',{'Gift Shop':shop},{'Gift Shop Solid':solid()})
