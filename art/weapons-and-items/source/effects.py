# Small symbol models behind the six effect icons. Kept in items.blend, left out of the GLB.
def fx_more(b):
 def shot(x,z,r,s,c):
  with b.at((x,0,z),(0,r,0),s):
   b.lathe([(0,-.52),(.17,-.50),(.20,-.42),(.20,-.30)],'navy',16);b.lathe([(.20,-.30),(.215,-.28),(.215,.12),(.20,.14)],c,16);b.lathe([(.215,.02),(.232,.03),(.232,.10),(.215,.11)],'cream',16,cap=False)
   b.lathe([(.20,.14),(.185,.28),(.13,.42),(.06,.50),(0,.52)],'cream',16)
   for a in(0,90,180,270):b.prism([(.16,-.52),(.36,-.60),(.36,-.44),(.19,-.18)],.05,'teal','navy',.012,T(r=(90,0,0))if a==0 else T(r=(0,0,a))@T(r=(90,0,0)))
 shot(-.50,-.06,-22,.98,'coral');shot(.42,-.06,22,.98,'coral');
 with b.at((0,-.34,0)):shot(-.04,.08,0,1.22,'orange')
 p=[(-.09,-.27),(.09,-.27),(.09,-.09),(.27,-.09),(.27,.09),(.09,.09),(.09,.27),(-.09,.27),(-.09,.09),(-.27,.09),(-.27,-.09),(-.09,-.09)]
 b.prism([(x*1.05,y*1.05) for x,y in p],.16,'lime','teal',.035,FRONT((.52,-.66,-.44)))
def fx_area(b):
 M=T(r=(52,0,0))
 with b.on(M):
  b.lathe([(.0,.0),(.30,.0),(.30,.10),(.24,.15),(0,.16)],'coral',26);b.prism(star(.22,.5,8),.07,'glowgold','orange',.015,T((0,0,.17)))
  b.ring((0,0,.05),.50,.07,'yellow',34,8);b.ring((0,0,.05),.78,.045,'cream',38,8)
  for i in range(4):
   with b.at((0,0,.12),(0,0,45+90*i)):b.prism([(-.10,.44),(.10,.44),(.10,.80),(.26,.80),(0,1.14),(-.26,.80),(-.10,.80)],.15,'orange','red',.035)
def fx_fast(b):
 b.lathe([(.60,-.14),(.70,-.10),(.72,0),(.70,.10),(.60,.14)],'coral',34,FRONT());b.ring((0,0,0),.63,.06,'chrome',34,8,M=FRONT((0,-.14,0)));b.disc((0,-.15,0),-Y,.60,'clock',32)
 b.lathe([(.12,.70),(.12,.84)],'chrome',14);b.lathe([(.17,.83),(.19,.86),(.19,.96),(.16,.99)],'navy',16)
 for s in(-1,1):
  with b.at((0,0,0),(0,s*42,0)):b.lathe([(.07,.70),(.07,.80)],'chrome',10);b.lathe([(.10,.79),(.10,.88)],'navy',10)
 b.prism([(.10,.56),(-.32,-.06),(-.06,-.06),(-.16,-.60),(.34,.10),(.06,.10),(.26,.56)],.15,'yellow','orange',.03,FRONT((0,-.28,0)))
 for i,z in enumerate((.30,.02,-.26)):b.tube([(-1.16+.10*abs(i-1),0,z),(-.82+.0*i,0,z)],[.03,.065],'cream',8,ends=True)
def fx_speed(b):
 def flame(x,z,h,w,c,y,l=0):b.tube([(x,y,z),(x-.03*h,y,z+.30*h),(x+(.10+l)*h,y,z+.65*h),(x+(.04+l)*h,y,z+h)],[(w,.12),(w*1.05,.12),(w*.55,.08),0],c,12,up=Y,sm=4)
 for x,h,w,l in((-.50,.78,.24,-.15),(-.16,1.02,.28,-.06),(.20,1.16,.28,.05),(.54,.84,.24,.18)):flame(x,.12,h,w,'red',.16,l);flame(x,.16,h*.78,w*.72,'orange',.02,l);flame(x,.2,h*.54,w*.42,'yellow',-.08,l)
 b.lathe([(.60,-.12),(.71,-.09),(.73,0),(.71,.09),(.62,.12)],'navy',36,FRONT((0,-.22,-.12)));b.disc((0,-.35,-.12),-Y,.64,'dial',34);b.ring((0,0,0),.655,.045,'chrome',36,8,M=FRONT((0,-.33,-.12)))
 a=radians(-18);b.prism([(-.17*cos(a)-.05*sin(-a),0) if False else p for p in [(-.16,-.06),(.0,-.085),(.54,-.02),(.54,.02),(0,.085),(-.16,.06)]],.07,'red','red',.015,FRONT((0,-.42,-.12))@T(r=(0,0,-14)));b.lathe([(.13,0),(.13,.06),(.09,.10)],'cream',18,FRONT((0,-.40,-.12)))
def fx_air(b):
 # fat sand tyre with wings, over a cloud
 W=T((0,0,.18),(0,0,-32));
 with b.on(W@T(r=(0,90,0))):
  b.lathe([(.26,-.20),(.40,-.23),(.50,-.19),(.53,-.08),(.53,.08),(.50,.19),(.40,.23),(.26,.20)],'rubber',26)
  for i in range(13):
   for s in(-1,1):
    with b.at((0,0,0),(0,0,360*(i+.25*s)/13)):b.box((.10,.13,.17),'rubber',.02,T((.53,0,s*.105)),1)
  for s in(-1,1):b.lathe([(.27,.16),(.29,.215),(.24,.225),(.20,.15),(0,.14)],['orange','orange','navy','steel'],22,aim((0,0,0),(0,0,s)));b.lathe([(.09,.13),(.09,.22),(.05,.25)],'teal',12,aim((0,0,0),(0,0,s)));
  for s in(-1,1):
   for i in range(5):t=tau*i/5;b.tube([(.05*cos(t),.05*sin(t),s*.16),(.22*cos(t),.22*sin(t),s*.17)],.035,'chrome',6)
 for s in(-1,1):
  with b.at((s*.30,.10,.28),(0,0,s*-14)):
   for i,(l,a,w) in enumerate(((.92,40,.13),(.88,22,.13),(.76,4,.12),(.58,-15,.10))):
    d=V((s*cos(radians(a)),0,sin(radians(a))));u=V((0,0,1));b.tube([d*.02-Z*.07*i,d*l*.45-Z*.05*i+Z*.03,d*l*.85-Z*.04*i,d*l-Z*.04*i],[(.05,.09),(.05,w),(.04,w*.8),0],'white' if i%2==0 else 'mint',9,up=Z,sm=3)
 for x,z,r in((-.46,-.60,.21),(-.18,-.52,.28),(.16,-.54,.27),(.46,-.61,.20),(0,-.68,.26),(-.30,-.69,.19),(.32,-.69,.19)):b.ball((x,.02,z),(r,r*.8,r*.86),'white',14,8)
FX={'more-at-once':fx_more,'bigger-area':fx_area,'faster-firing':fx_fast,'speed-is-power':fx_speed,'air-time':fx_air}
def build_effects(layout=True):
 collection('14 Effect icon models');out={}
 for i,(n,f) in enumerate(FX.items()):
  b=B();f(b);o=b.make('FX_'+n.title().replace('-','_'));out[n]=o;o.location=(20+2.2*i,0,1) if layout else (0,0,0)
 return out
