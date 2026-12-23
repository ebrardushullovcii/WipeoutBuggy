# The buggy drifts in a circle, the washer goes wild and the tornado takes the crowd for a spin
# PLACE 2 262
W=weapon('tornado-drift');SP=(0,.31,2.18);p,d,n=road(2,262);surfers([('Surfer_Spun',f) for f in(1,7,13,19)],big=(1,15))
tp=on(p+d*1+n*.6);F=31;TM=Matrix.Translation(tp)@T(r=(0,0,yaw(d)+8));rt=W['Tornado'];put(piece(rt,'Tornado_Loop',F),TM)
rig=W['Tornado_Rig']
for i,(k,tw) in enumerate((('catch_1',20),('catch_2',130),('catch_3',250))):
 q=(rt.matrix_world.inverted()@rig.matrix_world@rig.pose.bones[k].matrix).translation;a=degrees(atan2(q.x,-q.y));put(ACTS['Surfer_Spun',(1,7,13,19)[i]],TM@Matrix.Translation(q)@T(r=(0,0,a+20))@T(r=(0,(-25,20,-15)[i],0)))
# two more on their way out, and their boards
for q,r,f in(((3.9,.3,4.9),(20,60,40),19),((-3.8,-.8,3.3),(-30,-50,-60),7)):put(ACTS['Surfer_Spun',f],TM@T(q,r))
for q,r in(((3.0,-1.0,6.7),(70,20,30)),((-3.3,.6,5.6),(20,70,10)),((2.7,-1.8,2.5),(100,-20,60))):put([BOARD],TM@T(q,r)@T((0,0,-.9)))
bp=p+d*6.6+n*4.1;ba=yaw(-d)+62
free=lambda q:(q-tp).xy.length>3.3 and (q-bp).xy.length>3.4
crowd(p-d*5.5,-d,52,6.0,17,look=tuple(p),bigs=.07);crowd(p-d*2+n*-2,d,13,6.5,9.5,keep=lambda q:free(q) and (q-tp).dot(n)<-2.6,look=tuple(tp),bigs=0)
wash=W['Washer'];buggy(bp,ba,-2,6,[(piece(wash,'Washer_Spin',6),T(SP))])
# the drift: a circle around the tornado
C_=tp+n*.4;a0=atan2((bp-C_).y,(bp-C_).x);r0=(bp-C_).xy.length;arc=[on(C_+V((cos(a0+sg),sin(a0+sg),0))*r0) for sg in [ -.02-.09*i for i in range(16)]]
h=V((sin(radians(ba)),-cos(radians(ba)),0))
if (arc[3]-arc[0]).dot(h)>0:arc=[on(C_+V((cos(a0+sg),sin(a0+sg),0))*r0) for sg in [.02+.09*i for i in range(16)]]
tracks(arc);dust([on(q+n*U(-.5,.5),.1+.10*i) for i,q in enumerate(arc[1:7])],.36)
camera(on(p+d*16.6-n*.4,4.9),on(p,3.3)+d*2+n*.3,27);render()
