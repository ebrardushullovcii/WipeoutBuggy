# Glare's and Gurgle's babies at work on the rear wing, with their parents watching. The road, camera and crowd of last-weapons/source/shots/roof-tower.py
# PLACE 1 230
W=weapon('roof-tower');surfers([('Surfer_Aww',f) for f in(6,13,30,42)]+[('Surfer_Blasted',f) for f in(1,7)],big=(1,15));breakers([('Breaker_Coochie',3),('Breaker_Coochie',20)])
p,d,n=road(PL[0],PL[1]);bp=p+d*3.0-n*.6;s_=spot(SPOTS_['BabySeat'][0]);L_,R_=s_@T((-.235,0,0)),s_@T((.235,0,0))
BM=buggy(bp,yaw(-d)+8,0,-1,[(old_seat(W,1,None,'Baby_Fire',7),L_),(new_baby('Glare','Baby_Suck',1),R_),(old_seat(W,1,None,'Baby_Suck',30),R_),(new_baby('Gurgle','Baby_Fire',7),L_)])
cam=on(p+d*9.3+n*1.7,3.5)
A_=on(p-d*46+n*13);C_=on(p-d*40-n*13.5)
tower(ART+'/lighthouse-tower/lighthouse-tower.blend',Matrix.Translation(A_)@T(r=(0,0,yaw(bp-A_))));tower(ART+'/whirlpool-tower/whirlpool-tower.blend',Matrix.Translation(C_)@T(r=(0,0,yaw(bp-C_))))
sh=BM@L_;o=sh@V((0,-.25,.60));BQ=on(p+d*3.9-n*3.7);t0=BQ+Z*2.05+V(((o-BQ).x,(o-BQ).y,0)).normalized()*.95
q=o.lerp(t0,.52)+Z*.22;put(new_shot('Gurgle'),Matrix.Translation(q)@T(r=(-6,0,yaw(t0-o)))@T(r=(0,20,0),s=1.1))
for q,k,f,r in((p+d*2.0+n*3.6,'Surfer_Aww',13,-30),(p+d*1.4+n*4.4,'Surfer_Aww',6,-30),(p+d*1.2-n*5.4,'Surfer_Aww',42,30),(p+d*6.6+n*2.0-n*6.4,'Surfer_Aww',30,30)):
 q=on(q);put(ACTS[k,f],Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)+r)))
put(ACTS['Breaker_Coochie',20],Matrix.Translation(BQ)@T(r=(0,0,yaw(o-BQ))))
crowd(p-d*7,-d,34,7,12,keep=lambda q:(q-A_).xy.length>5.2 and (q-C_).xy.length>6,look=tuple(p),bigs=.07)
camera(cam,on(p+d*1.4-n*.75,2.95),26);render()
