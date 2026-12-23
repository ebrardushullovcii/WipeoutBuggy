# Axial segments start along Z so radial thickness and length can be set independently.
def shaft(name,A,B,parent,r,colors):
 bone(name,A,B-A,parent,True)
 tube([A.lerp(B,t)for t in [-.07,0,.19,.55,.84,1,1.07]],[r*f for f in [.57,.90,1.06,.96,.86,.83,.52]],colors,12,Y)
group='Legs'
for d,sd in [(-1,'.R'),(1,'.L')]:
 for i in range(4):
  a=V((d*(119+22*sin(i*pi/3)),i*63-101,321));b=a+Z*215;c=b+Z*185
  h,l,f=[k+str(i)+sd for k in ['merus','shin','toe']]
  shaft(h,a,b,'pelvis',42,['wine','red','shell','shell','red','wine'])
  shaft(l,b,c,h,37,['red','shell','shell','red','deep','teal'])
  ball(b,(42,41,40),'red',10,6)
  bone(f,c,Z*154,l,True)
  tube([c+Z*z+Y*(max(0,z-60)**2*.002) for z in [-18,0,16,29,39,78,119,147,154]],[21,36,39,39,31,30,24,13,3],['wine','teal','mint','deep','shell','red','deep','ink'],12,Y)
