"""The Express Ferry: a car cannon made from an old ship's funnel, with its ticket booth, signs and landing pad.

  blender -b --factory-startup --python-exit-code 1 -P build.py          writes express-ferry.blend next to this file

Metres, Z up, the car flies off along +X. The origin is the spot on the ground where the car gets fired."""
import bpy,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.join(HERE,'..','..','look')]
from brush import *
from town import SEA,SEA2,DEEP,FOAM,NIGHT,WOOD
from harbour import BRASS,RED,GOLD
from mathutils.geometry import tessellate_polygon
FONT=os.path.join(HERE,'..','..','..','screens','fonts','BowlbyOne-Regular.ttf')
F=rot('X',90)                                                          # stands a flat drawing up, facing -Y
SOOT='17202c'
ANGLE,LENGTH,THICK=55.,8.,3.                                           # degrees up, metres, radius at the widest rings
AXIS=V((cos(radians(ANGLE)),0,sin(radians(ANGLE))))
MUZZLE=V((-7.62,0,8.7));BREECH=MUZZLE-AXIS*LENGTH
BARREL=Matrix.Translation(BREECH)@rot('Y',90-ANGLE)                     # its +Z runs up the barrel, its +X is the underside

class Part:
 """One mesh out of three batches, one for each material."""
 def __init__(s,seed):s.enamel,s.brass,s.cedar=Batch(seed),Batch(seed+1),Batch(seed+2)
 def save(s,name,mats):
  me=bpy.data.meshes.new(name);bs=[(b,m) for b,m in zip((s.enamel,s.brass,s.cedar),mats) if b.f];v=[];f=[];k=[];sm=[];c=[]
  for i,(b,m) in enumerate(bs):n=len(v);v+=[tuple(p) for p in b.v];f+=[tuple(n+q for q in p) for p in b.f];k+=[i]*len(b.f);sm+=b.sm;c+=[np.array(q) for q in b.c];me.materials.append(m)
  me.from_pydata(v,[],f);me.polygons.foreach_set('use_smooth',sm);me.polygons.foreach_set('material_index',k)
  a=me.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='CORNER');q=np.ones((len(me.loops),4),'f');q[:,:3]=np.concatenate(c)**2.2
  a.data.foreach_set('color',q.ravel());me.color_attributes.active_color=a;me.color_attributes.render_color_index=0;me.update();return me

def simple(P,tol):
 """Drops the points of an outline that nobody would miss."""
 def go(i,j):
  if j-i<2:return []
  a,d=P[i],P[j%len(P)]-P[i];l=d.length or 1.;q=[abs(d.x*(P[k].y-a.y)-d.y*(P[k].x-a.x))/l if d.length>1e-6 else (P[k]-a).length for k in range(i+1,j)];m=max(range(len(q)),key=q.__getitem__)
  return go(i,i+1+m)+[i+1+m]+go(i+1+m,j) if q[m]>tol else []
 far=max(range(len(P)),key=lambda k:(P[k]-P[0]).length);return [P[k] for k in [0]+go(0,far)+[far]+go(far,len(P))]
def fill(L):
 """Triangles for outlines with holes. Each outline takes its own holes along, because some letters are drawn as two overlapping shapes."""
 area=lambda q:sum(a.x*b.y-a.y*b.x for a,b in zip(q,q[1:]+q[:1]));n=[sum(map(len,L[:i])) for i in range(len(L))];T=[]
 def inside(p,q):return sum((a.y>p.y)!=(b.y>p.y) and p.x<(b.x-a.x)*(p.y-a.y)/(b.y-a.y)+a.x for a,b in zip(q,q[1:]+q[:1]))%2
 hole=[any(o is not q and abs(area(o))>abs(area(q)) and all(inside(p,o) for p in q) for o in L) for q in L]
 for i,q in enumerate(L):
  if hole[i]:continue
  g=[i]+[j for j in range(len(L)) if hole[j] and inside(L[j][0],q)];ids=[n[j]+k for j in g for k in range(len(L[j]))];T+=[[ids[k] for k in t] for t in tessellate_polygon([L[j] for j in g])]
 return T
def letters(b,word,size,col,M,wrap=None,width=None,tol=.024):
 """Flat letters of the game's own font, looking along +Z of M. width: scales the line to that width.
 wrap: a function that bends the drawing round something. tol: how much of the font's roundness may go, in letter heights."""
 cu=bpy.data.curves.new('t','FONT');cu.font=bpy.data.fonts.load(FONT,check_existing=True);cu.size=1.;cu.resolution_u=6;cu.fill_mode='NONE'
 o=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(o);P=[];T=[];x=0.
 def outlines(c):
  cu.body=c;bpy.context.view_layer.update();me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();to={}
  for e in me.edges:
   for i,j in (e.vertices[:],e.vertices[::-1]):to.setdefault(i,[]).append(j)
  loops=[];left=set(to)
  while left:
   i=min(left);q=[i];left.discard(i)
   while True:
    n=next((k for k in to[q[-1]] if k in left),None)
    if n is None:break
    q.append(n);left.discard(n)
   loops.append(simple([me.vertices[k].co.copy() for k in q],tol))
  return loops
 for c in word:
  if c==' ':x+=.3;continue
  L=outlines(c);lo=min(p.x for q in L for p in q);hi=max(p.x for q in L for p in q);L=[[p+V((x-lo,0,0)) for p in q] for q in L];x+=hi-lo+.07
  n=len(P);P+=[p for q in L for p in q];T+=[[n+k for k in t] for t in fill(L)]
 bpy.data.objects.remove(o);bpy.data.curves.remove(cu);a,c=[min(p[i] for p in P) for i in (0,1)],[max(p[i] for p in P) for i in (0,1)];k=width/(c[0]-a[0]) if width else size
 P=[V(((p.x-(a[0]+c[0])/2)*k,(p.y-(a[1]+c[1])/2)*k,0)) for p in P];T=[t if (P[t[1]]-P[t[0]]).cross(P[t[2]]-P[t[0]]).z>0 else t[::-1] for t in T]
 if wrap:                                                              # narrow triangles can tip over when they get bent
  Q=[wrap(p) for p in P]
  for i,t in enumerate(T):
   m=(P[t[0]]+P[t[1]]+P[t[2]])/3;up=(wrap(m+X*.01)-wrap(m)).cross(wrap(m+Y*.01)-wrap(m))
   if (Q[t[1]]-Q[t[0]]).cross(Q[t[2]]-Q[t[0]]).dot(up)<0:T[i]=t[::-1]
  P=Q
 b.add(P,T,col,False,M,0);return (c[1]-a[1])*k
def flat(b,pts,col,M):
 """A painted shape in the XY plane of M, given anticlockwise."""
 b.add([(x,y,0) for x,y in pts],[list(range(len(pts)))],col,False,M,0)
def block(b,p,d,col,M=None):
 """A plain box without chamfers, for small things."""
 x,y,z=[q/2 for q in d];P=[(p[0]+i*x,p[1]+j*y,p[2]+k*z) for i in (-1,1) for j in (-1,1) for k in (-1,1)]
 b.add(P,[[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]],col,False,M,.03,p)
def slab(b,outline,y0,y1,col,edge,M=None):
 """An outline in XZ, given anticlockwise when seen from -Y, as thick as y0 to y1."""
 n=len(outline);P=[(x,y0,z) for x,z in outline]+[(x,y1,z) for x,z in outline]
 b.add(P,[list(range(n)),list(range(n,2*n))[::-1]],col,False,M,0);b.add(P,[[i,n+i,n+(i+1)%n,(i+1)%n] for i in range(n)],edge,False,M)
def hoop(b,r,t,M,cols,n=16,m=5):
 """A ring round the Z of M: lifebuoys, rims and frames."""
 P=[((r+t*cos(tau*j/m))*cos(tau*i/n),(r+t*cos(tau*j/m))*sin(tau*i/n),t*sin(tau*j/m)) for i in range(n) for j in range(m)]
 b.add(P,[[i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m] for i in range(n) for j in range(m)],[cols[(i//2)%len(cols)] for i in range(n) for j in range(m)],True,M)
def disc(r,n=20,a0=0,a1=360):return [(r*cos(radians(a0+(a1-a0)*i/n)),r*sin(radians(a0+(a1-a0)*i/n))) for i in range(n+(a1-a0<360))]

# ---- The cannon
def cannon(S,T):
 b,n=S.enamel,24;r=2.72;body=lambda p:mix(DEEP,SEA,min(max(p.z/5.6,0),1))
 # From the closed end up the outside, over the lip and down into the dark bore. One closed skin.
 prof=[(r,.9),(r,3.),(r,5.55),(r+.1,5.6),(r+.1,5.85),(r+.1,6.33),(r+.1,6.58),(r,6.62),(r,7.3)]
 tone=[body,body,FOAM,FOAM,RED,FOAM,FOAM,SOOT]
 b.lathe(prof,n,tone,BARREL,True,(True,False))
 b.lathe([(2.4,7.75),(2.36,6.3),(2.3,4.6)],n,[lambda p:mix('0b0f16','5a4038',min(max((p.z-4.6)/3.1,0),1)**2)],BARREL,True,(False,False))
 flat(b,disc(2.3,n),'0b0f16',BARREL@at(0,0,4.6))
 S.brass.lathe([(r,7.25),(THICK-.08,7.36),(THICK,7.6),(THICK-.05,LENGTH),(2.52,LENGTH),(2.4,7.75)],n,[BRASS[2],BRASS[0],BRASS[1],BRASS[1],BRASS[2]],BARREL,True,(False,False))
 S.brass.lathe([(.3,-1.),(1.4,-.78),(2.45,-.2),(2.86,.12),(THICK,.3),(THICK,.72),(r,.95)],n,[BRASS[2],BRASS[0],BRASS[0],BRASS[1],BRASS[1],BRASS[0]],BARREL)
 T.brass.lathe([(.4,-1.),(.4,-1.15),(.72,-1.35),(.8,-1.65),(.6,-1.95),(.2,-2.05)],12,[BRASS[2],BRASS[1],BRASS[1],BRASS[0],BRASS[0]],BARREL)
 for i in range(14):                                                    # rivets on the breech ring
  t=tau*(i+.5)/14;T.brass.lathe([(.15,-.02),(.08,.11)],4,'ffd27a',BARREL@at(THICK*cos(t),THICK*sin(t),.51)@rot('Z',degrees(t))@rot('Y',90),False,(False,True))
 # the name on both sides, "this way up" underneath
 for s in (-1,1):
  bend=lambda p,R=r+.03,s=s:V((R*cos(s*(pi/2+(p.y+shift)/R)),R*sin(s*(pi/2+(p.y+shift)/R)),4.27-s*p.x))
  shift=1.22;letters(T.enamel,'EXPRESS',1,FOAM,BARREL,bend,2.62);shift=.2;letters(T.enamel,'FERRY',1,GOLD,BARREL,bend,2.62)
 under=lambda p,R=r+.03:V((R*cos(p.x/R),R*sin(p.x/R),p.y))
 letters(T.enamel,'THIS WAY',1,FOAM,BARREL,lambda p:under(p+V((0,4.95,0))),3.);letters(T.enamel,'UP',1,GOLD,BARREL,lambda p:under(p+V((0,3.85,0))),1.45)
 for x in (-1.35,1.35):T.enamel.add([under(V((x+u,v,0))) for u,v in ((-.17,3.3),(.17,3.3),(.17,3.95),(.46,3.95),(0,4.45),(-.46,3.95),(-.17,3.95))],[[0,1,2,6],[5,6,2,3,4]],GOLD,False,BARREL,0)
 # steam pipe and whistle up the back, because it used to be a funnel
 K=BARREL@rot('Z',32);P=[(-2.6,.0,1.2),(-3.05,.0,1.5),(-3.05,.0,6.9),(-3.3,0,7.25),(-3.3,0,8.3)];T.brass.tube(P,.17,7,[BRASS[1]]*4,K)
 T.brass.lathe([(.17,8.2),(.36,8.3),(.36,8.42),(.2,8.45),(.2,8.55),(.36,8.58),(.36,9.2),(.12,9.42)],7,[BRASS[0],BRASS[1],BRASS[2],SOOT,BRASS[1],BRASS[1],BRASS[0]],K@at(-3.3,0,0),False)
 for z in (2.3,4.4):block(T.brass,(-2.9,0,z),(.5,.62,.2),BRASS[2],K)
 # ---- The carriage: stepped cedar cheeks like on an old ship's gun
 w=S.cedar;dark=mix(WOOD[2],'5b2233',.4)
 cheek=[(-14.9,-3.),(-5.75,-3.),(-5.75,.75),(-6.7,1.),(-7.1,1.9),(-8.2,2.15),(-8.7,3.05),(-9.6,3.3),(-9.95,4.35),(-11.8,4.35),(-12.2,3.35),(-13.2,3.1),(-13.6,2.2),(-14.5,1.95),(-14.9,1.1)]
 for y in (-3.42,3.42):slab(w,cheek,y-.36,y+.36,lambda p:mix(dark,WOOD[1],min(max(p.z/3.4,0),1)),mix(WOOD[1],'ffd9a0',.35))
 w.box((-10.3,0,-1.35),(8.9,6.2,3.3),WOOD[2],None,.05)
 slab(w,[(-9.1,-.5),(-5.85,-.5),(-5.85,.15),(-7.45,2.9),(-7.7,2.9)],-3.08,3.08,lambda p:mix(dark,WOOD[0],min(max(p.z/2.4,0),1)),WOOD[0])
 a=degrees(atan2(2.75,1.6));B=at(-6.65,0,1.525)@rot('Z',90)@rot('X',a)
 block(T.cedar,(0,0,.04),(5.7,2.1,.1),FOAM,B);flat(T.enamel,[(-2.7,-.9),(2.7,-.9),(2.7,.9),(-2.7,.9)],RED,B@at(0,0,.1));letters(T.enamel,'NO REFUNDS',1,FOAM,B@at(0,0,.12),None,5.)
 tr=BREECH+AXIS*2.05;S.brass.lathe([(.62,-4.05),(.62,4.05)],12,BRASS[1],Matrix.Translation(tr)@rot('X',90),True)
 # ---- Paddle wheels, from the days when there was water
 cx,cz,R=-11.2,2.05,2.1
 for s in (-1,1):
  W=at(cx,s*3.78,cz)@rot('X',90*-s)
  S.enamel.lathe([(R,-.05),(R,1.)],20,mix(DEEP,NIGHT,.35),W,False,(False,False));fan=[(0,0,1.)]+[(R*cos(tau*i/20),R*sin(tau*i/20),1.) for i in range(20)]
  S.enamel.add(fan,[[0,1+i,1+(i+1)%20] for i in range(20)],[(SEA,mix(SEA,DEEP,.55))[(i//2)%2] for i in range(20)],False,W)
  hoop(T.enamel,R+.12,.16,W@at(0,0,1.),[RED],20,4)
  for i in range(10):
   q=W@rot('Z',36*i);T.enamel.add([(.5,-.12,1.),(R,-.12,1.),(R,.12,1.),(.5,.12,1.),(.5,0,1.13),(R,0,1.13)],[[0,1,5,4],[2,3,4,5]],[FOAM,mix(FOAM,WOOD[0],.25)],False,q);block(T.cedar,(R+.3,0,.55),(.62,.16,1.3),WOOD[i%3],q)
  T.brass.lathe([(.62,.98),(.62,1.2),(.4,1.32),(.4,1.5),(.15,1.6)],8,[BRASS[0],BRASS[1],BRASS[2],BRASS[1]],W,False,(False,True))
 # ---- A pressure gauge on the pipe that is not worried at all
 G=K@at(-3.3,0,3.35)@rot('Z',-90)@F;T.brass.lathe([(.95,-.25),(.95,.12),(.82,.18)],16,[BRASS[1],BRASS[0]],G,False,(True,False));flat(T.enamel,disc(.82,16),FOAM,G@at(0,0,.15))
 flat(T.enamel,disc(.72,5,-40,40)+disc(.48,5,-40,40)[::-1],RED,G@at(0,0,.17));flat(T.enamel,[(-.14,-.1),(.64,-.035),(.64,.035),(-.14,.1)],SOOT,G@at(0,.1,.19)@rot('Z',-10));letters(T.enamel,'FINE',1,NIGHT,G@at(-.04,-.42,.18),None,.85)
 # ---- The fuse, lit
 P=[BARREL@V(p) for p in ((-2.95,0,.5),(-3.5,0,.55),(-3.75,0,1.),(-4.15,.15,1.1),(-4.35,.3,.75))];T.enamel.tube(P,.09,6,[FOAM,RED])
 for q,c,k,m in ((.7,'ff7a22',0,16),(.42,'fff0a0',11,12)):
  for z,turn in ((-1,0),(1,0),(-1,90),(1,90)):T.enamel.add([(0,0,z*q*.42)]+[((q if i%2 else q*.55)*cos(tau*i/m),(q if i%2 else q*.55)*sin(tau*i/m),0) for i in range(m)],[[0,1+i,1+(i+1)%m][::z] for i in range(m)],c,False,Matrix.Translation(P[-1])@rot('Z',turn)@rot('X',90)@rot('Z',k)@at(0,0,z*(.13 if m==12 else 0)))
 # ---- The anchor: parking brake
 A=at(-15.75,3.42,-.35)@rot('Y',14);T.brass.tube([(0,0,.3),(0,0,2.9)],.16,7,BRASS[0],A);hoop(T.brass,.32,.08,A@at(0,0,3.2)@rot('X',90),[BRASS[1]],10,4);block(T.cedar,(0,0,2.5),(.24,1.5,.24),WOOD[1],A)
 T.brass.tube([(0,1.25*sin(radians(t)),1.45-1.25*cos(radians(t))) for t in range(-75,76,25)],[.09,.15,.19,.21,.19,.15,.09],7,BRASS[0],A)
 for s in (-1,1):T.brass.add([(-.13,s*.86,1.05),(.13,s*.86,1.05),(0,s*1.5,.92),(0,s*1.28,1.62)],[[0,1,2],[0,1,3],[0,2,3],[1,2,3]],BRASS[1],False,A,.02,(0,s*1.2,1.15))

# ---- One passenger who can fly by himself, but bought a ticket
def gull(b,M):
 white,grey='fff6e6','9fb4bd'
 b.lathe([(.06,0),(.3,.12),(.43,.42),(.38,.72),(.22,.95),(.2,1.04)],10,[mix(white,grey,.35),white,white,white,white],M,True,(True,False),0,.86)
 b.lathe([(.19,.98),(.29,1.12),(.31,1.3),(.24,1.46),(.08,1.54)],10,white,M,True,(False,True));b.lathe([(.32,1.33),(.3,1.45),(.2,1.57),(.06,1.62)],10,'8a4a2a',M,True,(True,True))
 for s in (-1,1):
  b.add([(.08,s*.36,.82),(.1,s*.44,.5),(-.3,s*.36,.24),(-.78,s*.14,.2),(-.3,s*.4,.62),(-.1,s*.3,.5)],[[0,1,4],[1,2,4],[2,3,4],[0,4,5],[4,3,5],[3,2,5],[2,1,5],[1,0,5]],[grey,grey,mix(grey,NIGHT,.6),grey,grey,grey,grey,grey],False,M,.02,(-.25,s*.36,.5))
  b.tube([(.02,s*.13,.1),(.05,s*.14,-.24)],.035,5,'f2963c',M);b.add([(-.06,s*.14,-.24),(.3,s*.02,-.24),(.3,s*.27,-.24),(.05,s*.14,-.17)],[[0,1,2],[0,1,3],[1,2,3],[2,0,3]],'f2963c',False,M,.02,(.12,s*.14,-.22))
  E=M@at(.245,s*.13,1.27)@rot('Z',s*22)@rot('Y',90);b.lathe([(.125,-.04),(.125,.06),(.09,.085)],8,[GOLD,GOLD],E,False,(False,False));flat(b,disc(.095,8),'d8f2f4',E@at(0,0,.07));flat(b,disc(.045,8),'141a22',E@at(0,-s*.01,.082))
 b.add([(.26,-.075,1.13),(.26,.075,1.13),(.24,0,1.22),(.62,0,1.06),(.26,0,1.07)],[[0,3,2],[2,3,1],[1,3,4],[4,3,0],[0,2,1],[0,1,4]],'f2963c',False,M,.02,(.33,0,1.12))
 hoop(b,.24,.075,M@at(0,0,1.0),[RED],10,4)
 b.add([(-.2,-.06,1.03),(-.2,.1,1.03),(-.62,.02,1.2),(-.98,.12,1.1),(-1.02,-.1,1.2),(-.6,-.16,1.12)],[[0,1,2],[0,2,5],[5,2,3],[5,3,4]],RED,False,M);b.add([(-.2,-.06,1.),(-.2,.1,1.),(-.62,.02,1.17),(-.98,.12,1.07),(-1.02,-.1,1.17),(-.6,-.16,1.09)],[[2,1,0],[5,2,0],[3,2,5],[4,3,5]],mix(RED,NIGHT,.2),False,M)

# ---- The ticket booth, a striped beach hut
def booth(S,T,M):
 b,t=S.enamel,T.enamel;w,d,h=1.5,1.35,3.1
 S.cedar.box((0,0,-1.35),(2*w+.5,2*d+.5,3.2),WOOD[1],M,.08)
 for side,(a,c) in enumerate(((w,d),(d,w),(w,d),(d,w))):
  Q=M@rot('Z',90*side);n=6
  for i in range(n):
   u,v=-a+2*a*i/n,-a+2*a*(i+1)/n;b.add([(u,-c,.2),(v,-c,.2),(v,-c,h),(u,-c,h)],[[0,1,2,3]],lambda p,k=(RED,FOAM)[(i+side)%2]:mix(mix(k,'5b2233',.3),k,min(p.z/1.3,1)),False,Q)
 b.box((0,0,h+.1),(2*w+.5,2*d+.5,.24),SEA,M,.05);ov=.42;P=[(x*(w+ov),y*(d+ov),h+.2) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(-.45,0,h+1.15),(.45,0,h+1.15)]
 b.add(P,[[0,1,5,4],[1,2,5],[2,3,4,5],[3,0,4],[3,2,1,0]],[SEA,mix(SEA,DEEP,.45),mix(SEA,DEEP,.3),SEA2,DEEP],False,M)
 t.lathe([(.27,h+.7),(.27,h+1.35),(.3,h+1.36),(.3,h+1.6),(.3,h+1.62),(.3,h+1.85)],9,[RED,FOAM,FOAM,SOOT,SOOT],M@at(.85,.1),False)
 # the window: dark inside, a counter, and a note
 t.add([(-1.,-d-.03,1.25),(1.,-d-.03,1.25),(1.,-d-.03,2.6),(-1.,-d-.03,2.6)],[[0,1,2,3]],lambda p:NIGHT,False,M)
 for x in (-1.03,1.03):block(T.cedar,(x,-d-.05,1.92),(.15,.16,1.5),WOOD[1],M)
 block(T.cedar,(0,-d-.05,2.66),(2.3,.18,.16),WOOD[1],M);S.cedar.box((0,-d-.22,1.2),(2.5,.56,.14),WOOD[0],M,.03)
 N=M@at(.03,-d-.13,1.8)@rot('Y',4)@F;block(t,(0,0,0),(1.62,.98,.05),FOAM,N);letters(t,'BACK IN',1,NIGHT,N@at(0,.27,.04),None,1.);letters(t,'6 SECONDS',1,RED,N@at(0,-.12,.04),None,1.42)
 # striped awning, solid enough to look at from both sides
 for i in range(7):
  u,v=-1.26+.36*i,-.9+.36*i;c=(FOAM,GOLD)[i%2];q=[(u,-d-.02,3.08),(v,-d-.02,3.08),(v,-d-.86,2.84),(u,-d-.86,2.84),(v,-d-.86,2.66),((u+v)/2,-d-.86,2.58),(u,-d-.86,2.66)];t.add(q,[[3,2,1,0],[6,5,4,2,3]],c,False,M);t.add([(x,y+.02,z-.03) for x,y,z in q],[[0,1,2,3],[3,2,4,5,6]],mix(c,'5b2233',.35),False,M)
 K=M@at(0,-d-.62,h+.72)@rot('X',-4)@F;t.box((0,0,0),(3.3,.92,.14),FOAM,K,.05);flat(t,[(-1.56,-.38),(1.56,-.38),(1.56,.38),(-1.56,.38)],DEEP,K@at(0,0,.08));letters(t,'TICKETS',1,GOLD,K@at(0,0,.1),None,2.6)
 for x in (-1.2,1.2):block(T.cedar,(x,-d-.45,h+.3),(.12,.3,.7),WOOD[1],M)
 # a door for the staff, a porthole on the other side
 D=M@at(w+.02,.1,0)@rot('Z',90)@F;flat(t,[(-.62,.2),(.62,.2)]+[(.62*cos(a),1.75+.62*sin(a)) for a in np.linspace(0,pi,9)],GOLD,D);flat(t,[(-.5,.25),(.5,.25)]+[(.5*cos(a),1.75+.5*sin(a)) for a in np.linspace(0,pi,9)],DEEP,D@at(0,0,.02));block(T.brass,(.34,1.25,.06),(.12,.12,.12),BRASS[1],D)
 O=M@at(-w-.03,0,1.95)@rot('Z',-90)@F;flat(t,disc(.5,14),NIGHT,O);hoop(t,.56,.14,O@at(0,0,.04),[FOAM,RED],16,4)
 # luggage that wants to come along
 for x,y,z,s,c,a in ((1.35,-2.35,.26,(1.15,.42,.8),'a8502f',12),(1.28,-2.35,.9,(.8,.38,.5),SEA,-8),(.35,-2.5,.2,(.6,.4,.68),GOLD,-16)):
  Q=M@at(x,y,z+.15)@rot('Z',a);T.enamel.box((0,0,0),s,c,Q,.08);t.tube([(-.16,0,s[2]/2-.02),(-.13,0,s[2]/2+.13),(.13,0,s[2]/2+.13),(.16,0,s[2]/2-.02)],.035,4,NIGHT,Q)
  for q in (-.3,.3):block(t,(q*s[0],0,0),(.09,s[1]+.04,s[2]+.03),FOAM if c!=GOLD else RED,Q)

# ---- The big sign and the timetable
def billboard(T,M):
 b=T.enamel
 for x in (-3.,3.):
  T.cedar.tube([(x,.22,-3.),(x,.22,7.5)],[.26,.2],7,WOOD[1],M);b.lathe([(.3,0),(.3,.45)],7,FOAM,M@at(x,.22,1.),False);b.lathe([(.3,0),(.3,.45)],7,SEA,M@at(x,.22,1.45),False);T.brass.lathe([(.28,7.4),(.34,7.6),(.26,7.88),(.04,8.02)],8,GOLD,M@at(x,.22))
  T.cedar.tube([(x,.3,4.6),(x,2.5,-2.6)],.14,6,WOOD[2],M)
 b.box((0,0,4.7),(7.9,.2,4.7),FOAM,M,.1);B=M@at(0,-.12,4.7)@F
 flat(b,[(-3.75,.72),(3.75,.72),(3.75,2.15),(-3.75,2.15)],DEEP,B);flat(b,[(-3.75,-1.02),(3.75,-1.02),(3.75,.6),(-3.75,.6)],RED,B);flat(b,[(-3.75,-2.15),(3.75,-2.15),(3.75,-1.14),(-3.75,-1.14)],DEEP,B)
 letters(b,'EXPRESS FERRY',1,FOAM,B@at(0,1.43,.02),None,6.9);letters(b,'6 SECONDS',1,GOLD,B@at(0,-.21,.02),None,6.6);letters(b,'NO WATER NEEDED',1,FOAM,B@at(0,-1.64,.02),None,6.7)
 for y in (3.,6.4):block(T.cedar,(0,.2,y),(7.2,.2,.3),WOOD[2],M)
 letters(b,'WRONG SIDE',1,RED,M@at(0,.115,4.72)@rot('Z',180)@F,None,5.2)
 hoop(b,.62,.17,M@at(3.,-.16,1.72)@F,[FOAM,RED],16,4)
 # the car's way, drawn on top: a flight in one line
 A=[(-3.1+.62*i,7.2+2.05*(1-((i-4.5)/4.5)**2)) for i in range(10)]
 for i in (1,3,5):T.enamel.tube([(A[i][0],0,A[i][1]),(A[i+1][0],0,A[i+1][1])],.1,4,GOLD,M,False)
 x,z=A[7];Q=M@at(x,0,z)@rot('Y',35)@Matrix.Scale(1.3,4);block(b,(0,0,.12),(.95,.34,.26),RED,Q);block(b,(-.08,0,.38),(.45,.3,.28),FOAM,Q)
 for q in (-.3,.3):b.lathe([(.2,-.24),(.2,.24)],7,SOOT,Q@at(q,0,-.06)@F,False)
def timetable(T,M):
 b=T.enamel
 for x in (-1.75,1.75):T.cedar.tube([(x,.12,-3.),(x,.12,4.25)],.15,7,WOOD[1],M)
 b.box((0,0,2.75),(4.5,.22,2.9),FOAM,M,.07);B=M@at(0,-.13,2.75)@F;flat(b,[(-2.1,.62),(2.1,.62),(2.1,1.3),(-2.1,1.3)],RED,B);letters(b,'DEPARTURES',1,FOAM,B@at(0,.96,.02),None,3.6)
 flat(b,[(-2.1,-.72),(2.1,-.72),(2.1,.54),(-2.1,.54)],NIGHT,B);letters(b,'NOW',1,GOLD,B@at(0,-.09,.02),None,2.7)
 for i in range(2):flat(b,[(-2.1,-1.04-.32*i),(2.1,-1.04-.32*i),(2.1,-.77-.32*i),(-2.1,-.77-.32*i)],mix(NIGHT,DEEP,.4),B)
 letters(b,'STILL NOW',1,RED,M@at(0,.125,2.75)@rot('Z',180)@F,None,2.9)
 C=M@at(0,-.05,5.05)@F;b.lathe([(.8,-.2),(.88,-.1),(.88,.1),(.78,.17)],16,[SEA,SEA,GOLD],C,False,(True,False));flat(b,disc(.78,16),FOAM,C@at(0,0,.15))
 for i in range(12):flat(b,[(.6,-.04),(.72,-.04),(.72,.04),(.6,.04)],NIGHT,C@rot('Z',30*i)@at(0,0,.17))
 for a,l,w in ((90,.58,.045),(90-36,.4,.06)):flat(b,[(-.1,-w),(l,-w*.5),(l,w*.5),(-.1,w)],RED,C@rot('Z',a)@at(0,0,.18+w))
 block(T.cedar,(0,.05,4.25),(.3,.2,.3),WOOD[1],M)

# ---- Two painted floors you drive over
def floor(b,r,rings,skirt,n=40):
 """Rings from the middle outwards: (radius, colour). A gentle edge, and a skirt for uneven ground."""
 h=.1;k=[q for q,_ in rings][::-1];c=[q for _,q in rings][::-1]
 b.lathe([(r+.35,-skirt),(r+.35,-.04),(r,h)]+[(q,h) for q in k[1:]],n,[mix(NIGHT,DEEP,.3),mix(c[0],NIGHT,.3)]+c[:-1],None,False,(True,False));flat(b,disc(k[-1],n),c[-1],at(0,0,h))
def round_text(b,word,size,r,col,turn,span,z):
 """Written round a circle, to be read from outside."""
 letters(b,word,size,col,at(0,0,z)@rot('Z',turn),lambda p:V(((r-p.y)*sin(p.x/r),-(r-p.y)*cos(p.x/r),0)),span)
def boarding(S,T):
 floor(S.enamel,4.6,[(2.75,DEEP),(3.05,FOAM),(4.3,RED),(4.6,FOAM)],.6,30)
 for i in range(3):round_text(T.enamel,'STAND HERE',1,3.68,FOAM,90+120*i,5.6,.13)
 for i in range(3):x=-1.75+1.15*i;T.enamel.add([(x-.45,-1.25,0),(x+.1,-1.25,0),(x+1.25,0,0),(x+.1,1.25,0),(x-.45,1.25,0),(x+.7,0,0)],[[0,1,2,5],[5,2,3,4]],GOLD,False,at(0,0,.13),0)
def landing():
 P=Part(90);b=P.enamel;floor(b,5.65,[(1.2,GOLD),(2.35,RED),(3.5,FOAM),(5.35,DEEP),(5.65,FOAM)],2.6)
 for i in range(3):round_text(b,'ARRIVALS',1,4.42,FOAM,120*i-90,6.2,.13)
 for i in range(3):a=radians(120*i);flat(b,[(-.55,-.35),(.55,-.35),(0,.6)],GOLD,at(4.42*cos(a),4.42*sin(a),.13)@rot('Z',120*i+90))
 for s in (-1,1):                                                      # somebody was here before you
  for i in range(7):x=-3.1+.52*i;b.add([(x,s*.95-.24,0),(x+.36,s*.95-.24,0),(x+.46,s*.95+.24,0),(x+.1,s*.95+.24,0)],[[0,1,2,3]],SOOT,False,at(0,0,.13)@rot('Z',4),0)
 return P

def make(mats):
 S,T=Part(10),Part(50);cannon(S,T);boarding(S,T)
 lip=BARREL@V((-2.75,0,LENGTH));gull(T.enamel,Matrix.Translation(lip+V((-.1,0,.42)))@rot('Z',-20)@Matrix.Scale(1.4,4))
 hut=at(-7.6,-10.4)@rot('Z',112);booth(S,T,hut);billboard(T,at(-8.6,10.6)@rot('Z',72));timetable(T,at(-2.6,-12.6)@rot('Z',140))
 # bunting from the cannon's mouth to the booth and the sign
 for a,c in ((BARREL@V((-1.7,-2.5,7.7)),hut@V((.85,.1,4.9))),(BARREL@V((-1.7,2.5,7.7)),V((-9.2,7.9,7.75)))):
  q=[a.lerp(c,t)-Z*(1.1*4*t*(1-t)) for t in np.linspace(0,1,9)];T.enamel.tube(q,.03,3,[FOAM],None,True,False)
  for i in range(8):
   m=q[i].lerp(q[i+1],.5);e=(q[i+1]-q[i]).normalized()*.3
   for k in (1,-1):T.enamel.add([p+e.cross(Z)*.04*k for p in (m-e,m+e,m-Z*.75)],[[0,2,1][::k]],(RED,FOAM,GOLD,SEA)[i%4],False,None,0)
 return {'Express ferry':S.save('Express ferry',mats),'Express ferry • trim':T.save('Express ferry • trim',mats),'Express ferry landing':landing().save('Express ferry landing',mats)}

if __name__=='__main__':
 bpy.ops.wm.read_factory_settings(use_empty=True)
 paint=painted('Redwater enamel',.98,.42,0,.014);brass=painted('Redwater brass',.7,.27,0,.01);brass.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.35;cedar=painted('Redwater cedar',1.5,.66,0,.024)
 s=bpy.context.scene;s.name='Express ferry'
 for n,m in make((paint,brass,cedar)).items():
  o=bpy.data.objects.new(n,m);s.collection.objects.link(o);o['solid']=0 if 'trim' in n else 1
  if 'landing' in n:o.location=(26,0,0)
  print('%-24s %5d triangles, %d materials'%(n,sum(len(p.vertices)-2 for p in m.polygons),len(m.materials)))
 for f in list(bpy.data.fonts):bpy.data.fonts.remove(f)
 bpy.ops.outliner.orphans_purge(do_recursive=True)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.environ.get('SAVE_AS') or os.path.join(HERE,'express-ferry.blend'),compress=True)
