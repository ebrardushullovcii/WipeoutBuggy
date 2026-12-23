# hero, top and action. env: VIEWS=hero|top|action
exec(open('stage.py').read())
W=os.getenv('VIEWS','hero')
if W=='hero':
 bloom();beach();lights();backdrop();palm(-13.74,4.93,10.34,2.74);palm(13.97,4.93,8.169,-1.771);rocks(-13.7);rocks(14)
 tower(0,0,head=-9,jaw=5);root.location=(-6.3,-3.2,0);root.rotation_euler.z=radians(18)
 shoot('hero',(-12.6,-24.5,2.7),(-1.0,-.3,7.35),34)
if W=='top':
 bloom();beach(12.5,60,700,(24,-16,10),260,50);lights((.60,-.34,.5),((-14,-16,24),5200,12),((8,10,24),5200,10));backdrop()
 tower(6,0,V((-11.6,0,0)),head=6,jaw=6);tower(0,0,O,head=0);tower(0,6,V((11.2,0,0)),head=-4,jaw=6,extra={'O5_Arm':('Z',-20)})
 for x,y,h,l in((-21,8,8,2),(21,8.5,8,-2),(-5.6,9.4,6,1)):palm(x,y,h,l)
 root.location=(-4.9,-6.8,0);root.rotation_euler.z=radians(70)
 for x in(-11.6,0,11.2):                # build squares, 8 x 8 m
  for a in range(4):
   d=polar(a*pi/2);u=Z.cross(d)
   for k in range(-3,4,2):q=V((x,0,.012))+d*4.12+u*k*1.05;ribbon('Plot',[(q-u*.62-d*.07,q-u*.62+d*.07),(q+u*.62-d*.07,q+u*.62+d*.07)],'Suds')
 shoot('top',(0,-32,47.5),(0,.5,8.7),39.5,False,0)
if W=='action':exec(open('action.py').read())
