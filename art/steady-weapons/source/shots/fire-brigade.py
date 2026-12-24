# Fire brigade: water and fire at the same surfers, steam where they meet, and a full bucket on its way to the tank
# PLACE 1 230
W=weapon('fire-brigade');X_=weapon('squirt-gun');surfers([('Surfer_Blasted',f) for f in(1,4,7)]+[('Surfer_Swatted',f) for f in(1,5)],big=(1,15))
p,d,n=road(PL[0],PL[1]);at=p+d*.7-n*.2;ROWS=[(p-d*6.6-n*3.0,20),(p-d*6.0+n*3.6,17)]
def gun(M):
 global NOZ
 put(piece(W['Brigade_Engine']),M);top=M@V((0,0,.30));t=toward(on(ROWS[0][0],1.0)-(top+Z*.15),top);put(piece(W['Brigade_Gun'],'Brigade_Fire',4),t);NOZ=[t@V((x,-.42,.15)) for x in(.095,-.095)]
 put(piece(W['Brigade_Flame'],'Spark_Fire',4),t@T((-.172,.09,.205)));put(piece(X_['Squirt_Water'],'Water_Level',1),t@T((.172,.09,.215),s=.82));put(piece(X_['Drill_Fish'],'Chief_Fire',5),t@T((.172,.09,.445),s=.82))
car(at,yaw(-d),(1.0,1.35,1.30),gun);cam=on(p+d*6.8+n*2.6,3.8);LINE=[]
for j,(q,L) in enumerate(ROWS):
 q=on(q,1.0);o=(NOZ[0]+NOZ[1])/2;D_=(q-o).normalized();S_=D_.cross(Z).normalized();S_=S_ if (NOZ[0]-o).dot(S_)>0 else -S_;k=(q-o).length;LINE.append((o,D_,L))
 for i,(r,c) in enumerate(((X_['Water_Jet'],'Jet_Run'),(W['Fire_Jet'],'Fire_Run'))):e=o+D_*L+S_*(.16,-.16)[i];put(piece(r,c,3),toward(e-NOZ[i],NOZ[i],(.8,(e-NOZ[i]).length/10,.8)))
 for i,x in enumerate((0,1.7,3.6,5.6)):
  c=o+D_*(k+x);stand(c,(('Surfer_Blasted',1),('Surfer_Swatted',1),('Surfer_Blasted',4),('Surfer_Swatted',5))[i],look=at)
  if i:g=on(c,1.0);g.z=max(c.z,g.z-.25);put(piece(X_['Jet_Splash'],'Splash_Loop',3+2*i),toward(-D_,g-D_*.28,.62))
 put(piece(W['Steam_Burst'],'Steam_Puff',(7,5)[j]),Matrix.Translation(q+D_*.5-Z*.5)@T(s=(2.2,1.7)[j]))
for a,b,z,s,c in((-4.6,1.0,3.5,1.5,3),(-9.5,5.4,4.6,1.5,8)):q=on(p+d*a+n*b,z);put(piece(W['Brigade_Bucket'],'Bucket_Fly',c),Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)+(24,-20)[c>5]),s=s))
def clear(q):
 for o,D_,L in LINE:
  h=V((D_.x,D_.y,0)).normalized();w=(q-o);w.z=0;a=w.dot(h)
  if 0<a<L+1 and (w-h*a).length<.95:return False
 return True
crowd(p-d*6.6,-d,170,8.5,30,keep=clear,look=tuple(at),bigs=.04)
camera(cam,on(p-d*3.6+n*.6,1.6),28);render()
