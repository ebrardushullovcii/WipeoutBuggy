# Giant octopus. He came to the beach for a quiet day: deckchair, newspaper, cold drink. The surfers are flies.
# He swats them with giant fly swatters and never once looks up from the paper.
SET=3
from regions3 import R as REG
L0=9.0   # reach of the arm at size 1. The swatter is 2 m in radius, so both grow together with the level
NB=9
def suckers(b,P,rr,up,n0=1,every=1,ws=None):
 for i in range(n0,len(P)-1,every):
  t=(P[i+1]-P[i-1]).normalized();u=(up-t*up.dot(t)).normalized();s=t.cross(u);r=rr[i]
  for sd in(-1,1):
   d=(-u*.86+s*sd*.50).normalized();c=P[i]+d*r*.96
   if ws:b.bone=ws[i]
   b.lathe([(r*.27,-r*.05),(r*.30,r*.07),(r*.17,r*.10),(0,r*.02)],['sucker','sucker','octodk'],8,aim(c,d))
def arm():
 # the origin is where it leaves the octopus, 2.45 m above the ground. Reaches along -Y
 root=empty('OctoArm');Lb=(L0-2.0)/NB*1.075;RL=NB*Lb+2.0;bones={'root':((0,0,0),(0,0,.4),None)}
 for i in range(NB):bones['arm_%d'%(i+1)]=((0,-i*Lb,0),(0,-(i+1)*Lb,0),'root' if i==0 else 'arm_%d'%i)
 bones['swat']=((0,-NB*Lb,0),(0,-RL,0),'arm_%d'%NB);rig=armature('OctoArm_Rig',bones,root);b=B();N=36
 def w(y):
  q=max(0,min(NB-1e-4,-y/Lb-.5+.5));i=int(q);f=q-i;k=smoothstep(.55,1.45,f+.0) if 0 else 0
  # blend a quarter bone around each joint
  e=.28
  if f<e and i>0:t=.5+.5*f/e;return {'arm_%d'%(i+1):t,'arm_%d'%i:1-t}
  if f>1-e and i<NB-1:t=.5+.5*(1-f)/e;return {'arm_%d'%(i+1):t,'arm_%d'%(i+2):1-t}
  return {'arm_%d'%(i+1):1}
 LA=NB*Lb;P=[V((0,.25-(LA+.10)*i/N,0)) for i in range(N+1)];rr=[(.055+.36*smoothstep(0,.24,i/N))*(1-.62*smoothstep(.22,1,i/N)) for i in range(N+1)]
 b.tube(P,[(r,r*.92) for r in rr],'ospots',12,up=Z,ws=[w(p.y) for p in P],uv=lambda u,v:(u,.02+.96*abs((v*4)%2-1)))
 # the texture runs up and down the arm four times, mirrored, so it never jumps
 suckers(b,P,rr,Z,5,2,[w(p.y) for p in P])
 # last turn wraps the handle
 b.bone='swat';H0=V((0,-LA+.55,.0));b.tube([(.21*sin(t*1.0),-LA+.15-.62*t/9.4,.21*cos(t*1.0)) for t in(9.4*i/22 for i in range(23))],[.15-.09*i/22 for i in range(23)],'octo',8,ends=True)
 b.tube([(0,-LA+.55,0),(0,-LA-.35,0),(0,-RL+1.72,0)],[.085,.085,.075],'eqyel',10);b.ball((0,-LA+.55,0),.12,'coral',9,6)
 # the swatter: a round-cornered grid with a flower in the middle, 2 m radius
 c=V((0,-RL,0));Q=[(1.98*copysign(abs(cos(t))**.72,cos(t)),1.86*copysign(abs(sin(t))**.72,sin(t))) for t in(tau*i/32 for i in range(32))]
 b.tube([c+V((x,y,0)) for x,y in Q],.105,'pink',8,up=Z,closed=True)
 inside=lambda x,y:(abs(x)/1.98)**(2/.72)+(abs(y)/1.86)**(2/.72)<1
 for i in range(-5,6):
  a=i*.34;m=0
  while inside(a,m+.02):m+=.02
  b.tube([c+V((a,-m,0)),c+V((a,m,0))],.036,'pink',5,up=Z);m=0
  while inside(m+.02,a):m+=.02
  b.tube([c+V((-m,a,0)),c+V((m,a,0))],.036,'pink',5,up=Z)
 for s in(-1,1):
  with b.on(T((0,-RL,s*.05),(0 if s>0 else 180,0,0))):
   for k in range(5):t=tau*k/5;b.ball((.36*sin(t),.36*cos(t),.0),(.27,.27,.06),'eqyel',9,4)
   b.ball((0,0,.03),(.22,.22,.08),'eqcor',10,5)
 for s in(-1,1):b.tube([(s*.02,-RL+1.80,0),(s*.42,-RL+1.72,0)],.06,'pink',6)
 b.make('OctoArm_Mesh',None,rig=rig,sharp=60);HH=2.45
 def chainpose(path_ang,lift,sw=0,k=1,side=0):
  # path_ang: pitch of every bone about X, positive points it at the ground
  D={'root':I4};p=V((0,0,lift-HH));acc=0
  for i in range(NB):
   A=path_ang[i];R_=Matrix.Rotation(radians(side*sin(pi*(i+.5)/NB)),3,'Z')@Matrix.Rotation(radians(A),3,'X');h=V((0,-i*Lb,0));D['arm_%d'%(i+1)]=Matrix.Translation(p)@R_.to_4x4()@Matrix.Scale(k,4)@Matrix.Translation(-h);p=p+R_@V((0,-Lb*k,0))
  R_=Matrix.Rotation(radians(sw),3,'X');D['swat']=Matrix.Translation(p)@R_.to_4x4()@Matrix.Scale(k,4)@Matrix.Translation(V((0,NB*Lb,0)));return D
 # poses as pitch along the arm; the first bone sits at the octopus, 2.55 m up
 up_=[-62,-64,-52,-34,-12,14,34,46,40];back=[-74,-84,-92,-98,-100,-92,-78,-60,-44];flat=[-26,-14,6,24,36,40,32,18,4];curl=[-40,-70,-105,-140,-175,-205,-235,-262,-285]
 def solve(A,h=HH,target=.17):
  # bend the last pose so the swatter lands flat on the ground, exactly at the reach
  return A
 def mixp(a,b_,t):return [x+(y-x)*t for x,y in zip(a,b_)]
 # hit pose: a smooth bow from the car to a point just above the ground at L0-2
 def bow():
  best=None
  for s0 in range(-70,10,2):
   for s1 in range(0,90,2):
    A=[s0+(s1-s0)*(i/(NB-1))**.9 for i in range(NB)];y=sum(cos(radians(a)) for a in A)*Lb;z=HH-sum(sin(radians(a)) for a in A)*Lb;e=abs(z-.16)+abs(y-(L0-2.0))*.35+abs(s1-34)*.004
    if best is None or e<best[0]:best=(e,A,y,z)
  return best
 e_,hit_,yy,zz=bow();K2=(L0-2.0)/yy if yy>.1 else 1;print('RESULT arm hit',round(e_,3),[round(a) for a in hit_],'y',round(yy,2),'z',round(zz,3))
 def slap(f):
  # comes out of the chair, winds up, SWAT on frame 13, stays a beat, peels off, goes home
  t=f-1;w1=smoothstep(0,5,t);w2=smoothstep(4,8,t);w3=ease([(0,0),(8,0),(12,1),(29,1)],t);w3=0 if t<8 else ((t-8)/4)**2 if t<12 else 1;w4=smoothstep(17,22,t);w5=smoothstep(21,28,t)
  A=mixp(curl,up_,w1);A=mixp(A,back,w2);A=mixp(A,hit_,w3);A=mixp(A,up_,w4);A=mixp(A,curl,w5);k=ease([(0,.05),(5,.85),(8,1),(21,1),(28,.05),(29,.05)],t)
  sw=A[-1] if t<8 else A[-1]+(-52)*(1-w3)+0
  if 8<=t<=17:sw=(A[-1]-60)*(1-w3)+0*w3
  elif 17<t<22:sw=mixp([0],[A[-1]-30],smoothstep(17,20,t))[0]
  elif t<8:sw=A[-1]-60*w2
  else:sw=A[-1]-30*(1-w5)
  q=.05*sin((t-12)*2.2)*max(0,1-(t-12)/5) if 12<=t<17 else 0
  D=chainpose(A,HH+q,sw,k,side=10*sin(t*.35)*(1-w3)*(w1));return D
 def idle_(f):
  # hovering over the crowd, choosing
  a=tau*(f-1)/48;A=[x+6*sin(a-i*.5) for i,x in enumerate(up_)];return chainpose(A,HH,A[-1]-40+8*sin(a-3),1,side=14*sin(a))
 absclip(rig,'Arm_Hover',49,idle_);absclip(rig,'Arm_Swat',30,slap);e=empty('Swat_Spot',root,(0,-L0,-2.40),size=2,kind='CIRCLE');return root
def octo():
 cb=empty('Octopus');cb['socket']='flat';b=B()
 b.box((.56,.60,.030),'navy',.010,T((0,0,.015)));[b.ball((x,y,.031),.018,'gold',6,3) for x in(-.24,.24) for y in(-.26,.26)]
 # deckchair, foot towards -Y, back towards +Y
 for s in(-1,1):
  b.tube([(s*.235,-.24,.03),(s*.235,.10,.30),(s*.235,.31,.60)],.018,'bamboo',7);b.tube([(s*.255,.24,.03),(s*.255,-.02,.19),(s*.255,-.27,.235)],.018,'bamboo',7);b.lathe([(.022,-.01),(.022,.012)],'gold',8,aim((s*.268,.045,.185),(s,0,0)))
 for y,z in((-.24,.045),(.24,.045),(-.27,.235),(.31,.60)):b.tube([(-.265,y,z),(.265,y,z)],.018,'bamboo',7)
 S_=catmull([(0,-.27,.235),(0,-.12,.135),(0,.05,.155),(0,.18,.34),(0,.31,.60)],4);v0,f0=len(b.v),len(b.f);n=len(S_);G=[[b.vt((x,p.y,p.z)) for x in(-.215,-.07,.07,.215)] for p in S_]
 for i in range(n-1):
  for j in range(3):
   uv=[(j/3,i/(n-1)),((j+1)/3,i/(n-1)),((j+1)/3,(i+1)/(n-1)),(j/3,(i+1)/(n-1))];q=[G[i][j],G[i][j+1],G[i+1][j+1],G[i+1][j]];b.fc(q,'canvas',uv)
 b.close(v0,f0,V((0,-.5,1)));v0,f0=len(b.v),len(b.f);G=[[b.vt((x,p.y+.006,p.z-.012)) for x in(-.215,-.07,.07,.215)] for p in S_]
 for i in range(n-1):
  for j in range(3):b.fc([G[i][j],G[i+1][j],G[i+1][j+1],G[i][j+1]],'canvas',[(j/3,i/(n-1)),(j/3,(i+1)/(n-1)),((j+1)/3,(i+1)/(n-1)),((j+1)/3,i/(n-1))])
 b.close(v0,f0,V((0,.5,-1)));b.make('Octopus_Chair',cb)
 bones={'root':((0,0,0),(0,0,.1),None),'body':((0,.03,.22),(0,.10,.45),'root'),'head':((0,.13,.42),(0,.22,.72),'body'),'brow.L':((.05,-.03,.56),(.12,-.03,.56),'head'),'brow.R':((-.05,-.03,.56),(-.12,-.03,.56),'head'),'paper':((0,-.15,.36),(0,-.15,.56),'root'),'arm.L':((.12,.0,.28),(.20,-.12,.34),'root'),'arm.R':((-.12,.0,.28),(-.20,-.12,.34),'root'),'drink':((-.16,.02,.24),(-.33,-.05,.30),'root'),'foot':((.08,-.14,.20),(.10,-.30,.24),'root')}
 rig=armature('Octopus_Rig',bones,cb);b=B();b.bone='body'
 b.ball((0,.055,.27),(.165,.155,.145),'octo',14,8);b.bone='head'
 AX=V((0,.36,1)).normalized();O=V((0,.12,.42));M=aim(O,AX,up=Y)
 # big soft bag of a head, leaning back into the chair
 with b.on(M):b.loft([((0,0,z),X*r,Y*r2) for z,r,r2 in((-.09,0,0),(-.075,.115,.11),(.0,.160,.150),(.09,.172,.165),(.20,.205,.195),(.31,.205,.195),(.40,.155,.150),(.455,.075,.075),(.470,0,0))],'ospots',18,uv=lambda u,v:(.31+.38*abs(2*u-1),v),phase=9)
 fc=lambda x,u,z:M@V((x,u,z))
 for s in(-1,1):
  c=M@V((s*.082,-.150,.075)) if 0 else V((s*.082,-.045,.515));d=V((s*.22,-1,-.10)).normalized();b.eye(c,(.066,.074),d,look=(0,-.30),art='eye',n=16,flat=.6,rim='octodk')
  # half shut and reading: a lid over the top half, glasses over that
  b.ball(c+d*.004+Z*.004,(.072,.052,.078),'octo',12,7,z0=.60)
  b.ring((0,0,0),(.072,.068),.009,'eqyel',18,5,M=aim(c+V((s*.004,-.046,-.022)),d))
  b.tube([(s*.150,-.082,.500),(s*.175,.02,.51),(s*.178,.10,.52)],.008,'eqyel',5)
 b.tube([(-.018,-.100,.500),(0,-.106,.508),(.018,-.100,.500)],.008,'eqyel',5,sm=2)
 for s in(-1,1):b.bone='brow.L' if s>0 else 'brow.R';b.tube([(s*.026,-.075,.602),(s*.085,-.078,.618),(s*.146,-.040,.602)],[(.010,.013),(.015,.018),(.006,.006)],'octodk',7,sm=2,ends=True)
 b.bone='head';b.tube([(-.035,-.075,.405),(0,-.088,.398),(.035,-.075,.405)],.010,'maroon',6,sm=2,ends=True)
 # sun hat, a knotted handkerchief
 H=M@V((0,-.02,.40));b.on(aim(H,AX,up=Y));b.ball((0,0,-.05),(.175,.170,.125),'towel',14,8,z0=.52,uv=lambda u,v:(u,v));[b.ball((.165*cos(t),.160*sin(t),-.040),(.030,.030,.026),'towel',7,5) for t in(.8,2.35,3.9,5.5)];[b.tube([(.165*cos(t),.160*sin(t),-.04),(.215*cos(t),.21*sin(t),-.030+.02*sin(3*t))],[.012,.022],'cream',5) for t in(.8,2.35,3.9,5.5)];b.M=b.stack.pop()
 # the paper, held open. Front page towards -Y, so the crowd can read it
 b.bone='paper';pc=V((0,-.215,.358))
 for s in(-1,1):
  fr=Matrix.Translation(pc)@Matrix.Rotation(radians(-12),4,'X')@Matrix.Rotation(radians(s*-11),4,'Z')
  with b.on(fr):
   x0,x1=(0,.175) if s>0 else (-.175,0);b.prism([(x0,-.125),(x1,-.125),(x1,.125),(x0,.125)],.007,'news','cream',.001,FRONT(),art=('news',-.175,-.125,.175,.125))
 for s,n in((1,'arm.L'),(-1,'arm.R')):
  b.bone=n;P=catmull([(s*.10,.02,.26),(s*.20,-.02,.23),(s*.255,-.12,.27),(s*.215,-.21,.32),(s*.155,-.232,.36)],3);rr=[.050-.028*i/(len(P)-1) for i in range(len(P))];b.tube(P,rr,'octo',9,ends=True);suckers(b,P,rr,V((-s,0,.3)),2,3)
 # one arm with the drink, one leg crossed over, tips tapping
 b.bone='drink';P=catmull([(-.10,.06,.22),(-.24,.10,.20),(-.335,.03,.25),(-.355,-.045,.33),(-.33,-.09,.36)],3);rr=[.048-.028*i/(len(P)-1) for i in range(len(P))];b.tube(P,rr,'octo',9,ends=True)
 with b.at((-.352,-.10,.345),(8,-8,0)):
  b.lathe([(.030,-.02),(.045,.0),(.052,.10),(.046,.102),(.040,.09),(0,.088)],['eqcor','eqyel','cream','eqyel','eqyel'],14);b.tube([(.01,0,.06),(.03,.0,.17),(.055,0,.20)],.006,'pink',5);b.lathe([(.075,.130),(.004,.165)],'aqua',9,T((-.02,-.01,0),(0,-14,0)));b.tube([(-.02,-.01,.06),(-.05,-.01,.17)],.004,'bamboo',5)
 b.bone='foot';P=catmull([(.07,-.06,.20),(.10,-.20,.27),(.07,-.31,.29),(.02,-.375,.26),(.0,-.385,.20)],3);rr=[.056-.036*i/(len(P)-1) for i in range(len(P))];b.tube(P,rr,'octo',9,ends=True);b.bone='body';P=catmull([(-.07,-.06,.20),(-.10,-.20,.23),(-.13,-.32,.20),(-.12,-.36,.10)],3);rr=[.056-.036*i/(len(P)-1) for i in range(len(P))];b.tube(P,rr,'octo',9,ends=True)
 # four sleeves where the long arms come from
 for i,(x,y) in enumerate(((.17,.14),(-.17,.16),(.15,.02),(-.15,.04))):b.ball((x,y,.215),(.062,.062,.052),'octodk',9,6)
 b.make('Octopus_Mesh',None,rig=rig,sharp=60);empty('Arm_Spot',cb,(0,.08,.25),size=.2)
 def read(f):
  # reads, sighs, turns nothing. One brow
  a=tau*(f-1)/72;D={};br=.5-.5*cos(2*a);D['body']=about((0,.05,.15),k=1+.012*br);D['head']=D['body']@about((0,.12,.40),E3(3+1.5*sin(a),0,7*sin(a)))
  D['brow.L']=D['head']@Matrix.Translation(Z*.022*max(0,sin(a*2-1))**3);D['brow.R']=D['head']@Matrix.Translation(Z*.004*sin(a))
  D['paper']=about((0,-.205,.25),E3(2*sin(a),0,2.5*sin(a+1)));D['arm.L']=about((.10,.02,.26),E3(1.5*sin(a),0,1.5*sin(a+1)));D['arm.R']=about((-.10,.02,.26),E3(1.5*sin(a),0,1.5*sin(a+1)))
  D['drink']=about((-.10,.06,.22),E3(0,3*sin(a),0));D['foot']=about((.07,-.06,.20),E3(9*max(0,sin(6*a)),0,4*sin(a)));return D
 def swat(f):
  # the chair jolts, the paper shakes, his eyes stay on the sports page
  t=f-1;D=read(1);j=ease([(0,0),(8,.6),(12,-1),(15,.4),(19,0),(29,0)],t);sh=sin(t*2.4)*max(0,1-abs(t-14)/6)
  B_=about((0,.05,.10),E3(-5*j,2*sh,0),Z*.018*max(0,j));
  for n in('body','head','brow.L','brow.R','arm.L','arm.R','paper','drink','foot'):D[n]=B_@D[n]
  D['paper']=D['paper']@about((0,-.205,.25),E3(3*sh,0,3*sh));D['brow.R']=D['brow.R']@Matrix.Translation(Z*.030*smoothstep(3,8,t)*(1-smoothstep(20,28,t)));D['drink']=D['drink']@about((-.35,-.10,.36),E3(0,14*sh,0));return D
 absclip(rig,'Octopus_Swat',30,swat);absclip(rig,'Octopus_Read',73,read);return cb
def icon_scene():
 # him, the paper, and one swatter that means business
 r=bpy.data.objects['Octopus'];play('Octopus_Read');bpy.context.scene.frame_set(8);r.rotation_euler.z=radians(14);P_=bpy.data.objects['Octopus_Rig'].pose.bones;P_['head'].scale=(1.5,)*3;P_['head'].location.z+=0;P_['drink'].scale=(.01,)*3;P_['paper'].scale=(1.12,)*3;P_['paper'].location=P_['paper'].bone.matrix_local.to_3x3().transposed()@V((0,-.10,-.02));bpy.data.objects['Octopus_Chair'].hide_render=True;b=B();b.tube([(.10,.12,.30),(.30,.16,.34),(.44,.14,.40),(.36,.10,.60)],[.09,.08,.07,.05],'octo',10,sm=4,ends=True)
 with b.at((.44,.10,.96),(8,18,0),.175):
  b.tube([(0,0,-3.0),(0,0,-1.7)],.17,'eqyel',9,ends=True);b.tube([(1.98*copysign(abs(cos(t))**.72,cos(t)),0,1.86*copysign(abs(sin(t))**.72,sin(t))) for t in(tau*i/28 for i in range(28))],.20,'pink',8,up=Y,closed=True)
  for i in range(-2,3):b.tube([(i*.66,0,-1.72),(i*.66,0,1.72)],.095,'pink',6);b.tube([(-1.8,0,i*.62),(1.8,0,i*.62)],.095,'pink',6)
 b.prism([(.33*copysign(abs(cos(t))**.72,cos(t)),.31*copysign(abs(sin(t))**.72,sin(t))) for t in(tau*i/28 for i in range(28))],.01,'maroon','maroon',0,T((.44,.17,.96),(8,18,0))@FRONT())
 g=b.make('icon swatter');show([r,g]);bpy.data.objects['Octopus_Chair'].hide_render=True;return [o for o in r.children_recursive if o.type=='MESH' and not o.hide_render]+[g],0,12
SPOTS={'Octopus':[((0,.35,2.18),180,'Roof, middle'),((0,-1.02,1.045),180,'Hood, middle'),((.33,-.06,.96),0,'Passenger seat')]}
INSPECT={'OctoArm':(3,0,0)}
FILE='giant-octopus';LOOPS=('Arm_Hover','Octopus_Read');LIMIT={'OctoArm_Mesh':7500,'Octopus_Mesh':7000}
def build():
 collection('Giant octopus');return [octo(),arm()]
