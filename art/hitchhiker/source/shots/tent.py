# Shaken off: one is still in the air, one lies in his tent and has not given up
# PLACE 1 210
HN=['surfer-hitchhiker_LOD0'];O_=cast('hitchhiker-coast',HN,'Hitch_Off',(12,60));surfers()
c,o=bring(ROOT+'/hitchhiker-coast.blend',lambda n:n=='hitchhiker-tent_LOD0');TT=[o[0].data.copy()];AT_=o[0].location.copy();drop(c)
p,d,n=road(PL[0],PL[1],.2);r=p-d*.6+n*1.5;M=Matrix.Translation(on(r))@T(r=(0,0,yaw(-d)-24),s=1.1);put(O_[1][0].values(),M);put(TT,M@Matrix.Translation(AT_))
q=p+d*3.6-n*3.0;put(O_[0][0].values(),Matrix.Translation(on(q))@T(r=(0,0,yaw(-d)+60),s=1.1))
buggy(p+d*8.5+n*.2,yaw(d)+16,roll=5,z=.35);dust([on(p+d*6.6+n*(.2+s)) for s in(-.9,.9)],.45);crowd(p+d*20,d,14,4.2,16,look=p);camera(on(p-d*7.6+n*.5,2.1),on(p+d*2.4-n*.1,.95),34);render()
