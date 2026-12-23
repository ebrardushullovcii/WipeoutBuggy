# Somebody pulled the plug
# PLACE 1 120
exec(open(SRC+'/hole.py').read());exec(open(SRC+'/drain.py').read().split('def drain()')[0].split('from regions4')[1].split('\n',1)[1])
W=weapon('black-hole-drain');surfers([('Surfer_Swirled',f) for f in(1,7,13,19)]+[('Surfer_Flushed',f) for f in(13,)],big=(1,15));breakers([('Breaker_Stuck',f) for f in(7,)])
p,d,n=road(PL[0],PL[1]);h=yaw(-d);c1=on(p-d*3.0+n*1.6);c2=on(p+d*4.2-n*3.7);cam=on(p+d*11.6-n*.2,4.9)
DR=W['Drain'];A={o.name:o for o in DR.children_recursive};NM=[k for k in A if k not in('Drain_Shorts','Drain_Burp')];HOLES=[]
def sink(c,s,f,clip='Drain_Swirl'):
 M=Matrix(settle(height,c.x,c.y,radians(yaw(cam-c)),s)[0].tolist());ms=still([A[k] for k in NM],clip,f,DR);q=A['Drain_Mouth'].matrix_world.translation-DR.matrix_world.translation;HOLES.append(Hole(M,q.x,q.z));put(ms,M);return M
def ride(M,r,a,k,f,dz=.50):
 # on the water, feet first, tipped the way the water goes
 t=radians(a);o=V((sin(t),-cos(t),0));put(ACTS[k,f],M@Matrix.Translation(o*r+Z*(zz(r)+dz))@frame(Z.cross(-o)*1,o,Z)@Matrix.Rotation(slope(r),4,'X')@T(r=(0,0,18),s=1/M.to_scale().x))
def flush(M,f,z=-.42,turn=-40):s=M.to_scale().x;put(ACTS['Surfer_Flushed',f],M@Matrix.Translation(Z*z)@T(r=(0,0,turn),s=1/s))
M=sink(c1,1.12,9,'Drain_Gulp');[ride(M,r,a,'Surfer_Swirled',f) for r,a,f in((3.0,20,1),(2.6,-62,7),(3.1,112,13),(2.9,196,19),(1.75,-150,1))];flush(M,13,turn=10)
M=sink(c2,.80,30,'Drain_Gulp');put(ACTS['Breaker_Stuck',7],M@Matrix.Translation(Z*-.25)@T(r=(0,0,-8),s=1/.80));ride(M,3.2,128,'Surfer_Swirled',7);ride(M,3.1,-112,'Surfer_Swirled',13)
cut([o for o in D.objects if o==GR or o.name.startswith('Switchback')],HOLES)
bp=on(p+d*3.8+n*2.7);buggy(bp,h-14,0,0,[([m for m in piece(W['Tub'],'Tub_Drain',26) if 'BumperArms' not in m.name],spot(SPOTS_['Tub'][0]))])
crowd(p-d*6,-d,56,6.8,22,keep=lambda q:(q-c1).xy.length>5.3 and (q-c2).xy.length>4.3,look=tuple(c1),bigs=.06);camera(cam,on(p,.9)-n*.2,25);render()
