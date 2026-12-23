"""Beach patrol: his body, the slides and the ground in front. Runs inside build.py after whistler.py."""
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
e=HEAD+V((0,.14,.42));r=1.36;shell(e,(r,r*1.02,r*.98),yellow,10,89,26,7,thick=.10);ring(e+Z*.24,Z,r*.985,.12,red,28,6);q=random.Random(3)
for k,(el,m) in enumerate(((22,14),(40,12),(57,8),(74,4),(89,1))):
 for j in range(m):a=tau*(j+.5*(k%2))/m;d=V((cos(a)*cos(radians(el)),sin(a)*cos(radians(el)),sin(radians(el))));p=e+d*r*.99;lat(p,d,[(-.04,.23),(.18,.17),(.55,.07),(.78,.012)],yellow if (j+k)%3 else red,8,False)
for s in(1,-1):p=e+V((s*.74,-.94,.62));sticker(p*1.0+(p-e)*.02,(p-e),.58,.58,emblem,True)
done('P2_SwimCap',HP,'LP_Head')
# 3 Muscle Beach: he thinks he got ripped. The muscles are water wings, the belly hangs out of a tank top two sizes too small
BELLY=[(z,rx*(1+.05*exp(-((z-8.7)/.9)**2)),ry*(1+.09*exp(-((z-8.7)/.9)**2)),cy-.16*exp(-((z-8.7)/.9)**2)) for z,rx,ry,cy in rings(DROP) if z<=11.05]
def bare(name,parent,lo):
 blubber(BELLY,lambda z0,z1:(shorts,.99-(z0-6.9)/(lo-6.9)*0-(lo-z0)/(lo-6.9)*.9,.99-(lo-z1)/(lo-6.9)*.9) if z1<=lo+.02 else (skin,(z0-6.9)/6.8,(z1-6.9)/6.8),lambda z,a:rollfold(z,a,((8.30,.045),(9.9,.05))))
 r=min(BELLY,key=lambda q:abs(q[0]-lo));f=lambda a:rollfold(lo,a,((8.30,.045),));pipe([(r[1]*1.015*f(a)*sin(a),r[3]-r[2]*1.015*f(a)*cos(a),lo-.10*cos(a)) for a in[tau*i/36 for i in range(36)]],.13,cream,6,True)
 ball(onto([V((0,-4,8.95))],-.02)[0],(.17,.10,.20),mouth,10,6);R=[];n=44
 for k in range(8):                                          # the tank top
  t=k/7;r_=[]
  for i in range(n):
   a=tau*i/n;dip=.55*exp(-((min(a,tau-a))/.55)**2)+.45*exp(-((a-pi)/.55)**2)+.75*exp(-((abs(abs(a-pi)-pi/2))/.40)**2)*1.0;z=10.05+(1.75-dip)*t;r_.append(girth(z,a,.10,big=1.0,smooth=True))
  R.append(r_)
 b=len(G.vs);G.vs.extend(sum(R,[]))
 for k in range(7):
  for i in range(n):q=(i+1)%n;x0,x1=((i/n+.25)%1)*2,((i/n+.25)%1)*2+2/n;fr=x1<=1.001;face([b+k*n+i,b+k*n+q,b+k*n+n+q,b+k*n+n+i],tank if fr else cream,[(min(1,x0) if fr else .3,k/7),(min(1,x1) if fr else .4,k/7),(min(1,x1) if fr else .4,(k+1)/7),(min(1,x0) if fr else .3,(k+1)/7)])
 pipe(R[0],.075,red,6,True);pipe(R[-1],.075,red,6,True)
 for s in(1,-1):                                             # shoulder straps, stretched to the limit
  S_=[girth(z,s*a,.10) for z,a in((11.55,.72),(12.05,.85),(12.45,1.15),(12.55,1.6),(12.35,2.05),(11.9,2.35),(11.4,2.45))];pipe(catmull(S_,3),.20,cream,6,flat=.4,up=F)
 done(name,SEAT,parent)
bare('P3_Body','LP_Torso',7.95)
def wings_(S,E,k):
 "inflatable water wings on the upper arm: his biceps"
 u=(E-S).normalized()
 for t,m,r in((.18,orange,1.0),(.62,yellow,.98)):c=S.lerp(E,t)+u*.35;lat(c-u*.42*k,u,[(0,.72*k*r),(.08*k,1.02*k*r),(.42*k,1.24*k*r),(.76*k,1.02*k*r),(.84*k,.72*k*r)],m,20,False,colors=(lambda i,j:m if i%5 else cream))
 c=S.lerp(E,.4)+u*.35;d=(c-V((0,c.y,c.z))).normalized();rod(c+F*1.12*k,c+F*1.32*k,.09,red,8)
def muscle_arm(pre,s,target,pole,flat,k,W=1.0):
 "an arm with water wings, for the tiers where he thinks he is strong"
 n='L' if s>0 else 'R';S=mx(SH,s);E=ik(S,V(target),UP*k,LOW*k,pole);wings_(S,E,1.);arm(pre,s,target,pole,flat,k,W=W)
BAR=V((0,-1.25,16.95))
for s in(1,-1):muscle_arm('P3_',s,(s*3.70,-1.05,16.0),(s*7.5,-.6,12.6),(0,-1,.05),1.46,.80)
rod(BAR-X*6.4,BAR+X*6.4,.17,steel,14)
for s in(1,-1):
 lifering(BAR+X*s*5.2,X,1.72,.50,30,9);lifering(BAR+X*s*5.95,X,1.25,.36,26,8,teal,cream);rod(BAR+X*s*6.3,BAR+X*s*6.55,.30,gold,14);rod(BAR+X*s*4.55,BAR+X*s*4.7,.32,gold,14)
 for i in range(3):a=tau*i/3+.5;rod(BAR+X*s*5.2,BAR+X*s*5.2+(Y*cos(a)+Z*sin(a))*1.3,.09,steel,6)
done('P3_Barbell',BAR,'LP_Torso')
for s in(1,-1):
 for j in range(3):lifering(V((s*2.85,-1.95,DECK_Z+.26+j*.36)),Z,.62-.06*j,.19,20,7,navy if j%2 else red,cream)
 rod((s*2.85,-1.95,DECK_Z),(s*2.85,-1.95,DECK_Z+1.5),.09,steel,8)
done('P3_Gym',(0,0,DECK_Z),'LP_Platform')
# 4 belly flop: a diving board that bends under a very round sea lion
DB=V((3.2,.6,DECK_Z+.35));C=[DB+V((5.3*t,-.55*t,.12*t-1.75*t**2.3)) for t in[i/12 for i in range(13)]];rows=[]
for i,c in enumerate(C):w=(C[min(i+1,12)]-C[max(i-1,0)]).normalized();sd=Z.cross(w).normalized();up=w.cross(sd);rows.append([c+sd*a+up*b for a,b in((-.72,-.07),(.72,-.07),(.72,.07),(-.72,.07))])
join(rows,teal,4,False,colors=lambda i,j:cream if i==2 and j%4==3 else teal);e_=C[10]+Z*.05;C_TIP=C[12];posed('round',e_,82,clip=None,pose_={'upperarm.L':(-20,-62,0),'upperarm.R':(-20,62,0),'chest':(-6,0,0),'head':(-6,0,-30)},k=2.1,fine=.55)
done('P4_Board',DB,'LP_Platform')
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
# 6 the Big Hunk: he stands up on his tail flippers like a trained seal, with the chair on his back
bare('P6_Body','LP_Torso',7.95)
# the splits, like a gymnast: one broad tail flipper on each side of the way through, flat side to the front
for s in(1,-1):
 T_=catmull([(s*.6,.10,7.25),(s*2.2,.10,6.95),(s*3.75,.08,5.85),(s*4.75,.0,4.25),(s*5.35,-.10,2.60),(s*5.85,-.20,1.15),(s*6.30,-.30,.16)],5);k_=len(T_);A_=smooth1([1.05,1.12,1.0,.96,1.22,1.85,2.35],5);B2=smooth1([1.55,1.45,1.05,.72,.50,.36,.20],5);n_=30;R=[]
 for i,c in enumerate(T_):
  w=(T_[min(i+1,k_-1)]-T_[max(i-1,0)]).normalized();u=w.cross(Y).normalized();t=i/(k_-1);g_=max(0,(t-.45)/.55);r_=[]
  for m in range(n_):
   x=cos(tau*m/n_);y=sin(tau*m/n_);web=abs(cos(x*pi*2.5));f=1-.09*exp(-(((i%4)-1.5)/.6)**2)*(t<.62)*(t>.2);r_.append(c+u*A_[i]*x*f+Y*B2[i]*y*f*(1-.55*web*g_)+w*(.62*web**.8-.36*x*x)*g_**2*1.1)
  R.append(r_)
 for r_ in R:
  for m in range(n_):r_[m].z=max(r_[m].z,.03)
 join(R[::-1] if s>0 else [r_[::-1] for r_ in R[::-1]],skin,n_,colors=lambda i,j:red if k_-2-j<9 else skindark if k_-2-j>21 else skin)
 pipe([c+(c-T_[9]).normalized()*.05 for c in R[9]],.13,cream,6,True)
 for q_ in range(5):x=(q_-2)/2.6;c=T_[-3]+(T_[-3]-T_[-4]).normalized().cross(Y).normalized()*A_[-3]*x;ball(c+F*(B2[-3]*.8+.10)+Z*(.18-.25*abs(x)),(.12,.10,.12),rub,6,4)
soft([((0,.12,7.12),(2.9,1.75,.92)),((0,.05,7.55),(2.6,2.2,.7))],red,.26,4)                                     # the shorts, stretched to the limit
for x in(-1.3,-.65,0,.65,1.3):pipe(onto(catmull([V((x*.6,-3,7.5)),V((x*1.1,-2.4,6.6)),V((x*1.5,-.4,5.9))],3),.0),.035,reddark,4)
done('P6_Tail',(0,.10,7.4),'LP_Base')
muscle_arm('P6_',-1,(-4.55,-1.35,14.6),(-7,-1.2,10.2),(.4,-1,0),1.18,.95)
muscle_arm('P6_',1,(5.75,-1.75,14.0),(5.6,-1.0,9.0),(-.2,-1,.3),1.25,.95)
whistle('P6_Whistle',gold,1.8)
rows=[]                                                      # cape: his beach towel, blown to the side
for j in range(11):
 t=j/10;rows.append([V((a*(2.1+1.7*t)-2.2*t*t,2.15+1.6*t+.45*sin(a*5+t*3)*t+.25*(1-a*a),12.45-5.0*t+.9*t*t+.22*sin(a*6+1)*t)) for a in[-1+2*i/12 for i in range(13)]])
strip([r[::-1] for r in rows],towel,lambda j,i:(i/12,j/10));strip([[p-V((0,.05,0)) for p in r] for r in rows],towel,lambda j,i:(i/12,j/10));pipe([p-V((0,.02,0)) for p in rows[-1]],.09,cream,5);pipe(catmull([rows[0][0]]+[girth(12.35-.35*cos(a),a,.10) for a in(-1.7,-1.1,-.5,0,.5,1.1,1.7)]+[rows[0][-1]],3),.16,towel,7);done('P6_Cape',(0,1.4,12.3),'P6_Body')
# the chair on his back: legs folded up and out, straps over his shoulders
B0=V((0,3.35,9.2));box(B0,(5.9,.34,3.6),red,.06);[box(B0+V((0,.2,z)),(6.1,.18,.44),timber,.03) for z in(-1.2,-.4,.4,1.2)]
j0=len(G.vs);chair_legs()                                    # the same chair, upside down: buckets on top, ladder and all
for q in range(j0,len(G.vs)):v_=G.vs[q];G.vs[q]=V((v_.x*1.12,4.95-v_.y*.52,11.35+(DECK_Z-v_.z)*1.62))
box((0,4.95,11.2),(7.2,3.1,.24),timber,.04);box((0,3.40,11.2),(7.3,.16,.6),red,.04)
for sx in(1,-1):pipe(catmull([V((sx*1.6,3.3,12.4))]+[girth(z,sx*a,.13) for z,a in((12.75,2.5),(12.95,1.9),(12.75,1.25),(12.2,.80),(11.3,.66),(10.3,.78),(9.5,1.15),(9.1,1.75),(8.9,2.35))]+[V((sx*2.2,3.3,8.6))],3),.24,navy,7,flat=.45,up=X*sx)
done('P6_Backpack',B0,'LP_Torso')
