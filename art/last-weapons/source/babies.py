# Roof tower. A mini tower is of course a baby tower. It sits in a child seat, sucks its pacifier, and when the pacifier pops out, somebody gets it.
# One seat and one skeleton for every tower. A new tower only needs a new body and head on the same bones.
MZ=V((0,-.215,.505))      # where every baby shoots from, and where the pacifier sits
HC=V((0,.015,.530))
def seat():
 root=empty('BabySeat');b=B()
 # base with a belt through it, shell, wings
 b.box((.40,.40,.050),'navy',.018,T((0,.02,.028)),2);b.box((.34,.045,.030),'orange',.008,T((0,-.175,.034)),1);b.box((.44,.030,.022),'red',.006,T((0,.06,.060)),1)
 tl=T((0,.205,.12),(-12,0,0))
 b.on(tl);b.box((.400,.075,.640),'navy',.034,T((0,.035,.280)),3);b.box((.330,.050,.600),'fabric',.022,T((0,-.012,.285)),2)
 for s in(-1,1):
  b.box((.050,.180,.300),'navy',.022,T((s*.185,-.055,.120)),2);b.box((.034,.150,.255),'coral',.014,T((s*.158,-.060,.130)),2)
  b.box((.052,.185,.215),'navy',.024,T((s*.205,-.060,.470),(0,0,-s*8)),2);b.box((.036,.150,.165),'fabric',.015,T((s*.176,-.066,.470),(0,0,-s*8)),2)
 b.tube([(-.12,.075,.58),(-.12,.105,.665),(.12,.105,.665),(.12,.075,.58)],.015,'chrome',8,sm=2,ends=True)
 b.M=b.stack.pop();b.box((.370,.340,.110),'navy',.040,T((0,.010,.105)),3);b.box((.300,.310,.070),'fabric',.028,T((0,-.005,.150)),2)
 for x in(-.13,.13):b.disc((x,-.198,.036),(0,-1,0),.012,'chrome',8,bulge=.004)
 b.make('Seat_Shell',root,sharp=50)
 # sign on a spring
 b=B();b.tube([(.155+.012*cos(t*tau*5),.275+.012*sin(t*tau*5),.700+.10*t) for t in(i/40 for i in range(41))],.0045,'chrome',5);sg=empty('Sign',root,(.155,.275,.800));h=B()
 h.prism([(0,-.125),(.125,0),(0,.125),(-.125,0)],.014,'onboard','ink',.003,T((0,-.0,.105))@frame(X,Z,-Y),art=('onboard',-.127,-.127,.127,.127));b.make('Sign_Spring',root);h.make('Sign_Plate',sg)
 # level 2: a mobile to look at. Level 3: more milk, straight from the top. Level 4: a crown, because by now the baby runs this car
 b=B();b.tube([(-.10,.300,.60),(-.10,.300,.86),(-.07,.18,.985),(0,-.03,1.000)],[.012,.012,.010,.008],'white',7,sm=3,ends=True);b.ball((0,-.03,.990),.018,'coral',8,5);b.make('Seat_Mobile',root);mo=empty('Mobile',root,(0,-.03,.975));b=B()
 for k in range(4):
  a=tau*k/4;q=V((.150*cos(a),.150*sin(a),0));b.tube([(0,0,0),q],.006,'white',5,ends=True);b.tube([q,q+V((0,0,-.055))],.0028,'cream',4);e=q+V((0,0,-.085));M=T(e,(0,0,degrees(a)+90))
  b.on(M)
  if k==0:b.prism(star(.045,.5),.016,'yellow',None,.003,frame(X,Z,-Y))
  elif k==1:b.ball((0,0,0),(.036,.024,.022),'yellow',9,5);b.ball((.028,0,.026),(.019,.017,.019),'yellow',8,5);b.tube([(.042,0,.026),(.058,0,.022)],[.008,.004],'orange',5)
  elif k==2:b.prism([(0,.055),(.018,.02),(.016,-.045),(-.016,-.045),(-.018,.02)],.012,'coral','white',.003,frame(X,Z,-Y))
  else:b.ball((0,0,0),(.036,.020,.024),'aqua',9,5);b.prism([(.03,0),(.062,.022),(.062,-.022)],.010,'aqua',None,0,frame(X,Z,-Y))
  b.M=b.stack.pop()
 b.make('Mobile_Toys',mo)
 b=B();c=V((-.150,.285,.665));b.lathe([(.020,0),(.030,.006),(.042,.030),(.044,.040)],['cream','cream','coral'],14,T(c));b.lathe([(.050,.040),(.056,.050),(.058,.110),(.050,.130),(.058,.150),(.058,.215),(.040,.235),(0,.240)],'white',16,T(c));b.lathe([(.0595,.055),(.0595,.105)],'lotion',16,T(c),cap=False)
 for k in range(4):b.box((.034,.006,.005),'aqua',0,T(c+V((0,-.060 if k!=2 else -.053,.062+.038*k))),1)
 b.tube([c+V((0,-.0,.0)),c+V((-.02,-.04,-.05)),c+V((-.070,-.24,-.10)),(-.080,-.200,.455)],[.008]*4,'glass',6,sm=3,ends=True);b.ring((0,0,0),.060,.007,'chrome',14,5,M=T(c+V((0,0,.130))));b.tube([c+V((.058,0,.13)),(-.10,.300,.70)],.008,'chrome',6);b.make('Seat_Milk',root)
 b=B();b.on(T((0,.300,.715)));pts=[]
 b.lathe([(.082,0),(.088,.006),(.088,.030),(.082,.036)],'gold',20,cap=False);b.lathe([(.078,.036),(.078,.002)],'red',20,cap=False)
 for k in range(6):a=tau*k/6;d=V((cos(a),sin(a),0));b.tube([d*.084+V((0,0,.028)),d*.092+V((0,0,.066)),d*.104+V((0,0,.105))],[(.036,.007),(.020,.006),(.002,.002)],'gold',6,up=d);b.ball(d*.105+V((0,0,.110)),.013,('red','aqua')[k%2],7,4)
 b.M=b.stack.pop();b.make('Seat_Crown',root);return root,sg,mo
BONES={'root':((0,0,0),(0,0,.1),None),'body':((0,.03,.17),(0,.03,.36),'root'),'head':((0,.03,.38),(0,.03,.60),'body'),'gun':((0,-.05,.505),(0,-.20,.505),'head'),'lids':((0,-.06,.60),(0,-.12,.60),'head'),'brows':((0,-.06,.66),(0,-.12,.66),'head'),'spin':((0,-.10,.52),(0,-.18,.52),'head'),'hair':((0,.03,.66),(0,.03,.76),'head'),'jaw':((0,-.10,.46),(0,-.16,.45),'head'),'foot.L':((.085,-.08,.20),(.10,-.20,.22),'body'),'foot.R':((-.085,-.08,.20),(-.10,-.20,.22),'body'),'paci':((0,-.215,.505),(0,-.27,.505),'head'),'cord.1':((.02,-.150,.330),(.02,-.200,.400),'body'),'cord.2':((.02,-.200,.400),(0,-.250,.480),'cord.1')}
def body(b,sw,hoop,foot):
 # nappy with a safety pin, bib with a duck, booties
 b.bone='body';b.ball((0,.030,.290),(.128,.118,.130),sw,18,10);b.ball((0,.022,.220),(.142,.132,.072),'white',18,8);b.ring((0,.022,.262),(.134,.124),.011,'white',18,5);b.tube([(-.030,-.114,.232),(.0,-.120,.226),(.030,-.114,.232)],.0055,'chrome',5,ends=True);b.ball((.034,-.112,.234),(.012,.009,.011),'pink',7,4)
 b.prism([(-.058,.058),(-.030,.070),(.030,.070),(.058,.058),(.070,-.010),(.050,-.062),(0,-.076),(-.050,-.062),(-.070,-.010)],.012,'bib','coral',.003,T((0,-.106,.335),(-14,0,0))@frame(X,Z,-Y),art=('bib',-.072,-.078,.072,.072))
 b.ring((0,.022,.392),(.092,.088),.012,hoop,16,6)
 for s,n in((-1,'R'),(1,'L')):
  b.bone='foot.'+n;b.tube([(s*.070,-.060,.195),(s*.092,-.130,.205)],[.042,.038],sw,10,ends=True);b.ball((s*.098,-.178,.222),(.046,.040,.060),foot,12,8);b.ring((s*.094,-.142,.208),.038,.012,'white',12,5,M=Matrix.Translation(V((s*.094,-.142,.208)))@aim((0,0,0),(s*.25,-1,.15))@Matrix.Translation(-V((s*.094,-.142,.208))));b.ball((s*.098,-.205,.268),(.014,.014,.014),'white',7,4)
 # belts over the shoulders and the buckle
 b.bone='body'
 for s in(-1,1):b.tube([(s*.085,.135,.420),(s*.098,.040,.425),(s*.092,-.075,.360),(s*.060,-.118,.280),(s*.012,-.145,.222)],[(.020,.006)]*5,'red',6,up=Z,sm=2)
 b.box((.062,.026,.050),'chrome',.010,T((0,-.148,.212),(10,0,0)),2);b.box((.030,.012,.022),'red',.004,T((0,-.162,.212),(10,0,0)),1)
def pacifier(b,c1,c2):
 b.bone='paci';p=MZ;b.ball(p+V((0,-.006,0)),(.050,.012,.036),c1,16,6,k=.8);b.ball(p+V((0,-.022,0)),(.022,.014,.022),c2,10,6);b.ring((0,0,0),.026,.0065,c2,14,6,M=frame(Y,Z,X,p+V((0,-.050,0))));b.ball(p+V((0,.015,0)),(.020,.022,.018),'cream',9,5)
 # ribbon down to the bib
 b.bone='cord.1';b.tube([(.045,-.118,.372),(.040,-.165,.380),(.025,-.205,.410)],[(.007,.003)]*3,c1,5,sm=2);b.bone='cord.2';b.tube([(.025,-.205,.410),(.018,-.238,.445),(.012,-.258,.480)],[(.007,.003)]*3,c1,5,sm=2);b.bone='body';b.ball((.046,-.116,.372),(.014,.010,.012),c2,8,5)
def eyes(b,L,rim,lid,open_=.45,flat=.55):
 # L: (centre, radius, direction, art) for each eye
 b.bone='head'
 for c,r,d,a,lk in L:b.eye(c,r,d,look=lk,art=a,n=16,flat=flat,rim=rim)
 b.bone='lids'
 for c,r,d,a,lk in L:b.lid(c,(r[0]*1.03,r[1]*1.03),d,(0,0,1),lid,open_,flat=flat+.08)
def riptide(b):
 # the water cannon: all barrel. The pacifier is the cork
 body(b,'teal','orange','coral');b.bone='head';b.ball((0,.045,.535),(.128,.125,.122),'cream',18,11);b.ball((0,.100,.540),(.118,.085,.112),'orange',16,8)
 b.bone='gun';F=frame(X,Z,-Y,(0,-.040,.505));b.lathe([(.088,0),(.092,.010),(.080,.022),(.080,.095)],['orange','orange','teal'],18,F)
 for i in range(9):a=tau*i/9;b.box((.012,.012,.066),'mint',.003,F@T((.081*cos(a),.081*sin(a),.058),(0,0,degrees(a))),1)
 b.tube([(.080*cos(t),-.146,.505+.080*sin(t)) for t in(tau*i/24 for i in range(24))],.024,[('red' if (i//3)%2 else 'white') for i in range(24)],8,up=Y,closed=True);b.disc((0,-.140,.505),(0,-1,0),.066,'spout',18,bulge=-.004)
 b.tube([(0,-.150,.505),(0,-.208,.505)],[.030,.026],'cream',9)
 eyes(b,[(V((s*.074,-.050,.612)),(.050,.056),(s*.42,-1,.20),'eye',(-s*.03,0)) for s in(-1,1)],'orange','orange',.42)
 # knitted bonnet with a bow
 b.bone='head';b.ball((0,.070,.590),(.125,.118,.098),'aqua',18,8,z0=.45);b.ring((0,.030,.628),(.122,.100),.016,'white',22,6,M=Matrix.Translation(V((0,.03,.628)))@T(r=(38,0,0))@Matrix.Translation(-V((0,.03,.628))));b.bone='hair';b.ball((0,.055,.700),(.030,.030,.030),'white',10,6)
 pacifier(b,'yellow','coral')
def brainfreeze(b):
 # the freezer: tired since birth
 body(b,'mint','red','red');b.bone='head';b.ball((0,.030,.540),(.145,.132,.128),'navy',20,12)
 for s in(-1,1):b.ball((s*.052,-.060,.535),(.066,.052,.080),'white',13,8);b.lathe([(.056,0),(.060,.012),(.060,.040),(.040,.052),(0,.052)],['orange','teal','teal','orange'],14,aim((s*.128,.030,.545),(s,0,0)));b.ball((s*.100,-.088,.482),(.018,.010,.010),'pink',8,4)
 b.bone='gun';b.tube([(0,-.070,.505),(0,-.125,.505),(0,-.190,.505)],[.052,.046,.034],'orange',14);b.ring((0,-.190,.505),.034,.009,'gold',14,6,M=Matrix.Translation(V((0,-.190,.505)))@T(r=(90,0,0))@Matrix.Translation(-V((0,-.190,.505))));b.disc((0,-.190,.505),(0,-1,0),.030,'aqua',12)
 eyes(b,[(V((s*.056,-.098,.572)),(.043,.050),(s*.26,-1,.10),'eyeblue',(0,-.06)) for s in(-1,1)],'navy','blue',-.02)
 b.bone='head';b.ball((0,.035,.600),(.140,.128,.095),'coral',18,7,z0=.42);b.ring((0,.030,.612),(.141,.130),.018,'cream',22,6,M=Matrix.Translation(V((0,.03,.612)))@T(r=(14,0,0))@Matrix.Translation(-V((0,.03,.612))));b.bone='hair';b.ball((0,.035,.712),(.036,.036,.036),'white',11,7)
 b.bone='body';b.ring((0,.022,.408),(.108,.102),.030,'red',18,7);b.tube([(-.085,-.060,.405),(-.125,-.085,.350),(-.135,-.095,.280)],[(.028,.010)]*3,'stripes',7,sm=2,ends=True)
 pacifier(b,'aqua','white')
def gusto(b):
 # the giant fan: three months old, and the moustache is already coming
 body(b,'teal','gold','brown');b.bone='head';b.lathe([(.060,-.02),(.050,.03)],'gold',14,T((0,.03,.40)))
 b.tube([(.122*cos(t),.0,.545+.122*sin(t)) for t in(tau*i/30 for i in range(30))],(.030,.040),[('red' if (i//5)%2 else 'white') for i in range(30)],9,up=Y,closed=True);b.lathe([(0,.075),(.075,.062),(.105,.030),(.108,.0)],['navy','navy','teal'],18,frame(X,-Z,Y,(0,.012,.545)))
 b.bone='spin';b.on(T((0,-.012,.545)))
 for k in range(4):b.on(T(r=(0,90*k,0)));b.prism([(.012,-.010),(.050,-.040),(.092,-.026),(.096,.020),(.050,.030),(.012,.012)],.010,'red' if k%2 else 'yellow',None,.003,T((0,0,0),(0,0,0))@frame(X,Z,-Y)@T(r=(24,0,0)));b.M=b.stack.pop()
 b.ball((0,-.012,0),(.026,.026,.026),'gold',10,6);b.M=b.stack.pop()
 b.bone='head'
 for k in range(8):a=tau*(k+.5)/8;b.tube([(.028*cos(a),-.062,.545+.028*sin(a)),(.075*cos(a),-.058,.545+.075*sin(a)),(.118*cos(a),-.030,.545+.118*sin(a))],.0042,'chrome',5,sm=2)
 b.ring((0,0,0),.072,.004,'chrome',20,5,M=frame(X,Z,-Y,(0,-.059,.545)));b.bone='gun';b.tube([(0,-.060,.505+.04),(0,-.130,.52),(0,-.205,.505)],[.030,.024,.022],'orange',9,sm=2)
 eyes(b,[(V((s*.056,-.026,.690)),(.052,.056),(s*.22,-1,.08),'eye',(-s*.04,0)) for s in(-1,1)],'coral','coral',.30)
 b.bone='jaw'
 # five hairs on each side, combed with great care
 for s in(-1,1):
  for k in range(4):b.tube([(s*.008,-.072,.636+.003*k),(s*(.040+.008*k),-.086,.624+.012*k),(s*(.075+.012*k),-.076,.640+.017*k)],[.0065,.0055,.001],'brown',5,sm=2)
 b.bone='hair';b.tube([(0,.0,.728),(.012,-.004,.770),(-.012,-.010,.795),(-.030,-.012,.778)],[.010,.008,.006,.001],'brown',6,sm=2,ends=True)
 pacifier(b,'coral','gold')
def livewire(b):
 # the lightning tower: has never slept a single minute
 body(b,'violet','gold','ink');b.bone='body';b.ring((0,.022,.172),(.135,.128),.030,'rubber',20,7);b.bone='head';b.lathe([(.060,.385),(.075,.395),(.060,.405),(.074,.415),(.060,.425)],['copper','cream','copper','cream'],14,T((0,.03,0)))
 b.ball((0,.030,.550),(.158,.128,.118),'yellow',20,12);b.tube([(0,-.085-.012,.600),(0,-.050,.655),(0,.030,.672),(0,.110,.640)],[(.022,.006)]*4,'violet',6,up=X,sm=2) if 0 else None
 # the grin runs from ear to ear, three teeth so far
 patch(b,lambda u:((u-.5)*.250,.520+.030*(2*u-1)**2),lambda u:((u-.5)*.215,.462+.046*(2*u-1)**2),lambda x,z:.030-.128*sqrt(max(.02,1-(x/.158)**2-((z-.550)/.118)**2))-.004,'zigzag',14,3,'coral',.008)
 for s in(-1,1):b.lathe([(.030,0),(.034,.014),(.018,.026),(.024,.040)],['cream','cream','copper'],10,aim((s*.150,.030,.555),(s,0,0)));b.ball((s*.202,.030,.555),(.020,.020,.020),'copper',9,6)
 eyes(b,[(V((-.060,-.066,.628)),(.048,.050),(-.26,-1,.24),'eyevio',(.05,.05)),(V((.056,-.064,.642)),(.060,.066),(.26,-1,.24),'eyevio',(-.06,-.04))],'copper','violet',.92,.7)
 b.bone='hair'
 for s,x,h in((-1,-.075,.085),(-1,-.028,.120),(1,.028,.125),(1,.080,.080)):b.tube([(x,.040,.645),(x+s*.022,.040,.645+h*.40),(x-s*.004,.040,.645+h*.62),(x+s*.024,.040,.645+h)],[.012,.010,.009,.007],'copper',6,ends=True);b.ball((x+s*.024,.040,.650+h),(.017,.017,.017),'halo' if 0 else 'violet',9,6)
 b.bone='gun';b.tube([(0,-.090,.498),(0,-.200,.505)],[.018,.016],'cream',7);pacifier(b,'violet','yellow')
def kicker(b):
 # the ramp tower already has a kid who does the shooting. This is his little sister, still in the pouch
 body(b,'lime','cream','navy');b.bone='body';b.ball((0,-.030,.262),(.120,.100,.080),'lime',16,7);b.ring((0,-.030,.318),(.112,.094),.013,'cream',18,6)
 b.bone='head';b.ball((0,.030,.555),(.130,.122,.118),'joey',18,11);b.ball((0,-.080,.505),(.072,.070,.056),'joey',13,8);b.ring((0,.022,.622),(.112,.108),.014,'orange',20,6,M=Matrix.Translation(V((0,.022,.622)))@T(r=(12,0,0))@Matrix.Translation(-V((0,.022,.622))))
 b.ball((0,-.140,.545),(.034,.026,.024),'ink',10,6);b.ball((-.010,-.162,.555),(.009,.005,.006),'white',5,3)
 b.bone='hair'
 for s in(-1,1):b.tube([(s*.070,.040,.640),(s*.105,.045,.725),(s*.130,.050,.800),(s*.125,.050,.850)],[(.030,.016),(.042,.018),(.030,.013),(.003,.003)],'joey',10,up=Y,sm=2,ends=True);b.tube([(s*.076,.022,.660),(s*.106,.024,.728),(s*.126,.032,.800)],[(.016,.006),(.026,.007),(.004,.003)],'nose',8,up=Y,sm=2,ends=True)
 b.tube([(-.02,-.02,.668),(0,-.03,.700),(.022,-.02,.668)],[.012,.016,.012],'brown',6,sm=2,ends=True)
 eyes(b,[(V((s*.058,-.068,.592)),(.046,.052),(s*.30,-1,.10),'eye',(-s*.05,0)) for s in(-1,1)],'joey','teal',.36);b.bone='gun';b.tube([(0,-.120,.500),(0,-.205,.505)],[.026,.018],'nose',8);pacifier(b,'orange','cream')
def phony(b):
 # the decoy: a plywood baby. Real eyes behind goggles that are only painted on, and tape in all the wrong places
 body(b,'ply','orange','pink');b.bone='head';n=10
 for i in range(n):
  a=tau*i/n;d=V((sin(a),-cos(a),0));sw=('ply','plydk')[i%2];b.box((.082,.020,.225+.012*((i*7)%3-1)),sw,.004,Matrix.Translation(V((0,.035,.545))+d*.120+V((0,0,.004*((i*5)%3-1))))@T(r=(0,0,degrees(a))),1)
 for z in(.470,.632):b.tube([(.128*sin(tau*i/20),.035-.128*cos(tau*i/20),z) for i in range(20)],[(.012,.007)]*20,'orange',5,up=Z,closed=True)
 b.lathe([(.112,.0),(.112,.012),(0,.018)],'cream',14,T((0,.035,.640)));b.tube([(.108*cos(t),.035+.108*sin(t),.672) for t in(tau*i/20 for i in range(20))],.026,[('red' if (i//5)%2 else 'white') for i in range(20)],8,up=Z,closed=True)
 for s in(-1,1):
  b.tube([(s*.054+.058*cos(t),-.098-.012*abs(sin(t))*0,.578+.060*sin(t)) for t in(tau*i/18 for i in range(18))],[(.011,.006)]*18,'orange',5,up=Y,closed=True)
 b.box((.070,.006,.024),'cream',.002,T((.074,-.094,.500),(0,24,18)),1);b.box((.062,.006,.022),'cream',.002,T((-.110,-.050,.640),(0,-30,-50)),1)
 eyes(b,[(V((s*.054,-.092,.578)),(.047,.050),(s*.12,-1,.04),'eye',(s*.06,.02)) for s in(-1,1)],'ink','plydk',.40)
 # the family duck, plywood as well
 b.bone='hair';b.prism([(-.045,0),(.040,0),(.050,.030),(.026,.040),(.030,.075),(.0,.088),(-.018,.070),(-.012,.045),(-.050,.044)],.014,'yellow',None,.002,T((0,.02,.690))@frame(X,Z,-Y));b.ball((.012,.008,.762),(.007,.004,.008),'ink',5,3);b.box((.024,.012,.010),'orange',.002,T((.040,.02,.758)),1)
 b.bone='jaw';b.prism([(-.075,.020),(0,-.004),(.075,.020),(.050,-.028),(0,-.044),(-.050,-.028)],.012,'mouth','coral',.003,T((0,-.094,.505))@frame(X,Z,-Y));b.bone='gun';b.tube([(0,-.09,.500),(0,-.205,.505)],[.020,.016],'cream',7);pacifier(b,'pink','yellow')
BABIES={'Riptide':riptide,'BrainFreeze':brainfreeze,'Gusto':gusto,'Livewire':livewire,'BigPhony':phony,'Kicker':kicker}
def baby(root,name,fn):
 rig=armature('Baby_%s_Rig'%name,BONES,root);b=B();fn(b);b.make('Baby_%s'%name,None,rig=rig,sharp=58)
 G0=V((0,-.05,.505));NK=V((0,.03,.40))
 def pose_(bd=(0,0,0),bob=0,sq=1,hd=(0,0,0),hb=0,gun=0,gs=1,lid=0,brow=0,spin=0,hair=(0,0),jaw=0,fl=0,fr=0,pc=(0,0,0),pr=(0,0,0),hs=1):
  D={'root':I4};C=V((0,.03,.17));D['body']=Matrix.Translation(C+V((0,0,bob)))@(E3(*bd).to_4x4()@Matrix.Diagonal((1/sq**.5,1/sq**.5,sq,1)))@Matrix.Translation(-C);D['head']=H=D['body']@about(NK,E3(*hd),(0,0,hb),hs)
  D['gun']=H@Matrix.Translation(G0+V((0,gun,0)))@Matrix.Diagonal((gs,2-gs,gs,1))@Matrix.Translation(-G0);D['lids']=H@about((0,-.05,.60 if name!='Gusto' else .69),E3(lid,0,0));D['brows']=H;D['spin']=H@about((0,-.024,.545),E3(0,spin,0));D['hair']=H@about((0,.035,.65),E3(hair[0],hair[1],0));D['jaw']=H@about((0,-.07,.63 if name=='Gusto' else .46),E3(jaw,0,0))
  D['foot.L']=D['body']@about((.070,-.05,.195),E3(fl,0,0));D['foot.R']=D['body']@about((-.070,-.05,.195),E3(fr,0,0));D['paci']=P=D['gun']@Matrix.Translation(V(pc))@about(MZ,E3(*pr))
  # the ribbon always reaches from the bib to the ring
  S,E,Hn=V((.045,-.118,.372)),V((.025,-.205,.410)),V((.012,-.258,.480));D['cord.1'],D['cord.2']=reach(S,E,Hn,D['body']@S,P@Hn,(.3,-.6,-1));return D
 ph={'Riptide':0,'BrainFreeze':1.7,'Gusto':3.1,'Livewire':4.4,'BigPhony':5.2,'Kicker':2.4}[name];calm={'BrainFreeze':.45,'Livewire':1.7,'Kicker':1.3}.get(name,1)
 def suck(f):
  # sucks, looks around, kicks its feet. Brain Freeze nods off, Livewire can't sit still
  t=f-1;a=tau*t/72;s_=.5+.5*sin(6*a);nod=max(0,sin(a-.8))**2 if name=='BrainFreeze' else 0;j=sin(12*a)*(.8 if name=='Livewire' else 0)
  return pose_((1*sin(a),2*sin(a+ph),0),0,1+.010*sin(2*a),(3*sin(2*a)*calm+15*nod,3*sin(a+1)*calm+j,17*sin(a)*calm*(1-nod)),0,0,1+.05*s_,16*nod+(-7 if name=='Livewire' else 0)*s_,0,(360*t/72*2),(5*sin(2*a)+2*j,6*sin(a)),0,14*sin(4*a)*calm,-14*sin(4*a+.5)*calm,(0,.010*s_,0),(4*sin(3*a),0,8*sin(6*a)))
 def fire(f):
  # hold your breath, pop, shot on frame 6, giggle. The pacifier swings back on its ribbon
  t=f-1;up=ease([(0,0),(3,1),(4,1.1),(6,-.7),(10,.2),(14,0),(18,0)],t);o=ease([(0,0),(3.5,0),(5,1),(11,.9),(16,0),(18,0)],t);sw=sin(t*.9)*o;gg=sin(t*2.6)*smoothstep(7,9,t)*(1-smoothstep(14,18,t));bl=1+.16*max(0,up)
  return pose_((-7*max(0,-up)*1.4,0,0),.010*gg,1+.05*up,(6*up+(-10*max(0,-up)),0,0),.012*gg,.038*max(0,-up),1+.22*max(0,up)-.10*max(0,-up),-10*o,0,720*smoothstep(3,18,t),(-26*up,8*gg),5*gg,-30*o+8*gg,-30*o-8*gg,(.13*o+.02*sw,-.075*o,-.150*o+.02*sw),(70*o,20*sw,30*o),1+.05*max(0,up))
 absclip(rig,'Baby_Fire',19,fire);absclip(rig,'Baby_Suck',73,suck);empty('Shot_Spot_'+name,None).parent=rig;return rig
def seated():
 root,sg,mo=seat()
 for n,fn in BABIES.items():baby(root,n,fn)
 def sway(f):a=tau*(f-1)/72;sg.rotation_euler=(radians(3*sin(2*a+1)),radians(7*sin(2*a)),0);sg.location=(.155,.275,.800)
 clip(sg,'Baby_Suck',73,sway,3)
 def round_(f):mo.rotation_euler=(0,0,radians(5*(f-1)));mo.location=(0,-.03,.975)
 clip(mo,'Baby_Suck',73,round_,3);linear('Baby_Suck')
 def jolt(f):t=f-1;k=ease([(0,0),(5,0),(7,1),(10,-.7),(13,.4),(18,0)],t);sg.rotation_euler=(radians(14*k),radians(5*k),0);sg.location=(.155,.275,.800)
 clip(sg,'Baby_Fire',19,jolt,1)
 def quick(f):mo.rotation_euler=(radians(8*sin(f*1.1)*(1-f/19)),0,radians(360*smoothstep(1,19,f)));mo.location=(0,-.03,.975)
 clip(mo,'Baby_Fire',19,quick,1);return root
def shots():
 # what the babies shoot, all along -Y and about half a metre thick
 root=empty('Shot');al=[]
 b=B();b.mat='glow';b.lathe([(0,-.30),(.10,-.27),(.17,-.18),(.19,-.06),(.15,.08),(.08,.22),(0,.36)],'aqua',14,frame(X,-Z,Y));b.disc((0,-.292,0),(0,-1,0),.105,'spout',14,bulge=.02)
 for x,y,z,r in((.15,.16,.05,.045),(-.13,.24,-.05,.036),(.04,.36,.06,.034),(-.05,.46,0,.022)):b.ball((x,y,z),(r,r*1.5,r),'aqua',8,5)
 al.append(b.make('Shot_Riptide',root,sharp=70))
 # an ice lolly, somebody already had a bite
 b=B();b.loft([((0,y,0),X*w,Z*h) for y,w,h in((-.30,.05,.04),(-.28,.12,.075),(-.20,.155,.09),(.12,.155,.09),(.15,.135,.07))],lambda i,j:('coral','coral','yellow','aqua')[i],14,k=.75);b.box((.065,.26,.026),'wood',.010,T((0,.26,0)),1);[b.ball((-.13+.05*k,-.285+.012*(k%2),.0),(.040,.045,.10),'white',7,4) for k in range(3)];b.ball((.11,-.02,.075),(.03,.02,.012),'white',7,4)
 al.append(b.make('Shot_BrainFreeze',root,sharp=60))
 # a burp: three rings of wind, each a bit larger, with the milk still in it
 b=B();b.mat='glow'
 for k in range(3):y=-.18+.22*k;r=.12+.055*k;b.tube([(r*cos(a),y+.02*sin(3*a+k),r*sin(a)) for a in(tau*j/20 for j in range(20))],[.045-.006*k]*20,('ghost','mint','ghost')[k],6,up=Y,closed=True)
 for x,y,z in((.05,-.10,.03),(-.07,.10,-.02),(.02,.30,.08)):b.ball((x,y,z),.030,'white',7,5)
 al.append(b.make('Shot_Gusto',root,sharp=70))
 b=B();b.mat='hot';b.ball((0,0,0),.105,'bolt',10,7);q=random.Random(4)
 for k in range(9):
  z=1-2*(k+.5)/9;a=k*2.4;s_=sqrt(1-z*z);d=V((s_*cos(a),s_*sin(a),z));u=d.orthogonal().normalized();b.mat='glow' if k%2 else 'hot';b.tube([d*.08,d*.17+u*.05,d*.21-u*.04,d*.34],[.034,.026,.020,.002],'violet' if k%2 else 'bolt',5)
 al.append(b.make('Shot_Livewire',root,sharp=30))
 # Big Phony throws a tomato, Kicker's little one a coconut with a bite out of it
 b=B();b.ball((0,0,0),(.155,.150,.135),'red',14,9);[b.tube([(0,0,.125),(.06*cos(a),.06*sin(a),.150),(.105*cos(a),.105*sin(a),.120)],[(.018,.006),(.020,.006),(.002,.002)],'lime',5,sm=2) for a in(tau*k/5 for k in range(5))];b.ball((-.06,-.09,.07),(.03,.02,.03),'white',6,4);al.append(b.make('Shot_BigPhony',root,sharp=70))
 b=B();b.ball((0,0,0),.150,'brown',12,8);[b.ball((.05*cos(a),-.135,.05*sin(a)+.02),(.022,.016,.022),'ink',7,4) for a in(pi/2,pi*7/6,pi*11/6)];q=random.Random(6)
 for k in range(22):z=1-2*(k+.5)/22;a=k*2.4;s_=sqrt(1-z*z);d=V((s_*cos(a),s_*sin(a),z));u=d.orthogonal().normalized();b.tube([d*.146,d*.158+u*.04,d*.168+u*.09],[.010,.007,.001],'joey',4)
 al.append(b.make('Shot_Kicker',root,sharp=60))
 for o in al:o.rotation_mode='XYZ'
 def fly(f):
  a=tau*(f-1)/12
  for k,o in enumerate(al):o.location=(0,0,0);o.scale=(1+.08*sin(2*a+k),1-.08*sin(2*a+k),1+.08*sin(2*a+k));o.rotation_euler=(0,a,0) if k not in(1,4,5) else (a,0,0)
 clip(al,'Shot_Fly',13,fly,1);linear('Shot_Fly');return root
FILE='roof-tower';LOOPS=('Baby_Suck','Shot_Fly');LIMIT={'Baby_%s'%k:6500 for k in BABIES};SHOW='Riptide'
INSPECT={'Shot':(-1.5,0,.5)}
def dress(k,n):
 # tower k at level n, for the pictures
 O=bpy.data.objects
 for i,q in enumerate(BABIES):O['Baby_'+q].hide_render=q!=k
 for q,l in(('Seat_Mobile',2),('Mobile_Toys',2),('Seat_Milk',3),('Seat_Crown',4)):O[q].hide_render=n<l
def icon_scene():
 show([bpy.data.objects['BabySeat']]);dress('Riptide',1);play('Baby_Fire');bpy.context.scene.frame_set(6);return [o for o in bpy.data.objects['BabySeat'].children_recursive if o.type=='MESH' and not o.hide_render],-24,8
def level(n):
 # here the number is tower and level in one, 13 is Riptide at level 3, 24 Brain Freeze at level 4
 dress(list(BABIES)[(n//10-1) if n>9 else 0],n%10)
def build():
 collection('Roof tower');return [seated(),shots()]
