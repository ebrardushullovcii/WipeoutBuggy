# The hotel: a heap, half built, open, and what is left of it. One skeleton for all of them, 6 x 6 x 4.5 m, a door on every side. d is the distance, 0 near to 2 far.
# Front is -Y, his left is +X, as on the people. Everything is built once and turned for the other three sides.
from mathutils import noise
SIDES=('Front','Left','Back','Right')
def turnz(k):return Matrix.Rotation(k*pi/2,4,'Z')
CORNER,FLAG_AT=1.98,V((1.48,-2.90,.10))
SPOTS={'root':(0,0,0),'base':(0,0,.05),'keep':(0,0,1.7),'top':(0,0,3.35),'flag':(0,0,4.0),'little_flag':FLAG_AT,'rubble':(0,0,0)}
for k_,s_ in enumerate(SIDES):
 SPOTS['wall_'+s_]=turnz(k_)@V((0,-1.75,1.05));SPOTS['tower_'+s_]=turnz(k_)@V((CORNER,-CORNER,1.3));SPOTS['sign_'+s_]=turnz(k_)@V((0,-1.72,2.6))      # tower_Front stands between front and left, and so on around
UP_={k:('root' if k not in('root','flag') else 'top' if k=='flag' else None) for k in SPOTS}
PIECES=[k for k in SPOTS if k.split('_')[0] in('wall','tower','sign','keep','top')]
def hotel_rig():
 r=armature('hotel',{k:(V(p),V(p)+Z*.4,UP_[k]) for k,p in SPOTS.items()});return r
def crumble(b,v0,a=.035):
 # sand is never quite straight
 for i in range(v0,len(b.v)):p=b.v[i];q=noise.noise_vector(p*1.3+V((7,3,1)));b.v[i]=p+V((q.x*a,q.y*a,q.z*a*.6*(p.z>.2)))
def again(b,f0,times):
 # lets a picture go around a tower several times
 for k in range(f0,len(b.f)):
  uv=b.uv[k][1];u=[q[0]*times for q in uv];o=floor(min(u)+1e-4);b.uv[k][1]=[(max(0,min(1,x-o)),q[1]) for x,q in zip(u,uv)]
def tooth_(b,size,M,d):
 # a lump of sand, rounded on top, open below where it stands on the wall
 x,y,z=(q/2 for q in size);v0,f0=len(b.v),len(b.f);R_=((1,1,-1),(.74,.74,1))
 with b.on(M):G=[[b.vt((x*k*sx,y*m*sy,z*h)) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))] for k,m,h in R_]
 for g,h in zip(G,G[1:]):
  for i in range(4):b.fc([g[i],g[(i+1)%4],h[(i+1)%4],h[i]],'sand')
 b.fc(G[-1],'sand');b.close(v0,f0)
def round_tower(b,rows,sw,n,d,teeth,top,times=1,tooth=(.20,.17,.24),phase=0,full=False):
 # a bucket turned over: side with a picture, a lip, a flat top with teeth
 f0=len(b.f);v0=len(b.v);z0,z1=rows[0][1],rows[-1][1];b.loft([((0,0,z),X*r,Y*r) for r,z in rows],sw,n,False)
 for k in range(f0,len(b.f)):j=(k-f0)%n;b.uv[k][1]=[(((j+1)/n if (x-v0)%n==(j+1)%n else j/n),((b.M.inverted()@b.v[x]).z-z0)/(z1-z0)) for x in b.f[k]]
 again(b,f0,times);r=rows[-1][0];w=.13
 if d==0:b.loft([((0,0,z),X*q,Y*q) for q,z in((r,z1),(r+.075,z1+.05),(r+.06,top),(r-w,top),(r-w,top-.14),(0,top-.14))[:4 if full else 6]]+([((0,0,top-.02),X*0,Y*0)] if full else []),'sand',n,False)
 else:b.loft([((0,0,z),X*q,Y*q) for q,z in((r+.06,z1),(r+.06,top),(0,top))],'sand',n,False)
 for i in range(teeth):a=tau*(i+.5)/teeth+phase;tooth_(b,(tooth[0]*1.12,tooth[1]*1.1,tooth[2]*1.05),T(((r-.035)*sin(a),-(r-.035)*cos(a),top+tooth[2]*.40),(0,0,degrees(a))),d)
 crumble(b,v0)
def arch(hw,h,n):
 # from the right foot over the top to the left foot
 r=hw;return [(hw,0)]+[(r*cos(t),h-r*.92+r*.92*sin(t)) for t in(pi*i/n for i in range(n+1))]+[(-hw,0)]
DOOR=(.60,1.42)
def wall(b,where,k,d,low=False):
 b.bone='wall_'+SIDES[k];v0=len(b.v);hw=1.62;z0=.06
 if low:top=[(-hw,.95),(-1.25,1.22),(-.95,1.02),(-.66,1.30)]
 elif where=='desert' and d<2:top=[(-hw,1.86),(-1.15,1.86),(-1.15,2.12),(-.70,2.12),(-.70,2.36),(.70,2.36),(.70,2.12),(1.15,2.12),(1.15,1.86),(hw,1.86)]
 else:
  m,z1,z2=(5 if d==0 and where!='dam' else 4 if d==0 else 3),2.00,2.24;top=[];w=2*hw/(m*2-1)
  if d<2:
   for i in range(m):x=-hw+2*i*w;top+=[(x,z2),(x+w,z2)]+([(x+w,z1),(x+2*w,z1)] if i<m-1 else [])
  else:top=[(-hw,2.12),(hw,2.12)]
 a=arch(DOOR[0],DOOR[1],(6,4,2)[d]);a=[(x,max(z,z0)) for x,z in a]
 if low:P=[[(-hw,z0)]+top+[(-DOOR[0],.98),(-DOOR[0],z0)],[(DOOR[0],z0),(DOOR[0],1.12),(.92,1.26),(1.2,.90),(hw,1.08),(hw,z0)]]
 else:P=[[(-hw,z0)]+top+[(hw,z0)]+a]
 for O in P:
  O=[V((x,z)) for x,z in O];n=len(O)
  if sum(O[i].x*O[(i+1)%n].y-O[(i+1)%n].x*O[i].y for i in range(n))<0:O.reverse()
  bev=.045 if d==0 and where!='dam' else 0;ins=[]
  for i in range(n):
   e,f=(O[i]-O[i-1]).normalized(),(O[(i+1)%n]-O[i]).normalized();q=V((-e.y-f.y,e.x+f.x));q=q.normalized() if q.length>1e-5 else V((-e.y,e.x));ins.append(O[i]+q*bev/max(.4,q.dot(V((-e.y,e.x)))))
  y=lambda z,q:-2.16+q+.075*z;lay=([(ins,0)] if bev else [])+[(O,bev),(O,.86)];f0=len(b.f);v1=len(b.v);G=[[b.vt((p.x,y(p.y,q),p.y)) for p in o] for o,q in lay];U=lambda p:(.5+p.x/3.5,(p.y-.0)/2.4)
  for i in range(len(G)-1):
   for j in range(n):
    j2=(j+1)%n;door=abs(O[j].x)<.61 and abs(O[j2].x)<.61 and O[j].y<1.5 and O[j2].y<1.5;b.fc([G[i][j],G[i+1][j],G[i+1][j2],G[i][j2]],'inside' if door and not low and i==len(G)-2 else 'sand',None)
  tri=geometry.tessellate_polygon([[V((p.x,p.y,0)) for p in lay[0][0]]])
  for w_,(o,g) in enumerate(((lay[0][0],G[0]),(O,G[-1]))):
   if w_ and d:continue
   for t in tri:
    t=list(t);A_,B_,C_=[o[i] for i in t]
    if (B_-A_).x*(C_-A_).y-(B_-A_).y*(C_-A_).x<0:t.reverse()
    if w_:t.reverse()
    b.fc([g[i] for i in t],('sanddk' if low else 'inside') if w_ else 'wall',None if w_ else [U(o[i]) for i in t])
  for kf in range(f0,len(b.f)):   # sides need a paint gradient
   if b.uv[kf][1] is None:b.uv[kf][1]=[(.1+.8*((b.v[i].x+b.v[i].y)%1),max(.05,min(.95,(b.M.inverted()@b.v[i]).z/2.4))) for i in b.f[kf]]
 crumble(b,v0)
 if low:return
 # the way in: a painted lobby, so far inside that guests come out of the dark
 h=DOOR[1]+.04;w=DOOR[0]+.04;yy=-1.44;i=[b.vt(p) for p in((-w,yy,.05),(w,yy,.05),(w,yy,h),(-w,yy,h))];b.fc(i,'door',[(0,0),(1,0),(1,1),(0,1)])
 F=[(x,-2.17+.075*z,z) for x,z in arch(DOOR[0]+.03,DOOR[1]+.03,(6,4,2)[d])];F[0]=(F[0][0],F[0][1],.08);F[-1]=(F[-1][0],F[-1][1],.08)
 if where=='dam':b.tube(F,[(.125,.075)]*len(F),'porcelain',5,up=Y,cap=False) if d==0 else strip(b,F,.12) if d==1 else 0
 elif d==0:
  if where=='desert':
   for s in(-1,1):b.box((.13,.13,1.44),'wood',.015 if d==0 else 0,T((s*.66,-2.17,.76)),1)
  else:b.tube(F,[(.095,.065)]*len(F),'sanddk',(5,3)[d],up=Y,cap=False)
 if where=='coast' and d==0:   # shells over the door
  for q in((-38,0,38) if k==0 else (0,)):a_=radians(q);shell(b,(.67*sin(a_),-2.17,DOOR[1]-.52+.66*cos(a_)),.15 if q else .19,q)
def strip(b,F,w):
 # the same frame from further away: flat
 c=V((0,0,.8));G=[[b.vt(V(p)+(V(p)-c)*V((1,0,1))/max(.01,((V(p)-c)*V((1,0,1))).length)*k-Y*.04) for p in F] for k in(0,w)]
 for i in range(len(F)-1):b.fc([G[0][i],G[0][i+1],G[1][i+1],G[1][i]],'porcelain',[(.2,.2),(.8,.2),(.8,.8),(.2,.8)])
def shell(b,p,r,q=0):
 # a scallop, facing out
 pts=[(-.18*r,-.75*r),(.18*r,-.75*r)]+[(r*cos(t),r*sin(t)*.95) for t in(radians(-28+236*i/4) for i in range(5))];b.prism(pts,r*.35,'shell','shell',0,Matrix.Translation(V(p))@T(r=(0,q,0))@frame(X,Z,-Y),art=('shell',-r,-.8*r,r,r),back=False)
def sign(b,k,d,where):
 b.bone='sign_'+SIDES[k];w,h=1.23,.54;z=2.66 if where!='desert' else 2.90;M=T((0,-1.80,z),(-7,(-2.2,1.6,2.4,-1.8)[k],0))@frame(X,Z,-Y)
 b.prism([(-w,-h),(w,-h),(w,h),(-w,h)],.10 if d<2 else .08,'sign','wood',0,M,art=('sign',-w,-h,w,h),back=d<2)
 if d<2:[b.box((.10,.07,1.05),'wood',0,T((s*.80,-1.70,z-.32),(-7,s*2,0)),1) for s in(-1,1)] if d==0 else 0
def balcony(b,d,where,p,w=.62):
 # tiny, and nobody asked how much it holds
 x,y,z=p
 if where=='dam':
  b.lathe([(.06,-.16),(.22,-.11),(.325,.10),(.26,.10),(.0,-.02)] if d==0 else [(.10,-.14),(.31,.10),(0,.06)],'porcelain',(7,4)[d],T((x,y-.02,z)),cap=False)
  if d==0:b.tube([(x,y+.20,z+.08),(x,y+.20,z+.25),(x,y+.03,z+.22)],.034,'steel',4,up=X);b.box((.16,.04,.04),'steel',0,T((x,y+.20,z+.28)),1)
  return
 b.prism([(-w/2,-.15),(w/2,-.15),(w/2,.15),(-w/2,.15)],.30,'balcony','wood',0,T((x,y,z+.06))@frame(X,Z,-Y),art=('balcony',-w/2,-.15,w/2,.13),back=False)
 if d==0:b.box((w+.08,.42,.05),'sanddk',0,T((x,y+.02,z-.10)),1)
def towel(b,p,ang):
 # somebody's towel dries over the rail
 with b.on(T(p,(0,0,ang))):
  for i,s in enumerate(('towelb','towela','towelb')):b.box((.133,.05,.36),s,0,T((-.133+.133*i,-.168,-.04)),1)
def pole(b,h,d,r=.030):b.tube([(0,0,0),(0,0,h)],r,'trim',(4,3,3)[d],up=X,cap=False);d<2 and b.ball((0,0,h+.02),r*2.1,'gold',(6,4)[d],(4,2)[d])
def cloth_(b,w,h,z,n,x0=.03,amp=.07):
 # flag with a wave in it, painted on both sides
 for s in(1,-1):
  v0,f0=len(b.v),len(b.f);G=[[b.vt((x0+w*i/n,amp*sin(i/n*5.2)*(i/n)**.6+s*.006,z+h*(j-.5)-.05*w*(i/n)**2)) for i in range(n+1)] for j in(0,1)]
  for i in range(n):q=[G[0][i],G[0][i+1],G[1][i+1],G[1][i]];uv=[(i/n,0),((i+1)/n,0),((i+1)/n,1),(i/n,1)];b.fc(q if s<0 else q[::-1],'flag',uv if s<0 else uv[::-1])
  c=b.f[f0];nrm=(b.v[c[1]]-b.v[c[0]]).cross(b.v[c[2]]-b.v[c[1]])
def drips(b,z,r,h,d,sw='sand'):
 # wet sand, dripped from a fist
 n=(6,4,3)[d];v0=len(b.v);b.loft([((.03*sin(i*2.1),.03*cos(i*1.7),z+h*t),X*r*q,Y*r*q) for i,(t,q) in enumerate(((0,1),(.18,1.02),(.26,.72),(.46,.76),(.55,.44),(.74,.44),(1,.0)) if d==0 else ((0,1),(.45,.75),(1,0)))],sw,n,False);crumble(b,v0,.05)
def parasol(b,z,d):
 # from a cocktail
 n=(10,6,4)[d];b.tube([(0,0,z-.2),(.05,0,z+1.02)],.022,'wood',(5,3,3)[d],up=X);c=V((.045,0,z+.92))
 for i in range(n):
  a,e=tau*i/n,tau*(i+1)/n;q=[c+V((0,0,.06)),c+V((.60*cos(a),.60*sin(a),-.24)),c+V((.60*cos(e),.60*sin(e),-.24))];ii=[b.vt(p) for p in q];s=('red','trim')[i%2];b.fc(ii,s,[(.5,.95),(.1,.1),(.9,.1)]);b.fc([b.vt(p+V((0,0,-.012))) for p in q[::-1]],s,[(.9,.1),(.1,.1),(.5,.95)])
def hat_(b,z,r,d,sw='trim'):
 # a cowboy hat, for a tower
 n=(14 if r>.6 else 12,8 if r>.6 else 7,4)[d];v0=len(b.v);b.loft([((0,0,z+h),X*r*q,Y*r*q*.92) for q,h in(((1.65,.09),(1.0,.02),(.90,r*.74),(.72,r*.95),(0,r*.80)) if d==0 else ((1.62,.06),(.98,.04),(.86,r*.86),(0,r*.86)))],sw,n,False)
 if d==0 or (d==1 and r>.6):b.loft([((0,0,z+h),X*r*q,Y*r*q*.92) for q,h in((1.02,.06),(1.0,.22))],'cloth',n,False)
 for i in range(v0,len(b.v)):p=b.M.inverted()@b.v[i];x=abs(p.x)/r;b.v[i]=b.M@V((p.x*(1-.08*max(0,x-1)),p.y,p.z+.36*max(0,x-1.0)*r))
def duck(b,z,d):
 # it came with the bathtub
 if d==2:b.ball((0,0,z+.22),(.30,.36,.24),'yellow',4,3);b.ball((0,-.18,z+.55),.20,'yellow',3,3);return
 q=(0,0,z);b.ball((0,.0,z+.22),(.32,.40,.25),'yellow',(10,6)[d],(6,4)[d]);d or b.ball((0,.36,z+.36),(.10,.14,.10),'yellow',5,3,rot=(40,0,0));b.ball((0,-.18,z+.60),(.23,.23,.22),'yellow',(10,6)[d],(6,3)[d]);b.ball((0,-.42,z+.56),(.13,.10,.045),'coral',(6,4)[d],3)
 if d==0:
  for s in(-1,1):b.ball((s*.095,-.365,z+.665),(.038,.02,.05),'ink',6,3);b.ball((s*.30,.06,z+.26),(.06,.22,.13),'yellow',6,3)
def tap(b,z,d):
 # still dripping
 n=(7,5,3)[d];b.tube([(0,.10,z),(0,.10,z+.62),(0,-.02,z+.84),(0,-.40,z+.88),(0,-.66,z+.74),(0,-.70,z+.50)] if d<2 else [(0,.10,z),(0,.0,z+.86),(0,-.70,z+.62)],([.13,.13,.13,.12,.115,.13] if d<2 else .14),'steel',n,up=X,sm=(2,0,0)[d]);d<2 and b.lathe([(.24,z-.02),(.24,z+.08),(.14,z+.12)],'steel',(8,6)[d],T((0,.10,0)),cap=False)
 if d<2:
  b.tube([(0,.10,z+.80),(0,.10,z+1.02)],.05,'steel',(5,3)[d],up=X,cap=False)
  for a in((0,90) if d==0 else (0,)):b.box((.62,.10,.08),'steel',0,T((0,.10,z+1.02),(0,0,a+20)),1)
  d or b.ball((0,.10,z+1.07),(.09,.09,.05),'towela',6,3);b.lathe([(0,.10),(.03,.05),(.085,-.06),(.06,-.13),(0,-.15)][::1 if d==0 else 2],'glass',(6,4)[d],T((0,-.70,z+.24)))
def tower(b,where,k,d,low=0,stub=False):
 b.bone='tower_'+SIDES[k];H=2.44 if where!='desert' else 1.92;H*=(1 if not stub else .42);n=(12,8,5)[d];b.on(T((CORNER,-CORNER,.02),(0,0,0)))
 e=(1.5,-1.2,1.8,-1.6)[k];b.on(T(r=(e,-e*.7,0)));rows=[(.93,0),(.86,.16),(.80,H*.55),(.73,H)] if d==0 else [(.90,0),(.74,H)]
 round_tower(b,rows,'tower',n,d,(5,4 if where!='desert' or stub else 0,0)[d],H+.26,2,(.26,.20,.24),.3,where=='desert' and not stub)
 z=H+.12
 if stub:b.M=b.stack.pop();b.M=b.stack.pop();return
 if d<2:
  M=Matrix.Rotation(radians(45),4,'Z');b.on(M);balcony(b,d,where,(0,-.93,H*.555));b.M=b.stack.pop()
  if d==0 and where!='dam' and k%2==0:towel(b,(.66,-.66,H*.555+.10),45)
 if where=='desert':hat_(b,H+.22,.50,d,('trim','cloth')[k%2]) if d<2 or k==0 else 0
 elif where=='dam':
  if k==0:duck(b,z,d)
  elif k==2:b.on(T((0,0,z)));pole(b,1.15,d);cloth_(b,.72,.42,.90,(5,3,1)[d]);b.M=b.stack.pop()
  else:drips(b,z-.02,.50,.85,d)
 elif k==0:parasol(b,z,d)
 else:drips(b,z-.02,.50,.95,d)
 b.M=b.stack.pop();b.M=b.stack.pop()
def star5(b,p,r,ang,where='coast'):
 # a starfish, flat on the wall
 O=[((r if i%2==0 else r*.45)*sin(i*pi/5),(r if i%2==0 else r*.45)*cos(i*pi/5)) for i in range(10)];b.prism(O,.07,'star','star',0,Matrix.Translation(V(p))@T(r=(4,0,0))@frame(X,Z,-Y)@T(r=(0,0,ang)),art=('star',-r,-r,r,r),back=False)
def plinth(b,d,where,h=.17):
 # the beach it stands on: soft enough to roll over
 b.bone='base';n=(24,16,8)[d];v0=len(b.v);sq=lambda i,a,c:(copysign(abs(a)**.62,a),copysign(abs(c)**.62,c))
 rows=((2.98,-.02),(2.86,.07),(2.62,h),(1.0,h+.02)) if d==0 else ((2.98,-.02),(2.62,h),(0,h)) if d==1 else ((2.98,-.02),(2.50,h))
 b.loft([((0,0,z),X*r,Y*r) for r,z in rows],'top',n,d>0,ring=sq);planar(b,v0,3.1)
def planar(b,v0,r,reg='top',f0=None):
 # seen from above
 I=b.M.inverted()
 for k in range(len(b.f)):
  if min(b.f[k])>=v0 and b.uv[k][0]==reg:b.uv[k][1]=[(.5+(I@b.v[i]).x/2/r,.5+(I@b.v[i]).y/2/r) for i in b.f[k]]
def mat(b,k,d):b.bone='base';b.prism([(-.56,-.33),(.56,-.33),(.56,.33),(-.56,.33)],.045,'mat','cloth',0,T((0,-2.60,.185),(7,0,(3,-4,2,-3)[k])),art=('mat',-.56,-.33,.56,.33),back=False)
def little(b,d,ang=9.3):
 b.bone='little_flag';b.on(Matrix.Translation(FLAG_AT));pole(b,1.86,d,.026);cloth_(b,.52,.33,1.66,(5,3,1)[d]);b.M=b.stack.pop()
def open_(where,d,rig):
 b=B();plinth(b,d,where)
 for k in range(4):
  b.on(turnz(k));wall(b,where,k,d);tower(b,where,k,d);sign(b,k,d,where)
  if d<2:mat(b,k,d)
  b.bone='wall_'+SIDES[k]
  if where=='coast' and d<2:star5(b,(-.93+.10*k,-2.12,1.62-.12*k),.17,20+40*k) if k%2==0 and d==0 else 0
  if where=='desert':
   if d<2:   # swinging doors and a porch
    for s in(-1,1):b.prism([(-.27,-.40),(.27,-.40),(.27,.40 if s<0 else .33),(-.27,.33 if s<0 else .40)] ,.05,'swing','wood',0,T((s*.33,-2.13+.05*s,.80),(0,0,s*(16+4*k)))@frame(X,Z,-Y),art=('swing',-.27,-.40,.27,.40),back=d==0)
   b.prism([(-1.05,-.36),(1.05,-.36),(1.05,.36),(-1.05,.36)],.06,'awning','wood',0,T((0,-2.42,1.63),(14,0,0)),art=('awning',-1.05,-.36,1.05,.36),back=d==0)
   if d<2:[b.tube([(s*.93,-2.68,.10),(s*.93,-2.68,1.56)],.045,'wood',(5,3)[d],up=X,cap=False) for s in(-1,1)]
  b.M=b.stack.pop()
 b.bone='keep';b.on(T((0,0,1.0)));n=(14 if where!='dam' else 12,9,6 if where!='desert' else 5)[d];K=1.95 if where!='desert' else 1.75;round_tower(b,[(1.36,0),(1.24,K*.55),(1.16,K)] if d==0 else [(1.36,0),(1.16,K)],'keep',n,d,(7,5,0)[d],K+.26,1,(.30,.20,.24));b.M=b.stack.pop()
 b.bone='top';z=1.0+K+.10;b.on(T((0,0,z)))
 if where=='coast':
  round_tower(b,[(.66,0),(.56,.52)],'tower',(10,7,4)[d],d,(5,0,0)[d],.70,1,(.20,.15,.18));b.bone='flag';b.on(T((0,0,.55)));pole(b,.82,d,.034);cloth_(b,1.02,.54,.50,(7,4,1)[d]);b.M=b.stack.pop()
 elif where=='desert':
  hat_(b,.10,.80,d,'trim');b.bone='flag';b.on(T((0,.0,.72)));pole(b,.82,d,.034);cloth_(b,1.02,.54,.50,(7,4,1)[d]);b.M=b.stack.pop()
 else:round_tower(b,[(.66,0),(.58,.34)],'tower',(10,6,4)[d],d,0,.46,1);tap(b,.40,d)
 b.M=b.stack.pop()
 if d<2:little(b,d)
 return b.make('hotel_open_LOD%d'%d,None,rig=rig,sharp=48)
def soon(b,p,ang,d,k=1.0):
 with b.on(T(p,(0,0,ang),k)):
  b.tube([(0,.04,-.3),(.03,.04,1.0)],.045,'wood',(6,4,3)[d],up=X);b.prism([(-.60,-.48),(.60,-.48),(.60,.48),(-.60,.48)],.06,'soon','wood',.012 if d==0 else 0,T((.03,-.03,1.02),(-6,4,0))@frame(X,Z,-Y),art=('soon',-.60,-.48,.60,.48))
def stakes(b,d):
 # four stakes and a string. Everything exactly to plan
 for x,y in((1,-1),(1,1),(-1,1),(-1,-1)):b.tube([(x*2.86,y*2.86,-.1),(x*2.90,y*2.90,.62)],.045,'wood',(6,4,3)[d],up=X)
 if d<2:
  for k in range(4):b.on(turnz(k));b.tube([(-2.88,-2.88,.50),(-1.2,-2.86,.43),(1.2,-2.86,.43),(2.88,-2.88,.50)],.014,'red',(4,3)[d],up=Z,cap=False);b.M=b.stack.pop()
def mound(b,rows,n,seed,amp=.16):
 v0=len(b.v);f0=len(b.f);b.loft([((dx,dy,z),X*r,Y*r) for r,z,dx,dy in rows],'heap',n,False,uv=lambda u,v:(u,v));z1=max(r[1] for r in rows)
 for k in range(f0,len(b.f)):b.uv[k][1]=[(u,max(.0,min(1,(b.M.inverted()@b.v[i]).z/z1))) for (u,_),i in zip(b.uv[k][1],b.f[k])]
 for i in range(v0,len(b.v)):p=b.v[i];q=noise.noise(p*.9+V((seed,0,0)));r=(p.xy.length);b.v[i]=p+V((p.x,p.y,0))*amp*q*(p.z>.02)+Z*amp*.5*q*(p.z>.1)
def heap(where,d,rig):
 b=B();b.bone='base';mound(b,[(2.62,-.02,0,0),(2.30,.12,0,0),(1.85,.42,.05,.05),(1.35,.80,.10,.05),(.80,1.12,.12,.08),(.35,1.26,.12,.08),(0,1.30,.12,.08)] if d<2 else [(2.6,-.02,0,0),(1.6,.62,.05,.05),(0,1.30,.12,.08)],(24,14,7)[d],3);stakes(b,d)
 for x,y,r,h in((-1.75,-1.35,.46,.62),(1.55,1.45,.46,.62)):
  b.on(T((x,y,.06),(4,-5,30)));round_tower(b,[(r*1.12,0),(r*.92,h)],'tower',(11,7,4)[d],d,(5,0,0)[d],h+.14,1,(.15,.12,.14));b.M=b.stack.pop()
 soon(b,(1.45,-1.75,.32),12,d,1.05);return b.make('hotel_heap_LOD%d'%d,None,rig=rig,sharp=50)
def half(where,d,rig):
 b=B();plinth(b,d,where)
 for k in range(4):b.on(turnz(k));wall(b,where,k,d,True);tower(b,where,k,d,stub=k in(1,3)) ;b.M=b.stack.pop()
 b.bone='base';stakes(b,d);b.on(T((.1,.1,.1)));mound(b,[(1.25,0,0,0),(.95,.45,0,0),(.45,.95,.05,.05),(0,1.10,.05,.05)],(14,9,5)[d],8);b.M=b.stack.pop()
 if d<2:   # scaffolding out of popsicle sticks
  for x in(-1.0,0,1.0):b.box((.11,.05,2.2),'wood',.02 if d==0 else 0,T((x,-2.46,1.1),(-3,2*x,0)),1)
  for z,a in((.85,1),(1.62,-2)):b.box((2.7,.34,.05),'wood',.018 if d==0 else 0,T((0,-2.44,z),(0,a,0)),1)
  b.box((2.4,.045,.10),'wood',.018 if d==0 else 0,T((0,-2.51,1.22),(0,36,0)),1)
 soon(b,(-1.9,-2.75,.16),-9,d,.95)
 g=b.make('hotel_half_LOD%d'%d,None,rig=rig,sharp=48);return g
def rubble(where,d,rig):
 b=B();b.bone='rubble';mound(b,[(2.95,-.02,0,0),(2.70,.10,0,0),(2.1,.24,.1,0),(1.4,.30,.1,.1),(.7,.40,.1,.1),(0,.42,.1,.1)] if d<2 else [(2.9,-.02,0,0),(1.7,.28,0,0),(0,.42,0,0)],(24,14,7)[d],5,.14)
 R_=random.Random(4)
 for i in range((13,7,3)[d]):
  a,r=R_.uniform(0,tau),R_.uniform(.8,2.5);s=R_.uniform(.24,.52);v0=len(b.v);b.box((s*1.3,s,s*.75),('sand','sanddk')[i%2],s*.2 if d==0 else 0,T((r*cos(a),r*sin(a),.30-.05*r+.03),(R_.uniform(-25,25),R_.uniform(-25,25),R_.uniform(0,180))),1)
 w,h=1.0,.4375;b.prism([(-w,-h),(w,-h),(w,h),(-w,h)],.09,'sign','wood',0,T((-.25,-.75,.40),(16,-9,14)),art=('sign',-w,-h,w,h),back=False)
 if d<2:b.on(T((1.35,.55,.20),(8,24,0)));pole(b,.62,d,.026);cloth_(b,.50,.30,.44,(4,2)[d]);b.M=b.stack.pop()
 return b.make('hotel_rubble_LOD%d'%d,None,rig=rig,sharp=50)
STAGES=dict(heap=heap,half=half,open=open_,rubble=rubble)
# ---------------------------------------------------------------- clips
def on_bone(k,off=(0,0,0),r=(0,0,0),s=1):
 # movement of a piece around its own bone, in the model's axes
 p=V(SPOTS[k]);s=(s,)*3 if isinstance(s,(int,float)) else s;return Matrix.Translation(p+V(off))@E3(*r).to_4x4()@Matrix.Diagonal((*s,1))@Matrix.Translation(-p)
def foot_(k,s,r=(0,0,0),off=(0,0,0)):
 # squash and stretch from the ground up
 p=V(SPOTS[k]);p.z=.05;s=(s,)*3 if isinstance(s,(int,float)) else s;return Matrix.Translation(p+V(off))@E3(*r).to_4x4()@Matrix.Diagonal((*s,1))@Matrix.Translation(-p)
def crooked(w=0):return on_bone('little_flag',(0,0,0),(0,9.3*(1-w),0))
def still_():return {'little_flag':crooked()}
def h_open(f):
 # it breathes a little, so it looks soft. The flag waves
 a=tau*(f-1)/60;D_=still_()
 for k,s in enumerate(SIDES):q=.8*sin(a+k*1.7);D_['tower_'+s]=foot_('tower_'+s,(1,1,1+.008*sin(a+k)),(q,q*.6,0));D_['sign_'+s]=on_bone('sign_'+s,(0,0,.012*sin(2*a+k)),turnv(k,(0,.7*sin(2*a+k),0)))
 D_['top']=on_bone('top',(0,0,0),(.7*sin(a+2),.7*sin(a),0));D_['flag']=D_['top']@on_bone('flag',(0,0,0),(0,2*sin(2*a),11*sin(2*a)+5*sin(4*a+1)));D_['little_flag']=crooked(.10*sin(2*a))@on_bone('little_flag',(0,0,0),(0,0,12*sin(2*a+2)));return D_
def turnv(k,r):
 # a turn given for the front side, for side k. Only small ones around x and y
 v=turnz(k)@V(r);return tuple(v)
def h_guest(f):
 # a guest checks out: squeezed like a tube, 0.5 s
 t=f-1;z=ease([(0,1),(3,.90),(6,1.07),(9,.97),(12,1.01),(15,1)],t);w=1+(1-z)*.45;D_=still_();r=Matrix.Diagonal((w,w,z,1));D_={k:r@v for k,v in D_.items()};D_['root']=r
 for k,s in enumerate(SIDES):D_['sign_'+s]=r@on_bone('sign_'+s,(0,0,.10*max(0,sin(pi*(t-3)/7)) if 3<t<10 else 0),turnv(k,(0,5*sin(t*1.7)*(1-t/15),0)))
 return D_
def h_rise(f):
 # from half built to open, 1 second: walls, towers, keep, top, and then the signs drop into place
 t=f-1;D_={};pop=lambda o:ease([(0,.02),(o,.02),(o+4,1.18),(o+7,.92),(o+10,1.03),(o+12,1)],t);g=lambda k,o:foot_(k,(1+(1-min(1.2,pop(o)))*.25,1+(1-min(1.2,pop(o)))*.25,pop(o)))
 for k,s in enumerate(SIDES):
  D_['wall_'+s]=g('wall_'+s,0+k*.5);D_['tower_'+s]=g('tower_'+s,3+k*1.5);o=15+k*1.5;h=ease([(0,0),(o,0),(o+.5,1),(o+99,1)],t);y=ease([(o,2.4),(o+4,0),(o+6,.22),(o+8,0)],t);D_['sign_'+s]=on_bone('sign_'+s,(0,0,y),turnv(k,(0,9*sin((t-o)*1.3)*max(0,1-(t-o)/12) if t>o else 0,0)),max(.01,h))
 D_['keep']=g('keep',9);D_['top']=foot_('top',(1,1,pop(12)));D_['flag']=D_['top']@on_bone('flag',(0,0,0),(0,0,40*sin((t-14)*.8)*max(0,1-t/30)));D_['little_flag']=crooked()@on_bone('little_flag',(0,0,0),(0,14*sin(t*1.1)*max(0,1-t/26),0),(1,1,max(.02,pop(2))));return D_
def h_flag(f):
 # goes with Build_Proud: he straightens the little flag, and as soon as he looks away it falls back
 t=f-1;w=flag_up(t)*(1-ease([(62,0),(66,1.35),(69,.8),(72,1.08),(75,1)],t));D_=h_open(1);D_['little_flag']=crooked(w);return D_
def h_break(side):
 # a car comes through from the other side. Every piece flies on, turns over and falls to sand
 k0=SIDES.index(side);Dv=turnz(k0)@V((0,-1,0));Sv=turnz(k0)@V((1,0,0));q=random.Random(11);P={}
 for k in PIECES+['little_flag']:
  c=V(SPOTS[k]);far=c.dot(Dv);big=k.split('_')[0];late=(far+2.4)/12*30+1+(c.z>2.2)*1.5;vz=q.uniform(4.6,6.2)+(1.6 if big=='sign' else .8 if big in('top','little') else 0);P[k]=(late,Dv*q.uniform(5.0,8.2)+Sv*(c.dot(Sv)*q.uniform(.9,1.5)+q.uniform(-.6,.6)),vz,V((q.uniform(-1,1),q.uniform(-1,1),q.uniform(-.6,.6)))+Dv.cross(Z)*-1.6,q.uniform(230,380)*(1.5 if big=='sign' else 1))
 def fn(f):
  t=f-1;D_={};s=1-smoothstep(4,14,t);D_['base']=foot_('base',(1,1,max(.02,s)));q_=ease([(0,.02),(5,.02),(12,1.12),(16,1)],t);D_['rubble']=Matrix.Diagonal((.75+.25*min(1,q_),.75+.25*min(1,q_),q_,1))
  for k,(late,v,vz,ax,sp) in P.items():
   u=max(0,(t-late)/30);c=V(SPOTS[k]);G_=15;low=.35 if 'sign' not in k and k!='little_flag' else .15;land=(vz+sqrt(vz*vz+2*G_*max(.0,c.z-low)))/G_;w=min(u,land);z=vz*w-.5*G_*w*w;hit=max(0,u-land)*30;sq=smoothstep(0,9,hit)
   k_=(1-.10*min(1,u*3))*(1-sq)
   D_[k]=Matrix.Translation(c+v*w+Dv*1.2*sq+Z*(z-low*sq))@Matrix.Diagonal((1+.5*sq*(1-sq),1+.5*sq*(1-sq),1,1))@Matrix.Rotation(radians(sp)*w,4,ax.normalized())@Matrix.Scale(max(.002,k_),4)@Matrix.Translation(-c)
   if k=='little_flag' and u<=0:D_[k]=crooked()
  D_['flag']=D_['top'];return D_
 return fn
HOTEL={'Hotel_Open':(61,h_open),'Hotel_Guest':(16,h_guest),'Hotel_Rise':(31,h_rise),'Hotel_Flag':(81,h_flag),**{'Hotel_Break_'+s:(61,h_break(s)) for s in SIDES}}
def place(rig,D_):
 # puts every bone where the clip wants it. Bones left out follow their parent
 M={}
 for b_ in rig.data.bones:
  P_=M[b_.parent.name] if b_.parent else I4;M[b_.name]=D_.get(b_.name,P_);r=b_.matrix_local;m=r.inverted()@P_.inverted()@M[b_.name]@r;p=rig.pose.bones[b_.name];l,q,s=m.decompose();p.rotation_mode='QUATERNION';p.location=l;p.rotation_quaternion=q;p.scale=s
