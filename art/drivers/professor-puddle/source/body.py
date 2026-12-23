# Rest landmarks and contact surfaces follow the approved human rig (mm).
hip=Z*436;waist=Z*511;chest=Z*599;neck=Z*726;head=Z*750
bind={'root':(Z*0,Z*165,None),'pelvis':(hip,waist,'root'),'spine':(waist,chest,'pelvis'),'chest':(chest,neck,'spine'),'neck':(neck,head,'chest'),'head':(head,Z*H,'neck')}
group='Racing suit';bn='pelvis'
body([(367,74,62),(383,131,90),(408,155,110),(438,166,121),(465,164,120),(506,148,110)],'pants',16,k=.88)
ws=['pelvis',mix('pelvis','spine'), 'spine',mix('spine','chest',.22),mix('spine','chest',.78),*['chest']*4]
body([(452,164,119),(484,178,146,-5),(520,185,161,-10),(563,189,166,-11),(606,185,156,-14),(652,173,141,-12),(682,161,115,-5),(708,118,86),(733,68,59)],'suit',20,ws=ws)
# Weight belt, depth dial, helmet seal and twin air hoses
body([(441,166,130,-4),(451,178,143,-6),(489,186,157,-7),(495,184,158,-7)],['brass','deep','gold'],20,ws=['pelvis','pelvis',mix('pelvis','spine'),mix('pelvis','spine')])
ball((0,-163,472),(45,12,28),'brass',10,5,k=.43)
ball((0,-173,473),(30,5,17),'deep',9,5,k=.48)
for d in [-1,1]:ball((d*15,-180,473),7,'steel',7,4)
bn='chest'
group='Seal'
body([(624,74,65),(699,127,100),(740,117,93),(789,101,83)],'deep',14,ws=['seal']*4)
group='Collar';bn='seal'
bind['seal']=(Z*688,Z*741,'chest')
body([(651,171,146),(662,190,156),(677,188,158),(688,176,148),(710,173,145),(722,184,153),(738,181,151)],['rust','copper','gold','deep','brass','gold'],20)
group='Instruments';bn='gauge'
bind['gauge']=(V((0,-167,573)),V((0,-215,573)),'chest')
rings([((0,y,573),X*r,Z*r) for y,r in [(-141,61),(-178,78),(-193,73),(-200,64),(-203,61)]],['rust','brass','gold','ink'],24)
disc((0,-205,573),X*58,Z*58,1,'dial',26)
bind['needle']=(V((0,-210,573)),V((48,-210,573)),'gauge')
bn='needle'
tube([(-9,-210,571),(0,-210,573),(44,-211,570)],[3,6,1],'rose',7,Y)
ball((0,-212,573),10,'gold',9,5)
for d in [-1,1]:
 group='Hoses';bn='gauge'
 path=[(x*d,y,z)for x,y,z in [(60,-165,565),(106,-171,555),(153,-155,576),(166,-138,611),(158,-123,654),(132,-106,686)]]
 tube(path,[19,23,22,22,22,23],['brass','deep','deep','deep','gold'],10,Y,['gauge','gauge','gauge',mix('gauge','seal',.45),'seal','seal'])
 bn='seal'
 ball((d*149,-111,650),(26,26,19),'gold',9,5)
for d,side in [(-1,'.R'),(1,'.L')]:
 th,ca,ft,cl,ua,fa,ha=[a+side for a in ('thigh','calf','foot','clavicle','upperarm','forearm','hand')]
 P=V((d*87,0,436));K=V((d*100,-10,265));A=V((d*112,0,92));S=V((d*174,0,673));E=V((d*258,0,525));W=V((d*265,-152,495))
 bind.update({th:(P,K,'pelvis'),ca:(K,A,th),ft:(A,A-Y*135,ca),cl:(Z*675,S,'chest'),ua:(S,E,cl),fa:(E,W,ua),ha:(W,W-Y*84,fa)})
 group='Legs';bn=th
 body([(231,50,48,-8,102*d),(260,58,56,-10,100*d),(285,65,61,-10,98*d),(325,76,75,-6,94*d),(366,79,81,0,90*d),(399,81,82,0,88*d),(436,70,71,0,87*d),(458,55,50,0,85*d)],'pants',12,ws=[ca,mix(ca,th),th,th,th,th,mix(th,'pelvis',.42),'pelvis'])
 bn=ca
 body([(125,42,38,0,d*112),(180,51,50,0,d*107),(211,57,53,0,d*105),(245,54,49,-8,102*d),(270,52,49,-10,d*100)],'pants',12)
 ball((d*100,-61,268),(45,21,40),'boot',10,5,k=.63)
 ball((d*100,-76,267),(33,11,26),'deep',8,5,k=.6)
 group='Ballast boots';bn=ft;offset=X*(d*112)
 body([(0,66,104,-45),(6,77,115,-45),(18,79,117,-45),(25,80,118,-45),(39,80,118,-45),(48,77,115,-45),(69,76,112,-43),(83,71,104,-39),(96,65,79,-18),(127,57,55),(179,62,61),(192,67,66),(214,67,64),(221,64,61)],['ink','ink','brass','deep','gold','boot','boot','boot','deep','enamel','brass','copper','gold'],14,k=.72,ws=[ft]*9+[mix(ft,ca),ca,ca,ca,ca])
 ball((0,-121,58),(74,48,38),'brass',12,6,k=.63)
 for j in [-1,0,1]:
  ball((j*43,-167+abs(j)*7,60),7,'steel',7,4)
 body([(115,60,60),(158,62,62)],'caution',18,cap=False,ws=[mix(ft,ca),ca])
 offset=Z*0
 group='Sleeves';bn=ua
 tube([S.lerp(E,t) for t in [-.26,-.16,0,.23,.44,.66,.83,.9,1.01,1.12]],[34,54,66,72,71,69,62,60,57,42],'suit',12,Y,[mix(cl,ua,.5)]+[ua]*7+[mix(ua,fa,.2),mix(ua,fa,.62)])
 tube([S.lerp(E,t) for t in [.24,.32,.56,.61]],[74,75,75,72],['gold','caution','brass'],14,Y,cap=False)
 bn=fa
 tube([E.lerp(W,t) for t in [-.17,0,.19,.26,.34,.39,.65,.7,.88,.98]],[36,53,59,59,58,50,40,43,45,40],['pants','suit','copper','gold','deep','yellow','brass','deep','lemon'],12,X,[mix(ua,fa,.25),mix(ua,fa)]+[fa]*8)
 group='Gloves';bn=ha
 # grip axis Z at W-57Y
 offset=W-57*Y
 ball((24*d,21,0),(30,39,53),'yellow',12,7,k=.88)
 ball((12*d,41,0),(32,29,39),'yellow',10,6)
 ball((47*d,19,0),(9,26,34),'deep',10,6)
 disc((57*d,18,1),Y*d*18,Z*23,1,'yellow',10)
 for j in range(4):
  z=34-j*23
  path=[(d*34,4,z),(d*31,-14,z),(d*19,-28,z),(0,-33,z),(-17*d,-27,z),(-27*d,-14,z),(-27*d,-7,z)]
  if not j:
   ix=['index'+str(i)+side for i in range(6)]
   for i,b in enumerate(ix):
    bind[b]=(offset+V(path[i]),offset+V(path[i+1]),ix[i-1] if i else ha)
   iw=[mix(ha,ix[0],.7)]+[mix(a,b) for a,b in zip(ix,ix[1:])]+[ix[-1]]
  tube(path,[14,14,13,13,12,11,6],['deep','lemon','lemon','lemon','gum','gum'],7,Z,iw if not j else None)
 tn='thumb_01'+side;tt='thumb_02'+side
 bind[tn]=(offset+V((d*11,34,13)),offset+V((-d*21,25,31)),ha)
 bind[tt]=(bind[tn][1],offset+V((-d*32,0,11)),tn)
 tube([(d*17,34,11),(d*4,34,21),(-d*8,29,29),(-d*21,25,31),(-d*27,17,25),(-d*31,8,16),(-d*32,3,10),(-d*32,2,7)],[19,20,19,18,17,17,14,7],['yellow','yellow','lemon','lemon','lemon','gum','gum'],9,Z,[ha,mix(ha,tn,.7),tn,mix(tn,tt),tt,tt,tt,tt])
 offset=Z*0
for d,side in [(-1,'.R'),(1,'.L')]:
 ua='upperarm'+side;cl='clavicle'+side
 bn=cl;group='Yoke'
 tube([(0,0,681),(d*65,-2,681),(d*115,-4,678),(d*145,0,675),(d*174,0,673)],[34,44,48,46,38],'suit',9,Z,[mix('neck',cl,.47),cl,cl,cl,mix(cl,ua)])
group='Lining'
bn='pelvis'
ball((0,-2,405),(102,29,29),'pants',12,5)
bn='chest'
tube([(0,-20,665),(0,-18,675),(0,-14,699),(0,-10,713),(0,-8,728)],[35,44,46,44,40],['yellow','red','yellow','yellow'],12,X,['chest','chest',mix('chest','neck'),mix('neck','clavicle.R',.55),'neck'])
# Stretch inserts inside gauntlet & elbow keep seams closed under large bends.
for d,side in [(-1,'.R'),(1,'.L')]:
 ua,fa,ha=[n+side for n in ('upperarm','forearm','hand')]
 W=bind[ha][0];E=bind[fa][0];S=bind[ua][0]
 group='Wrist'
 tube([W.lerp(E,.40),W.lerp(E,.28),W.lerp(E,.15),W.lerp(E,.03),W-Y*12,W-Y*22],[26,32,32,28,26,20],['deep','deep','yellow','deep','deep'],10,X,[fa,fa,mix(fa,ha,.23),mix(fa,ha,.63),ha,ha])
 group='Elbow'
 tube([E.lerp(S,.28),E.lerp(S,.14),E,E.lerp(W,.13),E.lerp(W,.30)],[28,34,35,33,26],'yellow',10,X,[ua,ua,mix(ua,fa),fa,fa])
