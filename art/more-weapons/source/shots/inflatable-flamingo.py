# He cannot swim, but he can peck
# Level 3 has two heads, and both are out: a head that pecks is hidden on the car
# PLACE 4 200
W=weapon('inflatable-flamingo');surfers([('Surfer_Bonked',f) for f in(3,10,15)],big=(1,15));breakers([('Breaker_Bonked',19)])
p,d,n=road(PL[0],PL[1]);bp=on(p+d*3.4+n*1.2);h=yaw(-d);cam=on(p+d*11.6+n*.2,5.0)
sp=spot(SPOTS_['Flamingo'][0]);BM=buggy(bp,h-8,0,0,[([m for m in piece(W['Flamingo'],'Flamingo_Peck',7) if 'Head' not in m.name],sp)]);NK=W['PeckNeck']
def neck(j,at_,f,k=1.0):
 # from its place on the bird to the head of the one it is after. Beak at frame 7: 7 m out, 1.4 m down
 a=BM@sp@W['Neck_Spot_%d'%j].matrix_local.translation;v=at_-a;flat=V((v.x,v.y,0));s=k*flat.length/7.0;drop_=-1.4*s;put(piece(NK,'Neck_Peck',f),Matrix.Translation(a)@T(r=(0,0,yaw(flat)))@T(r=(degrees(atan2(drop_-v.z,flat.length)),0,0),s=s))
VC=[(p-d*3.4-n*2.6,'Surfer_Bonked',3,1.75),(p-d*2.8+n*4.0,'Breaker_Bonked',19,2.75)]
for i,(c,k,f,hh) in enumerate(VC):c=on(c);put(ACTS[k,f],Matrix.Translation(c)@T(r=(0,0,yaw(cam-c)+(12,-16)[i])));neck(i+1,c+Z*hh,7)
for a,s_,f in((-.6,-4.4,10),(-6.2,.4,15)):c=on(p+d*a+n*s_);put(ACTS['Surfer_Bonked',f],Matrix.Translation(c)@T(r=(0,0,yaw(cam-c)+20*s_/4)))
crowd(p-d*8,-d,56,6.8,18,keep=lambda q:all((q-on(c)).xy.length>1.6 for c,_,_,_ in VC),look=tuple(bp),bigs=.05);camera(cam,on(p-d*.6,1.9),26);render()
