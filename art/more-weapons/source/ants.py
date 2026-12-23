# Laser headlights. For a hundred years children burned ants with a magnifying glass. The ants remember.
# Now two of them stand on the headlights with a glass of their own.
SET=5
from regions5 import R as REG
def ant(name,cb,sign):
 # origin: middle of the headlight's glass. The light goes along -Y. He stands on top of the lamp, back to the player
 bones={'root':((0,.10,.24),(0,.10,.32),None),'body':((0,.10,.33),(0,.10,.48),'root'),'bum':((0,.16,.40),(0,.33,.46),'body'),'head':((0,.05,.56),(0,.05,.74),'body'),'ant.L':((.05,.04,.74),(.12,.06,.92),'head'),'ant.R':((-.05,.04,.74),(-.12,.06,.92),'head'),'arm.L':((.07,.05,.50),(.05,-.10,.44),'body'),'arm.R':((-.07,.05,.50),(-.05,-.10,.44),'body'),'glass':((0,-.15,.40),(0,-.15,0),'root')}
 rig=armature(name+'_Rig',bones,cb);b=B();b.bone='root'
 # clamp round the lamp: works on every round headlight
 b.tube([(.232*sin(t),.05,.232*cos(t)) for t in(radians(-62+124*i/12) for i in range(13))],(.022,.012),'steel',7,up=Y,ends=True);[b.ball((s*.207,.05,.105),(.022,.026,.022),'gold',7,4) for s in(-1,1)]
 # four legs planted, two arms for the job
 for s in(-1,1):
  for y0,y1 in((.12,.16),(.07,.02)):b.tube([(s*.045,y0,.40),(s*.150,(y0+y1)/2,.43),(s*.135,y1,.245)],[.017,.015,.019],'antdk',6,sm=2,ends=True);b.ball((s*.138,y1-.012,.243),(.028,.036,.016),'orange',7,4)
 b.bone='body';b.ball((0,.10,.42),(.072,.070,.092),'ant',12,8);b.ball((0,.075,.505),(.060,.058,.055),'ant',10,7)
 b.bone='bum';b.ball((0,.275,.435),(.118,.150,.112),'ant',16,10,rot=(18,0,0));[b.tube([(.118*cos(t)*k,y,.435+z+.112*sin(t)*k) for t in(tau*i/18 for i in range(18))],(.010,.007),'antlt',5,up=Y,closed=True) for y,z,k in((.235,-.012,.985),(.325,.018,.93))]
 # a plaster in the middle of his behind: he was there
 b.prism([(-.042,-.018),(.042,-.018),(.042,.018),(-.042,.018)],.016,'plaster','cream',.003,aim((.021,.420,.487),(.06,1,.42))@T(r=(0,0,38)),art=('plaster',-.042,-.018,.042,.018))
 b.bone='head';c=V((0,.03,.645));b.ball(c,(.128,.112,.108),'ant',16,10)
 for s in(-1,1):b.eye(c+V((s*.060,-.074,.018)),(.048,.054),(s*.42,-1,-.05),look=(-.08*s,-.28),art='eyemad',n=16,flat=.62,rim='antdk');b.tube([(s*.016,-.092,.708),(s*.060,-.088,.728),(s*.108,-.052,.738)],[(.007,.010),(.012,.016),(.004,.004)],'ink',7,sm=2,ends=True);b.tube([(s*.030,-.072,.568),(s*.050,-.120,.550),(s*.012,-.138,.545)],[.014,.011,.003],'antdk',6,sm=2,ends=True)
 # helmet from a bottle cap, with a strap
 b.on(T((0,.045,.735),(12,0,0)));n=18;b.lathe([(.128,-.028),(.118,.0),(.112,.030),(.094,.040),(0,.042)],'red' if sign else 'lime',n*2,ring:=None) if 0 else b.lathe([(.126,-.028),(.116,.0),(.112,.030),(.094,.040),(0,.042)],'red' if sign else 'teal',26);[b.ball((.122*cos(t),.122*sin(t),-.012),(.012,.012,.020),'red' if sign else 'teal',5,4) for t in(tau*i/18 for i in range(18))];b.disc((0,0,.043),Z,.066,'five',16);b.M=b.stack.pop()
 for s,nm in((1,'ant.L'),(-1,'ant.R')):
  # one of the feelers has burned off half way and still smokes
  b.bone=nm;sh=.55 if s>0 else 1;b.tube([(s*.070,.015,.715),(s*.125,-.01,.715+.13*sh),(s*.150,-.045,.715+.20*sh)],[.011,.009,.008],'antdk',6,sm=2,ends=True);b.ball((s*.152,-.048,.715+.205*sh),(.020,.020,.020) if s<0 else (.014,.014,.016),'antdk' if s<0 else 'scorch',7,5)
 for s,nm in((1,'arm.L'),(-1,'arm.R')):b.bone=nm;b.tube([(s*.050,.045,.500),(s*.120,-.005,.462),(s*.020,-.120,.440+.055*(s>0))],[.016,.014,.018],'antdk',7,sm=2,ends=True)
 # the glass hangs in front of the lamp, handle up into his hands
 b.bone='glass';b.lathe([(.020,.225),(.026,.24),(.026,.27),(.022,.29),(.030,.33),(.032,.47),(.026,.53),(0,.54)],['gold','gold','wood','wood','wood','wood','gold'],10,T((0,-.150,0)));b.ring((0,-.150,0),.215,.026,'gold',28,8,M=T(r=(90,0,0))) if 0 else b.tube([(.215*sin(t),-.150,.215*cos(t)) for t in(tau*i/28 for i in range(28))],(.030,.024),'gold',8,up=Y,closed=True)
 b.make(name+'_Mesh',None,rig=rig,sharp=60)
 b=B();b.bone='glass';b.mat='glass';b.disc((0,-.167,0),-Y,.200,'lens',24,bulge=.030);b.disc((0,-.133,0),Y,.200,'lens',24,bulge=.030);b.make(name+'_Lens',None,rig=rig,sharp=180)
 if sign:
  b=B();b.bone='body';b.tube([(-.10,.17,.44),(-.17,.21,1.02)],.010,'wood',6);b.prism([(-.165,-.083),(.165,-.083),(.165,.083),(-.165,.083)],.014,'remember','ink',.004,BACK((-.165,.225,.98))@T(r=(0,0,-6)),art=('remember',-.165,-.083,.165,.083));b.make(name+'_Sign',None,rig=rig)
 em=empty(name+'_Beam',None,size=.12);em.parent=rig;em.parent_type='BONE';em.parent_bone='glass';em.matrix_world=Matrix.Translation((0,-.185,0))
 N0=V((0,.06,.55));GL=V((0,-.150,.47));BP=V((0,.10,.36))
 def P_(bd=(0,0,0),dz=0,hd=(0,0,0),bum=(0,0),an=(0,0),gl=(0,0,0),go=(0,0,0),al=0):
  D={'root':I4};D['body']=about(BP,E3(*bd),Z*dz);D['bum']=D['body']@about((0,.16,.42),E3(bum[0],0,bum[1]));D['head']=D['body']@about(N0,E3(*hd))
  for s,nm in((1,'ant.L'),(-1,'ant.R')):D[nm]=D['head']@about((s*.07,.015,.715),E3(an[0],s*an[1],0))
  D['glass']=about(GL,E3(*gl),V(go));g=D['glass']@V((0,-.150,.44))-V((0,-.150,.44))
  for s,nm in((1,'arm.L'),(-1,'arm.R')):
   a0=D['body']@V((s*.050,.045,.50));h0=V((s*.02,-.120,.44+.055*(s>0)));h1=h0+g;d0=h0-V((s*.05,.045,.50));d1=h1-a0;D[nm]=Matrix.Translation(a0)@(d0.rotation_difference(d1)).to_matrix().to_4x4()@Matrix.Translation(-V((s*.05,.045,.50)))
  return D
 PH=0 if sign else pi
 def aim_(f):
  # moves the glass a hair, squints, giggles with his behind
  a=tau*(f-1)/48;return P_((7+2*sin(2*a),2*sin(a),0),.006*sin(4*a),(12+3*sin(2*a+PH),6*sin(a+PH),7*sin(a+PH)),(7*sin(4*a),6*sin(2*a)),(9*sin(4*a+1),5*sin(2*a)),(1.4*sin(2*a+PH),0,1.6*sin(a+PH)),(.006*sin(a),.008*sin(2*a),.004*sin(3*a)))
 def got(f):
  # one less. Looks over at the other one and nods
  t=f-1;u=smoothstep(0,5,t)*(1-smoothstep(18,24,t));nod=sin(t*1.05)*u;b0=P_;a=0;s=-1 if sign else 1
  return P_((7-10*u,0,s*14*u),.03*abs(sin(t*1.05))*u,(12-14*u+16*nod,3*0+6*sin(PH)*0,7*sin(PH)+s*40*u),(14*nod,16*sin(t*1.6)*u),(9*sin(1)+18*nod,0),(1.4*sin(PH),0,1.6*sin(PH)),(0,0,0))
 absclip(rig,name+'_Got_One',25,got);absclip(rig,name+'_Aim',49,aim_)
def ants():
 out=[]
 for n,s in(('Ant_L',True),('Ant_R',False)):e=empty(n);ant(n,e,s);out.append(e)
 return out
def beam():
 # 24 m of light, 1 m to each side at size 1: length by Y, width by X and Z. From the glass along -Y
 root=empty('LaserBeam');b=B();b.mat='glow';n=16
 b.tube([(0,0,0),(0,-.5,0),(0,-2,0),(0,-22,0),(0,-24,0)],[.12,.15,.20,.26,.02],'lasercore',12);b.make('LaserBeam_Core',root,sharp=180);b=B();b.mat='glass';b.tube([(0,0,0),(0,-.8,0),(0,-3,0),(0,-22,0),(0,-24,0)],[.18,.34,.52,.62,.06],'laser',14);b.make('LaserBeam_Glow',root,sharp=180)
 b=B();b.mat='glow'
 for i in range(9):y=-1.6-2.5*i;r=.40+.030*i;b.tube([(r*sin(t),y,r*cos(t)) for t in(tau*k/18 for k in range(18))],(.045,.030),'laser' if i%2 else 'glowgold',5,up=Y,closed=True)
 rg=b.make('LaserBeam_Rings',root);b=B();q=random.Random(4)
 for i in range(16):y=-1-1.42*i;a=i*2.4;r=.55+.22*q.random();b.prism(globals()['star'](.10+.05*q.random(),.38,4),.02,'glowgold' if i%3 else 'lasercore','glowgold',.004,T((r*cos(a),y,r*sin(a)))@frame(X,Z,-Y)@T(r=(0,0,30*i)))
 b=b;sp=b.make('LaserBeam_Sparks',root) if 0 else None;al=[o for o in root.children]
 for o in al:o.rotation_mode='XYZ'
 co,gl=[bpy.data.objects['LaserBeam_'+k] for k in('Core','Glow')]
 def on_(f):
  # rings run away from the car: 2 steps per loop, so the loop closes
  a=tau*(f-1)/12;rg.location=(0,-4.0*(f-1)/12,0);rg.scale=(1,.80,1);k=1+.10*sin(a);co.scale=(k,1,k);k=1+.08*sin(2*a+1);gl.scale=(k,1,k);rg.rotation_euler=(0,0,0)
 clip(al,'Beam_On',13,on_,1);linear('Beam_On');return root
def spot():
 # where the light hits: a burning mark on the ground, 1 m in radius
 root=empty('BurnSpot');b=B();n=26;v0,f0=len(b.v),len(b.f);G=[[b.vt((r*cos(tau*i/n)*(1+.05*sin(5*tau*i/n)),r*sin(tau*i/n)*(1+.05*sin(5*tau*i/n)),z)) for i in range(n)] for r,z in((.30,.030),(.70,.034),(1.0,.004))]
 U=lambda i:(.5+b.v[i].x*.47,.5+b.v[i].y*.47);b.fc(G[0],'burn',[U(i) for i in G[0]])
 for A,C in zip(G,G[1:]):
  for i in range(n):j=(i+1)%n;q=[A[i],C[i],C[j],A[j]];b.fc(q,'burn',[U(k) for k in q])
 b.close(v0,f0,Z);m=b.make('BurnSpot_Mark',root,sharp=180);b=B();b.mat='glow'
 for i in range(9):a=tau*i/9;r=.42+.16*(i%2);h=.26+.14*((i*.618)%1);b.tube([(r*cos(a),r*sin(a),.0),(r*1.05*cos(a+.10),r*1.05*sin(a+.10),h*.55),(r*.95*cos(a),r*.95*sin(a),h)],[.085,.070,.002],'laser' if i%3 else 'glowgold',7,sm=2)
 fl=b.make('BurnSpot_Flames',root)
 for o in(m,fl):o.rotation_mode='XYZ'
 def burn(f):a=tau*(f-1)/12;fl.scale=(1+.05*sin(a),1+.05*cos(a),1+.22*sin(2*a));fl.rotation_euler=(0,0,radians(10*sin(a)));m.scale=(1,1,1)
 clip([m,fl],'Burn_Loop',13,burn,1);return root
SPOTS={'Ant_L':[((.493,-1.70,.953),0,'Headlights')],'Ant_R':[((-.493,-1.70,.953),0,'Headlights')]}
INSPECT={'Ant_R':(-1,0,0),'LaserBeam':(3,0,1),'BurnSpot':(-3,0,0)}
FILE='laser-headlights';LIMIT={};LOOPS=('Ant_L_Aim','Ant_R_Aim','Burn_Loop')   # Beam_On ends two rings further on, which looks the same
def build():
 collection('Laser headlights');MAT['glass'].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value=.42;return [*ants(),beam(),spot()]
def icon_scene():
 # one of them up close, one huge eye behind the glass
 r=bpy.data.objects['Ant_R'];play('Ant_R_Aim');bpy.context.scene.frame_set(5);P_=bpy.data.objects['Ant_R_Rig'].pose.bones;P_['head'].scale=(1.55,)*3;P_['glass'].scale=(1.10,)*3;r.rotation_euler.z=radians(-24);b=B();b.mat='glow'
 with b.at((.10,-.62,-.30),(0,0,0)):b.prism(star(.20,.42,8),.05,'glowgold','laser',.01,FRONT())
 g=b.make('icon spark');show([r,g]);return [bpy.data.objects['Ant_R_Mesh'],bpy.data.objects['Ant_R_Lens'],g],0,10
