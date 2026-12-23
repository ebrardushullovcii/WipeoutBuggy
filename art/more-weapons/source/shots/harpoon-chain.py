# A good haul: two surfers by the shorts and one tower breaker who refuses to discuss it
# PLACE 2 262
W=weapon('harpoon-chain');surfers([('Surfer_Dragged',f) for f in(1,8,16)],big=(1,15));breakers([('Breaker_Dragged',f) for f in(4,)])
p,d,n=road(PL[0],PL[1]);u=(d*1.0-n*.10).normalized();sd=V((u.y,-u.x,0));bp=on(p+u*5.2)
# u: the way the buggy drives
BM=buggy(bp,yaw(u),-3,0,[([m for m in piece(W['Kennel'],'Kennel_Reel',8) if 'Arms' not in m.name],spot(SPOTS_['Kennel'][0]))]);mouth=BM@spot(SPOTS_['Kennel'][0])@V((0,-.27,.30))
CH=piece(W['Chain']);DG={f:piece(W['HarpoonDog'],'Dog_Hold',f) for f in(3,9,15)}
def drag(back,side,kind,f,df,h,s=1):
 v=on(bp-u*back+sd*side);to=(mouth-v);to.z=0;to.normalize();rot=yaw(-to);put(ACTS[kind,f],Matrix.Translation(v)@tilt(v.x,v.y)@T(r=(0,0,rot)))
 o=v+to*(2.02+(.34 if 'Break' in kind else 0));o=on(o,h);pt=mouth-o;az=yaw(-V((pt.x,pt.y,0)));put(DG[df],Matrix.Translation(o)@T(r=(0,0,az)))
 a=o+Z*.17;L=(mouth-a).length;k=round(L);P=[a.lerp(mouth,i/k)-Z*(.30*sin(pi*i/k)) for i in range(k+1)]
 for q,w in zip(P,P[1:]):e=(w-q);R=Matrix.Translation(q)@e.to_track_quat('Y','Z').to_matrix().to_4x4()@Matrix.Diagonal((1.25,e.length,1.25,1));put(CH,R)
 return v
V_=[drag(9.3,-1.9,'Surfer_Dragged',8,3,.50),drag(7.3,-.1,'Surfer_Dragged',1,9,.50),drag(8.6,1.75,'Breaker_Dragged',4,15,.62)]
tr=[]
for v in V_:tr+=[on(v-u*(.9+.55*i)+sd*U(-.3,.3),.10+.05*i) for i in range(2)]
dust(tr,.2);tracks([on(bp-u*(1.2+i)) for i in range(16)])
crowd(bp+u*7,u,34,6.0,12,look=tuple(bp),bigs=.06)
cam=on(bp-u*14.6-sd*.9,2.7);camera(cam,on(bp-u*5.0+sd*.15,1.05),27);render()
