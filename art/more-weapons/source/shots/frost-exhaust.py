# Bless you. Seen from the ones who drove up too close
# PLACE 3 170
W=weapon('frost-exhaust');surfers([('Surfer_Shiver',f) for f in(1,4,7,10)]+[('Surfer_Frozen',1)],big=(1,15));breakers([('Breaker_Shiver',4),('Breaker_Frozen',1)])
p,d,n=road(PL[0],PL[1]);bp=on(p+d*4.0+n*1.0);u=(d*.55+n*.84).normalized();sd=V((u.y,-u.x,0));cam=on(bp-u*8.3+sd*5.6,3.3)
# the car drives towards the camera's right, the crowd is behind it
u=(d*.55+n*.84).normalized();h=yaw(u);BM=buggy(bp,h,0,0,[([m for m in piece(W['Snowman'],'Snowman_Sneeze',13)],spot(SPOTS_['Snowman'][0]))])
o=BM@V((.56,1.9,.4));CL=W['FrostCloud'];b_=-u
for a in(-28,0,28):put(piece(CL,'Frost_Blast',9),Matrix.Translation(on(o))@T(r=(0,0,yaw(b_)+180+a)))
def back(r,a):t=radians(a);w=V((b_.x*cos(t)-b_.y*sin(t),b_.x*sin(t)+b_.y*cos(t),0));return on(o+w*r)
IB=W['IceBlock']
for r,a,k,f in((5.0,24,'Surfer_Frozen',1),(8.6,-26,'Breaker_Frozen',1),(3.6,-34,'Surfer_Shiver',4),(7.4,6,'Surfer_Shiver',1),(9.4,30,'Surfer_Shiver',7),(10.6,-6,'Breaker_Shiver',4)):
 q=back(r,a);M=Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)+a*.4));put(ACTS[k,f],M)
 if 'Frozen' in k:put(piece(IB,'Ice_Shake',1),M@T(s=1.55 if 'Break' in k else 1))
c=back(13,0);crowd(c,(c-on(o)).normalized(),30,6,10,look=tuple(bp),bigs=.05)
sd=V((-b_.y,b_.x,0));cam=on(o+b_*6.4+sd*5.6,3.3);camera(cam,on(o)+b_*2.6+sd*.4+Z*.9,24);render()
