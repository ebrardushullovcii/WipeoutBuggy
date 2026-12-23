"""The lifeguards: sea lions in red shorts. guard(kind) adds one to the mesh, standing, facing -Y, feet on the ground.
Kinds: 'guard' 2.2 m, 'muscle' 3 m, 'hunk' 7.6 m. Each has the same bones, so one set of moves fits all. Runs inside build.py and rig.py."""
GK=dict(guard=dict(h=1.,top=1.,low=1.,arm=1.,sh=1.,head=1.),
 round=dict(h=1.,top=1.35,low=1.62,arm=1.1,sh=1.15,head=1.),
 muscle=dict(h=1.24,top=1.62,low=.86,arm=1.95,sh=1.62,head=.90),
 hunk=dict(h=3.05,top=1.74,low=.84,arm=2.15,sh=1.76,head=.80))
def bones(kind):
 "joint positions in metres"
 k=GK[kind];s=k['sh'];h=k['h'];a=k['arm']**.25
 J=dict(root=(0,0,0),hips=(0,.05,.62),spine=(0,.05,.86),chest=(0,.0,1.16),neck=(0,-.01,1.52),head=(0,-.05,1.90),tail=(0,.22,.50),belly=(0,-.16,.86),pecs=(0,-.17,1.20),quiff=(0,-.02,2.24))
 for d,n in((1,'.L'),(-1,'.R')):
  J['upperarm'+n]=(d*.235*s,.0,1.26);J['forearm'+n]=(d*(.235*s+.19*a),-.02,1.05);J['flipper'+n]=(d*(.235*s+.29*a),-.07,.90)
  J['thigh'+n]=(d*.115,.03,.50);J['shin'+n]=(d*.135,-.02,.30);J['foot'+n]=(d*.14,.05,.12);J['whisker'+n]=(d*.11,-.35,2.02)
 return {n:V(p)*h for n,p in J.items()}
PARENT=dict(hips='root',spine='hips',chest='spine',neck='chest',head='neck',tail='hips',belly='spine',pecs='chest',quiff='head');[PARENT.update({'upperarm'+n:'chest','forearm'+n:'upperarm'+n,'flipper'+n:'forearm'+n,'thigh'+n:'hips','shin'+n:'thigh'+n,'foot'+n:'shin'+n,'whisker'+n:'head'}) for n in('.L','.R')]
ORDER='hips spine chest neck head tail upperarm.L forearm.L flipper.L upperarm.R forearm.R flipper.R thigh.L shin.L foot.L thigh.R shin.R foot.R whisker.L whisker.R belly pecs quiff'.split()
SEG=dict(hips='spine',spine='chest',chest='neck',neck='head',head=None,tail=None,belly=None,pecs=None,quiff=None);[SEG.update({'upperarm'+n:'forearm'+n,'forearm'+n:'flipper'+n,'flipper'+n:None,'thigh'+n:'shin'+n,'shin'+n:'foot'+n,'foot'+n:None,'whisker'+n:None}) for n in('.L','.R')]
def weights(vs,J,i0=0):
 "up to three bones per vertex, by distance to the bones. Whatever was built inside a tag follows one bone only"
 fixed={};allow={}
 for a,b,s in GROUPS:
  for i in range(a,b):allow[i-i0]=s
 for a,b,n in sorted(TAGS,key=lambda q:-(q[1]-q[0])):
  for i in range(a,b):fixed[i-i0]=n
 segs=[(n,J[n],J[SEG[n]] if SEG[n] else J[n]+(J[n]-J[PARENT[n]])*.5) for n in ORDER if not n.startswith(('whisker','belly','pecs','quiff'))];h=J['head'].z;out=[]
 for i,p in enumerate(vs):
  if i in fixed:out.append([(fixed[i],1.)]);continue
  D_=[]
  ok=allow.get(i)
  for n,a,b in segs:
   if ok and n not in ok:continue
   if n[-2:]=='.L' and p.x<-.02*h or n[-2:]=='.R' and p.x>.02*h:continue
   d=b-a;t=max(0,min(1,(p-a).dot(d)/max(d.length_squared,1e-9)));q=(p-a-d*t).length
   if n.startswith('thigh') and p.z>a.z+.03*h:q*=2.2
   if n.startswith('upperarm') and abs(p.x)<abs(a.x)*.72:q*=2.0
   D_.append((q/h+.012,n))
  D_.sort();D_=D_[:3];w=[(D_[0][0]/q)**4 for q,_ in D_];s=sum(w);o=[(n,x/s) for (q,n),x in zip(D_,w) if x/s>.03]
  if ok and 'spine' in ok:                                   # soft parts that wobble on their own
   for n,ry,rz,top in(('belly',.26,.24,.85),('pecs',.24,.20,.80)):
    q=J[n];e=((p.x/(.34*h/1.9))**2+((p.y-q.y)/(ry*h/1.9))**2+((p.z-q.z)/(rz*h/1.9))**2);m=top*exp(-e*1.1) if p.y<.06*h else 0
    if m>.05:o=[(b_,x*(1-m)) for b_,x in o]+[(n,m)]
  out.append(o)
 k=[sum(x for _,x in o) for o in out];return [[(n,x/z) for n,x in o] for o,z in zip(out,k)]
TAGS=[];GROUPS=[];PIECES={}
class piece:                                                   # what can be shown or hidden on its own: hair with sunglasses, swim cap, rescue float
 def __init__(s,n):s.n=n
 def __enter__(s):s.i=(len(G.vs),len(G.fs))
 def __exit__(s,*a):PIECES.setdefault(s.n,[]).append((s.i[0],len(G.vs),s.i[1],len(G.fs)))
class only:                                                    # vertices made inside follow only these bones, so a raised flipper never drags the belly along
 def __init__(s,*b):s.b=b
 def __enter__(s):s.i=len(G.vs)
 def __exit__(s,*a):GROUPS.append((s.i,len(G.vs),set(s.b)))
def paddle(a,d,side,L,W,T,m,toes=5,curl=0.,n=20):
 "a flipper: one broad flat blade with a scalloped end"
 a,d,side=V(a),V(d).normalized(),V(side).normalized();up=d.cross(side);rows=[]
 for t,w,h in((-.10,.40,1.25),(.10,.62,1.3),(.35,.92,1.05),(.60,1.06,.85),(.80,1.05,.62),(.94,.90,.40),(1.,.62,.12)):
  r=[]
  for i in range(n):q=tau*i/n;x=cos(q);sc=(.13*abs(cos(x*pi*toes/2))**.8-.17*x*x)*max(0,(t-.45)/.55);r.append(a+d*L*(t+sc)+side*W*w*x+up*(T*h*sin(q)*(1-.35*abs(cos(x*pi*toes/2))*(t>.5))+curl*L*t*t))
  rows.append(r)
 join(rows,m,n)
class tag:                                                     # vertices made inside belong to one bone
 def __init__(s,b):s.b=b
 def __enter__(s):s.i=len(G.vs)
 def __exit__(s,*a):TAGS.append((s.i,len(G.vs),s.b))
def paint_on(rows,m,off,d=Y):
 "a strip laid on the face, seen from the front"
 from mathutils.bvhtree import BVHTree
 t=BVHTree.FromPolygons(G.vs,G.fs);R=[]
 for r in rows:R.append([(lambda q:(q[0] if q[0] else p))(t.ray_cast(p-d*3*off*100,d))-d*off for p in r])
 b=len(G.vs);n=len(R[0]);G.vs.extend(sum(R,[]))
 for a in range(len(R)-1):
  for c in range(n-1):q=[(a,c),(a+1,c),(a+1,c+1),(a,c+1)];face([b+x*n+y for x,y in q],m(a) if callable(m) else m,[(y/(n-1),x/(len(R)-1)) for x,y in q])
def guard(kind='guard',cap=False,flt=True,fine=1.):
 "cap: False hair and sunglasses, True swim cap, 'both' for the skeleton file"
 k=GK[kind];J=bones(kind);h=k['h'];TAGS.clear();GROUPS.clear();PIECES.clear();i0=len(G.vs);v=lambda x,y,z:V((x,y,z))*h;w,l,a,s_=k['top'],k['low'],k['arm'],k['sh'];big=kind in('muscle','hunk');R=lambda x,y,z:(x*h,y*h,z*h)
 # one soft body: small behind, chest proudly out, long neck
 S=[(v(0,.05,.60),R(.245*l,.225*l,.17)),(v(0,.02,.84),R(.310*(l+w*.35)/1.35,.290*l,.25*max(1,l)**.4)),(v(0,-.045,1.12),R(.318*w**.72,.300*w**.52,.29)),(v(0,-.03,1.28),v(0,-.03,1.62),.278*h*w**.42,.192*h*w**.30),(v(0,-.03,1.58),v(0,-.05,1.92),.192*h*w**.30,.172*h*k['head']**.5)]
 if big:
  for d in(1,-1):S+=[(v(d*.17*w**.7,-.155*w**.55,1.22),R(.175*w**.7,.13*w**.6,.155)),(v(d*.20*s_*.9,.01,1.36),R(.165*w,.150*w,.155*w**.5))]
 with only('hips','spine','chest','neck','head'):
  soft(S,slate,.056*h/fine,5)
  f_=.012 if not big else .034;oval(v(0,0,1.12),F,.195*h*w**.62,.38*h,belly,f_*h*.7,20,5,pinch=.10)
 for d,n in((1,'.L'),(-1,'.R')):
  A,E,H_=J['upperarm'+n],J['forearm'+n],J['flipper'+n];S=[(A-V((d*.10*h,0,-.01*h)),A.lerp(E,.6),.135*h*a**.75,.110*h*a**.72),(A.lerp(E,.5),E.lerp(H_,.6),.105*h*a**.7,.080*h*a**.45)]
  if big:S+=[(A.lerp(E,.45)+V((d*.05,-.02,.02))*h,(.125*h*a**.7,.125*h*a**.7,.135*h*a**.55)),(A+V((-d*.02,.0,.05))*h,.150*h*a**.62)]
  with only('chest','upperarm'+n,'forearm'+n,'flipper'+n):soft(S,slate,.054*h/fine*(1.25 if big else 1),4)
  with only('thigh'+n,'shin'+n,'foot'+n):soft([(J['thigh'+n],J['shin'+n],.110*h*l,.088*h*l),(J['shin'+n],J['foot'+n],.085*h*l,.066*h*l)],slate,.052*h/fine,3)
 with tag('tail'):pipe([J['tail']+v(0,-.03,.03),J['tail']+v(0,.08,-.02),J['tail']+v(0,.17,-.09)],[.07*h,.055*h,.015*h],slate,8)
 # front flippers: broad, soft, no fingers
 for d,n in((1,'.L'),(-1,'.R')):
  E,H_=J['forearm'+n],J['flipper'+n];q=(H_-E).normalized();fw=V((0,-1,0));fw=(fw-q*fw.dot(q)).normalized();t_=q.cross(fw).normalized();sz=h*a**.38
  with tag('flipper'+n):paddle(H_-q*.12*sz,q,t_,.54*sz,.142*sz,.050*sz,slate,5,curl=.05)
  F_=J['foot'+n]
  with tag('foot'+n):paddle(F_+v(0,.07,-.050),V((d*.30,-1,-.05)),X,.46*h*l**.6,.172*h*l**.5,.052*h,slate,4)          # half of the double tail flipper
 # red shorts, pulled up a little too high
 nn=24
 with tag('hips'):
  rows=[[v((rx*l+.012)*cos(tau*i/nn),(ry*l+.012)*sin(tau*i/nn)+.045,z) for i in range(nn)] for z,rx,ry in((.405,.10,.10),(.44,.205,.185),(.50,.252,.228),(.60,.262,.240),(.70,.262,.240),(.765,.258,.238),(.775,.235,.215))];join(rows,shorts,nn,cap=False)
  rows=[[v((.262*l+.024)*cos(tau*i/nn),(.242*l+.024)*sin(tau*i/nn)+.045,z) for i in range(nn)] for z in(.725,.785)];join(rows,cream,nn,cap=False)
 for d,n in((1,'.L'),(-1,'.R')):
  T_,K_=J['thigh'+n],J['shin'+n];q=(K_-T_)
  with tag('thigh'+n):pipe([T_+v(0,0,.05),T_.lerp(K_,.35),T_.lerp(K_,.80)],[.120*h*l,.140*h*l,.150*h*l],shorts,14);ring(T_.lerp(K_,.80),q,.142*h*l,.016*h,cream,14,5)
 # the face: soft muzzle, huge shiny eyes, lashes, a dazzling smile
 hs=h*k['head'];C=J['head']+V((0,-.02,.13))*h;g=lambda x,y,z:C+V((x,y,z))*hs
 with tag('head'):
  j0=len(G.vs);soft([(g(0,.02,.03),(.222*hs,.232*hs,.215*hs)),(g(0,-.10,-.06),(.170*hs,.18*hs,.14*hs)),(g(.066,-.225,-.055),(.098*hs,.098*hs,.078*hs)),(g(-.066,-.225,-.055),(.098*hs,.098*hs,.078*hs)),(g(0,-.15,-.125),(.120*hs,.13*hs,.070*hs)),(J['head']-V((0,0,.02*h)),g(0,.01,-.06),.146*h*k['head']**.5,.165*hs)],slate,.046*hs/fine,4)
  xs=[-1+2*i/14 for i in range(15)];lo=lambda x:-.118+.062*abs(x)**1.7;wd=.170                          # the grin: teeth above, dark below, corners up in the cheeks
  up_=[g(x*wd,0,lo(x)+.006) for x in xs];mid=[g(x*wd*.97,0,lo(x)-.040*(1-abs(x)**2.4)) for x in xs];dn=[g(x*wd*.92,0,lo(x)-.066*(1-abs(x)**2.2)) for x in xs]
  paint_on([up_,mid],white,.009*hs);paint_on([mid,dn],mouth,.007*hs);L_=onto(up_,.010*hs);pipe(L_,[.002*hs]+[.0075*hs]*13+[.002*hs],navy,5)
  for d in(1,-1):q=onto([g(d*(wd+.004),-.10,lo(1)+.004)],.004*hs)[0];ball(q,(.022*hs,.014*hs,.020*hs),slate,8,5)
  p=onto([g(.066,-.3,-.124)],.024*hs)[0]                    # and one tooth sparkles
  for r_,n_,rot_ in((.060,.10,0),(.036,.16,pi/4)):slab(p,X*cos(rot_)+Z*sin(rot_),Z*cos(rot_)-X*sin(rot_),F,[(a_*r_*hs,b_*r_*hs) for a_,b_ in starpoly(1,n_,4)],.006*hs,halo)
  ball(g(0,-.325,-.012),(.056*hs,.036*hs,.040*hs),rub,14,8);ball(g(-.016,-.352,.008),(.014*hs,.007*hs,.008*hs),white,6,4)
  for d in(1,-1):
   e=g(d*.103,-.150,.072);D_=V((d*.20,-1,.03)).normalized();ax=frame(D_);r=.094*hs;q=random.Random(1);ball(e,(r*.92,r*1.12,r*.80),white,18,11,ax)
   eu=(ax[0],ax[1]);up3=Z-D_*D_.z;up3.normalize();sd=up3.cross(D_).normalized()
   def disc(rx,rz,off,m,cx=0,cz=0,n_=16):
    b=len(G.vs);G.vs.append(e+D_*(r*.80+off*hs+.004*hs)+sd*cx*hs+up3*cz*hs)
    for i in range(n_):a_=tau*i/n_;x_,z_=rx*cos(a_)+cx,rz*sin(a_)+cz;dp=sqrt(max(0,1-(x_*hs/(r*1.0))**2-(z_*hs/(r*1.16))**2));G.vs.append(e+D_*(r*.80*dp+off*hs)+sd*x_*hs+up3*z_*hs)
    for i in range(n_):face([b,b+1+i,b+1+(i+1)%n_],m)
   disc(.058,.074,.006,teal,-d*.010,-.002);disc(.038,.052,.0095,rub,-d*.012,-.002);disc(.017,.021,.0125,white,-.026,.028,10);disc(.009,.011,.0125,white,.018,-.026,8)
   shell(e,(r*1.02,r*.98,r*1.20),slate,50,88,16,4,(X,(Y*.97+Z*.16).normalized(),(Z*.97-Y*.16).normalized()),.006*hs)
   for i,(x_,z_,lx,lz) in enumerate(((.050,.078,.030,.030),(.074,.056,.042,.018),(.086,.030,.044,.002))):q0=e+D_*(.052*hs)+V((d*x_,0,z_))*hs;pipe([q0,q0+V((d*lx*.55,-.018,lz*.35))*hs,q0+V((d*lx,-.020,lz))*hs],[.0085*hs,.0065*hs,.0015*hs],navy,5)          # lashes
   lift=.030 if d<0 else .0;pipe([g(d*x,-.150+abs(x-.09)*.5,z+lift) for x,z in((.040,.186),(.085,.208),(.135,.200),(.172,.168))],[.007*hs,.014*hs,.013*hs,.004*hs],rub,6)
   pipe([g(d*.205,.03,.06),g(d*.240,.045,.02),g(d*.236,.05,-.03)],[.030*hs,.024*hs,.005*hs],slate,7)
   for a_,b_ in((0,0),(.03,.020),(-.006,.032)):ball(onto([g(d*(.098+a_),-.3,-.040-b_)])[0],.0075*hs,rub,4,3)
  if cap is not True:
   with piece('Hair'):                                                # sunglasses on the forehead, and a wave of fur
    for d in(1,-1):
     q=g(d*.092,-.120,.235);dn_=V((0,-.62,.78)).normalized();u_=X;v_=dn_.cross(u_);P0=[(x*.074*hs,z*.050*hs) for x,z in((-.95,.75),(-1.0,.0),(-.62,-.95),(.45,-1.05),(1.,-.45),(1.08,.75))][::-1];slab(q,u_,v_*-1 if v_.z<0 else v_,dn_,[(x*d,z) for x,z in P0][::(1 if d>0 else -1)],.022*hs,navy,.004*hs);slab(q+dn_*.017*hs,u_,v_*-1 if v_.z<0 else v_,dn_,[(x*d*.80,z*.78) for x,z in P0][::(1 if d>0 else -1)],.010*hs,teal,.002*hs)
     pipe([g(d*.172,-.10,.222),g(d*.222,.0,.185),g(d*.232,.10,.13)],.009*hs,navy,5)
    pipe([g(-.03,-.135,.243),g(0,-.140,.250),g(.03,-.135,.243)],.010*hs,navy,5)
    QF=len(G.vs)
    for x,hh,b_ in((-.045,.10,.05),(.0,.135,.075),(.045,.095,.05)):q=g(x,-.01,.225);pipe(catmull([q,q+V((x*.3-.01,.01,hh*.62))*hs,q+V((x*.8+.015,-b_*.7,hh*1.05))*hs,q+V((x+.055,-b_*2.0,hh*.98))*hs,q+V((x+.085,-b_*2.7,hh*.66))*hs],3),smooth1([.040*hs,.044*hs,.034*hs,.018*hs,.002*hs],3),slate,7)
    TAGS.append((QF,len(G.vs),'quiff'))
  if cap:
   with piece('Cap'):
    e=g(0,.02,.075);r=.228*hs;shell(e,(r,r*1.05,r*.93),yellow,24,89,18,6,thick=.01*hs);ring(e+V((0,0,.092*hs)),Z,r*.93,.012*hs,red,18,5)
    for ring_,(el,m) in enumerate(((33,9),(53,7),(72,4),(90,1))):
     for j in range(m):A_=tau*(j+.5*(ring_%2))/m;q=V((cos(A_)*cos(radians(el)),sin(A_)*cos(radians(el)),sin(radians(el))));p=e+V((q.x*r,q.y*r*1.05,q.z*r*.93));lat(p,q,[(-.01*hs,.028*hs),(.045*hs,.018*hs),(.080*hs,.004*hs)],yellow if (j+ring_)%2 else red,6,False)
 for d,n in((1,'.L'),(-1,'.R')):                              # long whiskers, made for the wind
  with tag('whisker'+n):
   for j in range(4):b=g(d*(.118+.012*(j%2)),-.262+.016*j,-.038-.020*j);L=.34-.03*j;pipe([b,b+V((d*.45,-.05,.06-.07*j))*L*hs,b+V((d*.85,.10,.02-.13*j))*L*hs,b+V((d*1.10,.32,-.06-.18*j))*L*hs],[.0085*hs,.0085*hs,.006*hs,.0025*hs],cream,4)
 with tag('chest'):                                          # whistle on a cord
  y0=-.055-.285*w**.52-(.045*w**.6 if big else 0);pipe([q+(q-v(0,0,q.z/h)).normalized()*.004*h for q in onto(catmull([v(d*x,y,z) for d,x,y,z in((1,.16,.20,1.60),(1,.26,.02,1.56),(1,.20,-.30,1.44),(1,.0,-.60,1.26),(-1,.20,-.30,1.44),(-1,.26,.02,1.56),(-1,.16,.20,1.60))],4),.006*h)],.012*h,cream,5);p=v(0,y0-.05,1.20);rod(p-X*.032*h,p+X*.032*h,.040*h,gold,10);box(p+v(0,-.032,.024),(.036*h,.075*h,.030*h),gold,.004*h)
  if flt:                                                     # red rescue float across the back
   piece_=piece('Float');piece_.__enter__();p=v(-.05,.235*w**.5+.03,1.10);q=V((.48,.02,1)).normalized();lat(p-q*.42*h,q,[(0,.03*h),(.06*h,.078*h),(.74*h,.078*h),(.82*h,.03*h)],red,10);[ring(p+q*z*h,q,.078*h,.011*h,cream,10,4) for z in(-.22,.22)];piece_.__exit__()
 return i0
from mathutils import Euler
exec(compile(open('clips.py').read(),'clips.py','exec'))
exec(compile(open('carry.py').read(),'carry.py','exec'))
def bend(kind,i0,A):
 "bend a guard that starts at vertex i0 with a matrix per bone"
 vs=G.vs[i0:];W=weights(vs,bones(kind),i0);G.vs[i0:]=[sum(((A[b]@p)*w for b,w in ww),V((0,0,0))) for p,ww in zip(vs,W)]
def posed(kind,at,turn,k=1.,cap=False,flt=False,pose_=None,clip=None,t=0,fine=.62):
 "a lifeguard as a fixed figure on the tower or in a picture, in any moment of any move"
 i0=len(G.vs);guard(kind,cap=cap,flt=flt,fine=fine);A=move(kind,clip,t) if clip else solve(kind,pose_ or {});bend(kind,i0,A);M=Matrix.Translation(V(at))@Matrix.Rotation(radians(turn),4,'Z')@Matrix.Scale(k,4);G.vs[i0:]=[M@p for p in G.vs[i0:]]
