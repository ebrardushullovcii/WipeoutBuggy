# The three new ghosts, with the finished monster truck ghost at the back, and the surfers who meet them
# PLACE 2 262
W=weapon('ghost-cars');N=new_ghosts();surfers([('Surfer_Spooked',f) for f in(1,8,11,20,25)]+[('Surfer_Dropped',1)],big=(1,15));breakers([('Breaker_CantSeeMe',3),('Breaker_CantSeeMe',22)])
p,d,n=road(PL[0],PL[1]);cam=on(p+d*17.6-n*.4,5.4)
G_=[(N['Ghost_TowTruck'],'tow',p+d*3.6+n*5.0,14,'White','Ghost_Boo',6),(N['Ghost_IceCreamTruck'],'icecream',p-d*1.0+n*.2,-20,'White','Ghost_Drift',14),(N['Ghost_ShoppingCart'],'cart',p+d*5.4-n*4.2,-54,'White','Ghost_Drift',34),(W['Ghost_Monster'],'monster',p-d*7.6-n*6.4,-14,'White','Ghost_Drift',20)]
for r_,car,q,a,k,c_,f in G_:ghost(r_,car,q,yaw(d)+a,k,c_,f)
for q,z,s in((p-d*4.4+n*2.0,3.0,1.7),(p-d*5.2+n*3.4,3.9,1.4)):put(still([W['Puff_Mesh']],'Puff_Rise',9,W['Puff_Mesh']),Matrix.Translation(on(q,z))@T(r=(0,0,yaw(cam-q)),s=s))
free=lambda q:all((q-g[2]).xy.length>3.6 for g in G_)
for q,k,f,r in((p+d*8.0+n*1.3,'Surfer_Spooked',11,15),(p+d*8.4+n*7.4,'Surfer_Spooked',20,-30),(p-d*4.6+n*4.4,'Surfer_Spooked',8,10),(p-d*2.0-n*4.4,'Surfer_Spooked',1,20),(p+d*8.8-n*7.2,'Surfer_Spooked',25,30)):q=on(q);put(ACTS[k,f],Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)+r)))
for q,f,r in((p+d*1.6-n*8.4,3,20),(p-d*3.4+n*8.2,22,-15)):q=on(q);put(ACTS['Breaker_CantSeeMe',f],Matrix.Translation(q)@T(r=(0,0,yaw(cam-q)+r)))
crowd(p-d*15,-d,44,8,13,keep=free,look=tuple(p),bigs=.07)
camera(cam,on(p+d*1.5+n*.1,1.2),27);render()
