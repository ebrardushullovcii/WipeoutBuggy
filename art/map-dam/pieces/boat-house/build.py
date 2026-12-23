"""The Boat House: boats for rent, please return with lake. Its boat ramp leads onto the flat roof, and the roof ends in the air.

  python build.py        writes boat-house.blend and boat-house-lods.blend next to this file

Metres, Z up, front is -Y, the ramp comes up from +Y. The origin is on the ground in the middle."""
import os,sys
FOLDER=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(FOLDER,'..'))
from kit import *
ROOF,FRONT,CREST,BACK,LANE,WIDE=3.4,-5.,-1.55,5.,4.1,7.                 # height of the roof, front edge, top and foot of the ramp, half widths at the top and at the foot
SLOPE=ROOF/(BACK-CREST);SHED=.6                                        # up to here the tower and the rack stand beside the lane
RED='d9361f'
def top(y):return ROOF-max(0,y-CREST)*SLOPE
def half(y):return LANE+(WIDE-LANE)*min(max((y-SHED)/(BACK-SHED),0),1.45)
paint=worn(TEAL,.0,.8,.13);old=worn(CREAM,.12,.9,.1);planks=('c99f6d','bd9160','d3ad7c','c4976a','b98a58')

def lane(t,b):
 """Everything you drive on. The solid shape is 3 cm lower."""
 n=(30,20,11,5)[level()];ys=list(np.linspace(FRONT-.12,CREST,max(2,n*3//10)))+list(np.linspace(CREST,BACK+.9,max(3,n*7//10)))[1:]
 q=Random(3)
 for i,(a,c) in enumerate(zip(ys,ys[1:])):
  a+=.012;c-=.012;P=[V((s*half(y),y,top(y)+z)) for z in (0,.03) for s,y in ((-1,a),(1,a),(1,c),(-1,c))];k=planks[q.randrange(5)]
  col=worn(k,0,1.6,.16);t.add(P,[[4,5,6,7]]+([[0,1,5,4],[2,3,7,6]] if level()<2 else []),col,False,None,.06,(0,(a+c)/2,-9))
 Y_=[FRONT-.1,CREST,SHED,BACK+.9]                                        # dark ground under the gaps
 for a,c in zip(Y_,Y_[1:]):t.add([V((s*(half(y)-.01),y,top(y)+.006)) for y in (a,c) for s in (-1,1)],[[0,1,3,2]],dark(WOOD,.6),False,None,0,(0,(a+c)/2,-30))
 def strip(x0,x1,y0,y1,c,z=.037):                                       # paint on the boards, bent over the crest
  Y_=[y0]+([CREST] if y0<CREST<y1 else [])+[y1];b.sheet(lambda u,y:V((u,y,top(y)+z)),[x0,x1],Y_,c)
 for s in (-1,1):                                                      # striped edges
  m=(13,9,7,5)[level()];E=np.linspace(FRONT-.1,BACK+.5,m)
  for i,(a,c) in enumerate(zip(E,E[1:])):
   Y_=[a]+([CREST] if a<CREST<c else [])+([SHED] if a<SHED<c else [])+[c];b.add([V((s*(half(y)-k),y,top(y)+.04)) for k in (.0,.34) for y in Y_],[[j,j+1,len(Y_)+j+1,len(Y_)+j] for j in range(len(Y_)-1)],ORANGE if i%2 else CREAM,False,None,.02,(0,0,-30))
 if level()<3:
  up=lambda u,v,d:V((-u,3.05-v*cos(atan(SLOPE)),top(3.05-v*cos(atan(SLOPE)))+.034+d));words(b,up,'LAUNCH',6.2,1.7,CREAM,0,.0,.006,tol=.012)
  for y in (-.15,-2.35,-3.6):                                           # arrows to the edge
   for s in (-1,1):b.add([V((x*1.,yy,top(yy)+.042)) for x,yy in ((0,y-.62),(s*1.5,y+.2),(s*1.5,y+.75),(0,y-.05))],[[0,1,2,3]],YELLOW,False,None,.02,(0,y,-30))
 b.box((0,FRONT-.16,ROOF-.13),(2*LANE,.14,.34),ORANGE,None,.03)
 if level()<2:
  for i in range(8):b.box((-LANE+.55+i*1.02,FRONT-.235,ROOF-.13),(.5,.03,.3),CREAM,None,.008)
 for s in (-1,1):                                                       # the sides of the ramp
  Y_=[SHED-.1,2.,3.5,BACK+.9]
  for a,c in zip(Y_,Y_[1:]):b.add([V((s*half(y),y,z)) for y in (a,c) for z in (-1.5,top(y)+.02)],[[0,1,3,2]],paint,False,None,.02,(0,(a+c)/2,0))

def rowboat(b,M,L,W,H,col,inside=WOOD,seats=True):
 """A chunky rowing boat, bow along -Y of M, keel at 0."""
 n=(9,6,5,4)[level()];AN=[radians(q) for q in ((-90,-76,-50,-18,18,50,76,90),(-90,-72,-30,30,72,90),(-90,-40,40,90),(-90,0,90))[level()]];m=len(AN);ts=np.linspace(-1,1,n);O=[];I=[]
 for t in ts:
  w=W/2*(1-max(0,-t)**2.4*.96)*(1-max(0,t)**3*.22);rise=.34*H*max(0,-t)**2.2+.08*H*max(0,t)**2
  for L_,k,z0 in ((O,1.,0.),(I,.86,.13*H)):L_+=[V((w*k*sin(a),t*L/2*(1. if k==1 else .95),z0+rise+(H-z0)*(1-cos(a)))) for a in AN]
 F=[[i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j] for i in range(n-1) for j in range(m-1)]
 low=[light(col,.75) if (j in (0,m-2) and m>4) else col for i in range(n-1) for j in range(m-1)]
 for L_,cc,sg in ((O,low,1),(I,inside,-1)):                              # outside looks away from the middle, inside towards it
  fs=[]
  for f in F:
   p=sum((L_[q] for q in f),V())/4;nn=(L_[f[1]]-L_[f[0]]).cross(L_[f[2]]-L_[f[1]]);out=p-V((0,p.y*.8,H*.95));fs.append(f if nn.dot(out)*sg>0 else f[::-1])
  b.add(L_,fs,cc,False,M,.03)
 for j in (0,m-1):                                                      # the rim
  A=[O[i*m+j] for i in range(n)];B=[I[i*m+j]+V((0,0,.0)) for i in range(n)];b.add(A+B,[[i,i+1,n+i+1,n+i] for i in range(n-1)],light(WOOD,.35),False,M,.02,(0,0,-20))
 e=(n-1)*m;b.add([O[e+j] for j in range(m)],[list(range(m))],dark(col,.15),False,M,0,(0,0,H/2));b.add([I[e+j] for j in range(m)],[list(range(m))],inside,False,M,0,(0,L,H/2))
 b.add([O[e],O[e+m-1],I[e+m-1],I[e]],[[0,1,2,3]],light(WOOD,.35),False,M,0,(0,0,-20))
 if seats and level()<3:
  for t in (-.3,.35):b.box((0,t*L/2,H*.68),(W*.84,.26,.07),light(inside,.2),M,.02)
 if level()<3:b.tube([M@V((0,-L/2-.01,.34*H)),M@V((0,-L/2-.05,H*.9)),M@V((0,-L/2+.0,H*1.42))],.05,5,light(WOOD,.15))         # the stem

def oar(b,M,L,col):
 b.tube([M@V((0,0,0)),M@V((0,0,L*.72))],.045,6,light(WOOD,.15));b.slab([(-.05,0),(.05,0),(.15,.25),(.14,.72),(-.14,.72),(-.15,.25)],-.03,.03,col,M@at(0,0,L*.7)@rot('X',90))
def buoy(b,M,R=.42):b.torus(R,.13,16,7,[ORANGE,CREAM]*4,M)

def front(b,t,l):
 """The wall below the edge you jump from: the sign and the garage with what is left to rent."""
 y=FRONT;F=face((0,y,0),X,Z);oh=1.78;ow=3.25
 boards(t,F@at(0,(oh+ROOF)/2,0),2*LANE,ROOF-oh,1,lambda i:TEAL)
 for s in (-1,1):boards(b,F@at(s*(ow+LANE)/2,oh/2,0),LANE-ow,oh,3,(TEAL,'2a817d','37999a'),base='17494a')
 D=2.1;dk='17303a';P=[V((x,y+d,z)) for d in (0,D) for x in (-ow,ow) for z in (0,oh)]     # the garage. Cars meet a flat wall here
 b.add(P,[[0,1,5,4]],'2b5a63',False,None,0,(-9,y,1));b.add(P,[[2,3,7,6]],'2b5a63',False,None,0,(9,y,1));b.add(P,[[4,5,7,6]],lambda p:mix(dk,'2b5a63',step(0,2.2,p[2])),False,None,0,(0,9,1));b.add(P,[[1,3,7,5]],dk,False,None,0,(0,y,9));b.add([V(p)+Z*.02 for p in P],[[0,2,6,4]],'8f7a58',False,None,0,(0,y,-9))
 for s in (-1,1):t.box((s*ow,y-.04,oh/2),(.22,.2,oh),light(WOOD,.1),None,.03)
 t.box((0,y-.05,oh),(2*ow+.5,.24,.24),light(WOOD,.1),None,.03)
 S=panel(b,F@at(0,2.55,.03),7.9,1.2,.14,worn(CREAM,.1,.8,.1),ORANGE,.09);f=flat(S)
 if level()<3:words(b,f,'BOATS FOR RENT',7.3,.56,RED,0,.2,.07,True,.007);words(b,f,'PLEASE RETURN WITH LAKE',7.2,.34,NIGHT,0,-.34,.03,tol=.009)
 rowboat(b,at(-1.95,y+.92,.28)@rot('Z',7),2.3,1.45,.62,RED);rowboat(b,at(-.15,y+1.02,.22)@rot('Z',-4),2.2,1.35,.6,YELLOW)
 if level()<1:
  for x in (-1.95,-.15):                                                # they come on wheels now
   for s in (-1,1):b.lathe([(.2,-.05),(.2,.05)],10,NIGHT,at(x+s*.52,y+.65,.2)@rot('Y',90),False);b.lathe([(.09,-.07),(.09,.07)],8,YELLOW,at(x+s*.52,y+.65,.2)@rot('Y',90),False)
  for x,w,a in ((-1.98,'LEAKS',7),(-.12,'LEAKS TOO',-4)):T=at(x,y-.38,1.02)@rot('Z',a)@rot('X',90);D_=panel(b,T,.86 if a<0 else .66,.26,.03,CREAM,NIGHT,.025);words(b,flat(D_),w,.74 if a<0 else .52,.15,NIGHT,0,0,.012,tol=.03)
 pedal(b,at(1.95,y+1.12,.16)@rot('Z',9))
 for s in (-1,1):
  l.egg((s*3.68,y-.3,1.62),(.15,.15,.19),8,6,'ffd98a');b.lathe([(.2,1.78),(.05,1.92),(.03,1.98)],8,STEEL,at(s*3.68,y-.3),False,(True,True));b.tube([V((s*3.68,y,2.02)),V((s*3.68,y-.3,1.98))],.03,4,STEEL)
def pedal(b,M):
 """The pedal duck. The only one that still smiles, because it is painted on."""
 K='ffcf2e';b.egg((0,.1,.42),(.78,1.05,.44),14,8,lambda p:mix(K,'f0a92c',step(.6,.2,p[2])),M);b.egg((0,-.62,1.06),(.36,.36,.37),12,8,K,M);b.tube([M@V((0,-.52,.5)),M@V((0,-.6,.95))],[.34,.24],10,K,None,True,False)
 if level()<3:
  n=8;t=np.linspace(-1,1,n);A=[(.17*x,-.92+.06*x*x,1.06-.02*x*x) for x in t];B=[(.24*x,-1.3+.22*x*x,1.05+.035*abs(x)) for x in t];C=[(.17*x,-.92+.06*x*x,.94+.05*abs(x)) for x in t]
  b.add(A+B,[[i,i+1,n+i+1,n+i] for i in range(n-1)],ORANGE,True,M,0,(0,-1.1,.9));b.add(B+C,[[i,i+1,n+i+1,n+i] for i in range(n-1)],dark(ORANGE,.2),True,M,0,(0,-1.1,1.15))
  for s in (-1,1):E=M@at(s*.16,-.9,1.2)@rot('Z',s*22);b.egg((0,0,0),(.1,.055,.12),8,5,WHITE,E);b.egg((s*.01,-.04,.0),(.05,.03,.065),7,4,NIGHT,E);b.egg((0,0,0),(.07,.52,.23),8,5,'f7b52a',M@at(s*.73,.42,.52)@rot('Z',s*-5)@rot('X',-10))
 if level()<2:
  for s in (-1,1):b.box((s*.27,.25,.92),(.42,.1,.42),RED,M@rot('X',-10),.04)
  T=M@at(0,-1.02,.52)@rot('X',78);D_=panel(b,T,1.02,.3,.03,CREAM,NIGHT,.025);words(b,flat(D_),'OUT OF LAKE',.9,.16,RED,0,0,.012,tol=.028)

def tower(b,t,l):
 """The office."""
 x0,x1,y0,y1,h=-WIDE,-LANE,FRONT-.05,SHED,5.35;cx,cy=(x0+x1)/2,(y0+y1)/2;w,d=x1-x0,y1-y0
 cols=(CREAM,'f3e2c2',CREAM,'fae9cd')
 for M,W,n in ((face((cx,y0,h/2),X,Z),w,7),(face((cx,y1,h/2),-X,Z),w,7),(face((x0,cy,h/2),-Y,Z),d,13),(face((x1,cy,h/2),Y,Z),d,13)):boards(b,M@at(0,-.4,0),W,h+.8,n,cols,base='8d7b5e')
 for x in (x0,x1):
  for y in (y0,y1):t.box((x,y,h/2-.4),(.24,.24,h+.8),TEAL,None,.04)
 b.box((cx,cy,.12),(w+.14,d+.14,.5),STEEL,None,.05)
 # the roof: a tent of stripes
 e=.42;A=[(x0-e,y0-e),(x1+e*.4,y0-e),(x1+e*.4,y1+e),(x0-e,y1+e)];r0=V((cx,cy-1.2,7.05));r1=V((cx,cy+1.2,7.05));n=(5,3,2,1)[level()]
 for i,(p,q) in enumerate(zip(A,A[1:]+A[:1])):
  p,q=V((*p,h-.05)),V((*q,h-.05));u,v=((r0,r0),(r0,r1),(r1,r1),(r1,r0))[i];k=n if i%2==0 else n*2-1
  for j in range(k):P=[p.lerp(q,j/k),p.lerp(q,(j+1)/k),u.lerp(v,(j+1)/k),u.lerp(v,j/k)];o=[x.copy()-Z*.2 for x in P[:2]];cc=ORANGE if j%2==0 else CREAM;b.add(P+o,[[0,1,2,3] if u!=v else [0,1,2]],cc,False,None,.02,(cx,cy,3));b.add(P+o,[[0,1,5,4]],dark(cc,.12),False,None,.02,(cx,cy,h))
 b.add([V((*p,h-.25)) for p in A],[[0,1,2,3]],'8a6238',False,None,0,(cx,cy,9));b.tube([r0-Y*.12,r1+Y*.12],.1,6,YELLOW)
 vane(b,cx,cy);office(b,t,cx,y0,w);prices(b,t,x0,cy)
 S=panel(b,face((cx,y1,3.05),-X,Z)@at(0,0,.03),2.5,1.5,.09,STEEL,YELLOW,.07);f=flat(S)
 if level()<3:
  words(b,f,'BOATS',2.1,.5,CREAM,0,.38,.03,tol=.009);words(b,f,'GO UP',2.1,.42,YELLOW,0,-.17,.03,tol=.009);words(b,f,'CARS TOO, APPARENTLY',2.15,.16,CREAM,0,-.53,.02,tol=.025)
def vane(b,x,y):
 """An oar points at where the lake went. A fish wants to know too."""
 b.tube([V((x,y,7.05)),V((x,y,7.95))],.04,6,STEEL);b.egg((x,y,7.2),(.13,.13,.13),8,5,YELLOW);M=at(x,y,7.66)@rot('Z',62)
 if level()>2:return
 b.egg((0,0,0),(.11,.42,.2),10,6,ORANGE,M);T=[(0,.36,0),(0,.68,.24),(0,.6,0),(0,.68,-.22)];b.add([(k+p[0],p[1],p[2]) for k in (-.03,.03) for p in T],[[2,1,0],[3,2,0],[4,5,6],[4,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],RUST,False,M,0,(0,.5,0))
 for s in (-1,1):b.egg((s*.09,-.24,.05),(.04,.06,.06),6,4,WHITE,M);b.egg((s*.115,-.265,.05),(.022,.03,.03),5,3,NIGHT,M)
def office(b,t,cx,y0,w):
 ww,z0,z1=2.1,1.42,2.72;F=face((cx,y0,0),X,Z)
 b.add([(-ww/2,z0,.034),(ww/2,z0,.034),(ww/2,z1,.034),(-ww/2,z1,.034)],[[0,1,2,3]],lambda p:mix('142a33','24505a',step(1.4,2.8,p[2])),False,F,0,(0,2,-1))
 for u,v,a,c in ((0,z1+.05,ww+.3,.16),(-ww/2-.07,(z0+z1)/2,.15,z1-z0),(ww/2+.07,(z0+z1)/2,.15,z1-z0)):t.box((u,v,.07),(a,c,.12),TEAL,F,.03)
 t.box((0,z0-.06,.3),(ww+.4,.13,.62),light(WOOD,.15),F,.03)
 n=(7,7,3,1)[level()]
 for i in range(n):                                                     # awning
  a,c=-1.28+2.56*i/n,-1.28+2.56*(i+1)/n;cc=ORANGE if i%2==0 else CREAM;P=[(a,3.2,.05),(c,3.2,.05),(c,2.84,.7),(a,2.84,.7),(a,2.66,.72),(c,2.66,.72)]
  b.add(P,[[0,1,2,3]],cc,False,F,.02,(0,2,0));b.add(P,[[3,2,5,4]],dark(cc,.06),False,F,.02,(0,2.7,0));b.add([(x,y-.03,z-.01) for x,y,z in P],[[0,1,2,3]],dark(cc,.35),False,F,.02,(0,4,1))
 S=panel(b,F@at(0,.86,.03),2.35,.78,.08,STEEL,YELLOW,.06)
 if level()<3:words(b,flat(S),'DEPOSIT:',1.75,.27,CREAM,0,.18,.03,tol=.01);words(b,flat(S),'1 LAKE',1.75,.33,YELLOW,0,-.17,.03,tol=.009)
 if level()<3:frog(b,F@at(-.32,z0,.36)@rot('X',-90));bowl(b,F@at(.72,z0+.01,.33)@rot('X',-90))
 # the window upstairs
 for u in (-.45,.45):b.add([(u-.4,3.78,.036),(u+.4,3.78,.036),(u+.4,4.78,.036),(u-.4,4.78,.036)],[[0,1,2,3]],lambda p:mix('2c5468','7fb6bd',step(4.,4.8,p[2])),False,F,0,(0,4,-1))
 for u,v,a,c in ((0,4.84,1.95,.14),(0,3.72,1.95,.14),(0,4.28,.12,1.),(-.9,4.28,.13,1.1),(.9,4.28,.13,1.1)):t.box((u,v,.07),(a,c,.1),TEAL,F,.025)
def frog(b,M):
 """It stands at the counter and has been waiting for customers since the lake left. M: the counter top, Z up, -Y to the customer."""
 G='6fae4a';g=lambda p:mix(G,'4b8a3c',.6*noise3(p,2.6));belly='dfe9b0';M=M@Matrix.Identity(4)
 b.egg((0,.3,.27),(.42,.34,.33),12,8,g,M);b.egg((0,.12,.25),(.32,.22,.27),10,6,belly,M);H=M@at(.02,.12,.66)@rot('Y',9)
 b.egg((0,0,0),(.5,.38,.3),16,10,g,H);b.egg((0,-.05,-.11),(.44,.345,.2),14,6,belly,H)
 n=9;A=np.linspace(-1.25,1.25,n)                                         # a long mouth that hangs at both ends
 if level()<2:b.tube([H@V((.478*sin(a),-.05-.362*cos(a),-.045-.075*abs(a/1.25)**2)) for a in A],.017,5,'35552a',None,False,True)
 for s in (-1,1):
  E=H@at(s*.25,-.06,.27);b.egg((0,0,0),(.165,.16,.165),10,7,g,E);b.egg((0,-.05,.0),(.125,.13,.125),10,7,'fff3c4',E);b.egg((0,-.155,-.02),(.075,.035,.038),8,4,NIGHT,E)
  if level()<2:m=seg(10);P=[(.175*sin(pi/2*j/3)*cos(tau*i/m),.19*sin(pi/2*j/3)*sin(tau*i/m)-.012,.172*cos(pi/2*j/3)+.006) for j in range(4) for i in range(m)];b.add(P,[[j*m+i,(j+1)*m+i,(j+1)*m+(i+1)%m,j*m+(i+1)%m] for j in range(3) for i in range(m)],'5b9a3e',True,E,0,(0,0,0))
  if level()<1:b.egg((s*.05,-.375,.07),(.016,.012,.016),5,3,'35552a',H)
 for s,P in ((-1,[(-.36,.2,.3),(-.62,-.04,.06),(-.44,-.18,.24),(-.34,-.16,.46)]),(1,[(.36,.2,.3),(.6,.0,.07),(.42,-.24,.05),(.2,-.28,.05)])):           # one hand holds the chin, the other lies there
  b.tube([M@V(p) for p in P],[.1,.09,.075,.07],7,g);h=M@V(P[-1])
  if level()<1:
   for k in (-1,0,1):q=h+(M.to_3x3()@(V((k*.09,-.02,.1)) if s<0 else V((-.11,-.1+k*.08,-.0))));b.tube([h,q],.026,5,G);b.egg(q,(.04,.04,.035),6,4,'86c25c')
 K=H@at(.02,.06,.36)@rot('Y',-6);b.lathe([(.24,0),(.25,.08)],12,NIGHT,K,False,(True,False));b.lathe([(.25,.08),(.36,.17),(.34,.22),(.2,.25)],12,[WHITE,CREAM,WHITE],K,False,(False,True));b.lathe([(.05,-.01),(.035,.02)],6,YELLOW,K@at(0,-.25,.07)@rot('X',90),False,(False,True))
 b.add([(.23*cos(a)*k,-.0+.23*sin(a)*k-.0,-.0-.045*(k>1.2)) for k in (1.,1.55) for a in np.linspace(pi*1.18,pi*1.82,6)],[[i,i+1,7+i,6+i] for i in range(5)],NIGHT,False,K,0,(0,0,-1));b.add([(.23*cos(a)*k,.23*sin(a)*k,-.01-.045*(k>1.2)) for k in (1.,1.55) for a in np.linspace(pi*1.18,pi*1.82,6)],[[i,i+1,7+i,6+i] for i in range(5)],NIGHT,False,K,0,(0,0,1))
def bowl(b,M):
 """All that is left of the lake. It is not for rent."""
 b.lathe([(.12,0),(.2,.05),(.255,.17),(.24,.3)],14,'5fc3d6',M,True,(True,False));b.lathe([(.24,.3),(.0,.31)],14,'a9e6ee',M,False,(False,False));b.lathe([(.24,.3),(.2,.37),(.22,.4)],14,'dff6f8',M,True,(False,False));b.lathe([(.22,.4),(.2,.37),(.235,.31)],14,'bfe6ec',M,True,(False,False))
 if level()<2:b.egg((-.03,-.235,.18),(.085,.03,.05),8,5,ORANGE,M);b.add([(.05,-.25,.18),(.13,-.235,.23),(.13,-.235,.13)],[[0,1,2]],ORANGE,False,M,0,(0,0,.18));b.egg((-.07,-.262,.195),(.013,.01,.013),5,3,NIGHT,M)
def prices(b,t,x0,cy):
 F=face((x0,cy,0),-Y,Z);S=panel(b,F@at(.55,2.75,.03),3.5,2.2,.1,NIGHT,light(WOOD,.1),.1);f=flat(S)
 if level()<2:
  words(b,f,'PRICES',1.7,.34,YELLOW,0,.76,.03,tol=.01)
  for v,a,c in ((.29,'ROWING BOAT','5'),(-.07,'PEDAL DUCK','8')):words(b,f,a,2.1,.21,CREAM,-.45,v,.02,tol=.014);words(b,f,c,.3,.21,CREAM,1.35,v,.02,tol=.014)
  words(b,f,'WATER',.98,.21,CREAM,-1.01,-.43,.02,tol=.014);words(b,f,'SOLD OUT',1.35,.25,RED,.75,-.43,.02,tol=.012);words(b,f,'ASK KELVIN',2.2,.2,'8fd0c8',0,-.8,.02,tol=.014)
 buoy(b,F@at(-2.05,3.,.14))
 for s in (-1,1):
  if level()<3:oar(b,F@at(-2.05,1.62,.1)@rot('Z',s*-24)@at(0,-1.05,0)@rot('X',-90),2.2,(ORANGE,TEAL)[s>0])

def rack(b,t,l):
 """Boats nobody needs right now, on the other side."""
 x0,x1,y0,y1=LANE,WIDE,FRONT-.05,SHED;cx,cy=(x0+x1)/2,(y0+y1)/2;d=y1-y0
 boards(b,face((x0+.06,cy,1.8),X*0-Y,Z)@at(0,.35,-.1)@rot('Y',180),d,5.1,9,(TEAL,'2a817d','37999a'),base='17494a');boards(b,face((x0+.02,cy,1.8),-Y,Z)@at(0,.35,0),d,5.1,9,(TEAL,'2a817d','37999a'),base='17494a')
 for x in (x0+.14,x1-.12):
  for y in (y0+.12,cy,y1-.12):h=4.4 if x<cx else 4.1;t.box((x,y,h/2-.4),(.24,.24,h+.8),'a97c4c',None,.04)
 for z in (.32,1.52,2.72):
  for y in (y0+.12,cy,y1-.12):t.box((cx,y,z-.09),(x1-x0-.1,.2,.18),WOOD,None,.03)
 for z,c,L,s in ((.3,'5fb7a4',5.1,1),(1.5,ORANGE,4.9,-1),(2.7,RED,5.,1)):rowboat(b,at(cx+.08,cy,z+.92)@rot('Y',180)@rot('Z',0 if s>0 else 180),L,2.2,.86,c,WOOD,False)
 A=[(x0-.02,4.62),(x1+.3,4.18)];                                         # a lean-to roof
 n=(8,4,3,2)[level()]
 for i in range(n):a,c=y0-.3+(d+.6)*i/n,y0-.3+(d+.6)*(i+1)/n;cc=ORANGE if i%2 else CREAM;P=[V((x,y,z+k)) for k in (0,-.12) for x,z in A for y in (a,c)];b.add(P,[[0,1,3,2]],cc,False,None,.02,(cx,cy,0));b.add(P,[[4,5,7,6]],'8a6238',False,None,0,(cx,cy,9));b.add(P,[[2,3,7,6]],dark(cc,.12),False,None,0,(cx,cy,4.2));b.add(P,[[0,1,5,4]],dark(cc,.12),False,None,0,(cx,cy,4.2))
 for y,s in ((y0-.3,-1),(y1+.3,1)):b.add([V((x,y,z+k)) for x,z in A for k in (0,-.12)],[[0,1,3,2]],ORANGE,False,None,0,(cx,cy,4.4))
 M=face((x1+.02,cy,3.86),Y,Z);S=panel(b,M,3.6,.52,.07,CREAM,STEEL,.05)
 if level()<3:words(b,flat(S),'ONE CAREFUL OWNER',3.3,.27,NIGHT,0,0,.02,tol=.012)
 if level()<2:
  F=face((cx,y0+.0,0),X,Z);buoy(b,F@at(0,3.62,.14),.38)
  for y,z in ((y0+.5,1.52),(y0+.5,2.72)):t.tube([V((x1-.0,y,z)),V((x1+.02,y+.1,z-.35)),V((x1+.02,y+.32,z-.42)),V((x1,y+.5,z))],.03,5,CREAM,None,True,False)

def house():
 b,t,l=Batch(1),Batch(2),Batch(3);lane(t,b);front(b,t,l);tower(b,t,l);rack(b,t,l);return {'enamel':b,'timber':t,'lamp':l}
def solid():
 b=Batch();LEVEL[0]=3;Y_=[FRONT-.2,CREST,SHED,BACK+1.5]                    # what you drive on, with walls down to 1.5 m under the ground
 P=[V((s*half(y),y,top(y)+.01)) for y in Y_ for s in (-1,1)]+[V((s*half(y),y,-1.5)) for y in Y_ for s in (-1,1)];n=8
 b.add(P,[[2*i,2*i+1,2*i+3,2*i+2] for i in range(3)],CONCRETE,False,None,0,(0,0,-30));b.add(P,[[n+2*i,n+2*i+1,n+2*i+3,n+2*i+2] for i in range(3)],CONCRETE,False,None,0,(0,0,30))
 for s in (0,1):b.add(P,[[2*i+s,2*i+2+s,n+2*i+2+s,n+2*i+s] for i in range(3)],CONCRETE,False,None,0,(0,0,0))
 b.add(P,[[0,1,n+1,n]],CONCRETE,False,None,0,(0,0,0))
 b.box(((-WIDE-LANE)/2,(FRONT-.05+SHED)/2,2.),(WIDE-LANE+.1,SHED-FRONT+.15,7.),CONCRETE);b.box(((WIDE+LANE)/2,(FRONT-.05+SHED)/2,1.45),(WIDE-LANE+.1,SHED-FRONT+.15,5.9),CONCRETE)
 LEVEL[0]=0;return b
if __name__=='__main__':deliver(FOLDER,'boat-house',{'Boat House':house},{'Boat House Solid':solid()})
