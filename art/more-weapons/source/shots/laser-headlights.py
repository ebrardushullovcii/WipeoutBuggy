# The ants remember
# PLACE 2 262
W=weapon('laser-headlights');surfers([('Surfer_Scurry',f) for f in(1,3,5,7)],big=(1,15));breakers([('Breaker_Tan',f) for f in(1,)])
p,d,n=road(PL[0],PL[1]);bp=on(p+d*4.6+n*1.5);h=yaw(-d);cam=on(p+d*12.0-n*.2,5.2);LB=W['LaserBeam']
BM=buggy(bp,h-4,0,0,[(piece(W['Ant_L'],'Ant_L_Aim',5),spot(SPOTS_['Ant_L'][0])),(piece(W['Ant_R'],'Ant_R_Aim',5),T((-.493,-1.709,.953)))])
for i,(x,t,w) in enumerate(((.493,on(p-d*5.2-n*1.0),1.0),(-.493,on(p-d*3.6+n*3.6),1.0))):
 a=BM@V((x,-1.98,.953));v=t+Z*.05-a;L=v.length;R_=(-v).to_track_quat('Y','Z').to_matrix().to_4x4();put(piece(LB,'Beam_On',(4,9)[i]),Matrix.Translation(a)@R_@Matrix.Diagonal((.55*w,L/24,.55*w,1)));put(piece(W['BurnSpot'],'Burn_Loop',4),Matrix.Translation(t+Z*.02)@tilt(t.x,t.y)@T(s=1.3))
bq=on(p-d*3.6+n*3.6);put(ACTS['Breaker_Tan',1],Matrix.Translation(bq)@T(r=(0,0,yaw(cam-bq)+14)))
for a,s_,f,r in((-3.4,-2.6,1,60),(-6.6,-3.2,3,-50),(-7.6,.6,5,30),(-1.6,-4.6,7,100),(-5.0,1.4,3,-110)):q=on(p+d*a+n*s_);put(ACTS['Surfer_Scurry',f],Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)+r)))
crowd(p-d*10,-d,56,6.8,18,look=tuple(bp),bigs=.05);camera(cam,on(p-d*.8,1.6),26);render()
