# The tower breaker's own reactions, on the same 20 bones: breakers.py save -> breaker-actions.blend + .glb
import os;BREAKERS=1;exec(open(os.path.dirname(os.path.abspath(__file__))+'/surfers.py').read())
FILE='breaker-actions';MASTER='/surfers/tower-breaker.blend';VIEW=4.4;MID=1.35;PRE='brk'
def headbang(arm,f):
 # finally some decent music
 a=tau*(f-1)/24;k=max(0,cos(a));d=cos(a)
 pose(arm,(10+8*d,0,0),(0,0,-.10*k),(10+10*d,0,0),(16+16*d,0,3*sin(a)),(4+34*cos(a-.5),0,0),
  ua=((-.72,-.42,-.35+.25*d),(.72,-.42,-.35+.25*d)),fa=((-.10,-.80,.60-.25*d),(.10,-.80,.60-.25*d)),th=((-.50,-.22-.16*k,-.85),(.50,-.22-.16*k,-.85)),ca=((-.06,.22+.18*k,-.97),(.06,.22+.18*k,-.97)),foot=((0,0,-22),(0,0,22)))
def ballet(arm,f):
 # eight years of lessons, and nobody was supposed to find out: plie, up on one toe, two pirouettes, and a curtsy
 t=(f-1)%96;up=smoothstep(14,24,t)*(1-smoothstep(66,74,t));pl=ease([(0,.35),(10,1),(20,0),(70,0),(82,1),(96,.35)],t);yaw_=ease([(0,0),(12,-26),(20,-10)],t) if t<20 else -10+730*smoothstep(18,68,t) if t<72 else 720-720;bow=smoothstep(74,84,t)*(1-smoothstep(88,96,t));s=1-up
 pose(arm,(12*bow,3*up*sin(t*.4),yaw_),(0,0,.17*up-.17*pl),(-4*up+8*bow,0,0),(-6*up+14*bow,0,0),(-10*up+16*bow,8*sin(t*.13)*s,0),
  ua=((-.62-.25*bow,-.62*s-.10*up,-.45*s+.86*up),(.62+.25*bow,-.62*s-.10*up,-.45*s+.86*up)),fa=((.50-.85*bow,-.72*s-.12*up+.3*bow,-.28*s+.84*up),(-.50+.85*bow,-.72*s-.12*up+.3*bow,-.28*s+.84*up)),
  th=((-.46*s-.80*up,-.30*pl-.32*up,-.86*s-.22*up),(.46*s+.06*up,-.30*pl,-.90)),ca=((-.06*s+.72*up,.32*pl+.12*up,-.92*s-.62*up),(.04*s,.32*pl,-.95)),foot=((62*up,0,-46*s),(58*up,0,46*s)))
def dragged(arm,f):
 # too heavy to fold and too proud to struggle: sits it out, arms crossed, looking the other way. Moves towards +Y
 a=tau*(f-1)/24;b_=abs(sin(2*a));j=sin(6*a)
 pose(arm,(-12+3*sin(2*a),2.5*sin(a),2*sin(a)),(0,0,-.57+.05*b_),(4,0,0),(9+2*sin(2*a),0,0),(-13+4*sin(2*a+.6),3*j*.4,27+3*sin(a)),
  ua=((-.66,-.52,-.50),(.66,-.52,-.50)),fa=((.86,-.44,.10+.04*j),(-.86,-.40,-.10+.04*j)),th=((-.36,-.93,.10+.05*b_),(.36,-.93,.10+.05*b_)),ca=((-.10,-.98,-.12+.08*j),(.10,-.98,-.12-.08*j)),foot=((-72+8*j,0,-14),(-72-8*j,0,14)))
def swatted(arm,f):
 # flat on his back like a beetle, rocking, and too proud to ask for help
 a=tau*(f-1)/48;w=sin(a);q=sin(3*a);v=cos(3*a)
 pose(arm,(-88,20*w,10*sin(a-.6)),(.10*w,0,-.62),(4,-6*w,0),(8,-8*w,0),(18+6*q,10*w,14*w),
  ua=((-.72,-.62+.12*q,.30),(.72,-.62-.12*q,.30)),fa=((-.35+.3*v,-.86,.30+.3*q),(.35+.3*v,-.86,.30-.3*q)),th=((-.42,-.78+.18*v,-.30-.2*q),(.42,-.78-.18*v,-.30+.2*q)),ca=((-.12,-.62+.3*q,-.62),(.12,-.62-.3*q,-.62)),foot=((-20+20*q,0,0),(-20-20*q,0,0)))
def spun(arm,f):
 # round and round in the tornado, both hands on his hair. The hair comes first
 a=tau*(f-1)/24;c,q=cos,sin
 pose(arm,(-58+9*q(a),14*q(a+1),0),(0,.20,-1.05+.05*q(2*a)),(10+4*q(a),0,5*q(a)),(8,0,6*q(a)),(6+6*q(2*a),7*q(a),0),
  ua=((-.80,-.22,.55+.05*q(2*a)),(.80,-.22,.55-.05*q(2*a))),fa=((.62,-.10,.78),(-.62,-.10,.78)),
  th=((-.42,-.60*q(a)-.1,-.80),(.42,.60*q(a)-.1,-.80)),ca=((-.20,.45-.5*q(a-.9),-.80),(.20,.45+.5*q(a-.9),-.80)),foot=((25,0,0),(25,0,0)))
def bubbled(arm,f):
 # folded up small, knees at his ears, hoping nobody he knows is watching. Fits a bubble of size 1.5
 a=tau*(f-1)/48;q=sin(2*a)
 pose(arm,(-20+3*sin(a),5*sin(a),6*sin(a+.7)),(0,.18,-1.36+.02*q),(16,0,0),(20,0,0),(4+3*q,6*sin(a),16*sin(a)),
  ua=((-.62,-.70,-.36),(.62,-.70,-.36)),fa=((.62,-.66,-.22+.05*q),(-.62,-.66,-.10+.05*q)),th=((-.52,-.62,.58),(.52,-.62,.58)),ca=((.16,-.42,-.88),(-.16,-.42,-.88)),foot=((-18+8*q,0,-10),(-18-8*q,0,10)))
def blasted(arm,f):
 # one fist forward: this was the plan all along. Flies towards -Y
 a=tau*(f-1)/24;q=sin(2*a)
 pose(arm,(74+3*q,7*sin(a),0),(0,0,-1.0),(-6,0,0),(-10,0,3*q),(-46+3*q,0,8*sin(a)),
  ua=((-.24,-.20,.95),(.70,-.30,-.62)),fa=((-.04,-.16,.98),(-.62,-.30,-.55)),th=((-.16,.06*q,-.98),(.16,-.06*q,-.98)),ca=((-.04,.14+.05*q,-.98),(.04,.30-.05*q,-.95)),foot=((58,0,0),(58,0,0)))
def hotfeet(arm,f):
 # holds one foot in both hands, hops on the other and blows
 a=tau*(f-1)/12;h=abs(sin(a/2+.0));q=sin(a)
 pose(arm,(4,-9+3*q,8*q),(0,0,0),(16,4,0),(20+4*q,0,-6),(14+8*q,0,-16),
  ua=((-.42,-.80,-.44),(.30,-.86,-.42)),fa=((.30,-.80,-.46),(-.62,-.62,-.44)),th=((-.42,-.88,-.12),(.12,-.12-.20*(1-h),-.97)),ca=((.66,-.66,-.24),(.06,.20*(1-h)+.05,-.98)),foot=((-38,0,40),(14*h,0,10)))
def clawed(arm,f):
 # the claw has him by the hair and pulls with everything it has. He is on tiptoe, no higher
 a=tau*(f-1)/24;q=sin(a);w=sin(2*a);l,r=max(0,w),max(0,-w)
 pose(arm,(0,5*q,6*q),(0,0,0),(-6,0,0),(-8,0,0),(-16,4*q,0),
  ua=((-.66,-.18,.62+.05*w),(.66,-.18,.62-.05*w)),fa=((.52,-.06,.84),(-.52,-.06,.84)),th=((-.20,-.42*r,-.95),(.20,-.42*l,-.95)),ca=((-.06,.50*r,-.90),(.06,.50*l,-.90)),foot=((62,0,-8),(62,0,8)))
def stuck(arm,f):
 # too wide for the drain. Now he is the plug. The root is the middle of the hole
 a=tau*(f-1)/48;u=max(0,sin(2*a));q=sin(8*a)*u
 pose(arm,(3*q,7*sin(a),9*sin(a)),(.03*q,0,-1.28+.10*u),(4-8*u,0,3*q),(6-10*u,0,3*q),(-10*u+8,4*q,16*sin(a)*(1-u)),
  ua=((-.88,-.24,-.40-.10*u),(.88,-.24,-.40-.10*u)),fa=((-.42,-.40,-.62-.25*u),(.42,-.40,-.62-.25*u)),th=((-.10,0,-1),(.10,0,-1)),ca=((-.02,.1,-1),(.02,.1,-1)))
def pecked(arm,f):
 # swings at them with everything he has, and hits the air
 a=tau*(f-1)/24;u=sin(a);v=cos(a);l,r=max(0,u),max(0,-u)
 pose(arm,(6,-6*u,34*u),(0,0,0),(4,0,8*u),(6,-5*u,18*u),(-14,0,-26*u),
  ua=((-.80,-.55*l+.35*r,.10+.38*l),(.80,-.55*r+.35*l,.10+.38*r)),fa=((-.25+.55*l,-.86,.25+.45*l),(.25-.55*r,-.86,.25+.45*r)),th=((-.52,-.12,-.86),(.52,-.12,-.86)),ca=((-.08,.20,-.97),(.08,.20,-.97)),foot=((22*l,0,-26),(22*r,0,26)))
def pinched(arm,f):
 # is it still there? Knees together, on his toes, hands at his mouth
 a=tau*(f-1)/12;s_=sin(a);l,r=max(0,s_),max(0,-s_);q=sin(4*a)
 pose(arm,(4,5*s_,3*q),(0,0,0),(6,0,0),(12,0,2*q),(20,5*s_,10*sin(a)),
  ua=((-.62,-.62,-.46),(.62,-.62,-.46)),fa=((.40,-.42,.80+.03*q),(-.40,-.42,.80-.03*q)),th=((.10,-.62*r-.22,-.90),(-.10,-.62*l-.22,-.90)),ca=((-.10,.62*r+.24,-.86),(.10,.62*l+.24,-.86)),foot=((52,0,10),(52,0,-10)))
def bonked(arm,f):
 # something touched his hair. Looks up left, looks up right, scratches his head. The beak has a dent now
 a=tau*(f-1)/72;q=sin(a);w=sin(6*a);u=smoothstep(-.2,.4,q)
 pose(arm,(0,2*q,7*q),(0,0,0),(-2,0,3*q),(-4,0,6*q),(-20,7*q,34*q),
  ua=((-.66,-.30,.52),(.62,-.10,-.78)),fa=((.42+.05*w,-.10,.90),(-.45,-.36,-.72)),th=((-.30,-.08,-.95),(.30,-.08,-.95)),ca=((-.04,.10,-1),(.04,.10,-1)),foot=((0,0,-18),(0,0,18)))
def sawn(arm,f):
 # the board held. The belt did not. Both hands on his trousers, tiny steps, nobody look
 a=tau*(f-1)/16;q=sin(a);l,r=max(0,q),max(0,-q);j=sin(2*a)
 pose(arm,(12,5*q,6*q),(0,0,0),(8,0,0),(10,0,-5*q),(4,0,24*sin(a+.4)),
  ua=((-.72,.16,-.66),(.72,.16,-.66)),fa=((.52,-.58,-.60+.04*j),(-.52,-.58,-.60+.04*j)),th=((.05,-.40*r-.14,-.96),(-.05,-.40*l-.14,-.96)),ca=((-.12,.40*r+.16,-.94),(.12,.40*l+.16,-.94)),foot=((14*r,0,10),(14*l,0,-10)))
def shiver(arm,f):
 # he is not cold. Arms crossed, chin up. The knees say something else
 a=tau*(f-1)/12;j=sin(3*a);q=sin(4*a)
 pose(arm,(-3,0,1.6*q),(.012*q,0,0),(-4,0,0),(-6,0,1.5*q),(-9,2.5*q,3*sin(a)),
  ua=((-.66,-.54,-.52),(.66,-.54,-.52)),fa=((.88,-.42,.10+.03*q),(-.88,-.40,-.08-.03*q)),th=((.10+.09*j,-.22,-.95),(-.10+.09*j,-.22,-.95)),ca=((-.22-.09*j,.22,-.93),(.22-.09*j,.22,-.93)),foot=((0,0,8),(0,0,-8)))
def frozen(arm,f):
 # if it has to be an ice block, then at least a good one: both arms up, all muscles. Goes inside IceBlock at 1.55
 a=tau*(f-1)/24;w=max(0,sin(a))*sin(8*a)
 pose(arm,(0,.8*w,0),(.018*w,0,0),(-4,0,0),(-6,0,0),(-6,0,16),ua=((-.80,-.18,.12),(.80,-.18,.12)),fa=((.40,-.10,.92),(-.40,-.10,.92)),th=((-.42,-.08,-.90),(.42,-.08,-.90)),ca=((-.12,.06,-1),(.12,.06,-1)),foot=((0,0,-24),(0,0,24)))
def tan_(arm,f):
 # laser? He calls it sun. Hands behind his head, eyes to the light, and turning so that he gets brown all over
 a=tau*(f-1)/96;q=sin(4*a);yaw_=360*(f-1)/96
 pose(arm,(-7,4*q,yaw_),(0,0,0),(-6,-3*q,0),(-10,0,0),(-20,4*q,0),
  ua=((-.86,.06,.48),(.86,.06,.48)),fa=((.70,.32,.62),(-.70,.32,.62)),th=((-.26-.05*q,-.10-.10*max(0,q),-.96),(.26-.05*q,-.10-.10*max(0,-q),-.96)),ca=((-.02,.10+.14*max(0,q),-1),(.02,.10+.14*max(0,-q),-1)),foot=((0,0,-18),(0,0,18)))
CLIPS={'Breaker_Bonked':(73,bonked,2),'Breaker_Sawn':(17,sawn,1),'Breaker_Shiver':(13,shiver,1),'Breaker_Frozen':(25,frozen,1),'Breaker_Tan':(97,tan_,2),'Breaker_Clawed':(25,clawed,1),'Breaker_Stuck':(49,stuck,1),'Breaker_Pecked':(25,pecked,1),'Breaker_Pinched':(13,pinched,1),'Breaker_Spun':(25,spun,1),'Breaker_Bubble':(49,bubbled,2),'Breaker_Blasted':(25,blasted,1),'Breaker_HotFeet':(13,hotfeet,1),'Breaker_Headbang':(25,headbang,1),'Breaker_Ballet':(97,ballet,2),'Breaker_Dragged':(25,dragged,1),'Breaker_Swatted':(49,swatted,2)}
LOOPS=tuple(CLIPS);LIMIT={'Knuckles':24000};FREE=('Breaker_Spun','Breaker_Bubble','Breaker_Blasted')
if ARGS and ARGS[0]=='save':save()
