# Meteor landing. A T-rex in a hi-vis vest waves the meteors in with two light sticks. Of all animals, he should know better.
# Tiny arms, so tiny waves. The meteor is a proud little pilot, and every landing leaves one giant dinosaur footprint.
RM=.9
def meteor():
 root=empty('Meteor');b=B();b.mat='glow';v0=len(b.v);b.ball((0,0,0),RM,'lava',16,10,uv=lambda u,v:(u,v),phase=8)
 q=random.Random(6);lum=[(V([q.gauss(0,1) for _ in range(3)]).normalized(),q.uniform(-.16,.20)) for _ in range(18)]
 for i in range(v0,len(b.v)):
  u=b.v[i].normalized();k=1+sum(h*max(0,u.dot(c)-.72)/.28 for c,h in lum);b.v[i]=u*RM*(k if u.y>-.45 else 1+(k-1)*.25)
 b.mat='paint'
 # leather flying cap with flaps, goggles, grin
 def sph(az,el,r=RM):a,e=radians(az),radians(el);return V((sin(a)*cos(e),-cos(a)*cos(e),sin(e)))*r
 with b.at((0,.06,.04),(-24,0,0)):
  b.ball((0,0,0),(RM*1.07,RM*1.09,RM*1.08),'brown',20,6,z0=.60);b.ring((0,0,RM*1.08*sin(pi*.10)),(RM*1.03,RM*1.05),.055,'rope',24,6)
  b.tube([(0,-RM*.98,.42),(0,-.55,.80),(0,0,RM*1.09),(0,.55,.80),(0,RM*.98,.42)],(.05,.03),'rope',6,sm=3)
 for s in(-1,1):b.tube([sph(s*88,14,RM*1.06),sph(s*86,-8,RM*1.08),sph(s*80,-26,RM*1.08)],[(.10,.20),(.09,.21),(.05,.10)],'brown',8,up=V((s,0,0)),sm=2,ends=True);b.ball(sph(s*80,-26,RM*1.13),.045,'gold',7,4)
 for s in(-1,1):
  c=sph(s*22,13,RM*.93);d=V((s*.26,-1,.10));b.eye(c,(.265,.285),d,look=(-.10*s,-.02),art='eye',n=18,flat=.62,rim='navy');b.ring((0,0,0),(.30,.32),.055,'brass',22,7,M=aim(c+V(d).normalized()*.05,d));b.tube([sph(s*44,14,RM*1.05),sph(s*62,18,RM*1.10),sph(s*92,22,RM*1.13)],(.085,.03),'navy',7,up=Z,sm=2)
 b.tube([sph(-4,13,RM*1.06),sph(4,13,RM*1.06)],.05,'brass',7)
 fy=lambda x,z:-(sqrt(max(.02,RM*RM-x*x-z*z))*1.02+.05)
 patch(b,lambda u:((u-.5)*1.02,-.21+.13*(2*u-1)**2),lambda u:((u-.5)*.94,-.235-.36*(1-(2*u-1)**2)**.6),fy,'fgrin',14,5,depth=.032,side='maroon')
 body=b.make('Meteor_Rock',root,sharp=26)
 # scarf, streaming back past the flames
 b=B();b.ring((0,0,0),(.74,.70),.12,'red',22,7,M=T((0,.06,-.52),(-24,0,0)));b.make('Meteor_Collar',body)
 sc=[]
 for i,(x,l,r) in enumerate(((.45,2.3,24),(.62,1.9,42))):
  b=B();P=[(0,l*t,.16*sin(t*7+i)) for t in[j/7 for j in range(8)]];b.tube(P,[(.05,.04)]+[(.17+.02*sin(j),.035) for j in range(1,8)],['red','red','cream','red','red','cream','cream'],8,up=Z);[b.tube([V(P[-1])+X*k,V(P[-1])+X*k+V((0,.14,.02))],[.03,.02],'cream',5) for k in(-.11,0,.11)]
  o=b.make('Meteor_Scarf_%d'%(i+1),body);o.location=(x,.42,-.60);o.rotation_euler=(radians(12),0,radians(-r));sc.append((o,r))
 # fire, a separate piece that can be hidden
 b=B();b.mat='glow'
 for i in range(11):
  a=tau*i/11;r=.70;h=1.25+.55*((i*5)%3);c=('flame','orange','flamelt')[i%3];p=V((r*cos(a),.12,r*sin(a)));o=V((cos(a),0,sin(a)));tn=V((-sin(a),0,cos(a)))
  b.tube([p-o*.05,p+o*.22+Y*h*.3,p+o*.10+Y*h*.66+tn*.12,p-o*.18+Y*h+tn*.02],[(.24,.10),(.27,.15),(.16,.10),0],c,7,up=o,sm=2)
 for i in range(5):a=tau*i/5+.3;p=V((.32*cos(a),.5,.32*sin(a)));b.tube([p,p*1.1+Y*.8,p*.7+Y*(1.7+.3*(i%2))],[.26,.24,0],'flamelt' if i%2 else 'flame',7,sm=3)
 fi=b.make('Meteor_Fire',root,sharp=80);parts=[body,fi]+[o for o,_ in sc]
 for o in parts:o.rotation_mode='XYZ'
 def fly(f):
  a=tau*(f-1)/24;body.rotation_euler=(radians(4*sin(2*a)),radians(15*sin(a)),radians(5*sin(a+1)));k=.09*sin(3*a);fi.scale=(1+k*.4,1+k,1+k*.4);fi.rotation_euler.y=radians(20*sin(a+.6))
  for i,(o,r) in enumerate(sc):o.rotation_euler=(radians(12+9*sin(3*a+i*2)),0,radians(-r+11*sin(2*a+i)))
 clip(parts,'Meteor_Fly',25,fly,1);return root
def crater():
 # six metres to the tip of the middle toe
 root=empty('Footprint');q=random.Random(8);LB=[(0,2.35,2.25,2.55,0),(0,-3.05,1.02,2.45,0),(2.75,-1.55,.95,2.35,40),(-2.75,-1.55,.95,2.35,-40)];b=B();b.mat='glow'
 def lobe(x,y,rx,ry,a,k,n=26,cl=1):
  M=T((x,y,0),(0,0,a));o=[]
  for i in range(n):
   t=tau*i/n;p=V((rx*k*cos(t),ry*k*sin(t),0))
   if cl and y<0 and p.y<0:p.y*=1+.34*(max(0,-sin(t))**10);p.x*=1-.0*0
   o.append(M@p)
  return o
 for x,y,rx,ry,a in LB:
  o=lobe(x,y,rx,ry,a,1);b.at();k=b.vt((x,y,.03));e=[b.vt((p.x,p.y,.10)) for p in o];n=len(e);U=lambda p:(.5+(p.x-x)/6.2,.5+(p.y-y)/7.6);f0=len(b.f);[b.fc([k,e[i],e[(i+1)%n]],'lava',[U(V((x,y,0))),U(o[i]),U(o[(i+1)%n])]) for i in range(n)];b.close(len(b.v),f0,Z);b.stack.pop()
 lv=b.make('Footprint_Lava',root);b=B()
 for x,y,rx,ry,a in LB:
  o=lobe(x,y,rx,ry,a,1.09,20)
  for i,p in enumerate(o):
   if any(((T((u,v,0),(0,0,w)).inverted()@p).x/(r1*1.02))**2+((T((u,v,0),(0,0,w)).inverted()@p).y/(r2*1.02))**2<1 for u,v,r1,r2,w in LB if (u,v)!=(x,y)):continue
   d=(p-V((x,y,0))).normalized();s=q.uniform(.30,.50);M=T((p.x,p.y,s*.18),(q.uniform(-16,16),q.uniform(-16,16),degrees(atan2(d.y,d.x))+q.uniform(-14,14)))@T(r=(0,-34,0));b.box((s*.75,s*1.75,s*1.15),'rock' if i%3 else 'rockdk',s*.17,M,1)
 rm=b.make('Footprint_Rim',root,sharp=30);b=B()
 for i in range(13):
  a=i*2.4;r=1.6+3.6*((i*7)%13)/13;z=1.0+2.5*((i*5)%13)/13;s=q.uniform(.22,.5);b.box((s,s*1.25,s*.85),'rock' if i%3 else 'rockdk',s*.2,T((r*cos(a),r*sin(a),z),(q.uniform(0,180),q.uniform(0,180),0)),1)
 ch=b.make('Footprint_Chunks',root,sharp=30);parts=[lv,rm,ch]
 def stomp(f):
  # punched into the ground, rubble up and down again
  t=f-1;k=ease([(0,.25),(3,1.10),(6,.97),(9,1),(24,1)],t);z=ease([(0,.05),(3,1.7),(6,.9),(9,1),(24,1)],t);lv.scale=(k,k,1);rm.scale=(k,k,z);c=ease([(0,.05),(4,.9),(14,1.15),(20,.6),(24,.001)],t);ch.scale=(c,)*3;u=t/20;ch.location=(0,0,(7.5*u-9.2*u*u) if t<20 else -1.7);ch.rotation_euler=(radians(5*t),radians(4*t),radians(7*t))
 clip(parts,'Footprint_Stomp',25,stomp,1);return root
def rex():
 cb=empty('Rex');cb['socket']='rear wing, middle'
 bones={'root':((0,0,0),(0,0,.1),None),'body':((0,.03,.2),(0,.03,.45),'root'),'head':((0,-.01,.56),(0,-.01,.8),'body'),'jaw':((0,-.04,.60),(0,-.3,.58),'head'),'hat':((0,.02,.80),(0,.02,.95),'head'),'arm.L':((.125,-.12,.47),(.19,-.2,.50),'body'),'arm.R':((-.125,-.12,.47),(-.19,-.2,.50),'body'),'tail':((0,.16,.30),(0,.40,.28),'body')}
 rig=armature('Rex_Rig',bones,cb);b=B();b.bone='root'
 b.box((.46,.30,.035),'hazard',.012,T((0,.08,.0175)));[b.ball((x,y+.08,.036),.018,'gold',6,3) for x in(-.2,.2) for y in(-.12,.12)]
 for s in(-1,1):
  b.ball((s*.125,-.035,.075),(.082,.135,.048),'dino',10,6,k=.85)
  for x in(-.05,0,.05):b.lathe([(.022,0),(.018,.03),(0,.06)],'cream',6,aim((s*.125+x,-.145,.062),(x*1.5,-1,-.15)))
  b.tube([(s*.115,.03,.25),(s*.13,.04,.15),(s*.125,.01,.08)],[.105,.085,.062],'dino',10,sm=2,ws=[{'body':.7,'root':.3},'root','root'])
 b.bone='body';fr=lambda i,j:'dinolt' if j in(0,1,14,15) else 'dino';b.ball((0,.03,.37),(.175,.170,.215),fr,16,10)
 b.ball((0,.03,.37),(.192,.187,.222),'vest',18,8,z0=.26,z1=.80,uv=lambda u,v:(u,v))
 b.lathe([(.075,-.03),(.075,.012)],'navy',16,aim((0,.222,.44),(0,1,.25)));b.disc((0,.237,.443),(0,1,.25),.07,'five',16)
 b.tube([(-.10,-.115,.545),(-.03,-.17,.47),(.03,-.17,.47),(.10,-.115,.545)],.008,'navy',5,sm=2);b.lathe([(.022,-.03),(.024,0),(.022,.03)],'red',9,aim((0,-.185,.45),X))
 tl=lambda y:{'tail':smoothstep(.12,.24,y),'body':1-smoothstep(.12,.24,y)}
 TP=[(0,.08,.30),(0,.20,.23),(0,.29,.26),(0,.335,.36),(0,.31,.49)];b.tube(TP,[.135,.110,.082,.052,.012],'dino',11,sm=2,ends=True,ws=[tl(p[1]) for p in TP]);b.bone='tail'
 for i,(y,z) in enumerate(((.225,.335),(.375,.30),(.375,.40))):b.lathe([(.032,0),(0,.05)],'dinodk',6,aim((0,y,z),(0,(.15,1,1)[i],(1,.2,.05)[i])))
 # head: long flat snout, lower jaw, tiny brain
 b.bone='head'
 b.loft([((0,y,z),X*a,Z*h) for y,z,a,h in((.17,.70,0,0),(.155,.70,.09,.085),(.08,.71,.155,.135),(-.02,.715,.17,.14),(-.12,.69,.155,.105),(-.22,.675,.135,.082),(-.31,.67,.115,.068),(-.365,.665,.075,.045),(-.375,.665,0,0))],lambda i,j:'dino',16,k=.82)
 for s in(-1,1):
  b.ball((s*.045,-.352,.715),(.024,.028,.018),'dinodk',7,4)
  c=V((s*.092,-.125,.785));d=(s*.42,-1,.18);b.eye(c,(.080,.090),d,look=(-.14*s,.05),art='eyemad',n=16,flat=.65);b.tube([(s*.030,-.185,.862),(s*.10,-.195,.888),(s*.172,-.14,.872)],[(.012,.015),(.017,.02),(.008,.008)],'dinodk',7,sm=2,ends=True)
  for y,x in((-.17,.137),(-.23,.125),(-.29,.111),(-.34,.082)):b.lathe([(.017,0),(0,.045)],'tooth',5,aim((s*x,y,.615),(0,0,-1)))
  b.lathe([(.062,0),(.066,.02),(.055,.05),(.0,.055)],'coral',14,aim((s*.160,.02,.71),(s,0,0)))
 b.bone='jaw';b.loft([((0,y,z),X*a,Z*h) for y,z,a,h in((-.02,.60,0,0),(-.03,.60,.12,.045),(-.12,.592,.125,.042),(-.22,.588,.112,.036),(-.30,.588,.09,.030),(-.335,.590,0,0))],lambda i,j:'mouth' if j in(5,6,7,8) else 'dinolt',14,k=.85);b.ball((0,-.20,.622),(.055,.10,.016),'tongue',9,5)
 for s in(-1,1):
  for y,x in((-.20,.10),(-.27,.085)):b.lathe([(.015,0),(0,.038)],'tooth',5,aim((s*x,y,.615),(0,0,1)))
 b.bone='hat';b.on(T((0,.045,.035),(-13,0,0)));b.ball((0,.015,.80),(.175,.185,.145),'yellow',18,8,z0=.5);b.lathe([(.17,.795),(.205,.79),(.208,.808),(.17,.818)],'yellow',20,T((0,.015,0),s=(1,1.06,1)));b.tube([(0,-.165,.83),(0,-.09,.93),(0,.02,.955),(0,.12,.93),(0,.195,.83)],(.025,.016),'gold',6,sm=2)
 b.lathe([(.03,0),(.035,.015),(.0,.02)],'navy',10,aim((0,-.148,.868),(0,-1,.55)));b.mat='glow';b.ball((0,-.165,.88),(.024,.018,.024),'flamelt',8,5);b.mat='paint'
 b.tube([(-.163,.02,.76),(-.17,.02,.84),(-.12,.02,.945),(0,.02,.975),(.12,.02,.945),(.17,.02,.84),(.163,.02,.76)],(.018,.014),'navy',6,sm=2);b.stack and setattr(b,'M',b.stack.pop())
 for s,n in((1,'arm.L'),(-1,'arm.R')):
  b.bone=n;b.tube([(s*.135,-.115,.47),(s*.185,-.165,.455),(s*.205,-.215,.485)],[.036,.029,.024],'dino',8,sm=2,ends=True)
  for k in(-.014,.014):b.lathe([(.011,0),(0,.028)],'cream',5,aim((s*.205+k,-.228,.505),(k*8,-.7,.7)))
  H=V((s*.207,-.222,.49));d=V((s*.30,-.12,1)).normalized();b.tube([H-d*.05,H+d*.055],.021,'navy',8,ends=True);b.mat='glow';b.tube([H+d*.05,H+d*.30],[.032,.027],'flame',9,ends=True);b.mat='paint';b.ring((0,0,0),.032,.009,'cream',10,5,M=aim(H+d*.055,d))
 b.make('Rex_Mesh',None,rig=rig,sharp=60);bumper_arms(1).make('Rex_BumperArms',cb)
 SH={s:V((s*.135,-.115,.47)) for s in(1,-1)}
 def wave_(f):
  # marshalling with all he has got, which is not much
  a=tau*(f-1)/24;D={};bo=about((0,.03,.18),E3(2*sin(2*a),5*sin(a),4*sin(a)),(0,0,-.012*(1-cos(2*a))));D['body']=bo;D['head']=bo@about((0,.02,.6),E3(-2+3*sin(2*a),-6*sin(a),8*sin(a+.5)));D['jaw']=D['head']@about((0,-.02,.61),E3(-(5+5*sin(2*a)),0,0));D['hat']=D['head']@about((0,.02,.80),E3(2*sin(2*a+2),0,0),Z*.008*max(0,sin(2*a+2)))
  for s,n in((1,'arm.L'),(-1,'arm.R')):D[n]=bo@about(SH[s],E3(18*sin(2*a),s*(-14+44*sin(2*a)),0))
  D['tail']=bo@about((0,.15,.3),E3(5*sin(2*a),0,-17*sin(a)));return D
 def brace(f):
  # sees it coming, drops, and the hat leaves without him
  t=f-1;D={};dn=ease([(0,0),(6,-.2),(9,1),(14,.75),(18,1),(24,0),(29,0)],t);bo=about((0,.03,.10),E3(10*dn,0,0),(0,0,-.075*max(0,dn)),1);D['body']=bo;D['head']=bo@about((0,.02,.6),E3(ease([(0,-2),(5,-11),(9,22),(18,16),(24,-2),(29,-2)],t),0,3*sin(t*2)*(9<t<20)));D['jaw']=D['head']@about((0,-.02,.61),E3(-ease([(0,5),(5,24),(9,1),(18,1),(23,12),(29,5)],t),0,0))
  hz=ease([(0,0),(9,0),(13,.26),(16,.23),(20,0),(22,.03),(29,0)],t);D['hat']=D['head']@about((0,.02,.80),E3(0,30*sin(t*.7)*(hz>.02),0),Z*hz)
  k=ease([(0,0),(5,.3),(9,1),(18,1),(24,0),(29,0)],t)
  for s,n in((1,'arm.L'),(-1,'arm.R')):D[n]=bo@about(SH[s],E3(-46*k,s*(-14-20*k+9*sin(t*2)*(9<t<20)),0))
  D['tail']=bo@about((0,.15,.3),E3(12*k,0,6*sin(t*1.7)));return D
 absclip(rig,'Rex_Brace',30,brace);absclip(rig,'Rex_Wave',25,wave_);shrink(cb,.86);return cb
SPOTS={'Rex':[((.07,1.72,1.505),180,'Rear wing, middle'),((0,-1.06,1.035),0,'Hood, middle'),((0,-2.30,.60),0,'Front bumper')]}
INSPECT={'Footprint':(9.5,0,0),'Rex':(-3,0,0)}
FILE='meteor-landing';LOOPS=('Meteor_Fly','Rex_Wave');LIMIT={'Rex_Mesh':7000}
def build():
 collection('Meteor landing');return [meteor(),crater(),rex()]
def icon_scene():
 r=bpy.data.objects['Meteor'];play('Meteor_Fly');bpy.context.scene.frame_set(5);w=empty('turn');r.parent=w;w.rotation_euler=(radians(12),0,radians(48));show([w]);f=bpy.data.objects['Meteor_Fire'];f.animation_data_clear();f.scale=(1.18,.80,1.18);[o.__setattr__('hide_render',True) for o in bpy.data.objects if 'Scarf' in o.name];return [o for o in r.children_recursive if o.type=='MESH' and not o.hide_render],8,10
