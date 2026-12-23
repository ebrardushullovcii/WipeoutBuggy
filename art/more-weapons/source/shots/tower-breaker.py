# What the first four weapons do to the big guy
# PLACE 3 170
W=weapon('bubble-blower');T_=weapon('tornado-drift');F_=weapon('fire-trail');surfers([('Surfer_Bubble',f) for f in(1,25)]+[('Surfer_HotFeet',f) for f in(3,9)]+[('Surfer_Spun',f) for f in(1,13)],big=(1,15))
breakers([('Breaker_Spun',7),('Breaker_Bubble',5),('Breaker_Blasted',5),('Breaker_HotFeet',5)]);p,d,n=road(PL[0],PL[1]);cam=on(p+d*11.0,3.0)
def big(k,f,M):put(ACTS[k,f],M)
# the bubble in front, scraping along
q=on(p+d*2.6+n*.9);bb=piece(W['Bubble'],'Bubble_Strain',26);MB=Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)-62),s=1.5);put(bb,MB);big('Breaker_Bubble',5,MB@T((0,0,1.06),(0,0,62),s=1/1.5))
for a,s_,z,i in((-4,-1.4,5.6,0),(-7,1.6,7.2,1)):
 v=on(p+d*a+n*s_,z);M=Matrix.Translation(v)@T(r=(0,0,yaw(cam-v)));put(piece(W['Bubble'],'Bubble_Float',(1,25)[i]),M@Matrix.Translation((0,0,-RB_)));put(ACTS['Surfer_Bubble',(1,25)[i]],M)
# the tornado on the left, his hands on his hair
tq=on(p-d*3.4+n*6.4);TM=Matrix.Translation(tq)@T(r=(0,0,yaw(cam-tq)));put(piece(T_['Tornado'],'Tornado_Loop',31),TM);v=tq+(cam-tq).normalized()*3.4+Z*1.2-n*1.6;big('Breaker_Spun',7,Matrix.Translation(V((v.x,v.y,tq.z+3.4)))@T(r=(0,-14,yaw(cam-v)-14)))
put(ACTS['Surfer_Spun',1],Matrix.Translation(tq+Z*6.6-n*2.9)@T(r=(0,30,yaw(cam-tq))))
# fire on the right
tr=piece(F_['Trail']);tr=[m for m in tr if 'Orange' in m.name];rg=F_['Flame_Rig'];FM=[still([F_['Flame_Orange'],rg],'Flame_Dance',f,rg) for f in(1,9,17)]
for i in range(6):a=on(p+d*(-4.6+2*i)-n*(5.0-.12*i),.03);put(tr,Matrix.Translation(a)@tilt(a.x,a.y)@T(r=(0,0,yaw(d))))
for i,(a,s_,k) in enumerate(((-3.4,-4.2,1.0),(-1.2,-6.0,1.1),(2.7,-5.9,1.1),(4.2,-4.0,.9))):v=on(p+d*a+n*s_,.03);put(FM[i%3],Matrix.Translation(v)@T(r=(0,0,yaw(cam-v)),s=k))
v=on(p+d*1.0-n*4.7,.05);big('Breaker_HotFeet',5,Matrix.Translation(v)@T(r=(0,0,yaw(cam-v)+22)));v=on(p-d*3.6-n*6.4,.05);put(ACTS['Surfer_HotFeet',3],Matrix.Translation(v)@T(r=(0,0,yaw(cam-v))))
# and the meteor: exactly as planned
v=on(p-d*1.0-n*1.9,5.3);big('Breaker_Blasted',5,Matrix.Translation(v)@T(r=(0,0,yaw(cam-v)+30))@T(r=(6,0,0)))
crowd(p-d*9,-d,40,6.4,14,look=tuple(p),bigs=.05);camera(cam,on(p-d*1.0,2.8),25);render()
