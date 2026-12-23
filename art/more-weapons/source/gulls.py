# Seagull swarm. Everybody knows seagulls only want your fries. So the car throws fries at surfers.
# These are the greedy ones: round as dumplings, a checkered napkin round the neck, ketchup on the beak, red bands on the wings.
SET=4
from regions4 import R as REG
def gull(name,root,star=False):
 # faces -Y, the origin is the middle of the body
 bones={'root':((0,0,0),(0,0,.25),None),'body':((0,.05,0),(0,-.15,0),'root'),'head':((0,-.24,.20),(0,-.40,.40),'body'),'jaw':((0,-.52,.27),(0,-.80,.22),'head'),'wing1.L':((.26,-.06,.12),(.70,-.06,.16),'body'),'wing1.R':((-.26,-.06,.12),(-.70,-.06,.16),'body'),'wing2.L':((.70,-.06,.16),(1.22,-.02,.16),'wing1.L'),'wing2.R':((-.70,-.06,.16),(-1.22,-.02,.16),'wing1.R'),'tail':((0,.36,.06),(0,.62,.10),'body'),'feet':((0,.08,-.30),(0,.10,-.46),'body'),'bib':((0,-.26,.02),(0,-.34,-.24),'body'),'knot':((0,-.02,.30),(0,.22,.34),'body')}
 rig=armature(name+'_Rig',bones,root);b=B();b.bone='body'
 b.loft([((0,y,z),X*a,Z*h) for y,z,a,h in((.50,.07,0,0),(.46,.07,.10,.07),(.34,.05,.24,.20),(.16,.01,.355,.315),(-.04,-.01,.390,.350),(-.22,.02,.340,.315),(-.34,.10,.215,.215),(-.40,.13,0,0))],lambda i,j:'gullgrey' if j in(6,7,8,9) and i<4 else 'gull',16)
 b.bone='head';hc=V((0,-.36,.34));b.ball(hc,(.235,.230,.215),'gull',18,11);b.tube([(0,-.18,.12),(0,-.32,.26)],[.24,.21],'gull',12)
 for s in(-1,1):
  c=hc+V((s*.098,-.150,.075));d=V((s*.36,-1,.10)).normalized();b.eye(c,(.105,.118),d,look=(-.18*s,-.06),art='eyemad',n=16,flat=.62,rim='gullgrey');b.tube([(s*.020,-.590,.545),(s*.095,-.602,.595),(s*.200,-.520,.625)],[(.013,.018),(.022,.028),(.008,.008)],'navy',7,sm=2,ends=True)
 # a tuft that never lies down
 for x,l in((-.035,.12),(.0,.17),(.035,.13)):b.tube([(x,-.36,.53),(x*2,-.35,.53+l*.6),(x*3.6,-.31,.53+l)],[.030,.022,.002],'gull',6,sm=1)
 # beak wide open, hooked, with ketchup. Tongue out
 b.tube([(0,-.52,.325),(0,-.66,.345),(0,-.80,.320),(0,-.865,.250)],[(.105,.055),(.090,.052),(.058,.044),(.012,.014)],'beak',12,up=Z,sm=2);b.tube([(0,-.752,.352),(0,-.822,.318),(0,-.873,.243)],[(.050,.026),(.050,.036),(.018,.018)],'ketchup',9,up=Z,sm=2,ends=True)
 b.bone='jaw';b.tube([(0,-.50,.265),(0,-.62,.215),(0,-.745,.180)],[(.090,.026),(.074,.028),(.022,.014)],'beak',11,up=Z,sm=2);b.tube([(0,-.52,.285),(.01,-.66,.238),(.03,-.76,.225),(.045,-.815,.165)],[(.048,.013),(.050,.015),(.046,.013),(.018,.008)],'tongue',8,up=Z,sm=2,ends=True);b.ball((-.035,-.735,.175),(.034,.030,.022),'ketchup',7,4)
 # napkin: bib in front, knot and two big ends behind, so it shows from above
 b.bone='body';b.tube([(.262*sin(tau*i/20),-.215-.075*cos(tau*i/20),.165-.115*cos(tau*i/20)) for i in range(20)],(.050,.038),'red',7,up=Y,closed=True)
 b.bone='bib'
 def cloth(P,sw,uv,t=.018):
  # little sheet with two sides
  v0,f0=len(b.v),len(b.f);G=[[b.vt(p) for p in r] for r in P];m,n=len(P)-1,len(P[0])-1
  nr=[(P[-1][n//2]-P[0][n//2]).cross(P[0][-1]-P[0][0]).normalized() for _ in(0,)][0];K=[[b.vt(p+nr*t) for p in r] for r in P]
  for j in range(m):
   for i in range(n):
    q=[G[j][i],G[j][i+1],G[j+1][i+1],G[j+1][i]];w=[(i/n,j/m),((i+1)/n,j/m),((i+1)/n,(j+1)/m),(i/n,(j+1)/m)];w=[uv(*x) for x in w];b.fc(q,sw,w);q=[K[j][i],K[j+1][i],K[j+1][i+1],K[j][i+1]];b.fc(q,sw,[w[0],w[3],w[2],w[1]])
  E_=[(j,0) for j in range(m+1)]+[(m,i) for i in range(1,n+1)]+[(j,n) for j in range(m-1,-1,-1)]
  for (a,c),(e,g) in zip(E_,E_[1:]):b.fc([G[a][c],G[e][g],K[e][g],K[a][c]],'red',None)
  b.close(v0,f0)
 cloth([[V((.27*(1-j/5)**.75*(i/3-1),-.300-.085*sin(pi*min(1,j/5+.18))*(1-.35*abs(i/3-1)),.085-.34*j/5)) for i in range(7)] for j in range(6)],'checks',lambda u,v:(.02+.96*u,.98-.96*v))
 b.bone='knot';b.ball((0,-.055,.305),(.070,.060,.055),'red',9,6)
 for s in(-1,1):cloth([[V((s*(.03+.085*j+(.03+.034*j)*(i/2-1)),-.03+.105*j+.02*(i/2-1),.325+.045*sin(j*1.3)-.012*j)) for i in range(5)] for j in range(5)],'checks',lambda u,v:(.05+.5*u,.05+.9*v))
 # wings: art on both sides, red band and navy tips, short and overworked
 for s,a,c in((1,'wing1.L','wing2.L'),(-1,'wing1.R','wing2.R')):
  OUT=[(.20,-.27),(.48,-.30),(.76,-.29),(1.02,-.23),(1.24,-.10),(1.30,-.02),(1.18,-.01),(1.24,.09),(1.09,.08),(1.12,.18),(.96,.15),(.90,.24),(.74,.20),(.50,.25),(.22,.21)];k=len(b.v);b.bone=a
  b.prism([(s*x,y) for x,y in OUT],.050,'wing','gullgrey',.012,T((0,0,.135)),art=('wing',.18,-.32,1.32,.26) if s>0 else ('wing',-.18,-.32,-1.32,.26))
  for i in range(k,len(b.v)):t=smoothstep(.56,.84,abs(b.v[i].x));b.w[i]={a:1-t,c:t} if 0<t<1 else {(c if t>=1 else a):1};b.v[i].z+=.05*smoothstep(.2,.7,abs(b.v[i].x))
  b.bone=a;b.tube([(s*.22,-.08,.10),(s*.40,-.12,.15),(s*.62,-.13,.185)],[(.11,.085),(.085,.06),(.03,.02)],'gull',9,up=Y,sm=2)
 b.bone='tail';[b.prism([(x-.05,0),(x+.05,0),(x*2.0+.06,.27),(x*2.0-.06,.27)],.028,'gull','gullgrey',.008,T((0,.40,.075+.008*abs(i)),(8,0,0))) for i,x in((-1,-.075),(0,0),(1,.075))]
 b.bone='feet'
 for s in(-1,1):b.tube([(s*.12,.04,-.29),(s*.125,.10,-.40),(s*.125,.05,-.46)],.022,'beak',6,sm=1);b.prism([(0,.03),(-.075,-.13),(-.03,-.115),(0,-.15),(.03,-.115),(.075,-.13)],.022,'beak','beak',.006,T((s*.125,.05,-.465),(14,0,0)))
 b.make(name+'_Mesh',None,rig=rig,sharp=60)
 if star:
  b=B();b.bone='jaw';b.mat='glow';b.prism(star_:=[(x,y) for x,y in globals()['star'](.20,.48,5)],.085,'magenta','violet',.022,T((0,-.80,.105),(0,0,0))@FRONT());b.make(name+'_XP',None,rig=rig)
 empty(name+'_Beak',root,(0,-.80,.27),size=.15);return rig
WR={1:(V((.26,-.06,.12)),V((.70,-.06,.18))),-1:(V((-.26,-.06,.12)),V((-.70,-.06,.18)))}
def gp(M=I4,w1=0,w2=0,sweep=0,twist=0,head=(0,0,0),jaw=0,tail=0,feet=0,bib=0,knot=0,fold=0):
 # w1, w2: wings up in degrees. fold tucks them away
 D={'root':I4,'body':M};D['head']=M@about((0,-.24,.20),E3(*head));D['jaw']=D['head']@about((0,-.50,.275),E3(jaw,0,0));D['tail']=M@about((0,.38,.07),E3(tail,0,0));D['feet']=M@about((0,.06,-.27),E3(feet,0,0));D['bib']=M@about((0,-.30,.08),E3(bib,0,0));D['knot']=M@about((0,-.05,.31),E3(knot,0,0))
 for s,n in((1,'L'),(-1,'R')):
  D['wing1.'+n]=M@about(WR[s][0],E3(twist,-s*w1,s*sweep));D['wing2.'+n]=D['wing1.'+n]@about(WR[s][1],E3(0,-s*w2,s*sweep*.9))
 return D
def fly_(f,N=12,k=1):
 a=tau*(f-1)/N;return dict(M=Matrix.Translation(Z*(-.085*sin(a)*k)),w1=38*sin(a)*k+6,w2=30*sin(a-.9)*k-4,head=(4*sin(a+.6),0,0),jaw=10+4*sin(a),tail=8*sin(a-1),feet=34+6*sin(a),bib=-14+9*sin(a-.8),knot=10+12*sin(a-1.2))
def swarm():
 root=empty('Gull');rig=gull('Gull',root,True)
 def fly(f):return gp(**fly_(f))
 def dive(f):
  # mouth first. Everything that is not mouth gets out of the way
  a=tau*(f-1)/12;return gp(about((0,0,0),E3(44,5*sin(a),3*sin(a))),8+4*sin(2*a),-10+5*sin(2*a),50,0,(-26+3*sin(2*a),0,4*sin(a)),34+6*sin(2*a),-16,70,-30+10*sin(3*a),24+14*sin(3*a+1))
 def snatch(f):
  # brakes, bites on frame 7, gulps, and is off again
  t=f-1;u=smoothstep(0,4,t);r=smoothstep(10,18,t);p=ease([(0,44),(4,-24),(7,16),(11,-10),(18,0)],t);j=ease([(0,34),(5,46),(6,2),(9,0),(12,14),(18,10)],t);e=fly_(1);fl=sin(t*1.7)*u*(1-r)
  return gp(about((0,0,0),E3(p,0,0),Z*(.12*sin(pi*min(1,t/9)))),ease([(0,8),(4,46),(18,6)],t)+26*fl,ease([(0,-10),(4,14),(18,-26*0-4+30*sin(-.9))],t)+18*fl,50*(1-u),0,(ease([(0,-26),(5,-30),(6,24),(10,-34),(14,-6),(18,4*sin(.6))],t),0,0),j if t<18 else 10,-16*(1-u)+8*sin(-1)*r,ease([(0,70),(4,-30),(12,10),(18,34)],t),ease([(0,-30),(4,22),(18,-14+9*sin(-.8))],t),ease([(0,24),(18,10+12*sin(-1.2))],t))
 absclip(rig,'Gull_Dive',13,dive);absclip(rig,'Gull_Snatch',19,snatch);absclip(rig,'Gull_Fly',13,fly);return root
def fry(b,x,y,z,l,rx=0,ry=0,rz=0,w=.032):b.box((w,w,l),'fry',.006,T((x,y,z),(rx,ry,rz)),1)
def fries():
 # one fry, one metre long: it has to be seen from the air
 root=empty('Fry');b=B();b.box((.13,.13,.92),'fry',.022,None,1);b.ball((0,0,.44),(.095,.095,.085),'ketchup',9,6);b.tube([(.05,-.05,.40),(.066,-.068,.28),(.062,-.066,.20)],[.035,.032,.02],'ketchup',6,ends=True);o=b.make('Fry_Mesh',root)
 def spin(f):o.rotation_mode='XYZ';o.rotation_euler=(tau*(f-1)/12,0,0)
 clip(o,'Fry_Spin',13,spin,1);linear('Fry_Spin');return root
def box():
 cb=empty('FryBox');cb['socket']='flat';b=B();b.box((.50,.40,.030),'navy',.010,T((0,0,.015)));[b.ball((x,y,.031),.017,'gold',6,3) for x in(-.21,.21) for y in(-.16,.16)];b.tube([(.085*cos(t*.72),.085*sin(t*.72),.03+.10*t/26) for t in range(27)],.014,'chrome',6);b.make('FryBox_Base',cb);hitch_arms().make('FryBox_HitchArms',cb)
 ct=empty('FryBox_Carton',cb,(0,0,.13));b=B()
 # carton, printed side towards +Y, the back higher
 b.lathe([(.10,-.012),(.13,0)],'cream',16)
 W=lambda z:.150+.055*z/.36;DD=lambda z:.095+.035*z/.36;n=10
 for sd in(1,-1):
  v0,f0=len(b.v),len(b.f);G=[]
  for j in range(5):
   z=.36*j/4;G.append([b.vt((W(z)*(1-2*i/n)*sd,sd*(DD(z)+.018*(1-(1-2*i/n)**2)),z-(.050*(1-(1-2*i/n)**2)*j/4 if sd>0 else -.05*(1-(1-2*i/n)**2)*j/4))) for i in range(n+1)])
  for j in range(4):
   for i in range(n):b.fc([G[j][i],G[j][i+1],G[j+1][i+1],G[j+1][i]],'fries',[(.02+.96*i/n,.02+.96*j/4),(.02+.96*(i+1)/n,.02+.96*j/4),(.02+.96*(i+1)/n,.02+.96*(j+1)/4),(.02+.96*i/n,.02+.96*(j+1)/4)])
  b.close(v0,f0,Y*sd);top=[b.v[k].copy() for k in G[-1]];b.tube(top,.009,'cream',5,ends=True)
 for s in(-1,1):b.fc([b.vt((s*W(0),-DD(0),0)),b.vt((s*W(0),DD(0),0)),b.vt((s*W(.36),DD(.36),.36)),b.vt((s*W(.36),-DD(.36),.36))][::s],'red',[(0,0),(1,0),(1,1),(0,1)])
 b.box((.36,.20,.02),'frydk',.004,T((0,0,.29)),1);q=random.Random(7)
 for i in range(30):
  x=-.165+.33*((i*7)%30)/29;y=-.085+.17*((i*11)%30)/29
  if abs(x-.0)<.085 and y>-.05:continue
  fry(b,x,y,.36+q.uniform(-.02,.075)+(.05 if y<-.03 else 0),.26,q.uniform(-9,9)-y*50,x*70+q.uniform(-6,6),q.uniform(0,90))
 b.ball((-.12,.045,.405),(.055,.045,.040),'ketchup',9,5);b.make('FryBox_Carton_Mesh',ct)
 # the spoon that throws, on the side
 b=B();b.tube([(0,0,0),(0,-.10,.03),(0,-.22,.05)],(.014,.010),'chrome',6);b.ball((0,-.27,.055),(.055,.070,.022),'chrome',10,5);fry(b,0,-.27,.085,.20,0,82,20,.030);sp=b.make('FryBox_Spoon',cb);sp.location=(-.235,.10,.20);b=B();b.box((.035,.05,.19),'teal',.008,T((-.235,.10,.115)),1);b.lathe([(.022,-.03),(.022,.03)],'gold',9,aim((-.235,.10,.20),X));b.make('FryBox_SpoonPost',cb)
 st=empty('FryBox_Gull',ct);rig=gull('Guard',st);parts=[ct,sp]
 for o in parts:o.rotation_mode='XYZ'
 # he sits in it up to the belly, wings folded, and guards his dinner. Front towards +Y
 def tucked(f,**k):d=dict(w1=-62,w2=-26,sweep=34,feet=0);d.update(k);return gp(**d)
 def guard(f):a=tau*(f-1)/72;l=30*max(-1,min(1,1.7*sin(a)));ch=max(0,sin(6*a))*(cos(a)>0);return tucked(f,M=about((0,0,0),E3(0,3*sin(a),0),Z*.02*sin(3*a)),head=(4+3*sin(3*a),4*sin(2*a),l),jaw=-14+22*ch,bib=3*sin(3*a),knot=4*sin(3*a+1),tail=6*sin(2*a))
 def guard_o(f):a=tau*(f-1)/72;ct.rotation_euler=(radians(1.2*sin(2*a)),radians(1.5*sin(a)),0);ct.scale=(1,1,1);sp.rotation_euler=(radians(3*sin(3*a)),0,0)
 def toss(f):
  # the spoon goes, a fry leaves on frame 5, and he sees exactly which one it was
  t=f-1;b0=ease([(0,0),(5,1),(18,1),(23,0)],t);return tucked(f,M=about((0,0,0),E3(-10*sin(pi*min(1,t/12))*(t<12),0,0),Z*.10*sin(pi*max(0,min(1,(t-3)/9)))),head=(4-26*b0,0,34*sin(t*.55)*b0),jaw=-14+46*b0,w1=-62+44*b0*(.7+.3*sin(t*1.9)),w2=-26+16*b0,sweep=34-22*b0,bib=10*sin(t*1.2)*b0,knot=4*sin(1)+(10*sin(t*1.4)-3)*b0)
 def toss_o(f):t=f-1;ct.rotation_euler=(radians(ease([(0,0),(3,-7),(5,9),(9,-4),(14,1),(23,0)],t)),0,0);q=ease([(0,0),(3,-.06),(6,.08),(10,-.02),(23,0)],t);ct.scale=(1-q*.5,1-q*.5,1+q);sp.rotation_euler=(radians(ease([(0,0),(2,12),(5,-128),(8,-112),(14,-118),(23,0)],t)),0,0)
 for nm,N,fd,fo in(('FryBox_Toss',24,toss,toss_o),('FryBox_Guard',73,guard,guard_o)):absclip(rig,nm,N,fd);clip(parts,nm,N,fo,1)
 shrink(st,.36);st.location=(0,.015,.385);st.rotation_euler=(0,0,pi);return cb
SPOTS={'FryBox':[((0,2.38,.50),0,'Rear bumper'),((.09,1.62,1.505),0,'Rear wing, middle'),((1.50,-.02,.42),-90,'Left running board')]}
INSPECT={'Fry':(2.4,0,0),'FryBox':(4.2,0,0)}
FILE='seagull-swarm';LOOPS=('Gull_Fly','Gull_Dive','FryBox_Guard','Fry_Spin');LIMIT={'Gull_Mesh':6500,'Guard_Mesh':6500}
def build():
 collection('Seagull swarm');return [swarm(),fries(),box()]
def icon_scene():
 # all beak, napkin and fry
 r=bpy.data.objects['Gull'];play('Gull_Fly');bpy.context.scene.frame_set(4);P_=bpy.data.objects['Gull_Rig'].pose.bones;P_['head'].scale=(1.35,)*3;P_['bib'].scale=(1.25,)*3;r.rotation_euler=(radians(-6),radians(8),radians(30));b=B()
 with b.at((-.62,-.72,-.32),(0,38,0),.92):b.box((.17,.17,.86),'fry',.03,None,1);b.ball((0,0,.42),(.125,.125,.11),'ketchup',10,6)
 g=b.make('icon fry');show([r,g]);bpy.data.objects['Gull_XP'].hide_render=True;return [bpy.data.objects['Gull_Mesh'],g],0,6
