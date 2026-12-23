# Lightning link. Rub a cat with a balloon and see what happens. One balloon sticks to her for every tower she is linked to, and she is not amused.
BD=V((0,.06,.29));HD=V((0,-.10,.585))
BALL={1:(V((.335,-.02,.40)),.155,'ball1'),2:(V((-.335,-.02,.36)),.150,'ball3'),3:(V((-.215,.03,.800)),.135,'ball2'),4:(V((.245,.07,.775)),.130,'ball4')}
TAIL=[V((0,.250,.22)),V((0,.375,.42)),V((0,.235,.62)),V((0,.395,.80)),V((0,.300,1.06))]     # a lightning bolt, of course
def cat():
 # origin: middle of the cushion. Faces -Y. The lightning leaves from the tip of the tail
 root=empty('Cat');bones={'root':((0,0,0),(0,0,.1),None),'body':((0,.06,.12),(0,.06,.40),'root'),'fluff':((0,.06,.29),(0,.06,.44),'body'),'head':((0,-.06,.47),(0,-.06,.74),'body'),'ears':((0,-.08,.70),(0,-.08,.80),'head'),'lids':((0,-.20,.63),(0,-.26,.63),'head'),'brows':((0,-.22,.69),(0,-.27,.69),'head'),'jaw':((0,-.20,.52),(0,-.26,.50),'head'),'whisk':((0,-.24,.55),(0,-.30,.55),'head')}
 for i in range(4):bones['tail.%d'%(i+1)]=(TAIL[i],TAIL[i+1],'tail.%d'%i if i else 'body')
 for i,(p,r,c) in BALL.items():bones['ball.%d'%i]=(p,p+Z*.1,'body' if i<3 else 'head')
 rig=armature('Cat_Rig',bones,root);b=B();b.bone='root'
 # ---- a good cushion with gold cord and tassels
 b.ball((0,.04,.070),(.300,.300,.075),'coral',4*6,8,k=.55,phase=.5);b.tube([(.262*copysign(abs(sin(t))**.62,sin(t)),.04-.262*copysign(abs(cos(t))**.62,cos(t)),.070) for t in(tau*i/28 for i in range(28))],.014,'gold',6,up=Z,closed=True)
 for sx in(-1,1):
  for sy in(-1,1):p=V((sx*.215,.04+sy*.215,.070))+V((sx*.045,sy*.045,0));b.ball(p,.020,'gold',8,5);b.tube([p,p+V((sx*.030,sy*.030,-.050))],[.012,.022],'gold',7)
 # ---- cat: a round body, folded paws, and fur that has had enough
 b.bone='body';b.ball(BD,(.205,.195,.200),'furry',20,12,uv=lambda u,v:(u,v*.9));b.ball((0,-.125,.300),(.115,.060,.135),'furlt',14,8)
 for s in(-1,1):
  b.tube([(s*.075,-.085,.300),(s*.078,-.165,.200),(s*.080,-.185,.150)],[.046,.040,.040],'fur',10,sm=2,ends=True);b.ball((s*.082,-.215,.140),(.050,.062,.036),'furlt',11,6)
  for k in(-1,0,1):b.tube([(s*.082+k*.017,-.262,.148),(s*.082+k*.018,-.274,.130)],.0045,'furdk',4)
  b.ball((s*.160,.0,.180),(.070,.110,.075),'fur',11,7);b.ball((s*.165,-.105,.135),(.044,.062,.032),'furlt',10,6)
 b.bone='fluff';spikes(b,BD,(.205,.195,.200),128,.130,.029,('fur','fur','furlt','furdk'),lambda d:not(d.y<-.55 and d.z<.55) and d.z>-.62)
 b.bone='head';b.ball(HD,(.165,.140,.140),'furry',20,12,uv=lambda u,v:(u,v*.9))
 for s in(-1,1):
  b.ball((s*.048,-.222,.535),(.056,.042,.042),'furlt',12,7)
  for i,(a,l) in enumerate(((34,.10),(8,.13),(-18,.12),(-42,.10))):p=HD+V((s*.145*cos(radians(a)),-.01,.115*sin(radians(a))));d=V((s*cos(radians(a)),-.05,sin(radians(a))));b.tube([p,p+d*l*.55,p+d*l],[(.038,.024),(.024,.016),(.002,.002)],('fur','furlt')[i%2],6,cap=False)
 spikes(b,HD,(.160,.135,.138),42,.115,.024,('fur','furlt','furdk'),lambda d:d.z>.25 and d.y>-.55,(0,0,.6),4)
 b.tube([(-.013,-.250,.572),(.013,-.250,.572)],[.013,.013],'nose',8,ends=True);b.ball((0,-.252,.562),(.012,.010,.013),'nose',8,5)
 for s in(-1,1):
  b.eye((s*.072,-.215,.622),(.058,.056),(s*.24,-1,.05),look=(-s*.03,0),art='cateye',n=18,flat=.55,rim='furdk')
  # a frown, one fang, whiskers
  b.tube([(0,-.262,.545),(0,-.262,.525),(s*.028,-.256,.508),(s*.055,-.240,.494)],[.005,.0058,.006,.004],'ink',6,sm=2,ends=True)
 b.tube([(.036,-.254,.512),(.038,-.258,.480)],[.011,.001],'tooth',6)
 b.bone='whisk'
 for s in(-1,1):
  for k in range(3):b.tube([(s*.070,-.246,.540-.012*k),(s*.170,-.262,.556-.030*k),(s*.262,-.240,.590-.052*k)],[.0040,.0034,.0010],'white',4,sm=2)
 b.bone='ears'
 for s in(-1,1):b.tube([(s*.100,-.090,.675),(s*.128,-.095,.750),(s*.150,-.098,.835)],[(.052,.022),(.036,.017),(.003,.003)],'fur',10,up=Y,sm=2,ends=True);b.tube([(s*.104,-.108,.690),(s*.127,-.110,.745),(s*.143,-.108,.800)],[(.030,.010),(.020,.008),(.002,.002)],'nose',8,up=Y,sm=2,ends=True)
 b.bone='lids'
 for s in(-1,1):b.lid((s*.072,-.215,.622),(.060,.058),(s*.24,-1,.05),(0,0,1),'furdk',.10,roll=-s*14,flat=.64)
 b.bone='brows'
 for s in(-1,1):b.tube([(s*.022,-.258,.662),(s*.075,-.258,.690),(s*.128,-.215,.708)],[(.010,.012),(.012,.017),(.004,.005)],'furlt',7,sm=2,ends=True)
 # collar with a bell
 b.bone='body';b.ring((0,-.045,.455),(.125,.118),.018,'red',20,7,M=T(r=(10,0,0)));b.ball((0,-.180,.425),(.028,.026,.028),'gold',10,7);b.tube([(-.016,-.204,.418),(.016,-.204,.418)],.004,'ink',5)
 # ---- tail like a bolt, every hair on end
 for i in range(4):
  b.bone='tail.%d'%(i+1);p,q=TAIL[i],TAIL[i+1];d=(q-p).normalized();b.tube([p-d*.012,q+d*.012],[.050-.004*i,.048-.004*i] if i<3 else [.036,.004],'fur',9,ends=i<3)
  for k in range(6 if i<3 else 8):
   t=(k+.4)/(6 if i<3 else 8);a=k*2.4+i;u=d.orthogonal().normalized();w=d.cross(u);o=(u*cos(a)+w*sin(a)+d*.45).normalized();c=p.lerp(q,t);l=.105*(1 if i<3 else 1-.65*t);b.tube([c,c+o*l*.55,c+o*l],[.030,.018,.001],('fur','furlt')[k%2],5,cap=False)
 b.make('Cat_Mesh',None,rig=rig,sharp=80)
 # the sign, for people who can't read cats
 b=B();b.bone='root';b.box((.250,.022,.165),'yellow',.010,T((-.0,-.335,.105),(-16,0,0)),2)
 b.prism([(-.118,-.076),(.118,-.076),(.118,.076),(-.118,.076)],.006,'nopet','yellow',.001,T((0,-.349,.105),(-16,0,0))@frame(X,Z,-Y),art=('nopet',-.118,-.076,.118,.076));b.make('Cat_Sign',root)
 # ---- balloons, one per linked tower
 for i,(p,r,c) in BALL.items():
  b=B();b.bone='ball.%d'%i;o=(p-(BD if i<3 else HD)).normalized();pr=[(0,-1.16),(.10,-1.12),(.34,-1.0),(.66,-.74),(.91,-.36),(1,.06),(.92,.46),(.66,.78),(.34,.95),(0,1)];b.on(aim(p,o,Y));b.lathe([(q.x*r,q.y*r) for q in catmull([V((*a,0)) for a in pr],2)],c,20)
  b.lathe([(.05*r,-1.14*r),(.17*r,-1.30*r),(.10*r,-1.26*r),(0,-1.2*r)],c,9) if 0 else None
  b.ball((-.42*r,-.45*r,.55*r),(.20*r,.12*r,.26*r),'white',8,5,rot=(-30,-35,20));b.M=b.stack.pop()
  # knot and string hang down on the outside
  k=p+V((o.x*.20*r,-.25*r,-1.04*r));b.lathe([(.008,.02),(.012,.0),(.034,-.026),(0,-.014)],c,9,T(k));b.tube([k+V((0,0,-.01)),k+V((.02*(1 if i%2 else -1),-.02,-.07)),k+V((-.015,.0,-.13)),k+V((.02,-.01,-.19))],.0045,'cream',5,sm=2,ends=True);b.make('Balloon_%d'%i,None,rig=rig,sharp=60)
 b=B();b.mat='hot'
 # sparks between the hairs
 q=random.Random(3)
 for n,bn,c,r,m in(('body','fluff',BD,.33,6),('head','head',HD+V((0,.02,.03)),.25,4)):
  b.bone=bn
  for i in range(m):a=tau*(i+.3)/m;p=c+V((r*cos(a),.04+.10*sin(3*a),r*sin(a)*(.8 if n=='body' else 1)));P=[p];d=V((-sin(a),q.uniform(-.4,.4),cos(a)));e=V((cos(a),0,sin(a)));[P.append(P[-1]+d*.045+e*(.030 if k%2 else -.030)) for k in range(4)];b.tube(P,[.003,.008,.009,.008,.002],'halo' if i%2 else 'bolt',4)
 b.bone='tail.4';p=TAIL[4];b.ball(p+V((0,0,.02)),.040,'bolt',10,6);[b.tube([p+V((0,0,.02)),p+V((.10*cos(a),.07*sin(a),.045+.05*(k%2))),p+V((.13*cos(a+.3),.10*sin(a+.3),.02+.09*(k%2))),p+V((.20*cos(a+.1),.14*sin(a+.1),.06+.08*(k%2)))],[.012,.009,.007,.001],'halo' if k%2 else 'bolt',4) for k,a in enumerate(tau*j/5+.4 for j in range(5))]
 b.make('Cat_Sparks',None,rig=rig,sharp=30);empty('Link_Spot',root,TAIL[4]+V((0,0,.02)));[empty('Link_Spot_%d'%i,root,p+(p-(BD if i<3 else HD)).normalized()*r*.9) for i,(p,r,c) in BALL.items()]
 NK=V((0,-.03,.46))
 def pose_(bd=(0,0,0),bob=0,sq=1,fl=1,hd=(0,0,0),hb=0,ear=0,lid=0,brow=0,wh=0,tail=(0,0,0,0),yaw_=(0,0,0,0),bl=None,j=0):
  D={'root':I4};C=V((0,.06,.12));D['body']=Matrix.Translation(C+V((j,0,bob)))@(E3(*bd).to_4x4()@Matrix.Diagonal((1/sq**.5,1/sq**.5,sq,1)))@Matrix.Translation(-C);D['fluff']=D['body']@about(BD,None,(0,0,0),fl)
  D['head']=D['body']@about(NK,E3(*hd),(0,0,hb));D['ears']=D['head']@about((0,-.09,.69),E3(ear,0,0));D['lids']=D['head']@about((0,-.215,.622),E3(lid,0,0));D['brows']=D['head']@Matrix.Translation((0,0,brow));D['whisk']=D['head']@about((0,-.246,.53),E3(wh,0,0));D['jaw']=D['head']
  for i in range(4):D['tail.%d'%(i+1)]=(D['tail.%d'%i] if i else D['body'])@about(TAIL[i],E3(tail[i],0,yaw_[i]))
  for i,(p,r,c) in BALL.items():
   P=D['body' if i<3 else 'head'];o=(p-(BD if i<3 else HD)).normalized();s,a=(bl[i-1] if bl else (0,0));k=o.cross(Y).normalized()
   # stuck to the fur, so it rolls along the side: s metres up and down, a degrees of wobble
   D['ball.%d'%i]=P@Matrix.Translation(k*s+o*(.05*(fl-1)*4))@about(p,E3(a,a*.6,a))
  return D
 def sulk(f):
  # balloons rub up and down. Every squeak makes an ear twitch. The tail tip says it all
  t=f-1;a=tau*t/72;rb=lambda ph:.035*sin(3*a+ph)*max(0,sin(a+ph*.3))**.5 if sin(a+ph*.3)>0 else 0;sl=max(0,sin(a-.6))
  return pose_((1.5*sin(2*a),1.5*sin(a),0),0,1+.012*sin(2*a),1+.025*sin(2*a),(2*sin(2*a),3*sin(a),11*sin(a-.4)*sl),0,-8*max(0,sin(9*a))*(sin(a)>0),5*sin(a)+8*max(0,sin(2*a))**6*3,-.004*sin(a),4*sin(6*a),(3*sin(2*a),4*sin(2*a+1),5*sin(2*a+2),14*sin(4*a)),(0,0,4*sin(a),12*sin(3*a)),[(rb(i*1.3),6*sin(3*a+i)) for i in range(4)])
 def zap(f):
  # BZZT: she goes up like a pipe brush, all hair, and the discharge runs out of the tail
  a=tau*(f-1)/12;j=sin(5*a);k=.5+.5*cos(a)
  return pose_((0,2.5*j,0),.012*abs(j),1.06+.05*k,1.28+.16*k+.05*sin(6*a),(-7+3*sin(6*a),2*j,2.5*j),.022,14+5*j,-34,.020,10*j,(-6+3*j,5*j,-6*j,8*j),(5*j,-6*j,7*j,-9*j),[(.012*sin(6*a+i),7*sin(6*a+2*i)) for i in range(4)],.004*j)
 absclip(rig,'Cat_Zap',13,zap);absclip(rig,'Cat_Sulk',73,sulk);return root
COLOR={1:'ball1',2:'ball3',3:'ball2',4:'ball4'}      # the same colours as the balloons on the cat
def zigzag(q,n,amp,y0,y1,step):
 # both ends in the middle, so pieces join without a gap
 P=[]
 for i in range(n+1):
  y=y0+(y1-y0)*i/n;k=0 if i in(0,n) else 1;a=(i%2*2-1)*amp*q.uniform(.55,1.1)*k;P.append(V((a,y,k*q.uniform(-.7,.7)*amp)))
 return P
def bolts():
 # two metres of lightning along -Y in each colour. Three shapes take turns. Put them end to end from the balloon to the paw, and stretch Y to fit
 root=empty('Bolt');al=[]
 for c,sw in COLOR.items():
  R0=empty('Bolt_%d'%c,root)
  for s in range(3):
   b=B();b.mat='hot';q=random.Random(10*c+s)
   # a thick white core, two coloured strands that jump across it, and short side sparks
   P=zigzag(q,6,.17,0,-2,0);b.tube(P,[.045,.100,.050,.105,.052,.095,.045],'bolt',5)
   b.mat='glow'
   for k in(0,1):b.tube(zigzag(q,5+k*2,.27,0,-2,0),[.030]+[.066,.040]*(2+k)+[.030],sw,4)
   for k in range(4):
    p=P[1+k];b.mat='glow' if k%2 else 'hot';d=V((q.choice((-1,1))*q.uniform(.6,1),q.uniform(-.5,.5),q.uniform(-1,.8))).normalized();u=d.cross(Y).normalized();b.tube([p,p+d*.20+u*.07,p+d*.32-u*.05,p+d*.55],[.042,.034,.026,.002],sw if k%2 else 'bolt',5)
   o=b.make('Bolt_%d_%s'%(c,'ABC'[s]),R0,sharp=20);o['s']=s;al.append(o)
 def crackle(f):
  k=((f-1)//2)%3
  for o in al:o.scale=(1,1,1) if o['s']==k else (.001,1,.001);o.location=(0,0,0);o.rotation_euler=(0,radians(120*((f-1)//2)%360) if (f-1)%6!=0 or f==1 else 0,0)
 clip(al,'Bolt_Crackle',7,crackle,1);return root
def paw():
 # where a link ends: a paw of lightning holds on to the tower, and it kneads. -Y points at the car, the tower's wall is at y = 0
 root=empty('Link_Paw');bones={'root':((0,0,0),(0,0,.3),None),'paw':((0,-.45,-.10),(0,-.45,.40),'root'),'balloon':((0,-.55,.75),(0,-.55,2.2),'root')}
 for i in range(4):x=-.42+.28*i;bones['toe.%d'%i]=((x,-.30,.36),(x*1.1,-.06,.62),'paw')
 rig=armature('Paw_Rig',bones,root);b=B();b.mat='glow';b.bone='paw';b.ball((0,-.20,-.02),(.58,.24,.50),'halo',18,10);b.mat='hot'
 # the big pad has three bumps at the bottom, like on every cat
 for x,z,r in((0,.03,.21),(-.17,-.12,.16),(.17,-.12,.16),(0,-.15,.15)):b.ball((x,-.40,z),(r,.075,r*.92),'nose',13,7)
 for i in range(4):
  b.bone='toe.%d'%i;x=-.45+.30*i;z=.52-.11*abs(i-1.5);b.mat='glow';b.ball((x,-.20,z),(.185,.20,.215),'halo',13,8);b.mat='hot';b.ball((x*1.0,-.375,z+.01),(.092,.050,.112),'nose',10,6);b.tube([(x*1.03,-.24,z+.17),(x*1.10,-.33,z+.27),(x*1.12,-.45,z+.27)],[.050,.036,.003],'bolt',6,sm=2)
 b.bone='paw';q=random.Random(2)
 for k in range(9):a=tau*k/9+.2;d=V((cos(a),-.10,sin(a)));p=V((0,-.15,.08))+V((.60*cos(a),0,.62*sin(a)));u=Y.cross(d);b.mat='hot' if k%2 else 'glow';b.tube([p,p+d*.16+u*.09,p+d*.26-u*.05,p+d*.56],[.056,.044,.032,.002],'bolt' if k%2 else 'halo',5)
 b.make('Paw_Mesh',None,rig=rig,sharp=60)
 # the same balloon again, large, so that you see from far away which tower is linked
 for c,sw in COLOR.items():
  b=B();b.bone='balloon';r=.62;C=V((0,-.55,2.30));pr=[(0,-1.16),(.10,-1.12),(.34,-1.0),(.66,-.74),(.91,-.36),(1,.06),(.92,.46),(.66,.78),(.34,.95),(0,1)];b.lathe([(q.x*r,q.y*r) for q in catmull([V((*a,0)) for a in pr],2)],sw,20,T(C));b.ball(C+V((-.26,-.44,.26)),(.10,.06,.15),'white',8,5,rot=(-25,-30,10));b.lathe([(.03,.05),(.05,.0),(.13,-.10),(0,-.05)],sw,9,T(C+V((0,0,-1.14*r))))
  b.tube([C+V((0,0,-1.2*r)),(.05,-.56,1.25),(-.04,-.56,.95),(0,-.52,.55)],.016,'cream',5,sm=2);b.make('Paw_Balloon_%d'%c,None,rig=rig,sharp=60)
 PW=V((0,-.45,-.05));BP=V((0,-.52,.55))
 def pose_(k=1,kn=(0,0,0,0),push=0,sw=(0,0),z=0):
  D={'root':I4};D['paw']=P=about(PW,E3(0,2*sw[1],0),(0,push,0),k)
  for i in range(4):x=-.42+.28*i;D['toe.%d'%i]=P@about((x,-.10,.36),E3(30*kn[i],0,0),(0,-.03*kn[i],-.02*kn[i]))
  D['balloon']=about(BP,E3(sw[0],sw[1],0),(0,0,0),max(.02,min(1,k)));return D
 def knead(f):a=tau*(f-1)/24;w=[.5+.5*sin(a+(0 if i<2 else pi)) for i in range(4)];return pose_(1+.03*sin(2*a),w,.05*sin(2*a),(5*sin(a),8*sin(a+1)))
 def grab(f):t=f-1;k=ease([(0,.02),(4,1.35),(8,.94),(12,1)],t);o=ease([(0,-1.2),(4,-.9),(6,.4),(12,.5)],t);return pose_(k,[o]*4,ease([(0,-.5),(5,.06),(12,0)],t),(20*(1-t/12),8*sin(1)*t/12))
 def letgo(f):t=f-1;k=ease([(0,1),(3,1.15),(12,.02)],t);return pose_(k,[.5-1.6*smoothstep(0,4,t)]*4,-.4*smoothstep(2,12,t),(0,8*sin(1)))
 absclip(rig,'Paw_Let_Go',13,letgo);absclip(rig,'Paw_Grab',13,grab);absclip(rig,'Paw_Knead',25,knead);return root
def mouse():
 # sparks look like mice to a cat. They run along the lightning from her to the tower, on the wire, towards -Y
 root=empty('Spark_Mouse');bones={'root':((0,0,0),(0,0,.1),None),'body':((0,.05,.14),(0,-.20,.16),'root'),'tail':((0,.24,.14),(0,.55,.20),'body')}
 for n,x,y in(('FL',.07,-.12),('FR',-.07,-.12),('BL',.08,.14),('BR',-.08,.14)):bones['leg.'+n]=((x,y,.09),(x,y,.0),'body')
 rig=armature('Mouse_Rig',bones,root);b=B();b.mat='glow';b.bone='body';b.tube([(0,.26,.14),(0,.10,.17),(0,-.12,.16),(0,-.28,.13),(0,-.36,.115)],[.05,.135,.115,.055,.018],'yellow',12,sm=2,ends=True);b.mat='paint'
 for s in(-1,1):b.lathe([(0,.016),(.085,.012),(.092,0),(.085,-.012),(0,-.016)],'pink',12,aim((s*.105,-.10,.285),(s*.35,-1,.25)));b.ball((s*.055,-.255,.175),(.022,.018,.028),'ink',7,5)
 b.ball((0,-.375,.115),(.020,.020,.018),'pink',7,4);b.mat='hot';b.bone='tail';b.tube([(0,.26,.14),(.08,.36,.20),(-.08,.44,.17),(.08,.54,.26),(0,.68,.24)],[.026,.024,.020,.016,.002],'bolt',5)
 for n,x,y in(('FL',.07,-.12),('FR',-.07,-.12),('BL',.08,.14),('BR',-.08,.14)):b.bone='leg.'+n;b.tube([(x,y,.10),(x,y-.01,.03),(x,y-.05,.015)],[.032,.022,.020],'yellow',6,ends=True)
 b.make('Mouse_Mesh',None,rig=rig,sharp=60)
 def run_(f):
  a=tau*(f-1)/8;s=sin(a);D={'root':I4,'body':about((0,0,.14),E3(9*s,0,0),(0,0,.035*abs(sin(a/1))))};D['tail']=D['body']@about((0,.25,.14),E3(-14*s,0,12*cos(a)))
  for n,x,y in(('FL',.07,-.12),('FR',-.07,-.12),('BL',.08,.14),('BR',-.08,.14)):D['leg.'+n]=D['body']@about((x,y,.10),E3((52 if n[0]=='F' else -52)*sin(a+(.4 if n[1]=='L' else 0)),0,0))
  return D
 absclip(rig,'Mouse_Run',9,run_);return root
FILE='lightning-link';LOOPS=('Cat_Zap','Cat_Sulk','Bolt_Crackle','Paw_Knead','Mouse_Run');LIMIT={'Cat_Mesh':12000}
SPOTS={'Cat':[((0,.30,2.18),180,'Roof, middle')]}
INSPECT={'Bolt':(3,1,1),'Link_Paw':(5,0,1),'Spark_Mouse':(-2,0,0)}
def icon_scene():
 show([bpy.data.objects['Cat']]);level(5);play('Cat_Zap');bpy.context.scene.frame_set(1);[setattr(bpy.data.objects['Paw_Balloon_%d'%i],'hide_render',True) for i in COLOR];return [o for o in bpy.data.objects['Cat'].children_recursive if o.type=='MESH' and not o.hide_render],-20,8
def level(n):
 O=bpy.data.objects
 for i in BALL:O['Balloon_%d'%i].hide_render=i>{1:1,2:1,3:2,4:3,5:4}[n]
 for i in COLOR:O['Paw_Balloon_%d'%i].hide_render=i!=min(n,4)
def build():
 collection('Lightning link');return [cat(),bolts(),paw(),mouse()]
