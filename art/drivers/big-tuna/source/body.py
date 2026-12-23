# Rest landmarks and contact surfaces follow the approved human rig (mm).
hip=Z*436;waist=Z*511;chest=Z*599;neck=Z*726;head=Z*750
bind={'root':(Z*0,Z*165,None),'pelvis':(hip,waist,'root'),'spine':(waist,chest,'pelvis'),'chest':(chest,neck,'spine'),'neck':(neck,head,'chest'),'head':(head,Z*H,'neck')}
group='Racing suit';bn='pelvis'
body([(367,74,62),(383,131,90),(408,155,110),(438,166,121),(465,164,120),(506,148,110)],'pants',16,k=.88)
ws=['pelvis',mix('pelvis','spine'), 'spine',mix('spine','chest',.22),mix('spine','chest',.78),*['chest']*4]
body([(452,164,119),(484,178,146,-5),(520,185,161,-10),(563,189,166,-11),(606,185,156,-14),(652,173,141,-12),(682,161,115,-5),(708,118,86),(733,68,59)],'oil',20,ws=ws)
body([(443,166,130,-4),(452,178,143,-6),(484,188,157,-7),(494,187,158,-7),(520,188,165,-10),(563,192,170,-11),(594,191,165,-13),(610,189,161,-13)],['boot','deep','teal','pants','pants','pants','deep'],20,ws=['pelvis','pelvis',mix('pelvis','spine'),*['spine']*2,*ws[3:6]])
ball((0,-161,469),(40,12,24),'gold',10,5,k=.55)
disc((0,-174,469),X*25,Z*15,1,'deep',12)
bn='chest'
body([(681,61,51),(720,64,57),(755,64,57),(825,71,67)],'tan',12,ws=['chest',mix('chest','neck'),mix('head','neck',.63),'head'])
body([(660,107,86),(681,145,111),(708,148,113),(727,141,107),(736,96,89)],['wine','red','rose','orange'],18)
for d in [-1,1]:
 # Wide suspenders, brass clasp, rubber patch
 pts=[(d*x,y,z) for x,y,z in [(95,-158,579),(94,-156,605),(103,-136,642),(116,-102,677),(112,-55,698),(105,0,705),(109,74,685),(96,122,642),(89,143,591),(84,153,548),(78,127,486)]]
 tube(pts,[(25,8)]*len(pts),'deep',8,X,[mix('spine','chest',.5)]+['chest']*7+[mix('spine','chest',.6),'spine',mix('spine','pelvis')],.5)
 Q=R('Z',d*24)
 bn=mix('spine','chest',.78)
 ball((d*95,-163,601),(28,9,27),'gold',10,5,Q,k=.46)
 ball((d*99,-171,605),(21,7,13),'deep',8,5,Q,k=.55)
 ball((d*98,-171,589),6,'steel',7,4)
bn='spine'
for d in [-1,1]:
 for z in [526,564]:
  ball((d*51,-191,z),5,'gold',7,4)
ball((0,-180,546),(67,13,42),'deep',12,6,k=.55)
ball((0,-191,547),(32,6,16),'yellow',9,5)
disc((-28,-198,547),X*15,Z*14,1,'yellow',3)
ball((17,-198,552),4,'ink',6,4)
for d,side in [(-1,'.R'),(1,'.L')]:
 th,ca,ft,cl,ua,fa,ha=[a+side for a in ('thigh','calf','foot','clavicle','upperarm','forearm','hand')]
 P=V((d*87,0,436));K=V((d*100,-10,265));A=V((d*112,0,92));S=V((d*174,0,673));E=V((d*258,0,525));W=V((d*265,-152,495))
 bind.update({th:(P,K,'pelvis'),ca:(K,A,th),ft:(A,A-Y*135,ca),cl:(Z*675,S,'chest'),ua:(S,E,cl),fa:(E,W,ua),ha:(W,W-Y*84,fa)})
 group='Legs';bn=th
 body([(231,50,48,-8,102*d),(260,58,56,-10,100*d),(285,65,61,-10,98*d),(325,76,75,-6,94*d),(366,79,81,0,90*d),(399,81,82,0,88*d),(436,70,71,0,87*d),(458,55,50,0,85*d)],'pants',12,ws=[ca,mix(ca,th),th,th,th,th,mix(th,'pelvis',.42),'pelvis'])
 bn=ca
 body([(125,42,38,0,d*112),(180,51,50,0,d*107),(211,57,53,0,d*105),(245,54,49,-8,102*d),(270,52,49,-10,d*100)],'pants',12)
 ball((d*100,-55,271),(52,25,41),'deep',10,5,k=.72)
 group='Wellies';bn=ft
 offset=X*(112*d)
 body([(0,66,104,-45),(6,77,115,-45),(18,79,117,-45),(25,80,118,-45),(32,80,118,-45),(45,77,115,-45),(69,76,112,-43),(80,71,104,-39),(96,65,79,-18),(127,57,55),(179,65,63),(194,70,67),(213,70,66),(221,67,64)],['ink','ink','gum','lemon','deep','oil','oil','oil','oil','oil','gum','deep','yellow'],16,k=.72,ws=[ft]*9+[mix(ft,ca),ca,ca,ca,ca])
 for j in range(5):
  y=-108+j*36
  for sign in [-1,1]:
   x=(71 if j in (0,4) else 78)*sign
   ball((x,y,11),(6,11,8),'ink',7,4,k=.58)
 ball((0,-121,55),(74,48,35),'deep',12,6,k=.65)
 for j in range(3):
  tube([(-48,-79+j*13,87+j*9),(0,-99+j*15,93+j*10),(48,-79+j*13,87+j*9)],5,'gum',5,Y)
 ball((d*60,-12,152),(8,31,29),'deep',10,5)
 disc((d*69,-12,152),d*Y*20,Z*20,2,'red',12)
 disc((d*72,-12,152),d*Y*11,Z*11,1,'cream',10)
 offset=Z*0
 group='Sleeves';bn=ua
 tube([S.lerp(E,t) for t in [-.26,-.16,0,.23,.44,.66,.83,.9,1.01,1.12]],[34,54,66,72,71,69,62,60,57,42],'oil',12,Y,[mix(cl,ua,.5)]+[ua]*7+[mix(ua,fa,.2),mix(ua,fa,.62)])
 tube([S.lerp(E,t) for t in [.24,.32,.46,.53]],[74,75,75,73],['cream','orange','cream'],12,Y,cap=False)
 bn=fa
 tube([E.lerp(W,t) for t in [-.17,0,.19,.26,.34,.39,.65,.7,.88,.98]],[36,53,59,59,58,50,40,43,45,40],['oil','oil','gum','yellow','lemon','slick','cream','slick','deep'],12,X,[mix(ua,fa,.25),mix(ua,fa)]+[fa]*8)
 tube([E.lerp(W,t) for t in [.48,.51,.55]],[48,47,46],['teal','deep'],14,X,cap=False)
 group='Gloves';bn=ha
 # grip axis Z at W-57Y
 offset=W-57*Y
 ball((24*d,21,0),(30,39,53),'slick',12,7,k=.88)
 ball((12*d,41,0),(32,29,39),'deep',10,6)
 ball((47*d,19,0),(9,26,34),'deep',10,6)
 disc((57*d,18,1),Y*d*18,Z*23,1,'yellow',10)
 for j in range(4):
  z=34-j*23
  tube([(d*34,4,z),(d*31,-14,z),(d*19,-28,z),(0,-33,z),(-17*d,-27,z),(-27*d,-14,z),(-27*d,-7,z)],[14,14,13,13,12,11,6],['deep','slick','slick','slick','deep','deep'],7,Z)
 tn='thumb_01'+side;tt='thumb_02'+side
 bind[tn]=(offset+V((d*11,34,13)),offset+V((-d*21,25,31)),ha)
 bind[tt]=(bind[tn][1],offset+V((-d*32,0,11)),tn)
 tube([(d*17,34,11),(d*4,34,21),(-d*8,29,29),(-d*21,25,31),(-d*27,17,25),(-d*31,8,16),(-d*32,3,10),(-d*32,2,7)],[19,20,19,18,17,17,14,7],['slick','slick','slick','slick','slick','deep','deep'],9,Z,[ha,mix(ha,tn,.7),tn,mix(tn,tt),tt,tt,tt,tt])
 offset=Z*0
for d,side in [(-1,'.R'),(1,'.L')]:
 ua='upperarm'+side;cl='clavicle'+side
 bn=cl;group='Yoke'
 tube([(0,0,681),(d*65,-2,681),(d*115,-4,678),(d*145,0,675),(d*174,0,673)],[34,44,48,46,38],'oil',9,Z,[mix('neck',cl,.47),cl,cl,cl,mix(cl,ua)])
group='Lining'
bn='pelvis'
ball((0,-2,405),(102,29,29),'pants',12,5)
bn='chest'
tube([(0,-20,665),(0,-18,675),(0,-14,699),(0,-10,713),(0,-8,728)],[35,44,46,44,40],['slick','red','slick','slick'],12,X,['chest','chest',mix('chest','neck'),mix('neck','clavicle.R',.55),'neck'])
# Stretch inserts inside gauntlet & elbow keep seams closed under large bends.
for d,side in [(-1,'.R'),(1,'.L')]:
 ua,fa,ha=[n+side for n in ('upperarm','forearm','hand')]
 W=bind[ha][0];E=bind[fa][0];S=bind[ua][0]
 group='Wrist'
 tube([W.lerp(E,.40),W.lerp(E,.28),W.lerp(E,.15),W.lerp(E,.03),W-Y*12,W-Y*22],[26,32,32,28,26,20],['deep','deep','slick','deep','deep'],10,X,[fa,fa,mix(fa,ha,.23),mix(fa,ha,.63),ha,ha])
 group='Elbow'
 tube([E.lerp(S,.28),E.lerp(S,.14),E,E.lerp(W,.13),E.lerp(W,.30)],[28,34,35,33,26],'slick',10,X,[ua,ua,mix(ua,fa),fa,fa])
