# Four dizzy saw fish and a lot of short surfboards. Level 3: 4 m from the middle of the car
# PLACE 1 230
W=weapon('saw-wheels');surfers([('Surfer_Sawn',f) for f in(1,7,13,19)]+[('Surfer_Blasted',5)],big=(1,15));breakers([('Breaker_Sawn',f) for f in(5,)])
p,d,n=road(PL[0],PL[1]);bp=on(p+d*1.6);h=yaw(-d);cam=on(p+d*10.8+n*1.2,5.6);SF=W['SawFish'];HB=W['HalfBoards'];REACH=4.0
def fish(M,f,reach):
 # the saw is one metre long at scale 1: make it as long as the level needs
 ob=list(SF.children_recursive);no=next(o for o in ob if 'Nose' in o.name);no.scale.x=max(.3,reach);m=piece(SF,'Saw_Spin',f);no.scale.x=1;return (m,M)
parts=[fish(T((x,y,z),(0,0,r)),f,REACH-abs(x)-.765) for (x,y,z),r,f in(((1.19,-1.045,.493),0,1),((1.225,1.04,.569),0,4),((-1.19,-1.045,.493),180,6),((-1.225,1.04,.569),180,3))]
buggy(bp,h-12,0,0,parts)
for a,s_,f in((-1.6,4.6,7),(-3.2,-4.2,1),(4.0,-4.6,13),(-6.0,1.2,19),(-5.6,-2.2,7)):
 q=on(p+d*a+n*s_);M=Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)+90+10*s_/4));put(piece(HB,'Half_Drift',f),M);put(ACTS['Surfer_Sawn',f],M)
q=on(p-d*2.0-n*6.4);put(ACTS['Breaker_Sawn',5],Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)-18)))
for a,s_,z,f in((.6,5.8,2.2,9),(-2.0,-3.0,3.2,6)):q=on(p+d*a+n*s_,z);put(piece(HB,'Half_Fly',f),Matrix.Translation(q-Z*1.6)@T(r=(0,0,40*s_)))
crowd(p-d*9,-d,56,6.8,18,look=tuple(bp),bigs=.05);camera(cam,on(p-d*.6,1.1),27);render()
