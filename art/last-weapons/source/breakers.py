# The tower breaker's own reactions to the last four weapons, on the same 20 bones: breakers.py save -> breaker-last.blend + .glb
import os;BREAKERS=1;exec(open(os.path.dirname(os.path.abspath(__file__))+'/surfers.py').read())
FILE='breaker-last';MASTER='/surfers/tower-breaker.blend';VIEW=4.4;MID=1.35;PRE='brk'
def oiled(arm,f):
 # covered in oil? Then there is only one thing to do. Three poses while he glides past, and one more for the ladies in the back
 t=f-1;b_=sin(tau*t/12)*.02
 side=dict(body=(0,0,62),at=(0,0,-.10),spine=(-4,0,0),chest=(-8,0,-10),head=(-6,0,-46),ua=((-.30,-.62,-.72),(.42,-.30,-.86)),fa=((.62,-.76,.12),(-.45,-.88,.10)),th=((-.20,-.42,-.88),(.20,.10,-.97)),ca=((-.04,.42,-.90),(.04,.24,-.97)),foot=((22,0,0),(0,0,10)))
 crab=dict(body=(16,0,0),at=(0,0,-.12),spine=(8,0,0),chest=(14,0,0),head=(-20,0,0),ua=((-.78,-.42,-.34),(.78,-.42,-.34)),fa=((.62,-.66,-.36),(-.62,-.66,-.36)),th=((-.46,-.30,-.84),(.46,-.30,-.84)),ca=((-.10,.30,-.95),(.10,.30,-.95)),foot=((0,0,-24),(0,0,24)))
 lats=dict(body=(0,0,180),at=(0,0,-.04),spine=(-4,0,0),chest=(-8,0,0),head=(-4,0,52),ua=((-.86,.10,.18),(.86,.10,.18)),fa=((.42,.06,.90),(-.42,.06,.90)),th=((-.34,-.05,-.94),(.34,-.05,-.94)),ca=((-.08,.10,-.99),(.08,.10,-.99)),foot=((0,0,-18),(0,0,18)))
 end=dict(side,body=(0,0,422))
 k=keyed(t,(0,side),(22,side),(32,crab),(54,crab),(66,dict(lats,body=(0,0,180))),(86,dict(lats,body=(0,0,180))),(96,end))
 fl=1 if (t%32)<22 else 0;k=dict(k,chest=tuple(x+fl*2.5*sin(tau*t/8)*(i==0) for i,x in enumerate(k['chest'])));pose(arm,**k)
def blowdry(arm,f):
 # fifty thousand volts? Finally some volume in the hair. Combs it back, checks the result, combs again
 a=tau*(f-1)/48;q=sin(2*a);j=.5*sin(24*a);u=.5+.5*q
 pose(arm,(-4,3*sin(a),6*sin(a)+j),(0,0,-.02),(-4,0,0),(-8,0,4*sin(a)+j),(-14+6*q,9*sin(a),12*sin(a)),ua=((-.62,-.42+.34*u,.62),(.60,-.10,-.80)),fa=((.46+.10*u,-.40+.75*u,.86),(-.62,-.46,-.44)),th=((-.34,-.06,-.94),(.34,-.16,-.92)),ca=((-.06,.10,-.99),(.06,.22,-.97)),foot=((0,0,-20),(8*u,0,20)))
def cantsee(arm,f):
 # both hands over his eyes. If he can't see the ghost, the ghost can't see him. Peeks once, regrets it
 a=tau*(f-1)/48;t=f-1;pk=smoothstep(14,18,t)*(1-smoothstep(26,28,t));q=sin(12*a)*(1-pk)
 pose(arm,(8,2*sin(a),3*sin(a)),(0,0,-.10),(8,0,0),(16,0,.8*q),(10-8*pk,0,.8*q+10*pk),ua=((-.62,-.76,-.12),(.62,-.76,-.12-.14*pk)),fa=((.62,-.40,.50),(-.62+.26*pk,-.46-.10*pk,.46-.16*pk)),
  th=((.06+.05*q,-.30,-.94),(-.06+.05*q,-.30,-.94)),ca=((-.16-.05*q,.32,-.92),(.16-.05*q,.32,-.92)),foot=((0,0,12),(0,0,-12)))
def coochie(arm,f):
 # coochie coo. Bends down to the little one, wiggles one hand, tilts his head. Nobody has ever seen him like this
 a=tau*(f-1)/48;w=sin(8*a);q=sin(a)
 pose(arm,(24,5*q,6*q),(0,.10,-.34),(8,0,4*q),(8,0,6*q),(-26,16*q,8*q),ua=((-.52,-.78,-.10),(.60,-.10,-.78)),fa=((.10+.10*w,-.90,.42),(-.30,-.80,-.42)),hand=((0,30*w,0),(0,0,0)),
  th=((-.52,-.62,-.58),(.52,-.62,-.58)),ca=((-.12,.42,-.90),(.12,.42,-.90)),foot=((0,0,-24),(0,0,24)))
def rubberduck(b,p,k):
 # nobody asks. Nobody dares
 b.ball(p,(.115*k,.05,.078*k),'yellow',12,7);b.ball(p+V((-.075*k,-.008,.095*k)),(.062*k,.045,.060*k),'yellow',10,6);b.tube([p+V((-.125*k,-.01,.092*k)),p+V((-.175*k,-.014,.088*k))],[(.020*k,.014*k),(.024*k,.008*k)],'orange',6,ends=True);b.ball(p+V((-.090*k,-.050,.110*k)),(.012*k,.008,.015*k),'ink',6,4);b.tube([p+V((.08*k,0,.03*k)),p+V((.150*k,0,.090*k))],[.04*k,.006*k],'yellow',7,ends=True)
def extra(arm):
 global COL
 materials();COL=bpy.context.scene.collection;xray(arm,[o for o in bpy.data.objects if o.type=='MESH' and o.parent==arm],'XRay_Breaker',rubberduck)
CLIPS={'Breaker_Pose':(97,oiled,2),'Breaker_Blowdry':(49,blowdry,1),'Breaker_CantSeeMe':(49,cantsee,1),'Breaker_Coochie':(49,coochie,1)}
ONCE=();LOOPS=tuple(CLIPS);LIMIT={'Knuckles':24000};FREE=()
if ARGS and ARGS[0]=='save':save()
