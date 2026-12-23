# Rest landmarks and contact surfaces follow the approved human rig (mm).
hip=Z*436;waist=Z*511;chest=Z*599;neck=Z*726;head=Z*750
bind={'root':(Z*0,Z*165,None),'pelvis':(hip,waist,'root'),'spine':(waist,chest,'pelvis'),'chest':(chest,neck,'spine'),'neck':(neck,head,'chest'),'head':(head,Z*H,'neck')}
group='Racing suit';bn='pelvis'
body([(367,74,62),(383,131,90),(408,155,110),(438,166,121),(465,164,120),(506,148,110)],'pants',16,k=.88)
ws=['pelvis',mix('pelvis','spine'), 'spine',mix('spine','chest',.22),mix('spine','chest',.78),*['chest']*4]
body([(452,164,119),(484,178,146,-5),(520,185,161,-10),(563,189,166,-11),(606,185,156,-14),(652,173,141,-12),(682,161,115,-5),(708,118,86),(733,68,59)],'suit',20,ws=ws)
# Inflatable gorget, armbands and heraldic swim ring
body([(444,156,127,-6),(469,178,148,-6),(495,184,158,-7)],['gold','deep'],20,ws=['pelvis',mix('pelvis','spine'),mix('pelvis','spine')])
group='Gorget'
bind['seal']=(Z*688,Z*741,'chest')
bn='seal'
body([(603,80,75),(672,149,116),(710,115,112),(791,110,99)],'deep',16)
def torus(rx,ry,z,rad,color,n=22):
 rows=[]
 steps=7 if rad<=12 else 10
 for i in range(steps+1):
  a=tau*i/steps
  rows.append(((0,0,z+rad*sin(a)),X*(rx+rad*cos(a)),Y*(ry+rad*cos(a))))
 rings(rows,color,n,cap=False)
torus(161,131,672,34,'pink')
torus(141,120,712,32,'purple')
torus(174,145,657,12,'gold')
group='Royal ring'
bn='ring';bind[bn]=(Z*463,Z*510,'pelvis')
torus(195,165,462,60,'pink',28)
torus(247,217,463,10,'orange',28)
for i in range(8):
 a=tau*i/8
 loop([(sin(a)*(195+61*cos(j*tau/10)),-cos(a)*(165+61*cos(j*tau/10)),462+62*sin(j*tau/10))for j in range(10)],8,'lemon',5,V((cos(a),sin(a),0)))
group='Order of the Lido';bn='medal';bind[bn]=(V((0,-171,589)),V((0,-211,589)),'chest')
rings([((0,y,580),X*r,Z*r) for y,r in [(-148,62),(-176,75),(-190,72),(-197,64)]],['deep','brass','gold'],24)
disc((0,-199,580),X*63,Z*63,1,'crest',28)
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
 group='Greaves';bn=ft;offset=X*(d*112)
 body([(0,66,104,-45),(6,77,115,-45),(18,79,117,-45),(25,80,118,-45),(39,80,118,-45),(48,77,115,-45),(69,76,112,-43),(83,71,104,-39),(96,65,79,-18),(127,57,55),(179,62,61),(192,67,66),(214,67,64),(221,64,61)],['ink','ink','brass','deep','gold','boot','boot','boot','deep','purple','brass','pink','gold'],14,k=.72,ws=[ft]*9+[mix(ft,ca),ca,ca,ca,ca])
 ball((0,-121,58),(74,48,38),'brass',12,6,k=.63)
 for j in [-1,0,1]:
  ball((j*43,-167+abs(j)*7,60),7,'steel',7,4)
 body([(115,60,60),(158,62,62)],'trim',18,cap=False,ws=[mix(ft,ca),ca])
 offset=Z*0
 group='Sleeves';bn=ua
 tube([S.lerp(E,t) for t in [-.26,-.16,0,.23,.44,.66,.83,.9,1.01,1.12]],[34,54,66,72,71,69,62,60,57,42],'suit',12,Y,[mix(cl,ua,.5)]+[ua]*7+[mix(ua,fa,.2),mix(ua,fa,.62)])
 group='Water wings'
 tube([S.lerp(E,t) for t in [-.26,-.19,-.07,.12,.19,.28,.47,.57,.62]],[63,96,101,101,94,96,93,86,73],['lemon','pink','pink','gold','orange','pink','pink','lemon'],14,Y,k=.72)
 D=S.lerp(E,.28)+X*d*88
 tube([D+d*X*t for t in [-22,-6,4,11]],[18,22,21,14],['gold','cream','orange'],9,Y)
 ball(D+d*X*11,13,'lemon',8,5)
 bn=fa
 tube([E.lerp(W,t) for t in [-.17,0,.19,.26,.34,.39,.65,.7,.88,.98]],[36,53,59,59,58,50,40,43,45,40],['pants','suit','pink','gold','deep','purple','brass','deep','lemon'],12,X,[mix(ua,fa,.25),mix(ua,fa)]+[fa]*8)
 group='Gloves';bn=ha
 # grip axis Z at W-57Y
 offset=W-57*Y
 ball((24*d,21,0),(30,39,53),'purple',12,7,k=.88)
 ball((12*d,41,0),(32,29,39),'purple',10,6)
 ball((47*d,19,0),(9,26,34),'deep',10,6)
 disc((57*d,18,1),Y*d*18,Z*23,1,'purple',10)
 for j in range(4):
  z=34-j*23
  path=[(d*34,4,z),(d*31,-14,z),(d*19,-28,z),(0,-33,z),(-17*d,-27,z),(-27*d,-14,z),(-27*d,-7,z)]
  if not j:
   ix=['index'+str(i)+side for i in range(6)]
   for i,b in enumerate(ix):
    bind[b]=(offset+V(path[i]),offset+V(path[i+1]),ix[i-1] if i else ha)
   iw=[mix(ha,ix[0],.7)]+[mix(a,b) for a,b in zip(ix,ix[1:])]+[ix[-1]]
  tube(path,[14,14,13,13,12,11,6],['deep','purple','purple','purple','deep','deep'],7,Z,iw if not j else None)
 tn='thumb_01'+side;tt='thumb_02'+side
 bind[tn]=(offset+V((d*11,34,13)),offset+V((-d*21,25,31)),ha)
 bind[tt]=(bind[tn][1],offset+V((-d*32,0,11)),tn)
 tube([(d*17,34,11),(d*4,34,21),(-d*8,29,29),(-d*21,25,31),(-d*27,17,25),(-d*31,8,16),(-d*32,3,10),(-d*32,2,7)],[19,20,19,18,17,17,14,7],['purple','purple','purple','purple','purple','deep','deep'],9,Z,[ha,mix(ha,tn,.7),tn,mix(tn,tt),tt,tt,tt,tt])
 offset=Z*0
for d,side in [(-1,'.R'),(1,'.L')]:
 ua='upperarm'+side;cl='clavicle'+side
 bn=cl;group='Yoke'
 tube([(0,0,681),(d*65,-2,681),(d*115,-4,678),(d*145,0,675),(d*174,0,673)],[34,44,48,46,38],'suit',9,Z,[mix('neck',cl,.47),cl,cl,cl,mix(cl,ua)])
group='Lining'
bn='pelvis'
ball((0,-2,405),(102,29,29),'pants',12,5)
bn='chest'
tube([(0,-20,665),(0,-18,675),(0,-14,699),(0,-10,713),(0,-8,728)],[35,44,46,44,40],['purple','red','purple','purple'],12,X,['chest','chest',mix('chest','neck'),mix('neck','clavicle.R',.55),'neck'])
# Stretch inserts inside gauntlet & elbow keep seams closed under large bends.
for d,side in [(-1,'.R'),(1,'.L')]:
 ua,fa,ha=[n+side for n in ('upperarm','forearm','hand')]
 W=bind[ha][0];E=bind[fa][0];S=bind[ua][0]
 group='Wrist'
 tube([W.lerp(E,.40),W.lerp(E,.28),W.lerp(E,.15),W.lerp(E,.03),W-Y*12,W-Y*22],[26,32,32,28,26,20],['deep','deep','purple','deep','deep'],10,X,[fa,fa,mix(fa,ha,.23),mix(fa,ha,.63),ha,ha])
 group='Elbow'
 tube([E.lerp(S,.28),E.lerp(S,.14),E,E.lerp(W,.13),E.lerp(W,.30)],[28,34,35,33,26],'purple',10,X,[ua,ua,mix(ua,fa),fa,fa])
