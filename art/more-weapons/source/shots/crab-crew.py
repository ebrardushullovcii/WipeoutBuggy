# Pit stop. Nobody asked for one
# PLACE 1 230
W=weapon('crab-crew');surfers([('Surfer_Pinched',f) for f in(1,4,7,10)],big=(1,15));breakers([('Breaker_Pinched',f) for f in(4,)])
p,d,n=road(PL[0],PL[1]);bp=on(p+d*2.6+n*3.3);h=yaw(-d);cam=on(p+d*10.4-n*.4,2.6);C_=W['Crab'];K_=W['CrabKing']
buggy(bp,h-16,0,0,[([m for m in piece(W['Toolbox'],'Toolbox_Out',14) if 'BumperArms' not in m.name],spot(SPOTS_['Toolbox'][0]))])
HD={f:piece(C_,'Crab_Hold',f) for f in(2,5,9)};RN={f:piece(C_,'Crab_Run',f) for f in(1,3,5,7)}
def victim(q,k,f,a,crabs=1):
 q=on(q);M=Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)+a));put(ACTS[k,f],M);w=M@ANK[k,f];o=w-q;o.z=0;o=o.normalized() if o.length>.05 else V((1,0,0))
 for i in range(crabs):
  e=Matrix.Rotation(radians((0,120,-115)[i]),3,'Z')@o;v=w+e*.40-Z*.20 if i==0 else on(q+e*.62,.0);t=(w if i==0 else q)-v;put(HD[(2,5,9)[i]],Matrix.Translation(v)@T(r=(0,0,yaw(V((t.x,t.y,0)))))@T(r=(-14 if i==0 else 0,0,0),s=1.25))
victim(p+d*4.0-n*1.4,'Surfer_Pinched',4,-8);victim(p+d*.6-n*3.9,'Surfer_Pinched',10,14);victim(p-d*1.6+n*1.6,'Surfer_Pinched',7,-20);victim(p-d*5.4-n*1.0,'Surfer_Pinched',1,10);victim(p-d*5.0+n*4.4,'Surfer_Pinched',4,0)
bq=on(p+d*.9+n*.4);victim(bq,'Breaker_Pinched',4,6,0);q=bq+(cam-bq).normalized()*1.35-n*.75;q=on(q);put(piece(C_,'Crab_Cheer',4),Matrix.Translation(q)@T(r=(0,0,yaw(bq-q)),s=1.25))
# the rest of the shift on its way, and the chief
for i,(a,s_,f) in enumerate(((6.0,1.0,1),(6.6,.1,3),(5.2,-.1,5),(6.9,-2.9,7),(2.7,-2.6,3),(-1.6,-2.2,5),(-3.6,.4,1))):q=on(p+d*a+n*s_);go=(p-d*3-n*1.5-q);put(RN[f],Matrix.Translation(q)@T(r=(0,0,degrees(atan2(go.y,go.x))+U(-14,14)),s=1.25))
q=on(p+d*5.6-n*2.3);put(piece(K_,'King_Cheer',4),Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)+14)))
crowd(p-d*8,-d,56,6.8,18,look=tuple(p),bigs=.05);camera(cam,on(p-d*1.0,1.55),26);render()
