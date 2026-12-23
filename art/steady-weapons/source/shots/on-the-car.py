# All three on the buggy, each on the first place the game gives it
# PLACE 1 230
W={k:weapon(k) for k in('popcorn-cannon','squirt-gun','flip-flop-launcher')};KIDS=BIG=[]
p,d,n=road(PL[0],PL[1]);at=p;M=buggy(at,yaw(-d)+16)
def on_(q):return M@T(q,(0,0,0))
w=W['popcorn-cannon'];A_=on_((0,1.88,1.505));put(piece(w['Popcorn_Cart']),A_);put(piece(w['Popcorn_Cob'],'Cob_Idle',1),A_@T((0,0,.36),(0,0,118)))
w=W['squirt-gun'];A_=on_((1.0,1.35,1.30));put(piece(w['Squirt_Stand']),A_);t=A_@T((0,0,.27),(0,0,112));put(piece(w['Squirt_Gun'],'Gun_Idle',1),t);put(piece(w['Squirt_Water'],'Water_Level',5),t@T((0,.075,.265)));put(piece(w['Squirt_Fish'],'Fish_Idle',1),t@T((0,.075,.265+.281*.85),s=.98))
w=W['flip-flop-launcher'];A_=on_((-1.08,1.31,1.34));put(piece(w['Shoe_Box']),A_);put(piece(w['Centipede'],'Pede_Idle',20),A_@T(r=(0,0,125)))
f=(M.to_3x3()@V((0,-1,0))).normalized();s=V((-f.y,f.x,0))
cam=on(at-f*4.4+s*3.4,3.1);camera(cam,on(at-f*1.1,1.55),36);render()
