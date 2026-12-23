"""Bases for towers that stand on a slope, one for each map: python build.py

They come out as tower-bases.blend (for the game) and tower-bases-lods.blend (lighter versions 1 to 3).
The origin is in the middle of the top, exactly where the tower stands. Everything else is below it, so the ground can swallow as much as it likes.
One side is drawn once and turned four times, so a base looks right from everywhere and can be turned in steps of 90 degrees."""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.dont_write_bytecode=True;sys.path.insert(0,os.path.join(HERE,'../map-dam/pieces'))
from kit import *
import kit
HERE=os.path.dirname(os.path.abspath(__file__))
NEAT,DEEP=-4.4,-6.2                     # down to here it has details, down to here it's plain, for the steepest places
KINDS.update({'coast wood':('Salted cedar',1.5,.61,0,.024),'coast paint':('Marine enamel',.98,.38,0,.014),
 'desert stone':('Redwater stone',.43,.82,0,.05),'desert wood':('Redwater cedar',1.5,.66,0,.024),'desert paint':('Redwater enamel',.98,.42,0,.014),'desert brass':('Redwater brass',.7,.27,0,.01)})
SIDES=[rot('Z',90*k) for k in range(4)]                                # side 0 is the front, it looks along -Y
def near(n=1):return level()<n
def shadow(col,top=-.36,reach=1.5,deep=.45,night='22303a'):
 """The same paint, darker right under the edge of the deck."""
 inner=col if callable(col) else (lambda p:col)
 return lambda p:mix(inner(p),night,deep*(1-step(0,reach,top-p[2])))
def frame(b,M,hue,corner,dash,rim,h=.36,w=.55):
 """A quarter of the painted border: flat on top, a thick edge on the outside, like the marked squares of the map."""
 a=4-w;b.add([(-4+.05,-4+.05,0),(4-.05,-4+.05,0),(a,-a,0),(-a,-a,0)],[[0,1,2,3]],hue,False,M,.01)
 b.add([(-4,-4,-.05),(4,-4,-.05),(3.95,-3.95,0),(-3.95,-3.95,0)],[[0,1,2,3]],light(hue,.22),False,M,.01)
 b.add([(-4,-4,-h),(4,-4,-h),(4,-4,-.05),(-4,-4,-.05)],[[0,1,2,3]],rim,False,M,.01)
 b.add([(-4,-4,-h),(4,-4,-h),(3.5,-3.5,-h),(-3.5,-3.5,-h)],[[3,2,1,0]],dark(rim,.5),False,M,0)
 if near(3):
  for i in range(5) if dash else ():x=(i-2)*1.1;b.add([(x-.36,-3.82,.004),(x+.36,-3.82,.004),(x+.36,-3.7,.004),(x-.36,-3.7,.004)],[[0,1,2,3]],dash,False,M,.02)
  for s in (-1,1):                                                      # corner plates, over the edge
   P=[(s*3.955,-3.955,.006),(s*2.75,-3.955,.006),(s*2.75,-3.7,.006),(s*3.7,-3.7,.006)];b.add(P,[[0,1,2,3][::-s]],corner,False,M,.02)
   if near(2):b.add([(s*4.012,-4.012,-h*.86),(s*2.75,-4.012,-h*.86),(s*2.75,-4.012,-.05),(s*4.012,-4.012,-.05)],[[0,1,2,3][::-s]],corner,False,M,.02)
def planks(b,cols,n=8,z=-.015):
 n=(n,n,4,1)[level()];W=6.9/n
 for i in range(n):
  x=-3.45+W*(i+.5);g=.025 if near(2) else 0;b.add([(x-W/2+g,-3.47,z),(x+W/2-g,-3.47,z),(x+W/2-g,3.47,z),(x-W/2+g,3.47,z)],[[0,1,2,3]],cols[(i*3+i//3)%len(cols)],False,None,.05)
 if near(2):b.add([(-3.5,-3.5,z-.03),(3.5,-3.5,z-.03),(3.5,3.5,z-.03),(-3.5,3.5,z-.03)],[[0,1,2,3]],'3a2a24',False,None,0)

# ---- Sunbreak Cay: a small jetty on thick wooden posts
def coast():
 TIMBER=['bd6c3d','cf8447','b2653a','d99658'];TEAL_,NAVY,BUTTER,MILK='317b70','17324a','ffbc14','fff2cb';w,p=Batch(3),Batch(4)
 planks(w,['d98540','c97a40','e09a58','b66035']);b_=.42
 def post(x,y,r,i):
  c=mix(TIMBER[i%4],'8a4a2c',.12);end=DEEP
  def paint(q):return mix(shadow(c,-.4,1.3,.5)(q),'5b3524',.35*step(-3.,-5.,q[2]))
  prof=[(r*1.06,end),(r*1.0,-2.2),(r*.97,-.36)] if near(2) else [(r,end),(r,-.36)]
  w.lathe(prof,9 if near(1) else 8,paint,at(x,y),level()<3,(False,False))
  if near(2):
   for z in (-.98,):w.lathe([(r*1.08,z-.1),(r*1.13,z-.06),(r*1.13,z+.06),(r*1.08,z+.1)],9,'4a3a33',at(x,y),True,(False,False))
 for k,M in enumerate(SIDES):
  frame(p,M,TEAL_,BUTTER,MILK if near(2) else None,'2a6a66')
  q=lambda x,y:tuple((M@V((x,y,0)))[:2])
  post(*q(-3.62,-3.62),.34,k);post(*q(0,-3.66),.29,k+2)                   # a corner and a middle on every side
  if level()<3:
   beam=shadow(TIMBER[(k+1)%4],-.36,1.,.35)
   w.box((0,-3.42,-.62),(7.1,.26,.46),beam,M,.05)                         # the beam the deck lies on
   w.box((0,-3.84,-2.35),(7.2,.17,.36),TIMBER[(k+3)%4],M,.04)             # and a rail lower down
   for s in (-1,1):                                                       # one slanted board per bay, so it leans against the slope
    a,c=V((s*3.5,-3.74,-3.95)),V((s*.25,-3.74,-.95));d=c-a;T=M@Matrix.Translation((a+c)/2)@rot('Y',-degrees(atan2(d.z,d.x)));w.box((0,0,0),(d.length,.13,.3),dark(TIMBER[k%4],.1),T,.035)
  if near(1):
   for x in (-3.62,0,3.62):bolt(w,M@at(x,-3.93,-2.35)@rot('X',90),.075,'2c3a44')
 # The underside, for anybody who drives past below.
 w.add([(-3.5,-3.5,-.37),(3.5,-3.5,-.37),(3.5,3.5,-.37),(-3.5,3.5,-.37)],[[3,2,1,0]],'6b4028',False,None,0)
 if near(2):
  for x in (-1.75,1.75):w.box((x,0,-.55),(.24,6.7,.34),'7c4a2e',None,.03)
  for z in (-1.28,-1.42,-1.56):p.torus(.36,.07,12,4,'f0dcae',at(3.62,-3.62,z)@rot('X',(z*40)%7-3))                 # rope round one post
  R=SIDES[0]@at(-1.85,-3.92,-1.14)@rot('X',90);p.torus(.37,.115,16,7,['ff5a38','ff5a38','fff2cb','fff2cb']*4,R)      # the lifebuoy
 return {'coast wood':w,'coast paint':p}

# ---- Redwater: a harbour wall that has been waiting for the sea since 1911
def desert():
 STONE=['e39a66','d98457','eeb07c','cf7850','e6a472'];GOLD,SEA,DEEP_,FOAM='ffc14d','2a9fb0','1c6f92','fff0cf';s,w,p,m=Batch(5),Batch(6),Batch(7),Batch(8)
 planks(w,['c08a5c','ad744a','cc9a6c']);half=lambda z:3.68+.038*(-z)     # the wall gets a little wider towards the ground
 lines=[-.36,-1.12,-1.62,-2.42,-3.24,-4.1,-5.1,DEEP] if level()<2 else [-.36,-1.12,-1.62,DEEP]
 for k,M in enumerate(SIDES):
  frame(p,M,GOLD,'c9583a',None,'c98a3a')
  for j,(z1,z0) in enumerate(zip(lines,lines[1:])):
   a1,a0=half(z1),half(z0)
   if j==1:                                                               # where the sea should be: a painted wave all round
    n=(32,12,4,1)[level()];U=[i/n for i in range(n+1)];crest=lambda u:z1-.17+.11*cos(u*tau*4) if level()<2 else z1-.17
    row=lambda f:[(-half(f(u))+2*half(f(u))*u,-half(f(u))-.02,f(u)) for u in U]
    A,B,C,D=row(lambda u:z0),row(lambda u:crest(u)-.1),row(crest),row(lambda u:z1);F=[[i,i+1,n+2+i,n+1+i] for i in range(n)]
    p.add(A+B,F,mix(SEA,'7f8f86',.22),False,M,.02);p.add(B+C,F,FOAM,False,M,.01);p.add(C+D,F,mix(STONE[2],FOAM,.35),False,M,.01);continue
   if level()>1:s.add([(-a0,-a0,z0),(a0,-a0,z0),(a1,-a1,z1),(-a1,-a1,z1)],[[0,1,2,3]],shadow(mix(STONE[j%3],'8d4638',.22),-.36,1.2,.35,'6b2f35'),False,M,.02);continue
   n=2 if j>5 else (4 if near(1) else 3);q=Random(k*17+j);cut=[0]+sorted((i+q.uniform(-.14,.14)+(.0 if j%2 else .22))/n for i in range(1,n))+[1] if n>1 else [0,1]
   for u0,u1 in zip(cut,cut[1:]):
    g=.035;out=q.uniform(0,.07);c=mix(STONE[q.randrange(5)],'8a4038',.10*step(-2.4,-4.4,z0));e=.07
    put=lambda u,z,d,gu=0.:(-half(z)+2*half(z)*u+gu,-half(z)-d,z)
    P=[put(u0,z0+g,0,0),put(u1,z0+g,0,0),put(u1,z1-g,0,0),put(u0,z1-g,0,0),put(u0,z0+g+e,out+.05,e+g),put(u1,z0+g+e,out+.05,-e-g),put(u1,z1-g-e,out+.05,-e-g),put(u0,z1-g-e,out+.05,e+g)]
    sh=shadow(c,-.36,1.1,.35,'6b2f35') if j==0 else c;lit=lambda f:(shadow(mix(c,*f),-.36,1.1,.35,'6b2f35') if j==0 else mix(c,*f))
    s.add(P,[[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]] if near(1) else [[4,5,6,7],[2,3,7,6]],[sh,lit(('7a3038',.3)),lit(('7a3038',.14)),lit(('fff0cf',.3)),lit(('7a3038',.05))] if near(1) else [sh,lit(('fff0cf',.3))],False,M,.03)
  if level()<2:                                                           # what you see between the blocks
   z0,z1=DEEP,-.36;a0,a1=half(z0)+.004,half(z1)+.004;s.add([(-a0,-a0,z0),(a0,-a0,z0),(a1,-a1,z1),(-a1,-a1,z1)],[[0,1,2,3]],'8d4638',False,M,0)
  if near(3):                                                             # fender posts, so no ship scratches the wall
   for x in (-2.3,2.3):
    c=shadow(['a8663f','95573a'][(k+(x>0))%2],-.36,1.,.45,'3d2030');y=half(-3.)+.02;w.box((x,-y+.02,-1.75),(.36,.3,2.75) if near(2) else (.36,.3,2.7),c,M,.05)
  if near(2):                                                             # a mooring ring on every side
   m.lathe([(.2,0),(.2,.06),(.1,.1),(.1,.2)],8,'d9973a',M@at(0,-half(-1.95)-.05,-1.98)@rot('X',90),False,(False,True));m.torus(.26,.05,12,5,'f3bd55',M@at(0,-half(-2.2)-.14,-2.22)@rot('X',80))
 return {'desert stone':s,'desert paint':p,'desert wood':w,'desert brass':m}

# ---- The giant dam: a dam of its own, just a very small one
def dam():
 c,p,r=Batch(9),Batch(10),Batch(11);MINT='7fcfc0';base=worn(CONCRETE,0,.9,.10);
 def wet(q):
  z=q[2];g=rgb(base(q));streak=step(.55,.85,noise3((q[0]*2.3,q[1]*2.3,z*.22+4),1.));g=mix(g,'6f858a',.45*streak*step(-.3,-1.6,z));g=mix(g,ALGAE,.5*step(-2.3,-4.6,z+.9*(noise3(q,.9)-.5)));return mix(g,NIGHT,.38*(1-step(0,1.,-.36-z)))
 zs=[-.36,-.9,-1.7,-2.6,-3.5,NEAT,DEEP] if level()<2 else [-.36,DEEP]
 # floor of the top: steel plate with a teal field, like the marked squares here
 p.add([(-3.5,-3.5,-.015),(3.5,-3.5,-.015),(3.5,3.5,-.015),(-3.5,3.5,-.015)],[[0,1,2,3]],TEAL,False,None,.01)
 if near(2):
  for i in range(1,4):
   for t in (0,90):x=-3.5+7*i/4;p.add([(x-.03,-3.5,-.008),(x+.03,-3.5,-.008),(x+.03,3.5,-.008),(x-.03,3.5,-.008)],[[0,1,2,3]],dark(TEAL,.3),False,rot('Z',t),0)
 arch=(12,6,4,2)[level()];PIER,MID,DEPTH=.62,.34,.62
 for k,M in enumerate(SIDES):
  frame(p,M,MINT,ORANGE,None,STEEL)
  def face_(x0,x1,z0s=zs):                                                # flat front of a pier
   n=len(z0s);c.add([(x,-3.86,z) for z in z0s for x in (x0,x1)],[[2*i+3,2*i+2,2*i,2*i+1][::-1] for i in range(n-1)],wet,False,M,.0,(0,0,-2))
  if level()==3:face_(-3.86,3.86);continue
  face_(-3.86,-3.86+PIER);face_(3.86-PIER,3.86);face_(-MID,MID)
  for s in (-1,1):                                                        # two arches a side: a hollow like a real arch dam, bent backwards
   x0,x1=(MID,3.86-PIER) if s>0 else (-3.86+PIER,-MID);mx,R=(x0+x1)/2,(x1-x0)/2;top=-.92;rise=.62;U=[-1+2*i/arch for i in range(arch+1)]
   lip=lambda u:top-rise*(1-sqrt(max(0,1-u*u)));back=lambda u:-3.86+.12+DEPTH*sqrt(max(0,1-(u*.92)**2))
   Fr=[(mx+R*u,-3.86,-.36) for u in U]+[(mx+R*u,-3.86,lip(u)) for u in U];n=arch+1
   c.add(Fr,[[i,i+1,n+i+1,n+i] for i in range(arch)],wet,False,M,0,(mx,0,-1))
   c.add([(mx+R*u,-3.86,lip(u)) for u in U]+[(mx+R*u,back(u),lip(u)-.1) for u in U],[[i,i+1,n+i+1,n+i] for i in range(arch)],lambda q:mix(wet(q),NIGHT,.42),False,M,0,(mx,-3.6,3.))
   Z_=[z for z in zs if z<-1.6] if level()<2 else [DEEP];rows=[[(mx+R*u,back(u),lip(u)-.1) for u in U]]+[[(mx+R*u,back(u),z) for u in U] for z in Z_]
   def hollow(q):return mix(wet(q),NIGHT,.12+.30*(1-step(0,1.5,-1.-q[2])))
   c.add([q for row in rows for q in row],[[j*n+i,(j+1)*n+i,(j+1)*n+i+1,j*n+i+1] for j in range(len(rows)-1) for i in range(arch)],hollow,True,M,0)
   for e,x in ((-1,x0),(1,x1)):c.add([(x,-3.86,lip(e)),(x,-3.86,DEEP),(x,back(e),DEEP),(x,back(e),lip(e)-.1)],[[0,1,2,3][::-e]],lambda q:mix(wet(q),NIGHT,.2),False,M,0)
  if near(2):
   c.box((0,-3.88,-.5),(7.72,.16,.24),lambda q:mix(wet(q),WHITE,.12),M,.04)                                       # a ledge under the edge
   for x in ((-3.55,3.55) if near(1) else ()):
    for z in (-1.1,-3.):bolt(c,M@at(x,-3.86,z)@rot('X',90),.06,'5a6f7a')
 if near(2):                                                              # on the front: a gauge without a lake, and a pipe that still drips a little rust
  for i in range(8):p.box((0,-3.9,-.92-.4*i),(.42,.06,.38),ORANGE if i%2 else CREAM,None,.015)
  p_=[(1.79+x_,-3.245+.02*abs(x_),z_) for x_,z_ in ((-.2,-2.05),(.2,-2.05),(.05,-3.5),(-.03,-3.5))];r.add(p_,[[3,2,1,0]],lambda q:mix('8f5236',CONCRETE,step(-2.1,-3.5,q[2])*.9+.08),False,None,0)
  x=1.79;y=-3.3;r.lathe([(.36,0),(.36,.42),(.44,.42),(.44,.54),(.3,.54)],12,'8f5236',at(x,y,-1.78)@rot('X',90),False,(False,False));r.lathe([(.3,0),(.3,.02)],12,'14222b',at(x,y-.3,-1.78)@rot('X',90),False,(False,True))
 return {'concrete':c,'enamel':p,'rusty':r}

def solid():
 """What cars, surfers and shots touch: an upright block with cut corners. It has a lid and no floor."""
 b=Batch(1);k=.35;q=[(-4,-4+k),(-4+k,-4),(4-k,-4),(4,-4+k),(4,4-k),(4-k,4),(-4+k,4),(-4,4-k)];b.add([(x,y,z) for z in (DEEP,0) for x,y in q],[[i,(i+1)%8,8+(i+1)%8,8+i] for i in range(8)]+[list(range(8,16))],CONCRETE);return b
MODELS={'Tower Base Coast':coast,'Tower Base Redwater':desert,'Tower Base Dam':dam}
if __name__=='__main__':deliver(HERE,'tower-bases',MODELS,{n+' Solid':solid() for n in MODELS})
