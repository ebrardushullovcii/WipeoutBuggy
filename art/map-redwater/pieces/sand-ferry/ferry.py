"""The Sand Ferry: a landing ferry that got here without a sea, on two giant caterpillar tracks.

  blender -b --python-exit-code 1 -P pieces/sand-ferry/ferry.py          from art/map-redwater; writes sand-ferry.blend and sand-ferry-lods.blend

Bow along +X, origin on the ground in the middle, metres. `Sand ferry` stops the car, `Sand ferry • trim` doesn't.
Everything on the port side (+Y) and the starboard side (-Y) goes through s = 1 or -1."""
import bpy,bmesh,sys,os
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__));LOOK=os.path.join(HERE,'..','..','look');sys.path[:0]=[LOOK]
from brush import *
from town import SEA,SEA2,DEEP,FOAM,WOOD,NIGHT
from harbour import BRASS,RED,GOLD,umbrella
PLUM='4a2c3a';PINK='e8917f'
FONT_FILE=os.path.join(HERE,'..','..','..','screens','fonts','BowlbyOne-Regular.ttf');FONT=bpy.data.fonts.load(FONT_FILE)

# ---- The shape a car drives on. Slopes of the deck from the bow to the stern: (metres from the tip, slope)
STEEP=.345                                                              # 19 degrees
SLOPES=[(-1.2,.10),(0,.16),(1.3,STEEP),(10.55,STEEP),(13.2,0),(16.4,0),(19.8,.13),(20.4,.13),(21.9,-STEEP),(33.3,-STEEP),(34.6,-.16),(35.8,-.10)]
_u=np.arange(-1.2,35.8001,.05);_s=np.interp(_u,*np.array(SLOPES).T);_z=np.r_[0,np.cumsum((_s[1:]+_s[:-1])*.025)];_z-=np.interp(0,_u,_z);MID=17.3
def deck(x):return float(np.interp(MID-x,_u,_z))
LANE=4.1;FOOT=5.7;LEAN=.085                                              # half the flat deck, half the width on the ground, how far the sides lean
PEAK=8.6                                                                 # where the painted bulwark is highest
FADE=3.;RAIL=.93;FULL=8.;TIP=16.                                                 # the solid rail: its height, where it starts to run out and where it is gone
# The numbers in the next five functions come from a search over about 250 shapes, driven by the test car of check.py:
# a steep rail that rises slowly from the ramp's end, and a hull that flares out at its foot. Change them only with check.py at hand.
def soft(q):q=min(max(q,0),1);return q*q*(3-2*q)
def wall(x):
 """Height of the solid rail over the deck."""
 q=(TIP-abs(x))/(TIP-FULL);return RAIL*(min(max(q,0),1)+soft(q))/2
def rim(x):
 """Outer top edge of the hull: y, z."""
 r=wall(x);return LANE+.5+.9*min(r/.85,1),deck(x)+r
def flare(x,q):
 """How far out the hull's side is over the ramps, from its top (q=0) to the ground (q=1)."""
 y=rim(x)[0];return y+(FOOT+.6*soft((abs(x)-9.7)/FADE)-y)*q**1.6
def sheer(x):
 """How far the painted bulwark stands above the solid rail. High at both ends, like on a ship. It doesn't stop a car."""
 a=abs(x);return 1.85*(max(0,(a-3.2)/(PEAK-3.2))**1.8 if a<PEAK else max(0,1-((a-PEAK)/(13.3-PEAK))**2)**.8)
R_=1.45;AX=9.6                                                          # track: radius of its ends, half the distance between their axles
def track(z,x=0.):return FOOT-LEAN*z-.45*(max(abs(x)-AX,0)/R_)**2          # its ends turn in a little, so a car slides past them

FINE=True                                                                # False builds the lighter version for far away
class Round(Batch):
 """Round things get more corners up close."""
 def lathe(s,prof,n,*a,**k):Batch.lathe(s,prof,round(n*1.7) if FINE and n>6 else n,*a,**k)
 def tube(s,path,r,n,*a,**k):Batch.tube(s,path,r,min(round(n*1.6),12) if FINE and n>3 else n,*a,**k)
class Kit:
 """One mesh made of several batches, one for each material."""
 def __init__(k,seed,kind=Batch):k.parts={m:kind(seed+i) for i,m in enumerate(('enamel','cedar','brass'))};k.enamel,k.cedar,k.brass=k.parts.values()
 def save(k,name,mats):
  used=[(b,mats[m]) for m,b in k.parts.items() if b.f];v=[];f=[];sm=[];c=[];mi=[]
  for i,(b,_) in enumerate(used):f+=[tuple(q+len(v) for q in g) for g in b.f];v+=b.v;sm+=b.sm;c+=b.c;mi+=[i]*len(b.f)
  a=Batch();a.v,a.f,a.sm,a.c=v,f,sm,c;me=a.save(name,used[0][1])
  for _,m in used[1:]:me.materials.append(m)
  me.polygons.foreach_set('material_index',mi);me.validate();me.update();return me
def face(b,pts,col,out,smooth=False,jit=.03):
 """One face that looks towards `out`."""
 P=[V(p) for p in pts];n=sum(((P[i]-P[0]).cross(P[i+1]-P[0]) for i in range(1,len(P)-1)),V());b.add(P if n.dot(V(out))>0 else P[::-1],[list(range(len(P)))],col,smooth,None,jit)
def strip(b,a,c,col,out,smooth=False):
 """Quads between two lines of points. col: one colour or one for each quad."""
 for i in range(len(a)-1):face(b,[a[i],a[i+1],c[i+1],c[i]],col[i%len(col)] if isinstance(col,list) else col,out,smooth)
def side(s,x,z,y,lean=LEAN):
 """A frame on the ship's side: +X to the reader's right, +Y up, +Z out of the wall."""
 o=V((0,s,lean)).normalized();r=V((-s,0,0));u=o.cross(r);return Matrix.Translation((x,s*y,z))@Matrix((r,u,o)).transposed().to_4x4()
def letters(b,word,size,col,place,depth=0.,edge=None,wide=1.):
 """Letters in the game's font as plain triangles. place(u, v, height) says where a point goes."""
 cu=bpy.data.curves.new('t','FONT');cu.body=word;cu.font=FONT;cu.size=size;cu.align_x='CENTER';cu.align_y='CENTER';cu.resolution_u=1;cu.space_character=1.05
 o=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
 m=bmesh.new();m.from_mesh(me);bmesh.ops.remove_doubles(m,verts=m.verts,dist=1e-4*size);bmesh.ops.dissolve_limit(m,angle_limit=radians(14),verts=m.verts,edges=m.edges);bmesh.ops.triangulate(m,faces=m.faces);m.verts.index_update()
 y=[v.co.y for v in m.verts];mid=(min(y)+max(y))/2;P=[(v.co.x*wide,v.co.y-mid) for v in m.verts];k=len(P)
 up=V(place(.1,0,0))-V(place(0,0,0));up=up.cross(V(place(0,.1,0))-V(place(0,0,0)))
 F=[[v.index for v in f.verts] for f in m.faces];F=[f if f_.normal.z>0 else f[::-1] for f,f_ in zip(F,m.faces)];b.add([place(u,v,depth) for u,v in P],F,col,False,None,0)
 if depth:
  E=[(l.vert.index,l.link_loop_next.vert.index) for e in m.edges if len(e.link_loops)==1 for l in e.link_loops];b.add([place(u,v,h) for h in (0,depth) for u,v in P],[[i,j,k+j,k+i] for i,j in E],mix(col,PLUM,.4) if edge is None else edge,False,None,0)
 m.free();bpy.data.objects.remove(o);bpy.data.curves.remove(cu)
def on(M):return lambda u,v,h:M@V((u,v,h))
def buoy(b,M,r,t,cols=(RED,FOAM),n=16,rope=None):
 """A lifebuoy lying against a wall: only the half that shows. rope: the batch that gets its rope."""
 parts=6 if n==12 else 8;n=n*5//3 if FINE else n;m=6 if FINE else 4
 q=[(r+t*cos(pi*i/(m-1)),(.9 if FINE else 1.)*t*sin(pi*i/(m-1))) for i in range(m)] if FINE else [(r+t,0),(r+.55*t,.85*t),(r-.55*t,.85*t),(r-t,0)];P=[(a*cos(tau*i/n),a*sin(tau*i/n),h) for a,h in q for i in range(n)]
 b.add(P,[[k*n+i,k*n+(i+1)%n,k*n+n+(i+1)%n,k*n+n+i] for k in range(m-1) for i in range(n)],[cols[(i*parts//n)%2] for k in range(m-1) for i in range(n)],True,M)
 if FINE and rope:
  for i in range(4):
   a=tau*(i+.5)/4;rope.tube([((r+t*(.55+.75*sin(pi*j/4)))*cos(a+(j/4-.5)*1.45),(r+t*(.55+.75*sin(pi*j/4)))*sin(a+(j/4-.5)*1.45),t*(.86-.5*sin(pi*j/4))) for j in range(5)],.05*t/.31+.012,3,'fff1cf',M,True,False)
def ball(b,p,r,col,n=10,rows=6,M=None,sx=1.,sy=1.,sz=1.):
 T=(M or Matrix())@at(*p)@Matrix.Diagonal((sx,sy,sz,1));b.lathe([(max(r*sin(pi*i/rows),1e-4),-r*cos(pi*i/rows)) for i in range(rows+1)],n,col,T,True,(False,False))
def bar(b,M,w,h,d,col,z=0.):
 """A flat plate on a wall: front and four edges."""
 x,y=w/2,h/2;b.add([(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z),(-x,-y,z+d),(x,-y,z+d),(x,y,z+d),(-x,y,z+d)],[[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],[col]+[mix(col,PLUM,.18)]*4,False,M,.02)
def sheet(b,pts,faces,col,gap=.006):
 """A thin sheet with a front and a back of its own."""
 P=[V(p) for p in pts];n=(P[faces[0][1]]-P[faces[0][0]]).cross(P[faces[0][2]]-P[faces[0][0]]).normalized()*gap;b.add([p+n for p in P],faces,col);b.add([p-n for p in P],[f[::-1] for f in faces],col)

# ---- What stops the car
def rows():
 """Cuts across the ship, one for each plank, closer together where the deck bends."""
 x=[MID+1.2]
 while x[-1]>-MID-1.2:u=MID-x[-1];bend=u<6.4 or 10.5<u<13.3 or 19.6<u<22.2 or u>28.2;x.append(x[-1]-(.62 if bend else .92))
 x[-1]=-MID-1.2
 for q in (9.7,-9.7):i=min(range(len(x)),key=lambda i:abs(x[i]-q));x[i]=q
 return x
def hull(k):
 X_=rows();E_,D_=k.enamel,k.cedar;seas={1:({},[]),-1:({},[])};sea=lambda p:mix(DEEP,SEA,min(max((p.z+.2)/3.4,0),1))
 for i,(x0,x1) in enumerate(zip(X_,X_[1:])):
  z0,z1=deck(x0),deck(x1);end=min(MID-x0,x1+MID)
  c=(RED if i%2 else FOAM) if end<.9 else mix(WOOD[(i*7)%3],'ffd9a0',.12+.06*(i%3));face(D_,[(x0,-LANE,z0),(x0,LANE,z0),(x1,LANE,z1),(x1,-LANE,z1)],c,(0,0,1))
  for s in (-1,1):
   def cut(x):
    r=wall(x);d=deck(x);y,t=rim(x);return [(x,s*LANE,d),(x,s*(LANE+.03*r),d+.3*r),(x,s*(LANE+.1*r),t),(x,s*(LANE+.1*r+.14),t),(x,s*(y-.2),t),(x,s*y,t)]
   a,b=cut(x0),cut(x1);stripe=RED if (i//2)%2 else FOAM
   for j,c in enumerate((stripe,mix(FOAM,WOOD[0],.14),GOLD,mix(WOOD[i%3],'ffd9a0',.35),GOLD)):
    q=[a[j],a[j+1],b[j+1],b[j]];q=[p for i,p in enumerate(q) if (V(p)-V(q[i-1])).length>1e-6];len(q)>2 and face(E_,q,c,(0,-s if j<2 else 0,.6 if j<2 else 1))
   def outer(x):
    y,t=rim(x)
    if max(abs(x0),abs(x1))<=9.7:return [(x,s*y,t),(x,s*(y+.02),t-.42),(x,s*(y+.06),min(3.12,t-.5)),(x,s*4.76,min(3.12,t-.5)-.1),(x,s*4.86,-1.)]      # room for the tracks
    f=min(0,t-.1);return [(x,s*flare(x,q),t+(f-t)*q) for q in (0,min(.42/(t-f),.25),.6,1)]+[(x,s*(FOOT+.7),-1.)]
   a,b=outer(x0),outer(x1)
   for j in range(len(a)-1):                                            # two triangles, so the paint on top knows exactly where the hull is
    for q in ((a[j],a[j+1],b[j+1]),(a[j],b[j+1],b[j])):
     if not j:face(E_,q,FOAM,(0,s,.1),False,.008);continue
     n=(V(q[1])-V(q[0])).cross(V(q[2])-V(q[0]));seen,tris=seas[s];tris.append([seen.setdefault(tuple(round(c,5) for c in p),len(seen)) for p in (q if n.y*s>0 else q[::-1])])
 for seen,tris in seas.values():E_.add(list(seen),tris,sea,True,None,0)                      # one smooth skin of sea
 for x in (X_[0],X_[-1]):face(E_,[(x,-FOOT-.7,-1),(x,FOOT+.7,-1),(x,FOOT+.6,deck(x)-.1),(x,rim(x)[0],deck(x)),(x,-rim(x)[0],deck(x)),(x,-FOOT-.6,deck(x)-.1)],DEEP,(x,0,0))
def loop(r,n=8):
 """The track's outline at the radius r, counter-clockwise from the bottom of the bow end."""
 return [(AX+r*sin(pi*i/n),R_-r*cos(pi*i/n)) for i in range(n+1)]+[(-AX-r*sin(pi*i/n),R_+r*cos(pi*i/n)) for i in range(n+1)]
def tracks(k,tips=False):
 """tips: only the tread at the very ends, where it runs into the hull. It's for the eye, because a car could catch on it."""
 for s in (-1,1):
  A,B,C=loop(R_),loop(R_-.1),loop(R_-.33);n=len(A)
  for i in range(n):
   j=(i+1)%n;(x0,z0),(x1,z1)=A[i],A[j];o=V((x0+x1,0,0)) if abs(x0-x1)<5 else V();o=V(((z1-z0),0,-(x1-x0)))
   if abs(x0-x1)>5 and z0>.01 and not tips:face(k.enamel,[(x0,s*4.8,z0),(x1,s*4.8,z1),(x1,s*(track(z1,x1)-.1),z1),(x0,s*(track(z0,x0)-.1),z0)],mix(PLUM,WOOD[2],.35),o)
   if (max(abs(x0),abs(x1))>10.3)!=tips:continue
   (u0,w0),(u1,w1)=B[i],B[j];face(k.enamel,[(x0,s*(track(z0,x0)-.1),z0),(x1,s*(track(z1,x1)-.1),z1),(u1,s*track(w1,u1),w1),(u0,s*track(w0,u0),w0)],mix(PLUM,WOOD[2],.6),o+V((0,s*o.length,0)))
   (p0,q0),(p1,q1)=C[i],C[j];face(k.enamel,[(u0,s*track(w0,u0),w0),(u1,s*track(w1,u1),w1),(p1,s*track(q1,p1),q1),(p0,s*track(q0,p0),q0)],mix(PLUM,WOOD[2],.45),(0,s,0))
  for q in [] if tips else [(i,i+1,8-i-1,8-i) for i in range(4)]+[(0,8,9,17)]+[(9+i,9+i+1,17-i-1,17-i) for i in range(4)]:face(k.enamel,[(C[i][0],s*track(C[i][1],C[i][0]),C[i][1]) for i in dict.fromkeys(q)],mix(NIGHT,PLUM,.45),(0,s,0),False,0)
def tower(b,rings,cols):
 """Walls between outlines of the same number of points: [(points, z)]. cols: one for each wall, then the top."""
 for (P,z),(Q,w),c in zip(rings,rings[1:],cols):
  m=sum((V((*p,0)) for p in P),V())/len(P)
  for i in range(len(P)):
   j=(i+1)%len(P);o=V((*P[i],0))+V((*P[j],0))-2*m;e=V((P[j][0]-P[i][0],P[j][1]-P[i][1],0));o=e.cross(Z) if e.cross(Z).dot(o)>0 else -e.cross(Z);face(b,[(*P[i],z),(*P[j],z),(*Q[j],w),(*Q[i],w)],c,o,False,.02)
 P,z=rings[0];face(b,[(*p,z) for p in P],mix(cols[0],PLUM,.4),(0,0,-1));P,z=rings[-1];face(b,[(*p,z) for p in P],cols[-1],(0,0,1))
HOUSE=(-6.9,-1.9,-7.1,-5.05);ROOF=9.05;TIPS=-6.4                       # the wheelhouse: x and y, and how far out its two pointed ends are
def hexagon(x0,x1,y0,y1,yt=TIPS,o=1.2,i=1.9):
 """Pointed at both ends like a boat, so a car that flies over the rail glances off instead of stopping. o, i: length of the point on the outside and next to the deck."""
 return [(x0,yt),(x0+o,y0),(x1-o,y0),(x1,yt),(x1-i,y1),(x0+i,y1)]
def casing(k,s):
 """The deckhouse under the bridge and the funnel. Its ends are long and pointed, so a car that comes over the rail slides past."""
 P=lambda g:[(-7.4+4*g,s*(5.74-g*.3)),(-1.5-4*g,s*(5.74-g*.3)),(-3.6-g,s*(5.02+g*.3)),(-5.3+g,s*(5.02+g*.3))];tower(k.enamel,[(P(0),2.6),(P(0),3.1),(P(0),5.4),(P(0),5.62),(P(.12),5.78)],[SEA,FOAM,GOLD,GOLD,mix(FOAM,WOOD[0],.2)])
def bridge(k):
 """The bridge stands on the starboard rail and leans out over the desert, never over the deck."""
 x0,x1,y0,y1=HOUSE;foot=hexagon(-6.4,-2.4,-5.72,-5.12,-5.52,.9,1.6);floor=hexagon(x0,x1,y0,y1)
 tower(k.enamel,[(foot,5.6),(floor,6.75),(floor,7.45),(floor,ROOF)],[SEA,SEA,FOAM,FOAM])
 lid=lambda g:hexagon(x0-.35-g,x1+.35+g,y0-.2-g,y1+.12+g);tower(k.enamel,[(lid(-.09),ROOF),(lid(0),ROOF+.09),(lid(0),ROOF+.2),(lid(-.1),ROOF+.28)],[mix(RED,PLUM,.2),RED,mix(RED,'ffffff',.15),RED])
FUN=V((-4.25,6.,5.7))                                                # it stands far enough out to keep clear of cars that jump the rail
def funnel(k):
 M=at(*FUN)@Matrix.Shear('XY',4,(-.17,0));z=[0,.4,1.6,2.05,2.25,2.75,2.95,3.45];r=[.85,1.22,1.18,1.17,1.17,1.15,1.15,1.14]
 k.enamel.lathe(list(zip(r,z)),28,[SEA,RED,RED,FOAM,SEA,FOAM,NIGHT],M,True,(True,False),0,.6)
 k.enamel.lathe([(1.14,3.45),(1.3,3.5),(1.3,3.72),(.98,3.72),(.9,3.1)],28,[GOLD,GOLD,GOLD,PLUM],M,False,(False,True),0,.6)

# ---- What only looks good
def running_gear(k):
 """Wooden track shoes and wheels made of lifebuoys, because something had to be round."""
 pitch=1.;P=loop(R_,24);P.append(P[0]);P=[V((x,0,z)) for x,z in P];L=np.r_[0,np.cumsum([(b-a).length for a,b in zip(P,P[1:])])];n=round(L[-1]/pitch)
 def along(d):i=min(int(np.searchsorted(L,d,'right'))-1,len(P)-2);return P[i].lerp(P[i+1],(d-L[i])/(L[i+1]-L[i]))
 for s in (-1,1):
  for j in range(n):
   d=(j+.5)*L[-1]/n;p=along(d)
   if abs(p.x)>10.75 or (p.z>2 and -6.9<p.x<-2.):continue               # inside the hull or under the deckhouse
   t=(along(min(d+.05,L[-1]))-along(max(d-.05,0))).normalized();o=V((t.z,0,-t.x));w=.33;c=WOOD[j%3];q=[]
   for e,(a,g) in enumerate(((-w,-.36),(w,-.36),(w*.8,.17),(-w*.8,.17))):v=p+t*a+o*g;q+=[(v.x,s*4.95,v.z),(v.x,s*(track(v.z,v.x)+.13),v.z)]
   m=p-o*.1;m.y=s*5.2;k.cedar.add(q,[[1,3,5,7],[2,3,5,4],[6,7,1,0]]+([[4,5,7,6]] if p.z>.05 else []),[mix(c,'ffd9a0',.22),mix(c,PLUM,.25),mix(c,PLUM,.25),c],False,None,.05,m)
   if FINE:u=V((t.x,0,t.z));f=V((o.x,0,o.z));T=Matrix((u,f,u.cross(f))).transposed().to_4x4();v=p-o*.1;T=(Matrix.Translation((v.x,s*(track(v.z,v.x)+.13),v.z))@T) if u.cross(f).y*s>0 else (Matrix.Translation((v.x,s*(track(v.z,v.x)+.13),v.z))@Matrix((-u,f,-u.cross(f))).transposed().to_4x4());Batch.lathe(k.brass,[(.075,0),(.05,.045)],6,BRASS[2],T,False,(False,True))
  for i in range(8):
   x=-AX+2*AX*i/7;M=side(s,x,R_,track(R_)+.01)
   if i in (0,7):                                                       # toothed drive wheels
    m=8;ps=[(a*cos(tau*(j+o)/m),a*sin(tau*(j+o)/m)) for j in range(m) for a,o in ((.84,-.3),(1.09,-.16),(1.09,.16),(.84,.3))]
    k.brass.add([(x_,y_,.2) for x_,y_ in ps],[list(range(4*m))],BRASS[0],False,M);k.brass.add([(x_,y_,h) for h in (-.25,.2) for x_,y_ in ps],[[j,(j+1)%(4*m),4*m+(j+1)%(4*m),4*m+j] for j in range(4*m)],BRASS[2],False,M)
    k.brass.lathe([(.55,.2),(.45,.36),(.17,.4),(.01,.54)],8,[BRASS[1],BRASS[0],BRASS[1]],M,False,(False,False))
   else:
    buoy(k.enamel,M,.8,.31,n=12,cols=(RED,FOAM),rope=k.cedar);k.brass.lathe([(.58,.0),(.46,.18),(.01,.32)],8,[BRASS[2],BRASS[1]],M,False,(False,False))
def paint(k):
 """Everything that is paint: a bow wave that never breaks, writing on the ramps, arrows to the stern."""
 b=k.enamel;h=Kit(9);hull(h);tree=BVHTree.FromPolygons(h.enamel.v,h.enamel.f)
 def onhull(s,x,z,out):q,n,_,_=tree.ray_cast(V((x,s*9,z)),V((0,-s,0)));return side(s,x,z,abs(q.y)+out,n.z/abs(n.y))
 for s in (-1,1):
  for e in (-1,1):                                                      # the sea, as far as paint can take it
   N=48 if FINE else 16;xs=[e*(11.35+.31*16*i/N) for i in range(N+1)];top=lambda x:min(deck(x)*.55,.95+.5*abs(sin((abs(x)-11.35)*pi/1.55)));thin=lambda x:min(1,(16.4-abs(x))/3.2)
   for lo,hi,c in ((-.24,.06,FOAM),(-.66,-.5,SEA2)):strip(b,[onhull(s,x,max(top(x)+lo*thin(x),.02),.035).translation for x in xs],[onhull(s,x,max(top(x)+hi*thin(x),.03),.035).translation for x in xs],c,(0,s,.1))
  for x in (11.7,14.):                                                  # drops of spray on the bow
   for i in range(3):p=onhull(s,x+.34*i,min(1.75+.33*i,deck(x+.34*i)*.86),.05);b.lathe([(.15-.02*i,0),(.1-.015*i,.05)],8,FOAM,p,False,(False,True))
 road=lambda x0,d,v=1.:(lambda u,w,h:(x0-d*w*v,d*u,deck(x0-d*w*v)+.016))
 letters(b,'MIND THE SEA',1.36,FOAM,road(11.4,1,1.9));letters(b,'BACK DOOR',1.42,FOAM,road(-11.3,-1,1.9))
 for x in (3.3,.8,-1.7):                                                 # arrows to the jump
  for s in (-1,1):
   q=lambda y,d:(x-1.1+y*.42+d,s*y,deck(x-1.1+y*.42+d)+.016)
   for y0,y1 in ((0,1.25),(1.25,2.5)):face(b,[q(y0,0),q(y0,.8),q(y1,.8),q(y1,0)],GOLD,(0,0,1))
def small(k):
 """What you only see up close: gaps between the planks, bolts on the tracks, rivets along the hull and the rail's posts."""
 if not FINE:return
 b=k.enamel;c=k.cedar;X_=rows();seam=mix(WOOD[2],PLUM,.55);dot=lambda M,q,col,h=.03:Batch.lathe(k.brass if any(col is q for q in BRASS) else b,[(q,0),(q*.7,h)],6,col,M,False,(False,True))
 for x in X_[2:-2]:
  z=deck(x)+.013;w=LANE-.02;d=.022;c.add([(x-d,-w,deck(x-d)+.013),(x+d,-w,deck(x+d)+.013),(x+d,w,deck(x+d)+.013),(x-d,w,deck(x-d)+.013)],[[0,1,2,3]],seam,False,None,0)
  for s in (-1,1):dot(at(x-.3,s*(LANE-.28),deck(x-.3)-.004),.06,mix(seam,NIGHT,.4),.018)
 for s in (-1,1):
  for i in range(39):
   x=-9.5+.5*i;y,z=rim(x)
   if not(-7.6<x<-1.3 or abs(x-4)<5.6):dot(side(s,x,z-.21,y+.012,.03),.055,GOLD)
   if not -7.6<x<-1.3:dot(side(s,x,3.24,y+.055,.0),.05,mix(SEA,DEEP,.5))
  for x,z in [(x,z) for x in (-1.35,9.35) for z in (3.37,4.57)]+[(1.2,3.32),(4.,3.32),(6.8,3.32)]:dot(side(s,x,z,rim(0)[0]+.1,.03),.075,BRASS[2],.06)
  for i in range(8):                                                    # cap and spokes on each wheel
   x=-AX+2*AX*i/7;M=side(s,x,R_,track(R_)+.01)
   if i in (0,7):
    for j in range(6):dot(M@at(.68*cos(tau*j/6),.68*sin(tau*j/6),.2),.075,BRASS[2],.07)
   else:dot(M@at(0,0,.31),.12,BRASS[0],.06)
def boards(k):
 b=k.enamel
 for s in (-1,1):
  x,z=4.0,3.97;M=side(s,x,z,rim(0)[0]+.1,.03)
  bar(b,M,10.9,1.5,.2,GOLD,-.2);bar(b,M,10.55,1.16,.05,FOAM);letters(b,'NEXT STOP: BEACH',1.4,NIGHT,on(M@at(-.05,0,.055)))
  # stern half: portholes in lifebuoys, the same as on the town's houses
  for x in (-8.45,-6.1,-4.4,-2.7) if s>0 else (-8.45,-6.1,-2.7):
   M=side(s,x,3.95,rim(x)[0]+.06,.03) if x<-7.5 else side(s,x,4.28,5.75,0);b.add([(.5*cos(tau*i/12),.5*sin(tau*i/12),.02) for i in range(12)],[list(range(12))],NIGHT,False,M);buoy(b,M,.6,.18,n=12,rope=k.cedar)
   bar(k.brass,M,.07,1.,.06,BRASS[1]);bar(k.brass,M,1.,.07,.07,BRASS[1])
  # the bulwark's high ends and the rail along the top
  xs=[-13.3,-13.1,-12.8,-12.4,-11.8,-11,-10.4,-9.8,-9.2,-8.6,-7.9,-7.2,-6.3,-5.4,-4.3,-3.2] if FINE else [-13.3,-12.4,-11,-9.8,-8.6,-7.2,-5.4,-3.2];h=len(xs);xs+=[0]+[-x for x in xs[::-1]]
  low=[V((x,s*(rim(x)[0]-.08),rim(x)[1])) for x in xs];top=[p+V((0,s*.07*sheer(x),sheer(x)+.05)) for p,x in zip(low,xs)]
  for g in (slice(0,h),slice(h+1,2*h+1)):
   for q,c in ((.04,SEA),(-.04,mix(FOAM,WOOD[0],.14))):o=V((0,s*q,0));strip(b,[p+o for p in low[g]],[p+o for p in top[g]],c,o)
  b.tube(top,[.05]+[.15]*(2*h-1)+[.05],5,GOLD)
def eyes(k):
 """Two landing lamps on the bow. They look a bit tired, after all that way."""
 for s in (-1,1):
  y,z=rim(PEAK);y+=.05;z+=sheer(PEAK)-.1;k.enamel.lathe([(.3,0),(.2,.2),(.2,.55)],8,[RED,FOAM],at(PEAK,s*y,z),False)
  M=at(PEAK,s*y,z+1.15)@rot('Z',s*-6)@rot('Y',90)                        # +Z of this frame looks ahead
  k.brass.lathe([(.12,-.62),(.42,-.5),(.66,-.12),(.7,.3),(.78,.32),(.78,.46),(.62,.46)],12,[BRASS[2],BRASS[0],BRASS[0],BRASS[1],BRASS[1],BRASS[1]],M,False,(True,False))
  k.enamel.lathe([(.63,.4),(.42,.56),(.01,.64)],12,'ffffff',M,True,(False,False));k.enamel.lathe([(.31,.6),(.27,.68),(.01,.7)],10,NIGHT,M@at(.1,s*-.12,0),False,(False,False));k.enamel.lathe([(.09,.7),(.01,.73)],6,'ffffff',M@at(-.02,s*-.02,0),False,(False,False))
  n=14 if FINE else 6;P=[(-.8*sin(pi*i/n),.8*cos(pi*i/n),h) for h in (.3,.85) for i in range(n+1)];P=[(min(x,-.12-.0*y_) if 0<i%(n+1)<n else -.12,y_,h) for i,(x,y_,h) in enumerate(P)]
  F=[[i,i+1,n+2+i,n+1+i] for i in range(n)]+[[n+1+i for i in range(n+1)],[i for i in range(n+1)]];F.append([0,n,2*n+1,n+1]);k.enamel.add(P,F,mix(SEA,'ffffff',.1),False,M,.02,(-.35,0,.55))
  # an anchor, for the day there is something to anchor in
  A=side(s,10.25,3.75,rim(10.25)[0]+.14,.12)@Matrix.Diagonal((.8,.8,1,1));t=k.brass.tube;t([(0,.75,.06),(0,-.7,.06)],.1,5,BRASS[1],A);t([(-.34,.42,.06),(.34,.42,.06)],.08,5,BRASS[1],A);t([(.62*cos(a),-.12+.62*sin(a),.06) for a in np.linspace(pi*1.03,pi*1.97,7)],[.03,.12,.1,.12,.1,.12,.03],5,BRASS[1],A,True,False)
  k.brass.lathe([(.2,0),(.2,.1),(.1,.1),(.1,0)],10,BRASS[0],A@at(0,.92,0),False,(False,False))
def wheelhouse(k):
 b=k.enamel;x0,x1,y0,y1=HOUSE;h=8.22
 def pane(M,w,q=1.):bar(b,M,w,1.08*q,.06,GOLD);b.add([(i*(w/2-.1),j*(.54*q-.1),.07) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))],[[0,1,2,3]],NIGHT,False,M);b.add([(-w*.3,-.3*q,.08),(-w*.12,-.3*q,.08),(w*.16,.34*q,.08),(-w*.02,.34*q,.08)],[[0,1,2,3]],'4f86a0',False,M)
 def wall_at(p,q,z):
  """A frame in the middle of the wall from p to q: +X along it, +Y up, +Z out."""
  a,b=V((*p,0)),V((*q,0));n=V((b.y-a.y,a.x-b.x,0)).normalized();n=n if n.dot((a+b)/2-V(((x0+x1)/2,TIPS,0)))>0 else -n;return Matrix.Translation((a+b)/2+Z*z+n*.01)@Matrix((Z.cross(n),Z,n)).transposed().to_4x4()
 P=hexagon(*HOUSE);walls=[(P[i],P[(i+1)%6]) for i in range(6)]
 for i,us,w in ((0,(0,),.98),(1,(-.65,.65),1.12),(2,(0,),.98),(3,(-.62,.62),1.04),(5,(-.62,.62),1.04)):
  for u in us:pane(wall_at(*walls[i],h)@at(u,0,0),w)
 f=hexagon(x0-.1,x1+.1,y0-.07,y1+.05);tower(b,[(f,7.38),(f,7.54)],[GOLD,GOLD])
 buoy(b,wall_at(*walls[2],7.02),.27,.1,n=8);M=side(-1,-4.4,7.,-y0+.02,0);buoy(b,M,.27,.1,n=8)
 M=side(-1,-4.4,4.12,5.75,.0);q=[(.55,-1.),(.55,.45)]+[(.55*cos(a),.45+.55*sin(a)) for a in np.linspace(.5,pi-.5,5)]+[(-.55,.45),(-.55,-1.)]
 for m,h_,c in ((1.2,.02,GOLD),(1.,.04,RED)):b.add([(u*m,v*m,h_) for u,v in q],[list(range(len(q)))],c,False,M)
 b.lathe([(.2,.05),(.2,.06)],8,NIGHT,M@at(0,.42,0),False,(False,True));bar(k.brass,M@at(-.36,-.3,.04),.12,.12,.08,BRASS[1])
 # a board like on a bus
 z=ROOF+1.08;M=at(x1-.75,-6.1,z)@rot('Z',90)@rot('X',90);b.box((0,0,-.12),(3.3,1.75,.26),GOLD,M,.08);bar(b,M,3.02,1.47,.05,NIGHT);letters(b,'NEXT STOP',.52,FOAM,on(M@at(0,.4,.052)));letters(b,'BEACH',1.05,GOLD,on(M@at(0,-.24,.052)),.05,RED)
 # the captain's sun deck behind it
 r=ROOF+.28;umbrella(b,at(-4.05,-5.75,r+2.15)@rot('Y',-7),1.3,(SEA2,FOAM));b.tube([(-4.1,-5.75,r),(-4.,-5.75,r+2.2)],.05,6,FOAM)
 S=[V((-3.25,0,.42)),V((-3.7,0,.3)),V((-4.15,0,.4)),V((-4.5,0,.85)),V((-4.8,0,1.35))]
 for i in range(4):sheet(b,[S[i]+V((0,-6.45,r)),S[i]+V((0,-5.7,r)),S[i+1]+V((0,-5.7,r)),S[i+1]+V((0,-6.45,r))],[[0,1,2,3]],RED if i%2 else FOAM)
 for y in (-6.5,-5.65):k.cedar.tube([(-3.25,y,r+.4),(-4.55,y,r)],.045,5,WOOD[1]);k.cedar.tube([(-3.7,y,r),(-4.85,y,r+1.4)],.045,5,WOOD[1])
 # mast, horn and signal flags down to the bow lamp
 m=V((-5.95,-5.95,r));k.cedar.tube([m,m+Z*4.2],[.13,.07],7,WOOD[1]);k.brass.lathe([(.0,.36),(.14,.24),(.14,.06),(.08,0)][::-1],8,BRASS[1],at(*(m+Z*4.2)),False);k.cedar.tube([m+V((0,-.8,3.1)),m+V((0,.8,3.1))],.06,5,WOOD[0])
 k.brass.lathe([(.07,0),(.08,.5),(.14,.75),(.32,.98),(.34,1.02),(.05,.7)],8,[BRASS[0],BRASS[0],BRASS[1],BRASS[1],BRASS[2]],at(-3.1,-5.36,5.95)@rot('Y',90),False,(True,False))
 for a,c,n,sag in ((V((x1+.25,TIPS,ROOF+.2)),V((PEAK-.5,-rim(PEAK)[0]-.05,rim(PEAK)[1]+sheer(PEAK)+1.2)),11,.6),(m+Z*4.1,V((-8.6,-rim(-8.6)[0]-.05,rim(-8.6)[1]+sheer(8.6))),7,.35)):
  Q=[a.lerp(c,i/n)-Z*sag*4*(i/n)*(1-i/n) for i in range(n+1)];b.tube(Q,.025,3,FOAM,None,False,False)
  for i in range(n):p,q=Q[i].lerp(Q[i+1],.18),Q[i].lerp(Q[i+1],.82);sheet(b,[p,q,(p+q)/2-Z*.78+Y*.12*(-1)**i],[[0,2,1]],(RED,FOAM,SEA2,GOLD)[i%4])
def flag(k):
 """ON TIME SINCE 1911, for everybody to see and nobody to check."""
 b=k.enamel;x=-9.;y,z=rim(x);y+=.02;z+=sheer(x)*.9;b.tube([(x,y,z-.1),(x-.25,y+.1,z+8.6)],[.17,.1],8,FOAM);ball(k.brass,(x-.26,y+.1,z+8.75),.24,BRASS[1],8,5)
  # it streams aft and outwards, so it reads from the side and from behind
 W,H=5.6,3.;d=V((-cos(radians(24)),sin(radians(24)),0));o=V((-d.y,d.x,0))*-1;top=z+8.4
 def cloth(u,v):f=u/W;return V((x-.24,y+.1,top-H/2))+d*u*.97+o*(.42*f**.7*sin(u*1.75+.4))+Z*(v-.3*f*f+.12*f*sin(u*1.5))
 n=12;us=[W*i/n for i in range(n+1)]
 def near(u,v):i=min(max(int(u*n/W),0),n-1);return cloth(us[i],v).lerp(cloth(us[i+1],v),u*n/W-i)
 for q in (-1,1):
  P=[cloth(u,v)+o*q*.007 for v in (-H/2,-H/2+.28,H/2-.28,H/2) for u in us];F=[[j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i] for j in range(3) for i in range(n)]
  s=(P[1]-P[0]).cross(P[n+1]-P[0]).dot(o*q)>0;b.add(P,F if s else [f[::-1] for f in F],[(GOLD,RED,GOLD)[j] for j in range(3) for i in range(n)],True,None,.0)
  e=1 if d.cross(Z).dot(o*q)>0 else -1                                    # the way round in which this side reads
  for word,size,v,c in (('ON TIME',1.5,.42,FOAM),('SINCE 1911',1.08,-.62,'ffd879')):letters(b,word,size,c,lambda u,w,h,v=v:near(W/2+e*u,v+w)+o*q*.03)
def motor(k):
 """The spare engine. It has never been in the water either."""
 x=-11.;s=-1;y,z=rim(x);z+=sheer(x)-.2;M=at(x,s*(y+.42),z)
 b=k.enamel;b.box((0,0,.55),(1.15,.72,.8),RED,M,.16);b.box((0,0,.12),(1.,.62,.14),FOAM,M,.04);b.lathe([(.2,.95),(.2,1.05),(.08,1.1)],8,NIGHT,M,False);b.box((0,.42,-.05),(.5,.5,.5),NIGHT,M,.06)
 k.brass.tube([(0,0,.05),(0,0,-1.75)],[.17,.13],7,BRASS[2],M);k.brass.lathe([(.05,-.5),(.2,-.25),(.2,.2),(.08,.42)],8,BRASS[1],M@at(0,0,-1.8)@rot('Y',-90),False);b.tube([(.5,0,.6),(1.5,.1,.95)],[.07,.09],6,NIGHT,M)
 for i in range(3):T=M@at(-.32,0,-1.8)@rot('X',120*i+20)@rot('Z',28);sheet(k.brass,[T@V(q) for q in ((0,-.08,.1),(0,-.22,.5),(0,-.1,.8),(0,.16,.74),(0,.2,.4),(0,.08,.1))],[list(range(6))],BRASS[1],.012)
def vulture(k):
 """Ship's pilot. He nests in the funnel, because it has never been lit."""
 b=k.enamel;c=k.cedar;T=at(*(FUN+V((-.17*3.7,0,3.7))));r=Random(9)
 for i in range(10):a=tau*i/10+r.uniform(-.1,.1);p=V((1.02*cos(a),.66*sin(a),r.uniform(.0,.26)));q=V((1.12*cos(a+.85),.72*sin(a+.85),r.uniform(.1,.42)));c.tube([p,q],.08,4,WOOD[i%3],T,False)
 c.lathe([(1.,.05),(1.08,.25),(.8,.2),(.2,.12)],12,[WOOD[2],mix(WOOD[2],PLUM,.4),mix(WOOD[2],PLUM,.5)],T,False,(False,True),0,.64)
 M=T@at(-.05,0,.22)@rot('Z',22);dark='5a3f55'
 ball(b,(-.12,0,.62),.62,lambda p:mix(dark,'7d5a72',min(max((p.z-9.4)/1.2,0),1)),10,5,M@rot('Y',-12),1.05,.82,1.12)
 for s in (-1,1):
  W=M@at(-.2,s*.5,.72)@rot('X',s*-12)@rot('Y',-24);ball(b,(0,0,0),.5,mix(dark,'2a1c30',.35),8,5,W,.95,.32,1.05)
  for i in range(3):b.lathe([(.09,0),(.11,.3),(.01,.6)],4,mix(dark,'2a1c30',.55),W@at(-.2-.1*i,0,-.28-.14*i)@rot('Y',-100-8*i),False)
 for i in range(3):b.lathe([(.08,0),(.13,.5),(.01,.72)],4,mix(dark,'2a1c30',.5),M@at(-.5,(i-1)*.16,.36)@rot('Y',-104)@rot('Z',45),False)
 b.lathe([(.36,0),(.46,.1),(.44,.22),(.26,.3)],10,['fff6e6',FOAM,'ffffff'],M@at(.13,0,1.0)@rot('Y',28),False)                      # ruff
 N=[(.2,0,1.08),(.5,0,1.55),(.66,0,1.85),(.8,0,2.08)];b.tube(N,[.2,.17,.16,.18],7,PINK,M,True,False)
 H=M@at(.88,0,2.2);ball(b,(0,0,0),.33,PINK,10,6,H,1.1,.92,1.)
 K=H@at(.24,0,-.06)@rot('Y',90);P=[(0,0,.0),(0,0,.32),(.16,0,.56),(.36,0,.62)];b.tube(P,[.19,.17,.11,.02],7,GOLD,K,True,False);b.lathe([(.13,0),(.1,.26),(.01,.36)],7,'d98f2e',H@at(.2,0,-.2)@rot('Y',98),True)
 for s in (-1,1):
  Q=H@at(.2,s*.19,.12)@rot('Z',s*24);ball(b,(0,0,0),.145,'ffffff',8,5,Q);ball(b,(.108,s*-.01,-.05),.06,NIGHT,6,4,Q)
  b.lathe([(.162,.0),(.12,.1),(.01,.15)],9,mix(PINK,PLUM,.3),Q@rot('Y',18)@at(0,0,.025),True,(True,False))
  for j in (-.14,0,.14):b.tube([(.1,s*.24,.03),(.46,s*.24+j,.03)],[.06,.035],4,GOLD,M)
 C=H@at(-.05,0,.24)@rot('Y',-10)@rot('X',9);b.lathe([(.26,0),(.27,.16),(.42,.32),(.4,.42),(.05,.46)],10,[NIGHT,'ffffff','ffffff',FOAM],C,False,(True,False));b.lathe([(.07,0),(.07,.03)],7,GOLD,C@at(.265,0,.09)@rot('Y',90),False)
 n=7;P=[(.24*cos(a),.24*sin(a),.03) for a in np.linspace(-1.1,1.1,n)]+[(.24*cos(a)+.2*cos(a*.8),.27*sin(a),-.03) for a in np.linspace(-1.1,1.1,n)];sheet(b,P,[[i,n+i,n+i+1,i+1] for i in range(n-1)],NIGHT,.012)

def make(mats,fine=True):
 global FINE;FINE=fine;a=Kit(1);hull(a);tracks(a);casing(a,1);casing(a,-1);bridge(a);funnel(a);b=Kit(20,Round);tracks(b,True);
 for f in (running_gear,paint,small,boards,eyes,wheelhouse,flag,motor,vulture):
  n=sum(len(q)-2 for p in b.parts.values() for q in p.f);f(b);fine and print('  %-13s'%f.__name__,sum(len(q)-2 for p in b.parts.values() for q in p.f)-n)
 return {n:k.save(n,mats) for n,k in (('Sand ferry',a),('Sand ferry • trim',b))}
if __name__=='__main__':
 for o in list(bpy.data.objects):bpy.data.objects.remove(o)
 for m in list(bpy.data.materials):bpy.data.materials.remove(m)
 # The same names and numbers as in look/build.py
 enamel=painted('Redwater enamel',.98,.42,0,.014);cedar=painted('Redwater cedar',1.5,.66,0,.024);brass=painted('Redwater brass',.7,.27,0,.01);brass.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.35
 M=dict(enamel=enamel,cedar=cedar,brass=brass);out=make(M);s=bpy.context.scene;s.name='Sand ferry';s.unit_settings.system='METRIC'
 for n,m in out.items():o=bpy.data.objects.new(n,m);s.collection.objects.link(o);o['solid']=int('trim' not in n)
 for f in list(bpy.data.fonts):bpy.data.fonts.remove(f)
 bpy.ops.outliner.orphans_purge(do_recursive=True);tri={n:sum(len(p.vertices)-2 for p in m.polygons) for n,m in out.items()};print('TRIANGLES',tri,'together',sum(tri.values()))
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'sand-ferry.blend'),compress=True)
 # The lighter trim for far away, in a file of its own
 for o in list(bpy.data.objects):bpy.data.objects.remove(o)
 for m in list(bpy.data.meshes):bpy.data.meshes.remove(m)
 FONT=bpy.data.fonts.load(FONT_FILE);m=make(M,False)['Sand ferry • trim'];m.name='Sand ferry • trim_LOD1';o=bpy.data.objects.new(m.name,m);s.collection.objects.link(o);o['solid']=0;print('LIGHTER',sum(len(p.vertices)-2 for p in m.polygons))
 for f in list(bpy.data.fonts):bpy.data.fonts.remove(f)
 bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'sand-ferry-lods.blend'),compress=True)
