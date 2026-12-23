"""Beach patrol: his body, the slides and the ground in front. Runs inside build.py after whistler.py."""
def posed(kind,at,turn,k=1.,cap=False,flt=False,pose=None):
 "a lifeguard standing or sitting on the tower, as a fixed figure. pose maps bones to a turn (x,y,z degrees)"
 i0=len(G.vs);guard(kind,cap=cap,flt=flt,fine=.72);vs=G.vs[i0:]
 if pose:
  J=bones(kind);W=weights([p for p in vs],J,i0);A={'root':Matrix.Identity(4)}
  from mathutils import Euler
  for n in ORDER:
   par=A[PARENT[n]];r=Euler([radians(q) for q in pose.get(n,(0,0,0))]).to_matrix().to_4x4();A[n]=par@Matrix.Translation(J[n])@r@Matrix.Translation(-J[n])
  vs=[sum(((A[b]@p)*w for b,w in ww),V((0,0,0))) for p,ww in zip(vs,W)]
 M=Matrix.Translation(V(at))@Matrix.Rotation(radians(turn),4,'Z')@Matrix.Scale(k,4);G.vs[i0:]=[M@p for p in vs]
ORDER='hips spine chest neck head jaw tail upperarm.L forearm.L flipper.L upperarm.R forearm.R flipper.R thigh.L shin.L foot.L thigh.R shin.R foot.R whisker.L whisker.R'.split()
SEG=dict(hips='spine',spine='chest',chest='neck',neck='head',head=None,jaw=None,tail=None);[SEG.update({'upperarm'+n:'forearm'+n,'forearm'+n:'flipper'+n,'flipper'+n:None,'thigh'+n:'shin'+n,'shin'+n:'foot'+n,'foot'+n:None,'whisker'+n:None}) for n in('.L','.R')]
def weights(vs,J,i0=0):
 "up to three bones per vertex, by distance to the bones. Whatever was built inside a tag follows one bone only"
 fixed={}
 for a,b,n in TAGS:
  for i in range(a,b):fixed[i-i0]=n
 segs=[(n,J[n],J[SEG[n]] if SEG[n] else J[n]+(J[n]-J[PARENT[n]])*.5) for n in ORDER if not n.startswith(('jaw','whisker'))];h=J['head'].z;out=[]
 for i,p in enumerate(vs):
  if i in fixed:out.append([(fixed[i],1.)]);continue
  D_=[]
  for n,a,b in segs:
   if n[-2:]=='.L' and p.x<-.02*h or n[-2:]=='.R' and p.x>.02*h:continue
   d=b-a;t=max(0,min(1,(p-a).dot(d)/max(d.length_squared,1e-9)));q=(p-a-d*t).length
   if n.startswith('thigh') and p.z>a.z+.03*h:q*=2.2
   if n.startswith('upperarm') and abs(p.x)<abs(a.x)*.72:q*=2.0
   D_.append((q/h+.012,n))
  D_.sort();D_=D_[:3];w=[(D_[0][0]/q)**4 for q,_ in D_];s=sum(w);out.append([(n,x/s) for (q,n),x in zip(D_,w) if x/s>.03])
 k=[sum(x for _,x in o) for o in out];return [[(n,x/z) for n,x in o] for o,z in zip(out,k)]
# 1 double shift: a second slide and three rescue floats on a rack
slide(-1,'LP_Platform','P1_Slide')
def rescuefloat(p,d,L,r):
 p=V(p);d=V(d).normalized();lat(p,d,[(0,r*.35),(L*.06,r*.8),(L*.16,r),(L*.84,r),(L*.94,r*.8),(L,r*.35)],red,14);[ring(p+d*L*t,d,r*.99,r*.13,cream,14,5) for t in(.24,.76)]
RK=V((-3.75,.9,DECK_Z+.2))
for y in(-.95,.95):timber_(RK+V((0,y,-.3)),RK+V((0,y,3.0)),(.22,.22))
for z in(.35,2.6):timber_(RK+V((-.05,-1.25,z)),RK+V((-.05,1.25,z)),(.18,.26),red)
for j in(-1,0,1):rescuefloat(RK+V((-.42,j*.72,.25)),(-.06,0,1),2.9,.31)
done('P1_Rack',RK,'LP_Platform')
# 2 spiky swim cap
e=HEAD+V((0,.10,.55));r=1.42;shell(e,(r,r*1.02,r*.98),yellow,2,89,26,7,thick=.10);ring(e+Z*.05,Z,r*.99,.12,red,28,6);q=random.Random(3)
for k,(el,m) in enumerate(((14,15),(33,13),(52,9),(70,5),(89,1))):
 for j in range(m):a=tau*(j+.5*(k%2))/m;d=V((cos(a)*cos(radians(el)),sin(a)*cos(radians(el)),sin(radians(el))));p=e+d*r*.99;lat(p,d,[(-.04,.23),(.18,.17),(.55,.07),(.78,.012)],yellow if (j+k)%3 else red,8,False)
for s in(1,-1):sticker(e+V((s*.95,-1.13,.33)),V((s*.75,-1,.2)),.62,.62,emblem,True)
done('P2_SwimCap',HP,'LP_Head')
# 3 Muscle Beach: he got ripped
def tankc(p,n):return tank
soft([((0,.25,8.15),(2.15,1.90,1.30)),((0,-.05,9.35),(1.80,1.62,1.25)),((0,.10,11.05),(2.75,1.75,1.20)),((1.05,-.95,11.15),(1.25,.95,.85)),((-1.05,-.95,11.15),(1.25,.95,.85)),((1.9,.25,12.0),(1.2,1.0,.75)),((-1.9,.25,12.0),(1.2,1.0,.75))]+[((sx*.48,-1.52,9.95-.62*k),(.46,.32,.34)) for sx in(1,-1) for k in range(3)],skin,.25,4)
b0=len(G.vs)
def shell_top(z0,z1,k,m):                                    # a tank top two sizes too small, laid onto the chest
 from mathutils.bvhtree import BVHTree
 t=BVHTree.FromPolygons(G.vs,G.fs);R=[];n=40
 for j in range(9):
  v=j/8;r=[]
  for i in range(n):
   a=tau*i/n;d=V((cos(a),sin(a),0));z=z0+(z1-z0)*v+(.28*abs(sin(a))*(v>.8)*0)-(.62*max(0,-sin(a))**3+.35*max(0,sin(a))**3)*(v if v>.6 else 0)*.9;o=V((0,.1,z));h_=t.ray_cast(o+d*6,-d);r.append((h_[0] if h_[0] else o+d*2)+d*.09)
  R.append(r)
 b=len(G.vs);G.vs.extend(sum(R,[]))
 for j in range(8):
  for i in range(n):q=(i+1)%n;u=lambda i_:((i_/n-.75)*2+.5)%2;us=(u(i),u(i+1) if u(i+1)>u(i) else u(i)+2/n);front=us[1]<=1.0001;face([b+j*n+i,b+j*n+q,b+j*n+n+q,b+j*n+n+i],m if front else cream,[(us[0]%1.0001,j/8),(us[1]%1.0001 if front else .9,j/8),(us[1]%1.0001 if front else .9,(j+1)/8),(us[0]%1.0001,(j+1)/8)])
 pipe(R[0],.07,red,6,True);pipe(R[-1],.07,red,6,True)
shell_top(10.15,12.05,1.,tank)
lat((0,.25,7.35),Z,[(0,2.05),(.35,2.28),(.95,2.26),(1.35,2.10)],shorts,30,False);pipe([(2.12*cos(a),.25+2.08*sin(a),8.70) for a in[tau*i/30 for i in range(30)]],.13,cream,7,True)
done('P3_Body',SEAT,'LP_Torso')
BAR=V((0,-1.15,17.35));PSH=V((2.85,.10,11.75))
for s in(1,-1):arm('P3_',s,(s*3.55,-1.10,16.35),(s*8,.4,13.0),(0,-1,.1),None,1.45,False,parent='P3_Body',sh=PSH)
rod(BAR-X*6.2,BAR+X*6.2,.17,steel,14)
for s in(1,-1):
 lifering(BAR+X*s*5.0,X,1.72,.50,30,9);lifering(BAR+X*s*5.75,X,1.25,.36,26,8,teal,cream);rod(BAR+X*s*6.1,BAR+X*s*6.35,.30,gold,14);rod(BAR+X*s*4.35,BAR+X*s*4.5,.32,gold,14)
 for i in range(3):a=tau*i/3+.5;rod(BAR+X*s*5.0,BAR+X*s*5.0+(Y*cos(a)+Z*sin(a))*1.3,.09,steel,6)
done('P3_Barbell',BAR,'P3_Body')
for s in(1,-1):
 for j in range(3):lifering(V((s*2.75,-1.75,DECK_Z+.26+j*.36)),Z,.62-.06*j,.19,20,7,navy if j%2 else red,cream)
 rod((s*2.75,-1.75,DECK_Z),(s*2.75,-1.75,DECK_Z+1.5),.09,steel,8)
done('P3_Gym',(0,0,DECK_Z),'LP_Platform')
# 4 belly flop: a diving board that bends under a very round sea lion
DB=V((3.2,.6,DECK_Z+.35));C=[DB+V((5.3*t,-.55*t,.12*t-1.25*t**2.4)) for t in[i/12 for i in range(13)]];rows=[]
for i,c in enumerate(C):w=(C[min(i+1,12)]-C[max(i-1,0)]).normalized();sd=Z.cross(w).normalized();up=w.cross(sd);rows.append([c+sd*a+up*b for a,b in((-.72,-.07),(.72,-.07),(.72,.07),(-.72,.07))])
join(rows,teal,4,False,colors=lambda i,j:cream if i==2 and j%4==3 else teal);done('P4_Board',DB,'LP_Platform')
for y in(-.75,.75):timber_(DB+V((1.0,y,-.95)),DB+V((.9,y,.0)),(.2,.2))
timber_(DB+V((-.6,0,-.42)),DB+V((1.25,0,-.95)),(.9,.2),red);rod(DB+V((.92,-.95,-.16)),DB+V((.92,.95,-.16)),.17,steel,12)
for y in(-.85,.85):pipe(catmull([DB+V((-.7,y,-.3)),DB+V((-.7,y,1.3)),DB+V((.7,y,1.3)),DB+V((.8,y,-.05))],4),.06,steel,7)
done('P4_Stand',DB,'LP_Platform')
# 5 beach closed: four tall flags, two raised barriers and a sign over the way through
def flag(c,h,name,s,seed):
 rod(c,c+Z*h,.13,cream,9);ball(c+Z*(h+.1),.24,gold,10,6)
 for k in range(4):ring(c+Z*(h*.2*(k+.6)),Z,.135,.05,red,9,4)
 t=c+Z*(h-.15);rows=[];nx,ny=10,5
 for j in range(ny+1):
  v=j/ny;rows.append([t+V((s*(.10+3.5*u_),.42*sin(u_*7+seed+v*.8)*u_**.6+.25*u_,-2.35*v+.10*sin(u_*6+seed)*u_-.25*u_*(1-v)*.6)) for u_ in[i/nx for i in range(nx+1)]])
 f=lambda j,i:cream if j==2 else red
 strip(rows,f,lambda j,i:(i/nx,j/ny));strip([r[::-1] for r in rows],f,lambda j,i:(i/nx,j/ny));done(name,c,'LP_Base')
for k,(sx,sy) in enumerate(((1,-1),(-1,-1),(1,1),(-1,1)),1):flag(V((sx*3.95,-3.05 if sy<0 else 3.55,DECK_Z-2.3)),12.6 if sy<0 else 14.2,'P5_Flag_%d'%k,sx,k*1.7)
for s,n in((1,'L'),(-1,'R')):                                # barrier arms point up, so nobody can drive into them
 a=V((s*3.35,-3.55,3.25));d=V((s*.34,-.10,1)).normalized();box(a,(.62,.5,.95),navy,.05);L=5.6
 for i in range(7):timber_(a+d*L*i/7,a+d*L*(i+1)/7,(.30,.16),red if i%2==0 else cream,.01)
 ball(a+d*(L+.1),.19,beacon,10,6);done('P5_Barrier_'+n,a,'LP_Base')
p=V((0,-3.02,DECK_Z-1.52));box(p,(4.5,.14,1.08),navy,.04)
for d in(F,Y):sticker(p+d*.085,d,4.35,.98,closed)
for x in(-1.9,1.9):pipe([p+V((x,0,.5)),p+V((x,.05,1.2))],.05,steel,5)
done('P5_Sign',p,'LP_Platform')
# 6 the Big Hunk pose: he stands up, and the chair turns into his backpack
for s,n in((1,'L'),(-1,'R')):
 h_=V((s*1.45,.20,8.15));k=V((s*3.72,-.75,5.05));f=V((s*4.05,.35,1.15))
 soft([(h_,h_.lerp(k,.55),1.45,1.38),(h_.lerp(k,.35)+V((s*.1,-.45,.1)),(1.15,1.05,1.15)),(h_.lerp(k,.55),k,1.22,.86),(k,k.lerp(f,.45),.84,.92),(k.lerp(f,.32)+Y*.30,(.78,.80,1.10)),(k.lerp(f,.45),f,.80,.56)],skin,.27,4)
 q=k-h_;cloth_pipe(catmull([h_-q*.02+Z*.25,h_.lerp(k,.25),h_.lerp(k,.50)],4),smooth1([1.52,1.60,1.62],4),shorts,24,.035);ring(h_.lerp(k,.5),q,1.56,.12,cream,24,6)
 for j in range(5):
  b=f+V((s*(j-2)*.18,-.15,-.45));tip=V((s*(4.18+(j-2)*.44),-3.05+.22*abs(j-2),.22));pipe([b,b.lerp(tip,.45)+Z*.22,b.lerp(tip,.85)+Z*.10,tip],[.42,.36,.30,.10],skindark,9,flat=.62,up=Z);ball(b.lerp(tip,.92)+Z*.20,(.10,.11,.07),rub,6,4)
 done('P6_Leg_'+n,h_,'LP_Base')
SHD=V((2.85,.10,11.75))
for s in(1,-1):arm('P6_',s,(s*3.35,-1.0,14.55) if s<0 else (6.35,-1.25,14.75),(-9,.2,12.0) if s<0 else (6.2,.4,9.5),(1,-.2,-.3) if s<0 else (0,-1,0),None if s<0 else 'point',1.45,False,parent='P3_Body',sh=SHD)
whistle('P6_Whistle',gold,1.75)
rows=[]                                                      # cape: his beach towel, blown to the side
for j in range(11):
 t=j/10;rows.append([V((a*(1.9+1.5*t)-1.6*t*t,1.45+1.9*t+.45*sin(a*5+t*3)*t+.25*(1-a*a),12.35-5.0*t+.9*t*t+.22*sin(a*6+1)*t)) for a in[-1+2*i/12 for i in range(13)]])
strip([r[::-1] for r in rows],towel,lambda j,i:(i/12,j/10));strip([[p-V((0,.05,0)) for p in r] for r in rows],towel,lambda j,i:(i/12,j/10));pipe([p-V((0,.02,0)) for p in rows[-1]],.09,cream,5);pipe([rows[0][0],V((-1.0,-1.35,12.15)),V((0,-1.75,11.75)),V((1.0,-1.35,12.15)),rows[0][-1]],.15,towel,7);done('P6_Cape',(0,1.4,12.3),'P3_Body')
# the chair on his back: legs folded up and out, straps over his shoulders
B0=V((0,3.35,9.2));box(B0,(5.9,.34,3.6),red,.06);[box(B0+V((0,.2,z)),(6.1,.18,.44),timber,.03) for z in(-1.2,-.4,.4,1.2)]
j0=len(G.vs);chair_legs()                                    # the same chair, upside down: buckets on top, ladder and all
for q in range(j0,len(G.vs)):v_=G.vs[q];G.vs[q]=V((v_.x*1.12,4.95-v_.y*.52,11.35+(DECK_Z-v_.z)*1.62))
box((0,4.95,11.2),(7.2,3.1,.24),timber,.04);box((0,3.40,11.2),(7.3,.16,.6),red,.04)
for sx in(1,-1):
 pipe(catmull([(sx*1.75,3.3,12.0),(sx*2.0,1.4,12.95),(sx*1.75,-1.35,12.35),(sx*1.95,-1.95,10.9),(sx*2.35,-.9,9.6),(sx*2.3,1.8,9.1),(sx*2.2,3.2,8.6)],4),.24,navy,8,flat=.45,up=X*sx)
done('P6_Backpack',B0,'P3_Body')
