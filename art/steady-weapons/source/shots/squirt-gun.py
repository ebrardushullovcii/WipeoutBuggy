# The squirt gun at level 5: two jets, and each goes through everybody who stands in a row
# PLACE 1 230
W=weapon('squirt-gun');surfers([('Surfer_Blasted',f) for f in(1,4,7)]+[('Surfer_Swatted',f) for f in(1,5)]+[('Surfer_Shiver',5)],big=(1,15))
p,d,n=road(PL[0],PL[1]);at=p+d*2;ROWS=[(p-d*6.4-n*2.0,20),(p-d*7.0+n*3.4,17)]
def gun(M):
 global NOZ,TOP
 put(piece(W['Squirt_Stand']),M);TOP=M@V((0,0,.27));dd=on(ROWS[0][0],1.0)-(TOP+Z*.165);t=toward(dd,TOP);put(piece(W['Squirt_Gun'],'Gun_Fire',4),t);NOZ=t@V((0,-.45,.165))
 put(piece(W['Squirt_Water'],'Water_Level',9),t@T((0,.075,.265)));put(piece(W['Squirt_Fish'],'Fish_Fire',5),t@T((0,.075,.265+.281*.75),s=.96))
car(at,yaw(-d),(1.0,1.35,1.30),gun);cam=on(p+d*6.6+n*3.0,3.7);LINE=[]
for q,L in ROWS:
 q=on(q,1.0);D_=(q-NOZ).normalized();k=(q-NOZ).length;put(piece(W['Water_Jet'],'Jet_Run',3),toward(D_,NOZ,(1.15,L/10,1.15)));LINE.append((NOZ,D_,L))
 for i,x in enumerate((0,1.7,3.6,5.6,7.9)):
  if k+x>L:break
  c=NOZ+D_*(k+x);stand(c,(('Surfer_Blasted',1),('Surfer_Swatted',1),('Surfer_Blasted',4),('Surfer_Shiver',5),('Surfer_Swatted',5))[i],look=at);g=on(c,1.0);g.z=max(c.z,g.z-.25);put(piece(W['Jet_Splash'],'Splash_Loop',3+2*i),toward(-D_,g-D_*.28,1.25))
def clear(q):
 for o,D_,L in LINE:
  h=V((D_.x,D_.y,0)).normalized();w=(q-o);w.z=0;a=w.dot(h)
  if 0<a<L+1 and (w-h*a).length<.95:return False
 return True
crowd(p-d*6.6,-d,170,8.5,30,keep=clear,look=tuple(at),bigs=.04)
camera(cam,on(p-d*4.2+n*.7,1.75),27);render()
