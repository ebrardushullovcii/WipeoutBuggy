# Somebody pulled the plug
# PLACE 1 120
W=weapon('black-hole-drain');surfers([('Surfer_Swirled',f) for f in(1,7,13,19)]+[('Surfer_Flushed',10)],big=(1,15));breakers([('Breaker_Stuck',f) for f in(7,)])
p,d,n=road(PL[0],PL[1]);h=yaw(-d);c1=on(p-d*3.0+n*1.6);c2=on(p+d*4.2-n*3.7);cam=on(p+d*11.6-n*.2,4.9)
DR=W['Drain'];A={o.name:o for o in DR.children_recursive};NM=[k for k in A if k not in('Drain_Shorts','Drain_Burp')]
def sink(c,s,f,skip=()):
 M=Matrix.Translation(on(c,.03))@tilt(c.x,c.y)@T(r=(0,0,yaw(cam-c)),s=s);put(still([A[k] for k in NM if k not in skip],'Drain_Swirl',f,DR),M);return M
def ride(M,r,a,k,f):q=M@V((r*sin(radians(a)),-r*cos(radians(a)),.52));e=M@V((0,0,.3))-q;put(ACTS[k,f],Matrix.Translation(q)@T(r=(0,0,yaw(e)+(18))))
M=sink(c1,1.12,9);[ride(M,r,a,'Surfer_Swirled',f) for r,a,f in((2.75,20,1),(2.5,-62,7),(2.9,112,13),(2.7,190,19),(1.55,-140,1),(1.75,66,13))];g=M@V((0,0,0));put(ACTS['Surfer_Flushed',10],Matrix.Translation(g+Z*.35)@T(r=(0,0,yaw(cam-g)-40)))
M=sink(c2,.80,30,('Drain_Eyes',));put(ACTS['Breaker_Stuck',7],Matrix.Translation(M@V((0,0,.12)))@T(r=(0,0,yaw(cam-c2)-8)));ride(M,2.9,128,'Surfer_Swirled',7);ride(M,2.8,-112,'Surfer_Swirled',13)
bp=on(p+d*3.8+n*2.7);buggy(bp,h-14,0,0,[([m for m in piece(W['Tub'],'Tub_Drain',26) if 'BumperArms' not in m.name],spot(SPOTS_['Tub'][0]))])
crowd(p-d*6,-d,56,6.8,22,keep=lambda q:(q-c1).xy.length>5.3 and (q-c2).xy.length>4.3,look=tuple(c1),bigs=.06);camera(cam,on(p,.9)-n*.2,25);render()
