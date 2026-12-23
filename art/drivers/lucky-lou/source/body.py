# Rest landmarks and contact surfaces follow the approved human rig (mm).
hip=Z*436;waist=Z*511;chest=Z*599;neck=Z*726;head=Z*750
bind={'root':(Z*0,Z*165,None),'pelvis':(hip,waist,'root'),'spine':(waist,chest,'pelvis'),'chest':(chest,neck,'spine'),'neck':(neck,head,'chest'),'head':(head,Z*H,'neck')}
group='Racing suit';bn='pelvis'
body([(367,74,62),(383,131,90),(408,155,110),(438,166,121),(465,164,120),(506,148,110)],'pants',16,k=.88)
ws=['pelvis',mix('pelvis','spine'), 'spine',mix('spine','chest',.22),mix('spine','chest',.78),*['chest']*4]
body([(452,164,119),(484,178,146,-5),(520,185,161,-10),(563,189,166,-11),(606,185,156,-14),(652,173,141,-12),(682,161,115,-5),(708,118,86),(733,68,59)],'suit',20,ws=ws)
# Belt and sleeveless resort shirt
body([(439,167,127,-4),(451,175,142,-6),(483,184,155,-7),(490,180,154,-7)],['boot','rust','boot'],20,ws=['pelvis','pelvis',mix('pelvis','spine'),mix('pelvis','spine')])
ball((0,-161,469),(41,13,26),'gold',10,5,k=.42)
ball((0,-171,469),(28,5,14),'boot',9,5,k=.47)
bn='chest'
body([(679,74,70),(720,64,57),(755,64,57),(825,71,67)],'coral',12,ws=['chest',mix('chest','neck'),mix('head','neck',.63),'head'])
# Camera, leatherette grips, lens barrel, finder and shutter
C=V((0,-189,572));bn='camera';group='Camera'
bind[bn]=(C,C-Y*94,'chest')
offset=C
ball((0,0,0),(143,56,85),'ink',16,9,k=.31)
for z in [-65,61]:ball((0,-2,z),(144,55,19),'steel',14,6,k=.34)
ball((-110,-33,0),(33,38,65),'deep',10,6,k=.42)
ball((25,-2,84),(46,42,22),'ink',10,6,k=.43)
ball((27,-43,88),(23,9,14),'mint',9,5,k=.5)
ball((108,-55,38),(22,6,16),'cream',9,5,k=.41)
ball((-75,-55,33),10,'rose',10,6)
for x,r,c in [(-96,21,'rose'),(104,23,'ink')]:body([(73,r,22,0,x),(83,r+1,23,0,x),(95,r,22,0,x)],['steel',c],12)
rings([((5,y,0),X*r,Z*r)for y,r in [(-48,65),(-67,68),(-73,65),(-87,61),(-92,60),(-101,62),(-122,62),(-129,58),(-134,55),(-132,46),(-125,46)]],['ink','steel','deep','rose','ink','deep','ink','steel','ink','black'],24)
disc((5,-132,0),X*46,Z*46,8,'iris',36)
for i in range(24):
 a=i*tau/24
 tube([(5+62*cos(a),y,62*sin(a))for y in [-102,-120]],3,'ink',5,X)
offset=Z*0
group='Camera strap'
for d in [-1,1]:
 path=[(d*x,y,z) for x,y,z in [(124,-198,602),(134,-190,634),(134,-158,659),(111,-125,695),(96,-66,720),(88,-12,727),(77,38,724),(54,76,707),(0,84,715)]]
 tube(path,[(12,8),(14,9)]+[(16,6)]*7,['gold','ink']+['strap']*6,8,X,['camera']*2+[mix('camera','sling',.56)]+['sling']*6,k=.44)
bind['sling']=(Z*705,Z*747,'chest')
for d,side in [(-1,'.R'),(1,'.L')]:
 th,ca,ft,cl,ua,fa,ha=[a+side for a in ('thigh','calf','foot','clavicle','upperarm','forearm','hand')]
 P=V((d*87,0,436));K=V((d*100,-10,265));A=V((d*112,0,92));S=V((d*174,0,673));E=V((d*258,0,525));W=V((d*265,-152,495))
 bind.update({th:(P,K,'pelvis'),ca:(K,A,th),ft:(A,A-Y*135,ca),cl:(Z*675,S,'chest'),ua:(S,E,cl),fa:(E,W,ua),ha:(W,W-Y*84,fa)})
 group='Legs';bn=th
 body([(290,68,66,-10,100*d),(302,73,71,-10,100*d),(310,69,67,-10,98*d),(325,76,75,-6,94*d),(366,79,81,0,90*d),(399,81,82,0,88*d),(436,70,71,0,87*d),(458,55,50,0,85*d)],['boot','tan']+['pants']*5,12,ws=[th,th,th,th,th,th,mix(th,'pelvis',.42),'pelvis'])
 bn=ca
 body([(125,42,38,0,d*112),(180,51,50,0,d*107),(211,57,53,0,d*105),(245,54,49,-8,102*d),(270,52,49,-10,d*100)],'coral',12)
 ball((d*100,-10,264),(58,58,61),'coral',14,9)
 group='Sandals';bn=ft;offset=X*(d*112)
 body([(0,66,104,-45),(6,77,115,-45),(18,79,117,-45),(25,80,118,-45),(39,80,118,-45),(48,77,115,-45),(69,76,112,-43),(83,71,104,-39),(96,65,79,-18),(127,57,55),(179,62,61),(192,67,66),(214,67,64),(221,64,61)],['ink','deep','teal','boot','tan','cream','cream','cream','cream','cream','cream','sock','cream'],14,k=.72,ws=[ft]*9+[mix(ft,ca),ca,ca,ca,ca])
 for k,y in enumerate([-117,-65]):
  path=[(x,y,z)for x,z in [(-74,36),(-78,75),(-56,96),(0,101+k*6),(56,96),(78,75),(74,36)]]
  tube(path,[(18,8)]*7,'boot',8,Y,k=.36)
  ball((d*57,y,98),(15,20,9),'gold',8,5,R('Y',d*36),k=.46)
 offset=Z*0
 group='Sleeves';bn=ua
 tube([S.lerp(E,t) for t in [-.26,-.16,0,.18,.32,.45,.66,.83,.9,1.01,1.12]],[34,54,66,71,73,71,69,62,60,57,42],['suit','teal','tan','tan']+['coral']*6,18,Y,[mix(cl,ua,.5)]+[ua]*8+[mix(ua,fa,.2),mix(ua,fa,.62)])
 bn=fa
 tube([E.lerp(W,t) for t in [-.17,0,.19,.26,.34,.39,.65,.7,.88,.98]],[36,53,59,59,58,50,40,43,45,40],['coral']*6+['tan','tan','coral'],16,X,[mix(ua,fa,.25),mix(ua,fa)]+[fa]*8)
 if d<0:
  tube([E.lerp(W,t) for t in [.41,.45,.58,.62]],[54,55,50,47],['gold','deep','gold'],12,X,cap=False)
  ball(E.lerp(W,.51)+Z*51,(33,32,12),'gold',10,5)
  ball(E.lerp(W,.51)+Z*60,(26,26,7),'azure',10,5)
 group='Gloves';bn=ha
 # grip axis Z at W-57Y
 offset=W-57*Y
 ball((24*d,21,0),(30,39,53),'coral',14,8,k=.88)
 ball((12*d,41,0),(32,29,39),'coral',10,6)
 for j in range(4):
  z=34-j*23
  path=[(d*34,4,z),(d*31,-14,z),(d*19,-28,z),(0,-33,z),(-17*d,-27,z),(-27*d,-14,z),(-27*d,-7,z)]
  if not j:
   ix=['index'+str(i)+side for i in range(6)]
   for i,b in enumerate(ix):
    bind[b]=(offset+V(path[i]),offset+V(path[i+1]),ix[i-1] if i else ha)
   iw=[mix(ha,ix[0],.7)]+[mix(a,b) for a,b in zip(ix,ix[1:])]+[ix[-1]]
  tube(path,[14,14,13,13,12,11,6],['coral','coral','coral','coral','nose','nose'],7,Z,iw if not j else None)
 tn='thumb_01'+side;tt='thumb_02'+side
 bind[tn]=(offset+V((d*11,34,13)),offset+V((-d*21,25,31)),ha)
 bind[tt]=(bind[tn][1],offset+V((-d*32,0,11)),tn)
 tube([(d*17,34,11),(d*4,34,21),(-d*8,29,29),(-d*21,25,31),(-d*27,17,25),(-d*31,8,16),(-d*32,3,10),(-d*32,2,7)],[19,20,19,18,17,17,14,7],['coral','coral','coral','coral','coral','nose','nose'],9,Z,[ha,mix(ha,tn,.7),tn,mix(tn,tt),tt,tt,tt,tt])
 offset=Z*0
for d,side in [(-1,'.R'),(1,'.L')]:
 ua='upperarm'+side;cl='clavicle'+side
 bn=cl;group='Yoke'
 tube([(0,0,681),(d*65,-2,681),(d*115,-4,678),(d*145,0,675),(d*174,0,673)],[34,44,48,46,38],'suit',9,Z,[mix('neck',cl,.47),cl,cl,cl,mix(cl,ua)])
group='Lining'
bn='pelvis'
ball((0,-2,405),(102,29,29),'pants',12,5)
bn='chest'
tube([(0,-20,665),(0,-18,675),(0,-14,699),(0,-10,713),(0,-8,728)],[35,44,46,44,40],['coral','red','coral','coral'],12,X,['chest','chest',mix('chest','neck'),mix('neck','clavicle.R',.55),'neck'])
# Stretch inserts inside gauntlet & elbow keep seams closed under large bends.
for d,side in [(-1,'.R'),(1,'.L')]:
 ua,fa,ha=[n+side for n in ('upperarm','forearm','hand')]
 W=bind[ha][0];E=bind[fa][0];S=bind[ua][0]
 group='Wrist'
 tube([W.lerp(E,.40),W.lerp(E,.28),W.lerp(E,.15),W.lerp(E,.03),W-Y*12,W-Y*22],[26,32,32,28,26,20],['coral','coral','coral','coral','coral'],10,X,[fa,fa,mix(fa,ha,.23),mix(fa,ha,.63),ha,ha])
 group='Elbow'
 tube([E.lerp(S,.28),E.lerp(S,.14),E,E.lerp(W,.13),E.lerp(W,.30)],[28,34,35,33,26],'coral',10,X,[ua,ua,mix(ua,fa),fa,fa])
