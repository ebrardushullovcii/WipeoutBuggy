# The fifteen reaction stickers of endless mode. Only the figure is rendered here, finish.py puts the two halves of the mix behind it.
# ONLY="popsicle geyser" PX=360 SPP=8 python stickers.py  (needs bpy 5.3.1), or blender -b --factory-startup -P stickers.py
import os
HERE_=os.path.dirname(os.path.abspath(__file__));ICONS=os.path.join(os.path.dirname(os.path.dirname(HERE_)),'icons','source','common.py')
_g=__file__;__file__=ICONS;HERE=os.path.dirname(ICONS);exec(open(ICONS,encoding='utf8').read());__file__=_g
OUT=os.path.dirname(HERE_)+'/work/raw';os.makedirs(OUT,exist_ok=True)
exec(open(HERE_+'/people.py',encoding='utf8').read())
def clear(name,col,alpha,rough=.12,glow=0):
 # see-through paint: ice and bubbles
 m=bpy.data.materials.new('M_'+name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];c=[(int(col[i:i+2],16)/255)**2.2 for i in(0,2,4)];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Alpha'].default_value=alpha;b.inputs['Roughness'].default_value=rough;b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=glow;MATS.append(name);MAT[name]=m
def paints():
 clear('ice','4cc0f4',.62,.10,.12);clear('icelt','c4f0ff',.90,.12,.14);clear('block','7fd4f8',.34,.08,.10);clear('film','c8f2ff',.07,.05,.2);tint('storm','55688a',.7);tint('stormlt','8597b8',.7);tint('potato','c98a4a',.8);tint('foil','b9c9d6',.28)
rnd=random.Random
def bolt(b,p,q,w=.5,sw='yellow',z=.16,side=None):
 # the classic flash from p down to q, flat towards side. w: width as a part of its length
 p,q=V(p),V(q);d=p-q;L=d.length/2;u=d.normalized();s=V(side or(0,-1,0));s=(s-u*s.dot(u)).normalized();x=u.cross(s)
 b.prism([(a*L*w*1.6,c*L) for a,c in((.18,1.0),(-.60,-.16),(-.08,-.12),(-.24,-1.0),(.60,.26),(.08,.18))],z,sw,bev=.025,M=Matrix.Translation((p+q)/2)@Matrix((x,u,x.cross(u))).transposed().to_4x4())
def gstar(b,c,r,M=None,cols=('yellow','yellow','gold'),q=.55):m0=b.mat;b.mat='paint';puffstar(b,r,r*.42,q=q,cols=cols,M=T(c)@(M or FRONT()));b.mat=m0
def puffs(b,P,sw):
 for (x,y,z,r) in P:b.ball((x,y,z),(r,r,r*.95),sw,18,11)
def drop(b,c,d,r,sw='water'):
 # a drop flying along d, thick end first
 with b.on(aim(c,d)):b.lathe([(0,-2.3),(.20,-1.6),(.55,-.75),(.92,0),(1,.38),(.80,.80),(.42,1.03),(0,1.12)] and [(r*a,r*z) for a,z in((0,-2.3),(.20,-1.6),(.55,-.75),(.92,0),(1,.38),(.80,.80),(.42,1.03),(0,1.12))],sw,16)
def shard(b,c,r,seed,sw='white',mat='icelt'):
 # an ice cube that has seen better days
 g=rnd(seed);m0=b.mat;b.mat=mat;b.box((r*g.uniform(1.4,2),r*g.uniform(1.2,1.8),r*g.uniform(1.3,2)),'white',r*.22,T(c,(g.uniform(0,360),g.uniform(0,360),g.uniform(0,360))));b.mat=m0
CURL={'thigh.L':(.35,-1,.75),'calf.L':(.0,-.25,-1),'foot.L':(.1,-1,-.35),'thigh.R':(-.35,-1,.75),'calf.R':(0,-.25,-1),'foot.R':(-.1,-1,-.35)}
STAR={'upperarm.L':(1,-.1,.75),'forearm.L':(.8,-.1,1),'hand.L':(.7,-.1,1),'upperarm.R':(-1,-.1,.75),'forearm.R':(-.8,-.1,1),'hand.R':(-.7,-.1,1),'thigh.L':(.85,-.25,-.9),'calf.L':(.7,0,-1),'thigh.R':(-.85,-.25,-.9),'calf.R':(-.7,0,-1)}
FEAR=dict(eyes='wide',pupil=.62,brow=(30,.022))
def popsicle(b):
 # rounded bar with two bites out of the top right corner: the outline is measured from the middle, so it can never fold over
 w,top,c0=.90,2.42,V((0,1.30));P=[(-w,.0),(w,.0)]
 for a in np.linspace(radians(-20),radians(200),110):
  u=V((cos(a),sin(a)));r=.05
  while True:
   q=c0+u*r;out=abs(q.x)>w or (q.y>top-w and hypot(q.x,q.y-(top-w))>w) or any(hypot(q.x-x,q.y-y)<R for x,y,R in((1.02,1.80,.30),(.74,2.18,.30),(.36,2.50,.26)))
   if out or r>2:break
   r+=.004
  P.append(tuple(q))
 b.mat='ice';b.prism(P,.80,'white',bev=.07,M=FRONT((0,.12,0)));b.mat='paint'
 b.box((.36,.15,1.0),'wood',.06,T((0,.12,-.42)));b.ball((0,.12,-.90),(.18,.075,.13),'wood',14,8)
 b.mat='icelt'
 for x,l,r in((-.66,.30,.11),(-.34,.17,.09),(.44,.36,.12),(.72,.16,.09)):b.tube([(x,-.05,.12),(x,-.05,-l*.5),(x,-.05,-l)],[r*.8,r*.62,r],'white',12,sm=3,ends=True)
 b.mat='paint';b.tube([(-.74,-.31,.35),(-.76,-.31,.85),(-.70,-.31,1.30)],[.02,.05,.02],'white',8,sm=3)
 person('kip',mouth='grit',look_at=(0,0),**FEAR,aim={'upperarm.L':(1,-.55,.05),'forearm.L':(.25,-.9,.9),'hand.L':(.2,-.3,1),'upperarm.R':(-1,-.55,.05),'forearm.R':(-.25,-.9,.9),'hand.R':(-.2,-.3,1),'thigh.L':(.25,-.3,-1),'thigh.R':(-.25,-.3,-1)},M=T((-.05,.02,-.02),(0,-5,0)),head=1.42,hands=1.4)
 return (10,3)
def geyser(b):
 b.mat='paint'
 b.loft([((0,0,z),X*r,Y*r) for r,z in((1.02,-.02),(.98,.10),(.80,.24),(.56,.30),(.42,.22),(.30,.05))],'peel',26)
 g=rnd(4)
 for i in range(9):a=tau*i/9+.2;b.ball((.92*cos(a),.92*sin(a),.09),g.uniform(.10,.19),'cocolt' if i%3 else 'peel',10,6)
 b.mat='water';b.loft([((.03*sin(z*5),0,z),X*r,Y*r) for r,z in((.44,.1),(.37,.35),(.33,.65),(.35,.95),(.44,1.15),(.62,1.30))],'WATER',24,uv=lambda u,v:(u*2%1,v));b.mat='paint'
 for i in range(5):a=tau*i/5+.3;b.tube([(.36*cos(a+t*1.6),.36*sin(a+t*1.6),.25+t*.9) for t in np.linspace(0,1,6)],[.02,.05,.06,.06,.06,.03],'foam',8,sm=2)
 puffs(b,[(.62*cos(a),.50*sin(a),1.36+.06*sin(3*a),.30+.05*sin(2*a+1)) for a in np.linspace(0,tau,9)[:-1]]+[(0,0,1.40,.45)],'foam')
 puffs(b,[(-.52,-.35,.30,.20),(-.76,-.2,.42,.14),(.55,-.38,.28,.22),(.84,-.2,.40,.13)],'foam')
 for x,z,r,dx in((-1.02,1.02,.14,-.5),(1.05,1.05,.15,.5),(-.76,.72,.10,-.4),(.76,.70,.09,.4)):drop(b,(x,-.1,z),(dx,0,-1),r,'aqua')
 person('june',mouth='yell',look_at=(0,-.028),**FEAR,aim={'upperarm.L':(1,-.1,.9),'forearm.L':(.4,-.1,1),'hand.L':(.6,0,1),'upperarm.R':(-1,-.1,.9),'forearm.R':(-.4,-.1,1),'hand.R':(-.6,0,1),'thigh.L':(.75,-1,.25),'calf.L':(.5,-.7,.35),'foot.L':(.3,-.4,1),'thigh.R':(-.75,-1,.25),'calf.R':(-.5,-.7,.35),'foot.R':(-.3,-.4,1)},M=T((0,0,.92),s=1.06),head=1.55,hands=1.35)
 return (8,4)
def conga(b):
 # they face -Y in a line, the camera stands at their front left. The shock hops from head to head
 n=view(50,6);tops=[]
 for i,(l,m,e) in enumerate((('coco','joy','happy'),('bo','yell','wide'),('june','joy','spiral'))):
  y=i*1.02;first=i==0
  arm={'upperarm.L':(.40,-1,.15),'forearm.L':(-.05,-1,.10),'hand.L':(-.1,-1,-.15),'upperarm.R':(-.35,-1,.25),'forearm.R':(.10,-1,.12),'hand.R':(.1,-1,-.15)} if not first else {'upperarm.L':(1,-.3,.4),'forearm.L':(.35,-.3,1),'hand.L':(.2,0,1),'upperarm.R':(-1,-.3,.6),'forearm.R':(-.25,-.1,1),'hand.R':(-.2,0,1)}
  leg={'thigh.L':(1,-.35,-.10),'calf.L':(1,-.25,-.30),'foot.L':(.7,-.5,.75),'thigh.R':(-.12,-.1,-1),'calf.R':(.05,.05,-1)}
  z=(0,.12,0)[i];person(l,mouth=m,eyes=e,pupil=.62,brow=(24,.02),aim={**arm,**leg},turn={'spine':(0,-10,0),'chest':(0,-6,0),'head':(0,10,26)},M=T((0,y,z),(0,6,0)),head=1.46,hands=1.3);tops.append(V((.10,y-.08,2.36+z)))
 for p,q in zip(tops,tops[1:]):m=(p+q)/2;bolt(b,m+V((0,.34,.52)),m+V((0,-.30,-.22)),.62,side=n)
 return (50,6)
def bubble_trouble(b):
 v=view(6,3);R4=aim((0,0,1.25),v)
 b.mat='film';b.ball((0,0,1.25),1.30,'white',40,24);b.mat='paint';b.ring((0,0,0),1.30,.045,'white',56,8,M=R4)
 for a0,a1,r,w in((105,158,1.10,.055),(168,176,1.10,.05),(-60,-28,1.13,.04)):
  b.tube([R4@V((r*cos(radians(a)),r*sin(radians(a)),.62)) for a in np.linspace(a0,a1,9)],[w*.5]+[w]*7+[w*.5],'white',8,ends=True)
 # a sea urchin is waiting
 c=V((1.02,-.30,-.18));b.ball(c,.36,'navy',18,11);g=rnd(3)
 for i in range(64):
  z=1-2*(i+.5)/64;a=i*2.39996;d=V((sqrt(1-z*z)*cos(a),sqrt(1-z*z)*sin(a),z));q=c+d*.30;b.tube([q,q+d*g.uniform(.26,.36)],[.052,.006],'coral' if i%4==0 else 'navy',6)
 person('bo',mouth='oh',look_at=(.030,-.034),**FEAR,aim={'upperarm.L':(1,-.4,.5),'forearm.L':(.9,-.5,.8),'hand.L':(.2,-.3,1),'upperarm.R':(-1,-.4,.7),'forearm.R':(-.6,-.5,1),'hand.R':(-.2,-.3,1),'thigh.L':(.6,-1,.35),'calf.L':(.7,-.1,-1),'foot.L':(.3,-1,.2),'thigh.R':(-.7,-1,.1),'calf.R':(-.6,.2,-1),'foot.R':(-.3,-1,.2)},turn={'head':(8,0,14)},M=T((.22,.0,.16),(0,-12,0),1.02),head=1.55,hands=1.35)
 return (6,3)
def belly_flop(b):
 b.mat='water';b.lathe([(1.62,-.05),(1.70,.05),(1.52,.12),(.9,.08),(0,.06)],'WATER',40,uv=lambda u,v:(abs(2*u-1),v))
 n=15      # the crown of the splash
 for i in range(n):
  a=tau*(i+.5)/n;r=1.38;h=.74+.24*sin(i*2.3);d=V((cos(a),sin(a),0));t=V((-sin(a),cos(a),0));w=.33
  if d.y<-.35:h*=.5
  b.mat='water';b.loft([(d*r,t*w,d*.14),(d*(r+.08)+Z*h*.35,t*w*.86,d*.12),(d*(r+.24)+Z*h*.72,t*w*.50,d*.10),(d*(r+.38)+Z*h,t*.12,d*.08),(d*(r+.44)+Z*h*1.08,t*.0,d*.0)],'WATER',12)
  b.mat='paint';b.ball(d*(r+.48)+Z*(h*1.10+.12),.10+.035*(i%3),'aqua' if i%2 else 'foam',12,8)
 puffs(b,[(1.30*cos(a),1.30*sin(a),.12,.18+.04*sin(5*a)) for a in np.linspace(0,tau,17)[:-1]],'foam')
 # flat as a board, seen from the side, his face to us
 A={'upperarm.L':(1,-.35,.75),'forearm.L':(.9,-.5,1),'hand.L':(.8,-.4,1),'upperarm.R':(-1,.25,.55),'forearm.R':(-.9,.35,.8),'hand.R':(-.8,.3,1),'thigh.L':(.55,.10,-1),'calf.L':(.5,.40,-1),'foot.L':(.2,.8,-1),'thigh.R':(-.55,.25,-1),'calf.R':(-.5,.65,-1),'foot.R':(-.2,1,-.8)}
 R3=Euler((radians(86),0,radians(-68)),'XYZ').to_matrix();L=lambda q:R3.transposed()@V(q)
 person('luna',mouth='grit',eyes='spiral',brow=(30,.02),aim=A,gaze=(L((-.25,-1,.30)),L((-.45,.0,1))),turn={'chest':(-10,0,0),'neck':(-10,0,0)},M=Matrix.Translation((1.08,.05,.92))@R3.to_4x4()@T(s=1.34),head=1.42,hands=1.5)
 return (0,24)
def ice_crack(b):
 # lower half of the block still stands, with a torn edge
 n=20;g=rnd(8);E=[(.46+.30*g.random()+(.16 if i%2 else -.08)) for i in range(n)];b.mat='ice'
 sq=lambda a,r:(r*copysign(abs(cos(a))**.5,cos(a)),r*.82*copysign(abs(sin(a))**.5,sin(a)))
 for lo,hi,s in((1.0,.80,1),):
  v0,f0=len(b.v),len(b.f);A=[tau*i/n for i in range(n)];o0=[b.vt((*sq(a,.98),0)) for a in A];o1=[b.vt((*sq(a,.96),E[i])) for i,a in enumerate(A)];i1=[b.vt((*sq(a,.74),E[i]-.05)) for i,a in enumerate(A)];i0=[b.vt((*sq(a,.74),.10)) for a in A]
  for q,w in((o0,o1),(o1,i1),(i1,i0)):
   for i in range(n):b.fc([q[i],q[(i+1)%n],w[(i+1)%n],w[i]],'white')
  b.fc(i0,'white');b.fc(o0[::-1],'white');b.close(v0,f0)
 for i in range(15):
  a=radians(-28+236*i/14);r=1.20+.30*(i%2)+.06*sin(i*3);shard(b,(r*cos(a),-.15+.3*(i%3)*.5,1.40+r*.95*sin(a)),.15+.06*((i*5)%3),i)
 b.mat='paint'
 for a in(20,62,118,160):
  d=V((cos(radians(a)),0,sin(radians(a))));c=V((0,.2,1.25));b.tube([c+d*1.24,c+d*1.46],[.012,.05],'white',8,ends=True)
 person('coco',mouth='joy',eyes='wide',pupil=.9,brow=(16,.03),aim={**STAR,'thigh.L':(.35,-.3,-1),'calf.L':(.2,.1,-1),'thigh.R':(-.35,-.3,-1),'calf.R':(-.2,.1,-1)},M=T((0,-.04,.12),s=1.1),head=1.50,hands=1.4)
 return (8,8)
def brain_freeze(b):
 # only head, shoulders and hands: finish.py lets the disc cut him off
 person('finn',mouth='grit',eyes='shut',brow=(26,.012),aim={'upperarm.L':(1,-.55,-.05),'forearm.L':(-.30,-.25,1),'hand.L':(-.35,.05,1),'upperarm.R':(-1,-.55,-.05),'forearm.R':(.30,-.25,1),'hand.R':(.35,.05,1)},head=1.15,hands=1.25)
 b.mat='block';b.box((.96,.86,.56),'white',.10,T((0,-.08,2.13),(0,-5,0)),3)      # his hair, on ice
 g=rnd(5);b.mat='icelt'
 for x,l,r in((-.42,.30,.075),(-.29,.15,.055),(-.19,.09,.045),(.16,.08,.045),(.27,.17,.06),(.41,.34,.08)):p=V((x,-.44,1.90+.0875*x));b.tube([p+Z*.06,p-Z*l*.4,p-Z*l],[r,r*.65,.004],'white',10)
 b.mat='paint';b.tube([(-.36,-.53,2.30),(-.38,-.53,2.18),(-.37,-.53,2.05)],[.02,.042,.02],'white',8,sm=3)
 for i in range(6):      # the front stays free for the ice
  a=radians(-38+256*i/5);p=T((0,-.08,2.36),(24,-6,0))@V((.86*cos(a),.80*sin(a),0));gstar(b,p,.19,M=FRONT()@T(r=(0,0,25*sin(i*2))))
 return (0,4)
def hail_yes(b):
 P=[(0,0,.95,.62),(-.62,.02,.86,.46),(.62,.02,.86,.46),(-1.02,.05,.78,.30),(1.02,.05,.78,.30),(-.34,-.30,.80,.44),(.36,-.30,.80,.44),(0,-.42,.74,.38),(-.78,-.22,.70,.32),(.78,-.22,.70,.32),(-.4,.28,1.05,.45),(.4,.28,1.05,.45)]
 puffs(b,P,'foam');b.mat='stormlt';puffs(b,[(x,y+.02,z-.13,r*.95) for x,y,z,r in P[:10]],'cream');b.mat='paint'
 g=rnd(2)
 for i,(x,z,r) in enumerate(((-.92,.16,.16),(-.50,-.20,.20),(.46,-.16,.19),(.94,.10,.15),(-.86,-.46,.17),(.06,-.52,.21),(.72,-.60,.18),(-.36,-.80,.15))):
  b.mat='icelt';b.ball((x,-.25,z),r,'white',12,7);b.mat='paint'
 person('kip',mouth='joy',eyes='happy',brow=(4,.03),aim={'upperarm.L':(1,-.1,.55),'forearm.L':(.15,-.15,1),'hand.L':(.0,-.05,1),'upperarm.R':(-1,-.1,.55),'forearm.R':(-.15,-.15,1),'hand.R':(0,-.05,1),'thigh.L':(.3,-.3,-1),'thigh.R':(-.3,-.3,-1)},turn={'head':(-6,0,0)},M=T((0,0,.06)),head=1.62,hands=1.6)
 return (6,3)
def curling(b):
 b.lathe([(0,0),(.62,.0),(.90,.10),(1.04,.30),(1.05,.38),(1.05,.46),(1.02,.58),(.86,.74),(.55,.80),(0,.80)],['slate','slate','slate','grey','cream','grey','slate','slate','slate'],40)
 # he lies on the stone, and the handle is on him
 A={'upperarm.L':(1,0,.75),'forearm.L':(.8,-.3,1),'hand.L':(.6,-.2,1),'upperarm.R':(-1,0,.75),'forearm.R':(-.8,-.3,1),'hand.R':(-.6,-.2,1),'thigh.L':(.35,.05,-1),'calf.L':(.25,.65,-1),'foot.L':(.1,1,-.5),'thigh.R':(-.35,.05,-1),'calf.R':(-.25,.35,-1),'foot.R':(-.1,1,-.5)}
 person('finn',mouth='joy',eyes='wide',pupil=.8,brow=(22,.03),aim=A,turn={'head':(-62,0,0),'neck':(-10,0,0)},M=T((0,.98,1.06),(84,0,0),1.08),head=1.48,hands=1.4)
 b.tube([(.05,.55,1.15),(.05,.55,2.05),(-.05,.55,2.40),(-.40,.50,2.52),(-.85,.42,2.50)],[.11,.11,.125,.15,.15],'red',14,sm=4,ends=True);b.ring((.05,.55,1.34),.16,.06,'chrome',18,8)
 p,q=V((-1.20,-.95,.06)),V((-1.42,.05,1.95));b.tube([p,q],.065,'yellow',10,ends=True);M=aim(p,q-p,up=X);b.box((.72,.24,.15),'red',.05,M@T((0,0,.02)))
 for i in range(11):x=-.31+.062*i;b.tube([M@V((x,0,-.02)),M@V((x*1.12,0,-.26))],[.052,.04],'cream' if i%2 else 'peel',6)
 puffs(b,[(-.70,-1.22,.04,.17),(-.42,-1.26,.07,.12),(-1.62,-1.0,.02,.14),(-.95,-1.36,.0,.12)],'foam')
 return (-24,16)
def popkernel(b,c,r,seed):
 g=rnd(seed);n=5
 for i in range(n):a=tau*i/n+g.random();b.ball((c[0]+r*.62*cos(a),c[1]+r*.55*sin(a)*.8,c[2]+r*.5*sin(a*1.3+seed)),r*g.uniform(.52,.70),'flesh' if i%4 else 'peel',10,7)
 b.ball((c[0],c[1]-r*.3,c[2]-r*.35),r*.34,'yellow',8,6)
def popcorn(b):
 n=32;b.loft([((0,0,z),X*r,Y*r) for r,z in((.66,0),(.70,.10),(.86,1.02),(.90,1.10),(.92,1.16),(.86,1.18),(.80,1.05))],lambda i,j:'red' if (j//2)%2 else 'white',n)
 g=rnd(9)
 for i in range(30):
  a=i*2.4;r=.80*sqrt((i+.5)/30);popkernel(b,(r*cos(a),r*sin(a),1.20+.20*(1-r*r)+.05*g.random()),.19,i)
 for i,(x,z) in enumerate(((-1.10,1.52),(1.12,1.58),(-1.08,2.52),(1.10,2.55),(-1.04,.98),(1.08,.92))):popkernel(b,(x,-.15,z),.17+.03*(i%2),40+i)
 person('coco',mouth='joy',eyes='wide',pupil=.85,brow=(18,.03),aim={'upperarm.L':(1,-.2,.85),'forearm.L':(.5,-.2,1),'hand.L':(.5,0,1),'upperarm.R':(-1,-.2,.85),'forearm.R':(-.5,-.2,1),'hand.R':(-.5,0,1)},turn={'head':(-4,8,0)},M=T((0,-.02,.50)),head=1.62,hands=1.5)
 return (6,8)
def balloon(b):
 n=32;R=.94;c=V((0,0,.62));col=('orange','cream','red','cream')
 b.loft([(c+Z*(-R*.98*cos(t)),X*(R*sin(t)**.92 if 0<t<pi else .2),Y*(R*sin(t)**.92 if 0<t<pi else .2)) for t in np.linspace(.20,pi-.24,16)],lambda i,j:col[(j//2)%4],n)
 b.ring((0,0,1.50),.27,.07,'yellow',26,8)
 for s in(-1,1):b.ring((0,0,0),.23,.06,'yellow',22,8,M=aim((s*.34,-.10,-.27),(s*.30,-.05,-1)))
 A={'upperarm.L':(1,-.2,.35),'forearm.L':(.55,-.35,1),'hand.L':(.4,-.1,1),'upperarm.R':(-1,-.2,.35),'forearm.R':(-.55,-.35,1),'hand.R':(-.4,-.1,1)}
 person('kip',mouth='oh',look_at=(0,-.036),**FEAR,aim=A,turn={'head':(10,0,0)},M=T((0,0,.74)),head=1.65,hands=1.5)
 # legs hang far below, on a second copy cut at the thighs
 o,_,_=person('kip',aim={'thigh.L':(.25,-.05,-1),'calf.L':(.35,.12,-1),'foot.L':(.5,-1,-.3),'thigh.R':(-.25,-.1,-1),'calf.R':(-.2,.25,-1),'foot.R':(-.4,-1,-.3)},M=T((0,0,-.76)),name='Legs');bm=bmesh.new();bm.from_mesh(o[0].data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>.62],context='VERTS');bm.to_mesh(o[0].data);bm.free();o[0].location.x=0
 for x,z,r in((-.98,-.55,.20),(-.74,-.72,.15),(.98,-.58,.18),(.72,-.78,.13)):b.ball((x,0,z),r,'foam',14,8)
 return (4,-4)
def mitt(b,M,s):
 with b.on(M):
  b.tube([(0,0,-.42),(0,0,-.20),(0,0,.05),(0,-.02,.32),(0,-.04,.52)],[(.22,.17),(.22,.17),(.30,.19),(.31,.18),(.18,.13)],'red',16,up=Y,sm=4,ends=True)
  b.tube([(s*.20,-.02,-.02),(s*.40,-.04,.12),(s*.47,-.06,.30)],[.13,.13,.10],'red',12,sm=3,ends=True);b.tube([(0,0,-.50),(0,0,-.34)],[(.27,.21),(.25,.20)],'cream',16,up=Y,ends=False)
  gstar(b,(0,-.20,.16),.13,cols=('cream','cream','cream'))
def hot_potato(b):
 # a baked potato in foil, split open, with butter. The mitts have just let go
 g=rnd(12);b.mat='potato';n=30;b.loft([((x,.04,.80+.05*sin(x*3)),Y*.60*r,Z*.66*r) for x,r in((-1.20,0),(-1.17,.30),(-1.05,.58),(-.80,.84),(-.40,.99),(0,1.0),(.40,1.03),(.82,.90),(1.08,.60),(1.19,.30),(1.22,0))],'cream',n);b.mat='paint'
 for i in range(14):
  a=g.uniform(.05,.95);x=g.uniform(-.9,.9);k=sqrt(max(.1,1-(x/1.22)**2));b.ball((x,.04-.61*k*cos(a),.80+.66*k*sin(a)),(.05,.035,.03),'brown',9,6)
 # the split and the fluffy inside
 for i in range(16):a=tau*i/16;b.ball((.60*cos(a),-.02+.34*sin(a),1.42+.03*sin(i*2.2)-.10*abs(cos(a))),.15+.03*(i%2),'peel',12,8)
 b.box((.26,.22,.12),'yellow',.035,T((.62,-.34,1.50),(14,10,20)));b.tube([(.60,-.45,1.46),(.62,-.57,1.30),(.61,-.62,1.12)],[.06,.05,.065],'yellow',10,sm=3,ends=True)
 # crumpled foil below
 m=26;b.mat='foil';v0,f0=len(b.v),len(b.f);R=[];g=rnd(5);top=[g.uniform(-.10,.20)+(.10 if j%2 else 0) for j in range(m)]
 for r,z,k in((.10,.08,0),(.62,.16,.03),(.96,.36,.05),(1.12,.60,.06),(1.28,.82,.07),(1.17,.78,.04)):R.append([b.vt((r*(1+k*g.uniform(-1,1))*1.03*sin(tau*j/m),.04-r*.58*(1+k*g.uniform(-1,1))*cos(tau*j/m),z+(top[j] if z>.7 else 0)*.8)) for j in range(m)])
 for p,q in zip(R,R[1:]):
  for j in range(m):b.fc([p[j],p[(j+1)%m],q[(j+1)%m],q[j]],'cream')
 b.fc(R[0][::-1],'cream');b.close(v0,f0);b.mat='paint'
 person('bo',mouth='yell',look_at=(0,-.0),**FEAR,aim={'upperarm.L':(1,-.1,.5),'forearm.L':(.5,-.1,1),'hand.L':(.4,0,1),'upperarm.R':(-1,-.1,.5),'forearm.R':(-.5,-.1,1),'hand.R':(-.4,0,1)},M=T((0,-.0,.26)),head=1.62,hands=1.5)
 mitt(b,T((-.95,-.30,-.42),(0,24,0),1.12),1);mitt(b,T((.95,-.30,-.42),(0,-24,0),1.12),-1)
 for s in(-1,1):b.tube([(s*(1.18+.11*sin(t*7)),-.05,1.45+t*.70) for t in np.linspace(0,1,8)],[.02,.06,.075,.075,.075,.065,.05,.015],'foam',8,sm=2)
 return (4,5)
def thundercloud(b):
 c=V((.05,-.02,2.55));P=[(0,0,0,.60),(-.60,.02,-.10,.44),(.62,.02,-.08,.46),(-1.0,.05,-.18,.28),(1.04,.05,-.16,.30),(-.32,.05,.30,.42),(.36,.05,.32,.44),(-.30,-.24,-.18,.40),(.32,-.24,-.18,.40)]
 b.mat='storm';puffs(b,[(c.x+x,c.y+y,c.z+z,r) for x,y,z,r in P],'cream');b.mat='paint'
 for s in(-1,1):
  e=c+V((s*.27,-.60,.04));b.ball(e+V((0,.10,0)),(.215,.14,.225),'white',18,11);b.eye(e+V((-s*.03,-.02,-.05)),(.125,.125),(0,-1,-.1),look=(0,-.05),rim=None,flat=.3)
  b.tube([e+V((-s*.20,-.09,.05)),e+V((s*.02,-.11,.17)),e+V((s*.25,-.05,.27))],[(.05,.06),(.05,.075),(.03,.045)],'ink',10,up=-Y,sm=3,ends=True)
 b.tube([c+V((.17*u,-.625+.05*u*u,-.34-.075*u*u)) for u in np.linspace(-1,1,7)],[.014,.028,.03,.03,.03,.028,.014],'ink',8,ends=True)
 bolt(b,(1.12,-.1,2.34),(.60,-.1,.62),.60)
 bolt(b,(-1.02,-.1,2.24),(-1.16,-.1,1.42),.62)
 person('june',mouth='yell',look_at=(.018,.034),**FEAR,aim={'upperarm.L':(.8,-.6,.3),'forearm.L':(.3,-.5,1),'hand.L':(.2,0,1),'upperarm.R':(-1,.1,.3),'forearm.R':(-.6,-.3,1),'hand.R':(-.3,0,1),'thigh.L':(.35,-1,-.15),'calf.L':(.2,.5,-1),'foot.L':(.1,-1,-.6),'thigh.R':(-.25,.4,-1),'calf.R':(-.2,1,-.35),'foot.R':(-.1,.2,-1)},turn={'spine':(8,0,0),'head':(-6,0,0)},M=T((-.10,0,-.36),(0,-5,0),1.08),head=1.45,hands=1.4)
 return (-12,3)
def magnetic(b):
 c=V((0,.35,1.0));who=['finn','june','coco','luna','bo'];mo=['yell','joy','grit','oh','wavy'];ey=['wide','happy','wide','wide','spiral']
 # five friends stuck around him, heads outwards
 for i,(l,m,e) in enumerate(zip(who,mo,ey)):
  a=radians(90+72*i);d=V((cos(a),0,sin(a)));ang=degrees(atan2(d.x,d.z));k=1 if i%2 else -1
  R4=T(c+V((0,.10*(i%2),0)),(0,ang,0))@T((0,0,-.42))
  person(l,mouth=m,eyes=e,pupil=.7,brow=(26,.02),aim={'upperarm.L':(1,-.5,.35),'forearm.L':(.4,-.6,1),'upperarm.R':(-1,-.5,.35),'forearm.R':(-.4,-.6,1),'thigh.L':(1,-.5,.2),'calf.L':(.8,-.3,.7),'thigh.R':(-1,-.5,.2),'calf.R':(-.8,-.3,.7)},M=R4,head=1.38,hands=1.3,name='F%d'%i)
 person('kip',mouth='joy',look_at=(0,0),eyes='wide',pupil=.8,brow=(30,.03),aim={**CURL,'upperarm.L':(1,-.8,-.35),'forearm.L':(.5,-.9,.5),'hand.L':(.2,-.3,1),'upperarm.R':(-1,-.8,-.35),'forearm.R':(-.5,-.9,.5),'hand.R':(-.2,-.3,1)},M=T((0,-.42,.04)),head=1.55,hands=1.3)
 return (0,4)
def home_run(b):
 # the bat comes from the lower left, he leaves to the upper right
 p,q=V((-1.35,-.10,-.75)),V((.30,-.10,.80));d=(q-p);L=d.length;M=aim(p,d);prof=[(0,-.08),(.17,-.06),(.19,.0),(.16,.06),(.095,.12),(.10,L*.28),(.16,L*.50),(.26,L*.74),(.30,L*.90),(.27,L*.97),(.13,L*1.01),(0,L*1.012)];b.lathe(prof,['wood','wood','wood','navy','navy','wood','wood','wood','wood','wood','wood'],24,M)
 for t in(.68,.72):b.ring((0,0,L*t),.236+(t-.68)*.7,.026,'red',24,6,M=M)
 for r,q,c,y in((1.02,.60,'red',.80),(.80,.58,'yellow',.68),(.50,.60,'cream',.56)):b.prism([(.34+r*(1+.12*sin(i*2.1))*(1 if i%2==0 else q)*sin(i*pi/9),.80+r*(1+.12*sin(i*2.1))*(1 if i%2==0 else q)*cos(i*pi/9)) for i in range(18)],.08,c,M=FRONT((0,y,0)))
 person('luna',mouth='yell',look_at=(-.02,-.03),**FEAR,aim={**CURL,'thigh.L':(.6,-1,.45),'calf.L':(.6,-.7,.3),'foot.L':(.4,-.4,1),'thigh.R':(-.2,-1,.85),'calf.R':(-.1,-.8,.2),'foot.R':(-.2,-.4,1),'upperarm.L':(1,-.2,.6),'forearm.L':(.6,-.2,1),'hand.L':(.4,0,1),'upperarm.R':(-1,-.2,.6),'forearm.R':(-.6,-.2,1),'hand.R':(-.4,0,1)},M=T((.42,-.20,.30),(0,24,0),1.12),head=1.55,hands=1.4)
 for x,z in((-.72,.92),(-.60,1.34),(-.98,.52)):
  u=V((.72,0,.68));c=V((x,.1,z));b.tube([c-u*.34,c+u*.22],[.008,.065],'foam',8,ends=True)
 return (0,2)
ALL={'popsicle':popsicle,'geyser':geyser,'conga-shock':conga,'bubble-trouble':bubble_trouble,'belly-flop':belly_flop,'ice-crack':ice_crack,'brain-freeze':brain_freeze,'hail-yes':hail_yes,'curling':curling,'popcorn':popcorn,'hot-air-balloon':balloon,'hot-potato':hot_potato,'thundercloud':thundercloud,'magnetic-personality':magnetic,'home-run':home_run}
begin();stage();paints();bpy.context.scene.render.threads=int(os.getenv('THREADS','4'))
S=bpy.context.scene;S.cycles.transparent_max_bounces=12
for n in(os.getenv('ONLY') or ' '.join(ALL)).split():
 crowd();had=set(S.collection.objects);b=B();v=ALL[n](b);b.make('RS_'+n,col=S.collection);new=[o for o in S.collection.objects if o not in had];snap(n,view(*v),points([o for o in new if o.type=='MESH'],1),1.06)
 for o in new:bpy.data.objects.remove(o,do_unlink=True)
