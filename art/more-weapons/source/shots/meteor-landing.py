# Touchdown: the buggy lands, two meteors land with it, Rex loses his hat
# PLACE 4 200
W=weapon('meteor-landing');surfers([('Surfer_Blasted',f) for f in(1,4,7,10)],big=(1,15))
p,d,n=road(PL[0],PL[1]);cp=p+d*5.5;h=yaw(-d)
def print_(q,s,a,f=25):put(piece(W['Footprint'],'Footprint_Stomp',f),Matrix.Translation(on(q,.04))@tilt(q[0],q[1])@T(r=(0,0,a),s=s))
print_(cp,1,h,7);h2=on(p-d*8.5-n*3.4);h3=on(p-d*13+n*4.6);print_(h2,.72,h+25,8)
buggy(cp,h,-3,2,[(piece(W['Rex'],'Rex_Brace',13),spot(SPOTS_['Rex'][0]))],z=.16)
def met(q,az,dive,s=1):put(piece(W['Meteor'],'Meteor_Fly',5),Matrix.Translation(q)@T(r=(0,0,az))@T(r=(dive,0,0),s=s))
met(on(h2,4.4)+d*-.6,yaw(d)+30,30,1.5);met(on(h3,7.6)-n*1.5,yaw(d)-30,30,1.4)
for i,(a,s_,z) in enumerate(((-3.4,-5.8,3.4),(-4.4,.4,4.2),(-9,-7.6,4.4),(-10,-.2,6.2),(-2.6,4.6,3.0),(1.4,-6.6,2.4),(-6.6,5.2,4.6))):
 q=on(p+d*a+n*s_,z);put(ACTS['Surfer_Blasted',(1,4,7,10)[i%4]],Matrix.Translation(q)@T(r=(0,0,U(-70,70)+yaw(d)))@T(r=(U(-40,30),U(-40,40),0)))
 if i%2:put([BOARD],Matrix.Translation(q+V((U(-1,1),U(-1,1),.9)))@T(r=(U(0,360),U(0,360),U(0,360)))@T((0,0,-.9)))
crowd(p-d*1.5,-d,70,6.6,24,keep=lambda q:(q-h2).xy.length>3.6 and (q-cp).xy.length>6.6,look=tuple(cp),bigs=.07)
dust([on(h2+V((cos(t),sin(t),0))*4.6,.25) for t in[tau*i/9 for i in range(9)]],.4)
camera(on(cp+d*9.6-n*3.0,7.0),on(cp-d*4.6,1.7)+n*-.4,27);render()
