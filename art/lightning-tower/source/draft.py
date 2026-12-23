exec(open('stage.py').read())
bloom();beach();lights();backdrop();palm(-13.74,4.93,10.34,2.74);palm(13.97,4.93,8.169,-1.771)
root.location=(-6.19,-2.56,0);root.rotation_euler.z=radians(17)
def clear():
 for o in list(s.objects):
  if o.name.split('.')[0] in P:B.remove(o,do_unlink=True)
for spec in os.getenv('T','0,0').split():
 st,ov=map(int,spec.split(','));tower(st,ov,head=-8)
 h=float(os.getenv('H','8.2'));dd=float(os.getenv('DIST','27'))
 V_={'front':((-dd*.42,-dd*.9,2.84),(-.6,-.25,h),32),'face':((-5,-16,11.5),(0,-.5,11.4),44),'base':((-6,-12,4),(0,0,3),36),'baser':((9,-10,4),(0,0,3),36),'top':((9,-12,33),(0,-.6,9.5),39),'back':((14,20,9),(0,0,8),32),'side':((dd,-3,5),(0,0,h),32),'crown':((-6,-19,15),(0,0,15),44)}
 for k in os.getenv('VIEW','front').split(','):shoot(f'd_{k}_{st}{ov}',*V_[k])
 clear()
