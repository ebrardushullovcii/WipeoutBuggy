# The trail gets everybody, and the tower breaker makes the best of it
# PLACE 1 230
W=weapon('sunscreen-slick');surfers([('Surfer_Slide',f) for f in(1,7,13,19)]+[('Surfer_Slip',f) for f in(6,9,11,15)]+[('Surfer_Skate',f) for f in(1,5,9,13)],big=(1,15));breakers([('Breaker_Pose',2),('Breaker_Pose',38)])
for i in range(1,5):W['Bottle_%d'%i].hide_render=True
for k in('Count_Rig','Coffin_Base'):W[k].location.z+=W['Seat_5'].location.z
p,d,n=road(PL[0],PL[1]);h=yaw(-d);way=lambda t:p+d*(4.6+2*t)+n*(-1.0+.16*t)
bp=p+d*2.4-n*1.0;BM=buggy(bp,h+9,-3,2,[(piece(W['Coffin'],'Count_Pump',4),spot(SPOTS_['Coffin'][0]))],z=.05)
TL=still([W['Slick_Tile']],'Slick_Land',10,W['Slick']);SU=still([W['Sun_Relief']],'Slick_Land',10,W['Slick_Sun'])
for t in range(0,9):a=way(t);e=way(t+.5)-way(t-.5);put(TL,Matrix.Translation(on(a,.05))@tilt(a.x,a.y)@T(r=(0,0,yaw(e)),s=(1.0,1.09,1.2)))
a=way(3.3);put(SU,Matrix.Translation(on(a+n*.1,.20))@tilt(a.x,a.y)@T(r=(0,0,yaw(d)),s=1.25))
# globs in the air behind the spout
o=BM@spot(SPOTS_['Coffin'][0])@V((0,-.52,1.02));e=on(way(.8),.1)
for i,u in enumerate((.42,.74)):q=o.lerp(e,u)+Z*1.0*u*(1-u)*2;put(still([W['Glob_Drop']],'Glob_Fly',1+4*i,W['Glob']),Matrix.Translation(q)@T(r=(-20+60*u,0,yaw(e-o)),s=1.0+.4*i))
put(still([W['Glob_Splat']],'Glob_Splat',4,W['Glob']),Matrix.Translation(on(way(.7),.1))@T(s=1.5))
cam=on(p+d*11.6+n*3.7,3.9);L=lambda t,s_,z=.14:on(way(t)+n*s_,z)
for t,s_,k,f,r in((1.75,-.2,'Surfer_Slide',7,-10),(1.1,2.3,'Surfer_Slide',19,40),(1.9,-2.0,'Surfer_Slip',9,25),(1.0,-2.3,'Surfer_Skate',5,-10),(.5,2.9,'Surfer_Skate',1,-25),(-.6,3.6,'Surfer_Slip',11,-10),(-.4,-3.6,'Surfer_Slip',15,20)):q=L(t,s_);put(ACTS[k,f],Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)+r)))
q=L(1.0,-4.6);put(ACTS['Breaker_Pose',2],Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)-30)));q=L(-1.6,5.6);put(ACTS['Breaker_Pose',38],Matrix.Translation(q)@T(r=(0,0,yaw(cam-q))))
crowd(p-d*6.5,-d,40,6.0,13,look=tuple(p),bigs=.08)
camera(cam,on(p+d*3.2-n*.3,1.95),29);render()
