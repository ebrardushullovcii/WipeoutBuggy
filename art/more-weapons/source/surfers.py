# What the weapons do to the approved surfer: extra clips on his own skeleton. surfers.py -> surfer-actions.blend + .glb
import os;exec(open(os.path.dirname(os.path.abspath(__file__))+'/kit.py').read())
ART=os.path.dirname(ROOT)
def world_turn(arm,tag,R3):
 p=arm.pose.bones[tag];m=p.bone.matrix_local.to_3x3();q=p.parent;rp=q.matrix.to_3x3()@q.bone.matrix_local.to_3x3().transposed() if q else Matrix.Identity(3);p.rotation_quaternion=(m.transposed()@rp.transposed()@R3@m).to_quaternion();bpy.context.view_layer.update()
def bone_to(arm,tag,d,R0):b=arm.pose.bones[tag].bone;world_turn(arm,tag,(R0@(b.tail_local-b.head_local)).rotation_difference(R0@V(d)).to_matrix()@R0)
def pose(arm,body=(0,0,0),at=(0,0,0),spine=(0,0,0),chest=(0,0,0),head=(0,0,0),ua=None,fa=None,th=None,ca=None,foot=((0,0,0),(0,0,0)),hand=None):
 # body turns everything about the hips; limb directions are in the surfer's own space, right side first
 for p in arm.pose.bones:p.rotation_mode='QUATERNION';p.matrix_basis=I4.copy()
 R0=E3(*body);p=arm.pose.bones['pelvis'];p.location=p.bone.matrix_local.to_3x3().transposed()@V(at);world_turn(arm,'pelvis',R0);world_turn(arm,'spine',R0@E3(*spine));world_turn(arm,'chest',R0@E3(*chest));world_turn(arm,'head',R0@E3(*chest)@E3(*head))
 for k,sd in enumerate('RL'):
  for t,b in((ua,'upperarm.'),(fa,'forearm.'),(th,'thigh.'),(ca,'calf.')):
   if t:bone_to(arm,b+sd,t[k],R0)
  if hand:world_turn(arm,'hand.'+sd,(R0@V(hand[k])).to_track_quat('Z','Y').to_matrix() if 0 else R0@E3(*hand[k]))
  world_turn(arm,'foot.'+sd,R0@E3(*foot[k]))
def spun(arm,f,N=24):
 # going round in the tornado, belly out, limbs everywhere, still smiling
 a=tau*(f-1)/N;c,s=cos,sin
 pose(arm,(-62+10*s(a),16*s(a+1),0),(0,.25,-.80+.05*s(2*a)),(8*s(a),0,6*s(a)),(-8,0,9*s(a)),(-14+8*s(a),10*s(a),0),
  ua=((-.75,-.45*c(a),.65+.3*s(a)),(.75,.45*c(a),.65-.3*s(a))),fa=((-.55,-.6*c(a-.7),.75+.4*s(a-.7)),(.55,.6*c(a-.7),.75-.4*s(a-.7))),
  th=((-.45,-.55*s(a),-.8),(.45,.55*s(a),-.8)),ca=((-.25,.5-.55*s(a-.9),-.75),(.25,.5+.55*s(a-.9),-.75)),foot=((25,0,0),(25,0,0)))
def bubbled(arm,f):
 # upside down in the bubble: hands and feet pressed to the wall, turning slowly, quite happy about it
 a=tau*(f-1)/48;pose(arm,(8+7*sin(a),180+9*sin(a+1),0),(0,.05,-.50+.05*sin(a)),(16,0,5*sin(a)),(10,0,0),(-16+5*sin(a),8*sin(a+.6),0),
  ua=((-.80,-.62,.10+.12*sin(2*a)),(.80,-.62,.10-.12*sin(2*a))),fa=((-.30,-.75,.60),(.30,-.75,.60)),
  th=((-.66,-.50,-.50+.14*sin(a)),(.66,-.50,-.50-.14*sin(a))),ca=((-.30,-.05,-.95),(.30,-.05,-.95)),foot=((-20,0,-20),(-20,0,20)))
def dropped(arm,f):
 # the bubble is gone and he has just noticed: running in the air
 a=tau*(f-1)/12;c=cos;s_=sin
 pose(arm,(12,5*s_(a),0),(0,0,-.80+.02*s_(2*a)),(-8,0,8*s_(a)),(-6,0,6*s_(a)),(26,0,8*s_(a)),
  ua=((-.8,-.55*c(a),.55*s_(a)),(.8,.55*c(a),-.55*s_(a))),fa=((-.65,-.7*c(a-.5),.7*s_(a-.5)+.2),(.65,.7*c(a-.5),-.7*s_(a-.5)+.2)),
  th=((-.22,-.85*s_(a),-.75),(.22,.85*s_(a),-.75)),ca=((-.12,.55-.45*s_(a-1),-.7),(.12,.55+.45*s_(a-1),-.7)),foot=((10,0,0),(10,0,0)))
def blasted(arm,f):
 # leaves the ground bottom first, both hands on the part that is smoking
 a=tau*(f-1)/12;pose(arm,(28+6*sin(a),8*sin(a+1),0),(0,0,-.80),(14,0,7*sin(a)),(12,0,5*sin(a)),(-34,6*sin(a),0),
  ua=((-.62,.42,-.66),(.62,.42,-.66)),fa=((.34,.62,-.62),(-.34,.62,-.62)),th=((-.30,-.55*sin(a)-.25,-.75),(.30,.55*sin(a)-.25,-.75)),ca=((-.25,.70,-.45-.3*sin(a)),(.25,.70,-.45+.3*sin(a))),foot=((30,0,0),(30,0,0)))
def hotfeet(arm,f):
 # hot, hot, hot: from one foot to the other, on his heels
 a=tau*(f-1)/12;s=sin(a);l,r=max(0,s),max(0,-s);pose(arm,(0,-7*s,8*s),(0,0,.10*abs(s)+.02),(4,-6*s,0),(-8,-8*s,0),(-10,6*s,9*sin(2*a)),
  ua=((-.85,-.25,.35+.4*sin(2*a)),(.85,-.25,.35-.4*sin(2*a))),fa=((-.45,-.45,.85),(.45,-.45,.85)),
  th=((-.18-.2*r,-.9*r-.10,-.95+.65*r),(.18+.2*l,-.9*l-.10,-.95+.65*l)),ca=((-.05,.25*r+.05,-1),(.05,.25*l+.05,-1)),foot=((-28*r,0,-14),(-28*l,0,14)))
def loud(arm,f,big=0):
 # both hands on his ears, knees give on every beat
 a=tau*(f-1)/24;k=max(0,cos(a))**3;h=max(0,sin(a*.5))**2
 pose(arm,(6*k,3*sin(2*a),4*sin(a)),(0,0,-.13*k+.05*h),(10*k,3*sin(2*a),0),(12*k,4*sin(2*a),0),(-6+16*k,12*sin(2*a),5*sin(3*a)),
  ua=((-.88,-.20,.12),(.88,-.20,.12)),fa=((.50,-.18,.86),(-.50,-.18,.86)),th=((-.30-.18*k,-.30*k-.05,-.95),(.30+.18*k,-.30*k-.05,-.95)),ca=((-.02+.12*k,.30*k,-1),(.02-.12*k,.30*k,-1)),foot=((0,0,-16),(0,0,16)))
def sq(x,k=2.2):return tanh(k*sin(x))
def point(arm,f):
 # up to the stars, down to the sand
 a=tau*(f-1)/48;u=sq(a);h=abs(sin(2*a));l=(1+u)/2
 pose(arm,(0,7*u,9*u),(.05*u,0,-.07*(1-h)),(0,-5*u,5*u),(-6*l,-6*u,10*u),(-12*l+4,6*u,-14*u),
  ua=((-.55-.15*l,-.25,-.75+1.45*l),(.80,-.05,-.58)),fa=((.55-1.25*l,-.45+.35*l,-.55+1.35*l),(-.62,-.40,-.30)),th=((-.26-.08*u,-.12*(1-h)-.1,-.95),(.26-.08*u,-.12*(1-h)-.1,-.95)),ca=((-.02,.22*(1-h)+.05,-1),(.02,.22*(1-h)+.05,-1)),foot=((0,0,-24),(18*(1-h),0,24)))
def swim(arm,f):
 # holds his nose and goes under, still waving
 a=tau*(f-1)/48;d=.5-.5*cos(a);w=sin(4*a)
 pose(arm,(2,6*w*.6,10*w*.6),(.05*w,0,-.03-.26*d),(4,5*w,0),(2,-7*w,8*w),(-4-6*d,6*w,8*w),
  ua=((-.30,-.86,.20),(.42,-.10,.92)),fa=((.62,-.30,.86),(.10+.55*w,-.12,.95)),th=((-.42-.25*d,-.20-.55*d,-.92+.20*d),(.42+.25*d,-.20-.55*d,-.92+.20*d)),ca=((.10*d,.15+.75*d,-.95),(-.10*d,.15+.75*d,-.95)),foot=((22*d,0,-20),(22*d,0,20)))
def twist(arm,f):
 a=tau*(f-1)/24;u=sin(a);d=.5+.35*sin(a*2)
 pose(arm,(-4,0,26*u),(0,0,-.10-.06*d),(6,0,-14*u),(6,0,-26*u),(0,8*u,20*u),
  ua=((-.72,-.35-.35*u,-.55),(.72,-.35+.35*u,-.55)),fa=((-.18,-.90,.35+.2*u),(.18,-.90,.35-.2*u)),th=((-.20,-.42,-.88),(.20,-.42,-.88)),ca=((-.02,.42,-.90),(.02,.42,-.90)),foot=((16,0,-30*u),(16,0,-30*u)))
def dragged(arm,f):
 # pulled away by the seat of his shorts, folded in half, hands and feet trailing. Moves towards +Y
 a=tau*(f-1)/24;b_=abs(sin(2*a));c=cos(3*a)
 pose(arm,(80+7*sin(2*a),5*sin(a),4*sin(a)),(0,0,-.33+.10*b_),(-14,4*sin(2*a),0),(-22+6*sin(2*a),0,6*sin(a)),(-44+9*sin(2*a+1),7*sin(3*a),10*sin(a)),
  ua=((-.62,-.10-.25*max(0,c),.74),(.62,-.10-.25*max(0,-c),.74)),fa=((-.22,-.12-.45*max(0,c),.95),(.22,-.12-.45*max(0,-c),.95)),
  th=((-.70,-.16+.10*sin(4*a),.62),(.70,-.16-.10*sin(4*a),.62)),ca=((-.38,.18+.18*sin(4*a),.88),(.38,.18-.18*sin(4*a),.88)),foot=((-150,0,0),(-150,0,0)))
def swatted(arm,f):
 # on his back like a fly on a window sill, arms and legs still going
 a=tau*(f-1)/24;q=sin(4*a);v=cos(4*a);tw=max(0,sin(a))**2
 pose(arm,(-88,3*q*tw,4*sin(a)),(0,0,-.545),(2,0,0),(4,0,0),(10+5*q*tw,0,12*sin(a)),
  ua=((-.50,-.84,.16+.16*q),(.50,-.84,.16-.16*q)),fa=((-.10+.25*v,-.92,.30+.34*q),(.10+.25*v,-.92,.30-.34*q)),th=((-.34,-.88,-.22+.16*v),(.34,-.88,-.22-.16*v)),ca=((-.10,-.66+.3*q,-.60),(.10,-.66-.3*q,-.60)),foot=((-10+25*q,0,0),(-10-25*q,0,0)))
def longer(arm,k):
 # pulls him longer by k: every joint moves away from the one before
 for n in('calf.L','calf.R','foot.L','foot.R','spine','chest','neck','forearm.L','forearm.R','hand.L','hand.R'):
  p=arm.pose.bones[n];b=p.bone;q=b.parent;p.location+=b.matrix_local.to_3x3().transposed()@((b.head_local-q.head_local)*k)
def clawed(arm,f):
 # a plush toy in a claw machine: stiff, smiling, and swinging by the head. The root is the top of his head
 a=tau*(f-1)/24;w=sin(a);c=cos(a)
 pose(arm,(7*w,9*c,4*w),(-.26*c*.6,.20*w,-1.80),(0,0,0),(-2*w,-2*c,0),(-5*w,-7*c,0),
  ua=((-.80,-.10,-.52-.06*w),(.80,-.10,-.52+.06*w)),fa=((-.76,-.24,-.48),(.76,-.24,-.48)),th=((-.40,-.08+.05*w,-.90),(.40,-.08-.05*w,-.90)),ca=((-.36,.02+.10*w,-.93),(.36,.02-.10*w,-.93)),foot=((14,0,-18),(14,0,18)))
def swirled(arm,f):
 # round the drain on his back, feet first, paddling the wrong way. -Y points at the hole
 a=tau*(f-1)/24;c=cos;q=sin
 pose(arm,(-66+5*q(a),9*q(a+1),0),(0,.30,-.70+.04*q(2*a)),(12,0,5*q(a)),(14,0,8*q(a)),(18+4*q(a),6*q(a),0),
  ua=((-.82,.30*c(a),.45+.35*q(a)),(.82,-.30*c(a),.45-.35*q(a))),fa=((-.62,-.30+.5*c(a-.6),.60+.35*q(a-.6)),(.62,-.30-.5*c(a-.6),.60-.35*q(a-.6))),
  th=((-.28,-.46+.35*q(2*a),-.84),(.28,-.46-.35*q(2*a),-.84)),ca=((-.14,-.10+.30*q(2*a-.8),-.95),(.14,-.10-.30*q(2*a-.8),-.95)),foot=((-20,0,0),(-20,0,0)))
def flushed(arm,f):
 # over the edge: turns, waves, gets long, and is gone by frame 25. The root is the middle of the hole
 t=f-1;u=smoothstep(0,24,t);w=sin(t*1.3)
 pose(arm,(-10*(1-u),0,30*t),(0,0,-.55-3.1*u*u),(4,0,0),(4,0,0),(-14,8*w,0),
  ua=((-.42*(1-.5*u),-.12,.90),(.42*(1-.5*u),-.12,.90)),fa=((-.12+.30*w,-.10,.96),(.12+.30*w,-.10,.96)),th=((-.12,-.05,-1),(.12,-.05,-1)),ca=((-.03,.04,-1),(.03,.04,-1)),foot=((55*u,0,0),(55*u,0,0)))
 longer(arm,.75*smoothstep(5,20,t))
def pecked(arm,f):
 # arms over his head, running on the spot. They still get the fries
 a=tau*(f-1)/12;s_=sin(a);l,r=max(0,s_),max(0,-s_)
 pose(arm,(16,5*s_,6*s_),(0,0,0),(14,0,0),(14,4*s_,8*sin(a+.6)),(8+5*sin(2*a),6*s_,10*s_),
  ua=((-.80,-.34,.42+.12*s_),(.80,-.34,.42-.12*s_)),fa=((.74,-.14,.62),(-.74,-.14,.62)),th=((-.18,-.75*r-.12,-.95+.35*r),(.18,-.75*l-.12,-.95+.35*l)),ca=((-.05,.55*r+.10,-.90),(.05,.55*l+.10,-.90)),foot=((20*r,0,-8),(20*l,0,8)))
def pinched(arm,f):
 # something is on his right ankle and it will not come off
 a=tau*(f-1)/12;k=sin(2*a);h=abs(sin(a))
 pose(arm,(-6,16+3*k,8*sin(a)),(.10,0,0),(-6,-10,0),(-6,-10+3*k,6*sin(a)),(16,-6,16),
  ua=((-.72,-.15+.45*sin(a),.55+.35*cos(a)),(.86,-.10-.45*sin(a),.30-.35*cos(a))),fa=((-.62,-.30+.4*cos(a),.66),(.72,-.30-.4*cos(a),.52)),th=((-.74,-.52,-.30+.14*k),(.10,-.10*(1-h),-.99)),ca=((-.72,-.42,-.50+.30*k),(.02,.16*(1-h)+.04,-.98)),foot=((-10+18*k,0,-24),(12*h,0,10)))
def headshift(arm,dz,dy=0):
 # head and neck up or down between the shoulders, in metres
 p=arm.pose.bones['neck'];p.location+=p.bone.matrix_local.to_3x3().transposed()@V((0,dy,dz))
def bonked(arm,f):
 # the flamingo got him right on the top of the head: down between the shoulders, up like a cork, and little birds. Plays once
 t=f-1;h=ease([(0,0),(2,-.17),(6,-.15),(9,.13),(12,-.05),(15,.03),(18,0),(24,0)],t);k=ease([(0,0),(2,1),(6,.9),(10,-.25),(14,.1),(24,0)],t);w=sin(t*.9)*smoothstep(9,14,t)*(1-smoothstep(21,24,t));u=smoothstep(0,2,t)*(1-smoothstep(7,12,t))
 pose(arm,(3*k,4*w,5*w),(0,0,0),(4*k,3*w,0),(-3*k,5*w,0),(8*k,13*w,16*w),
  ua=((-.45-.50*u,-.10,-.88+.80*u),(.45+.50*u,-.10,-.88+.80*u)),fa=((-.25-.55*u,-.35+.30*u,-.80+.95*u),(.25+.55*u,-.35+.30*u,-.80+.95*u)),
  th=((-.18-.38*u,-.10-.30*u,-1),(.18+.38*u,-.10-.30*u,-1)),ca=((-.04-.02*u,.12+.30*u,-1),(.04+.02*u,.12+.30*u,-1)),foot=((0,0,-10-16*u),(0,0,10+16*u)))
 headshift(arm,h)
def sawn(arm,f):
 # his board has just become two boards, and he has a foot on each. Stands across it. Goes with Half_Drift
 a=tau*(f-1)/24;q=sin(a);c=cos(a);o=.035*q
 pose(arm,(0,6*sin(2*a),-90),(0,0,0),(10+4*q,0,0),(12+5*q,8*sin(2*a+.5),0),(-16+6*c,0,22*q),
  ua=((-.80,-.30*c,.50+.45*q),(.80,.30*c,.50-.45*q)),fa=((-.62,-.55*cos(a-.7),.58+.6*sin(a-.7)),(.62,.55*cos(a-.7),.58-.6*sin(a-.7))),
  th=((-.90-o,-.06,-.42+o),(.90+o,-.06,-.42+o)),ca=((-.80-o,.03,-.58+o),(.80+o,.03,-.58+o)),foot=((0,24,-10),(0,-24,10)))
def shiver(arm,f):
 # hugs himself and hops from one cold foot to the other
 a=tau*(f-1)/12;q=sin(a);l,r=max(0,q),max(0,-q);j=sin(4*a)
 pose(arm,(10,5*q,4*j),(.012*j,0,0),(12,0,0),(14,0,3*j),(8,4*j,9*q),
  ua=((-.52,-.62,-.62+.03*j),(.52,-.62,-.62-.03*j)),fa=((.86,-.38,.30+.05*j),(-.86,-.40,.12-.05*j)),th=((.06,-.42*r-.24,-.95),(-.06,-.42*l-.24,-.95)),ca=((-.10,.52*r+.26,-.92),(.10,.52*l+.26,-.92)),foot=((18*r,0,8),(18*l,0,-8)))
def frozen(arm,f):
 # stopped in the middle of running away. Only the eyebrows were still warm. Goes inside IceBlock
 a=tau*(f-1)/24;w=max(0,sin(a))*sin(8*a)
 pose(arm,(12,-5+.8*w,0),(.018*w,.02,0),(4,0,10),(4,0,8),(-10,5,-18),
  ua=((-.72,-.20,.42),(.72,.25,.10)),fa=((-.18,-.42,.90),(.10,-.55,.82)),th=((-.24,-.86,-.42),(.16,.16,-.98)),ca=((-.08,.32,-.94),(.06,.42,-.90)),foot=((-8,0,-8),(24,0,8)))
def scurry(arm,f):
 # now he knows what it is like: on all fours, zigzag, like an ant under a magnifying glass. Moves towards -Y
 a=tau*(f-1)/8;q=sin(a);c=cos(a);z=sin(a+.5)
 pose(arm,(80,3*q,9*q),(0,0,0),(-4,0,7*c),(-8,0,8*c),(-62,0,14*sin(a)),
  ua=((-.50,-.82,.34*q),(.50,-.82,-.34*q)),fa=((-.10,-.95,.16*q-.25*max(0,c)),(.10,-.95,-.16*q-.25*max(0,-c))),
  th=((-.60,-.66,-.40-.34*q),(.60,-.66,-.40+.34*q)),ca=((-.16,-.86,-.46+.20*max(0,c)),(.16,-.86,-.46+.20*max(0,-c))),foot=((-30,0,-14),(-30,0,14)))
CLIPS={'Surfer_Spun':(25,spun,2),'Surfer_Bubble':(49,bubbled,3),'Surfer_Dropped':(13,dropped,1),'Surfer_Blasted':(13,blasted,1),'Surfer_HotFeet':(13,hotfeet,1),'Surfer_Loud':(25,loud,1),'Surfer_Dance_Point':(49,point,2),'Surfer_Dance_Swim':(49,swim,2),'Surfer_Dance_Twist':(25,twist,1),'Surfer_Dragged':(25,dragged,1),'Surfer_Swatted':(25,swatted,1),'Surfer_Clawed':(25,clawed,1),'Surfer_Swirled':(25,swirled,1),'Surfer_Flushed':(25,flushed,1),'Surfer_Pecked':(13,pecked,1),'Surfer_Pinched':(13,pinched,1),'Surfer_Bonked':(25,bonked,1),'Surfer_Sawn':(25,sawn,1),'Surfer_Shiver':(13,shiver,1),'Surfer_Frozen':(25,frozen,1),'Surfer_Scurry':(9,scurry,1)}
FILE='surfer-actions';LOOPS=tuple(c for c in CLIPS if c not in('Surfer_Flushed','Surfer_Bonked'));LIMIT={'Kip':12000}
FREE=('Surfer_Spun','Surfer_Bubble','Surfer_Dropped','Surfer_Blasted','Surfer_Clawed','Surfer_Swirled','Surfer_Flushed')   # root at the middle of the body
PRE='surf';MASTER='/surfers/surfer.blend';VIEW=2.6;MID=.9
# clips that touch the ground, and how high the lowest point is in each frame
GROUND={'Surfer_Bonked':lambda f:0,'Surfer_Sawn':lambda f:.085,'Surfer_Shiver':lambda f:.03*abs(sin(tau*(f-1)/12)),'Surfer_Frozen':lambda f:.05,'Surfer_Scurry':lambda f:.03*abs(sin(tau*(f-1)/8)),'Breaker_Bonked':lambda f:0,'Breaker_Sawn':lambda f:0,'Breaker_Shiver':lambda f:0,'Breaker_Frozen':lambda f:.05,'Breaker_Tan':lambda f:0,'Surfer_Pecked':lambda f:.07*abs(sin(tau*(f-1)/12)),'Surfer_Pinched':lambda f:.13*abs(sin(tau*(f-1)/12)),'Breaker_Clawed':lambda f:.03*abs(sin(tau*(f-1)/12)),'Breaker_Pecked':lambda f:0,'Breaker_Pinched':lambda f:.05*abs(sin(tau*(f-1)/12)),'Surfer_HotFeet':lambda f:.09*abs(sin(tau*(f-1)/12)),'Surfer_Loud':lambda f:0,'Surfer_Dance_Point':lambda f:0,'Surfer_Dance_Swim':lambda f:0,'Surfer_Dance_Twist':lambda f:0,'Surfer_Swatted':lambda f:0,'Surfer_Dragged':lambda f:.01+.09*abs(sin(2*tau*(f-1)/24)),
 'Breaker_HotFeet':lambda f:.22*abs(sin(tau*(f-1)/24)),'Breaker_Headbang':lambda f:0,'Breaker_Ballet':lambda f:0,'Breaker_Swatted':lambda f:0,'Breaker_Dragged':lambda f:.01+.04*abs(sin(2*tau*(f-1)/24))}
def lowest(arm):
 import numpy as np
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();z=9
 for o in bpy.data.objects:
  if o.type=='MESH' and o.parent==arm:e=o.evaluated_get(dg);m=e.to_mesh();a=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',a);z=min(z,float(a[2::3].min()));e.to_mesh_clear()
 return z
def grounded(arm,fn,n,f):
 fn(arm,f)
 if n in GROUND:p=arm.pose.bones['pelvis'];p.location+=p.bone.matrix_local.to_3x3().transposed()@V((0,0,GROUND[n](f)-lowest(arm)))
def library():
 bpy.ops.wm.open_mainfile(filepath=ART+MASTER,load_ui=False);arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');arm.animation_data_clear();[bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith('Riptide')]
 for a in list(bpy.data.actions):bpy.data.actions.remove(a)
 im=next((i for i in bpy.data.images if i.name.startswith('face0')),None)
 if im:
  # the corrected mouth, with clear skin under the nose. surfers/surfer.blend still has the old one
  new=bpy.data.images.load(ART+'/surfers/crowd/source/maps/surfer-face.png');new.colorspace_settings.name=im.colorspace_settings.name;im.user_remap(new);bpy.data.images.remove(im);new.name='face0';new.pack()
 return arm
def save():
  arm=library()
  for n,(k,fn,st_) in CLIPS.items():
   if arm.animation_data:
    for t in arm.animation_data.nla_tracks:t.mute=True   # or an earlier clip leaks into the first frame
   bpy.context.scene.frame_set(1);clip(arm,n,k,lambda f:grounded(arm,fn,n,f),st_)
  for p in arm.pose.bones:p.matrix_basis=I4.copy()
  for a in bpy.data.actions:a.use_fake_user=True
  play(next(iter(CLIPS)));bpy.context.scene.render.fps=24;bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/%s.blend'%FILE,compress=True)
  for t in arm.animation_data.nla_tracks:t.mute=False
  bpy.ops.object.select_all(action='DESELECT')
  for o in bpy.data.objects:
   if o.type in('MESH','ARMATURE') and (o==arm or o.parent==arm):o.select_set(True)
  bpy.ops.export_scene.gltf(filepath=ROOT+'/%s.glb'%FILE,export_format='GLB',use_selection=True,export_animation_mode='NLA_TRACKS',export_force_sampling=True,export_image_format='JPEG')
  # name clips to look at them: three frames of each go side by side into work/scene_look_<FILE>.blend, and draft.py draws that
  L=[n for n in CLIPS if n in ARGS[1:]]
  if not L:return
  kids=[o for o in bpy.data.objects if o.type=='MESH' and (o.parent==arm or o.find_armature()==arm) and not o.hide_render];out=[]
  for r,n in enumerate(L):
   play(n);k=CLIPS[n][0]
   for c,f in enumerate((1,k//4+1,k//2+1)):
    bpy.context.scene.frame_set(f);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();i=r*3+c;M=Matrix.Translation(((i%6)*VIEW*.62,0,-(i//6)*VIEW*.80+(MID if n in FREE else 0)))@T(r=(8,0,0))@T(r=(0,0,-25))
    for o in kids:m=bpy.data.meshes.new_from_object(o.evaluated_get(dg));m.transform(M@o.matrix_world);out.append(m)
  for o in list(bpy.data.objects):bpy.data.objects.remove(o)
  bpy.context.scene.world=bpy.data.worlds.new('w');collection('look');studio();S_=bpy.context.scene
  for m in out:COL.objects.link(bpy.data.objects.new('v',m))
  R_=(len(L)*3-1)//6+1;c=bpy.data.cameras.new('look');c.type='ORTHO';c.ortho_scale=VIEW*3.75;o=bpy.data.objects.new('look',c);COL.objects.link(o);S_.camera=o;o.location=(VIEW*1.55,-40,MID-(R_-1)*VIEW*.40);o.rotation_euler=(pi/2,0,0);c.clip_end=200
  S_.render.resolution_x=1800;S_.render.resolution_y=int(1800*R_*.80/3.75);bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/work/scene_look_%s.blend'%FILE,compress=False)
if ARGS and ARGS[0]=='save' and 'BREAKERS' not in globals():save()
