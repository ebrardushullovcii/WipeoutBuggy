# Saw wheels. Real saw fish have a real saw on their nose, so nobody had to build anything: one is clamped into every hub by the tail.
# They get so dizzy. With every level the nose gets longer.
SET=5
from regions5 import R as REG
def fish():
 # sticks out along +X, the hub is at the origin. Everything that spins hangs on SawFish_Body
 root=empty('SawFish');b=B();b.lathe([(.150,-.02),(.160,.0),(.160,.05),(.135,.075),(.09,.08)],['navy','gold','gold','navy'],20,frame(-Z,Y,X))
 for i in range(5):a=tau*i/5;b.lathe([(.020,.06),(.020,.095),(0,.10)],'chrome',6,frame(-Z,Y,X,(0,.118*sin(a),.118*cos(a))))
 b.make('SawFish_Hub',root)
 b=B()
 # tail in the clamp, belly, flat head. z is up when the fish lies on its belly
 rows=[(.05,.035,.075,0),(.13,.045,.055,0),(.24,.085,.085,0),(.36,.135,.115,0),(.48,.165,.118,0),(.60,.165,.095,.0),(.70,.135,.070,.0),(.76,.095,.045,.0),(.79,.05,.03,0)]
 b.loft([((x,0,z),Y*w,Z*h) for x,w,h,z in rows],'fishskin',18,uv=lambda i,j,*a:None) if 0 else b.loft([((x,0,z),Y*w,Z*h) for x,w,h,z in rows],lambda i,j:'fishlt' if 10<=j<=16 else 'fishdk' if 2<=j<=6 else 'fish',18)
 # tail fin behind the clamp jaws, two back fins, wide side fins
 b.prism([(.06,.0),(.16,.0),(.14,.13),(.03,.24),(.02,.12)],.030,'fishdk','fish',.008,frame(X,Z,-Y));b.prism([(.06,.0),(.15,.0),(.11,-.10),(.03,-.17)],.030,'fishdk','fish',.008,frame(X,Z,-Y))
 b.prism([(.50,.09),(.46,.155),(.39,.20),(.31,.215),(.24,.205),(.275,.165),(.27,.12),(.22,.07)],.034,'fishdk','fish',.010,frame(X,Z,-Y))
 for s in(-1,1):b.prism([(.63,s*.11),(.60,s*.20),(.53,s*.285),(.44,s*.325),(.36,s*.315),(.39,s*.25),(.385,s*.18),(.34,s*.10)][::s],.034,'fishdk','fish',.010,T((0,0,-.03),(s*-12,0,0)))
 # one pair of eyes on top and one below, because he is upside down half of the time anyway: dizzy either way
 for z in(1,-1):
  for s in(-1,1):c=V((.635,s*.088,z*.095));b.eye(c,(.070,.074),(.30,s*.16,z),up=X,art='dizzy',n=16,flat=.62,rim='ink')
  b.tube([(.560,-.06*1,z*.128),(.575,0,z*.134),(.560,.06,z*.128)],.0001,'ink',3) if 0 else 0
 # mouth on the edge, tongue flying
 for s in(-1,1):b.tube([(.735,s*.10,-.006),(.70,s*.139,-.004),(.64,s*.160,.004)],[(.009,.017),(.012,.024),(.004,.006)],'mouth',7,sm=2,ends=True)
 b.tube([(.70,.135,-.005),(.68,.205,.012),(.61,.265,-.010),(.53,.275,.020)],[(.030,.012),(.036,.013),(.036,.013),(.020,.009)],'tongue',8,up=Z,sm=3,ends=True)
 # gills
 for s in(-1,1):[b.tube([(.50-.035*i,s*(.160-.002*i),.03),(.485-.035*i,s*(.166-.004*i),-.01)],.006,'fishdk',5,ends=True) for i in range(3)]
 body=b.make('SawFish_Body',root)
 # the saw. One metre long from its own origin, so its X scale is its length in metres
 b=B();n=9;b.on(T((.765,0,0)));b.prism([(0,-.060),(.90,-.046),(.985,-.022),(1.0,0),(.985,.022),(.90,.046),(0,.060)],.034,'blade','steel',.008,None)
 b.tube([(.0,0,0),(.86,0,0)],[(.026,.024),(.016,.021)],'fishlt',8,up=Z,ends=True)
 for i in range(n):
  x=.09+.093*i;w=.058-.014*x;h=.105-.012*i/n
  for s in(-1,1):b.prism([(x-.038,s*w*.8),(x+.036,s*w*.8),(x+.026,s*(w+h))][::s],.030,'blade','chrome',.006,None)
 nose=b.make('SawFish_Nose',body,(.765,0,0))
 # little stars that go round his head, only while he spins
 b=B();b.mat='glow'
 for i in range(5):a=tau*i/5;b.prism(star(.055,.45),.022,'yellow' if i%2 else 'glowgold','gold',.004,T((.60,.30*cos(a),.30*sin(a)))@frame(Y,Z,X)@T(r=(0,0,30*i)))
 st=b.make('SawFish_Stars',root);parts=[body,st]
 for o in parts:o.rotation_mode='XYZ'
 def spin(f):a=tau*(f-1)/8;body.rotation_euler=(a,radians(2.2*sin(a)),radians(2.2*cos(a)));st.rotation_euler=(-a,0,0);st.scale=(1,1,1)
 def rest_(f):
  # finally. He hangs there and breathes
  a=tau*(f-1)/72;st.scale=(.001,)*3;body.rotation_euler=(radians(8*sin(a)),radians(9+2.5*sin(2*a)),radians(3*sin(a+1)));st.rotation_euler=(0,0,0)
 def start(f):
  t=f-1;u=t/24;e=u*u;body.rotation_euler=(tau*3*e*u,radians(9*(1-u)+2.2*sin(tau*3*e*u)*u),radians(2.2*u));st.scale=(max(.001,smoothstep(.5,1,u)),)*3;st.rotation_euler=(-tau*u*u,0,0)
 clip(parts,'Saw_Start',25,start,1);clip(parts,'Saw_Rest',73,rest_,2);clip(parts,'Saw_Spin',9,spin,1);linear('Saw_Spin');return root
def halves():
 # what is left of a surfboard. Cut right between the feet
 root=empty('HalfBoards');out=[]
 for s,nm in((1,'A'),(-1,'B')):
  P=[(.27*sin(t)**.0*(1-abs(q)**2.6)**.5*1.0,q*.98) for q,t in((k/12,1) for k in range(0,13))];P=[(w if w>0 else .012,y) for w,y in P];o=[(-w,y) for w,y in P]+[(w,y) for w,y in P[::-1]];z=[(-.20,.0),(-.13,.05),(-.06,-.02),(.01,.055),(.08,-.01),(.15,.05),(.22,-.02)]
  o=[(x,y) for x,y in o if y>.03]+[(x,y+.012) for x,y in z[::-1]];b=B();b.prism(o,.075,'board','cream',.018,T(r=(0,0,0 if s>0 else 180)),art=('board',-.62,-.05,.62,1.02))
  m=b.make('HalfBoard_'+nm,root);m.rotation_mode='XYZ';out.append(m)
 A,Q=out
 def drift(f):
  # goes with Surfer_Sawn: one foot on each, and they part
  a=tau*(f-1)/24
  for m,s in((A,1),(Q,-1)):m.location=(0,s*(.10+.035*sin(a)),.045+.01*sin(2*a+s));m.rotation_euler=(radians(3*sin(2*a+s)),radians(2*s*sin(a)),radians(4*s*sin(a)));
 def fly(f):
  t=f-1;u=t/20
  for m,s in((A,1),(Q,-1)):m.location=(s*.5*u,s*(.10+1.9*u),.05+6.4*u*(1-u));m.rotation_euler=(radians(500*u*s),radians(90*u),radians(210*u*s))
 clip(out,'Half_Fly',21,fly,1);clip(out,'Half_Drift',25,drift,1);return root
SPOTS={'SawFish':[((1.26,-1.045,.493),0,'Front left wheel')]}
INSPECT={'HalfBoards':(0,2.6,0)}
FILE='saw-wheels';LOOPS=('Saw_Spin','Saw_Rest','Half_Drift');LIMIT={}
def build():
 collection('Saw wheels');return [fish(),halves()]
def icon_scene():
 # short saw, big dizzy eyes
 r=bpy.data.objects['SawFish'];play('Saw_Spin');bpy.context.scene.frame_set(1);bpy.data.objects['SawFish_Nose'].scale.x=.62;r.rotation_euler=(radians(20),radians(24),radians(-14));show([r]);bpy.data.objects['SawFish_Stars'].hide_render=True;return [o for o in r.children_recursive if o.type=='MESH' and 'Stars' not in o.name],0,30
