# Close to the car: the finished Riptide and Whistler's baby on the rear fenders, the new one between them
# PLACE 1 230
W=weapon('roof-tower');surfers([('Surfer_Aww',f) for f in(6,30)],big=())
p,d,n=road(PL[0],PL[1]);bp=p+d*3.0-n*.6;S1,S2,S3=(spot(SPOTS_['BabySeat'][i]) for i in(8,0,7))
BM=buggy(bp,yaw(-d)+8,0,-1,[(old_seat(W,1,'Riptide','Baby_Suck',1),S1),(old_seat(W,1,None,'Baby_Suck',14),S2),(new_baby('Max','Baby_Suck',57),S2),(old_seat(W,1,None,'Baby_Suck',50),S3),(new_baby('Whistler','Baby_Suck',4),S3)])
c=BM@V((0,1.55,1.98));cam=BM@V((.62,5.05,2.95))
crowd(p-d*8,-d,22,7,10,look=tuple(p),bigs=0);camera(cam,c,34);render()
