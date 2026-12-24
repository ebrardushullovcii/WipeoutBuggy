# Fire Drill: the hose gets away and swings once around the whole car
# PLACE 1 230
W=weapon('squirt-gun');surfers([('Surfer_Blasted',f) for f in(1,4,7,10)]+[('Surfer_Swatted',f) for f in(1,5)],big=(1,15))
p,d,n=road(PL[0],PL[1]);at=p+d*1.0;h0=(-d-n*.95).normalized()
def gun(M):
 global NOZ
 put(piece(W['Drill_Stand']),M);TOP=M@V((0,0,.27));t=toward(on(at+h0*11,.6)-(TOP+Z*.165),TOP);put(piece(W['Drill_Gun'],'Drill_Fire',4),t);NOZ=t@V((0,-.45,.165))
 put(piece(W['Squirt_Water'],'Water_Level',9),t@T((0,.075,.265)));put(piece(W['Drill_Fish'],'Chief_Panic',5),t@T((0,.075,.265+.281*.75),s=.96))
car(at,yaw(-d),(0,1.64,1.505),gun);cam=on(p+d*8.2+n*1.6,5.4);D_=(on(at+h0*11,.55)-NOZ);put(piece(W['Water_Jet'],'Jet_Run',3),toward(D_,NOZ,(2.4,D_.length/10*1.05,2.4)))
for i,(a,r,z) in enumerate(((3,6,.15),(4,8.6,.2),(9,7.2,.5),(12,9.8,.7),(16,5.6,.9),(20,8.4,1.2),(26,6.6,1.0),(29,9.6,1.3),(36,7.8,1.1),(44,6.2,.9),(48,9.0,.8),(56,7.4,.5),(64,8.8,.3),(72,6.6,.1))):
 # it turns to the right, whoever it has passed is in the air
 v=Matrix.Rotation(radians(a),3,'Z')@h0;q=at+v*r;f=(('Surfer_Blasted',1),('Surfer_Swatted',5),('Surfer_Blasted',4),('Surfer_Blasted',7))[i%4];put(ACTS[f],Matrix.Translation(on(q,z))@T(r=(0,0,yaw(-v)+40*i)))
 if i<5:put(piece(W['Jet_Splash'],'Splash_Loop',1+2*i),toward(-D_,on(q,z+.8),1.0))
def clear(q):
 w=q-at;w.z=0;a=degrees(atan2(h0.x*w.y-h0.y*w.x,h0.dot(w)));return not(-7<a<80 and w.length<11.6) and w.length>4.2
crowd(p-d*3,-d,190,9.5,30,keep=clear,look=tuple(at),bigs=.04)
camera(cam,on(p-d*4.4-n*.5,1.0),25);render()
