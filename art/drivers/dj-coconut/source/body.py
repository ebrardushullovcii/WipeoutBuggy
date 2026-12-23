# Rest landmarks and contact surfaces follow the approved human rig (mm).
hip=Z*436;waist=Z*511;chest=Z*599;neck=Z*726;head=Z*750
bind={'root':(Z*0,Z*165,None),'pelvis':(hip,waist,'root'),'spine':(waist,chest,'pelvis'),'chest':(chest,neck,'spine'),'neck':(neck,head,'chest'),'head':(head,Z*H,'neck')}
group='Racing suit';bn='pelvis'
body([(367,74,62),(383,131,90),(408,155,110),(438,166,121),(465,164,120),(506,148,110)],'pants',16,k=.88)
# Cropped satin bomber over a spectrum tape waistband
bn='spine'
ws=['pelvis',mix('pelvis','spine',.65),'spine',mix('spine','chest',.3),mix('spine','chest',.83),'chest','chest','chest','chest']
body([(445,154,117),(481,147,112),(521,132,104),(560,133,109,-3),(601,145,126,-7),(645,158,126,-8),(682,149,104),(705,114,85),(731,57,49)],'deep',18,ws=ws)
body([(441,171,132),(496,166,133)],'meter',28,ws=['pelvis',mix('pelvis','spine',.72)],cap=False,k=.84)
bn='chest'
body([(685,59,51),(720,60,51),(755,59,53),(821,65,58)],'tan',12,ws=['chest',mix('chest','neck'),mix('neck','head',.53),'head'])
body([(676,89,74),(696,95,86),(711,82,74),(717,73,68)],['nylon','teal','mint'],14)
group='Jacket'
coat=[(492,151,121,.24),(502,164,133,.24),(524,165,133,.25),(543,183,143,.25),(583,192,151,.27),(624,192,152,.32),(656,187,139,.39),(672,185,136,.47),(693,161,113,.58),(710,124,91,.66),(717,100,85,.65)]
ws=[mix('pelvis','spine',.86),'spine','spine',mix('spine','chest',.18),mix('spine','chest',.6),*['chest']*6]
def panel(t,r):
 z,a,b,g=coat[r];ang=t*(tau-2*g)+g
 return V((a*sin(ang),-6-b*cos(ang),z))
cc=[[vert(panel(j/20,i),ws[i]) for j in range(21)] for i in range(len(coat))]
for i,c in enumerate(['teal','deep','satin','satin','satin','satin','white','nylon','nylon','nylon']):
 for j in range(20):
  pts=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]
  face([cc[l][h] for h,l in pts],c,[(h/20,l/10) for h,l in pts])
for d in [-1,1]:
 pts=[panel(0 if d>0 else 1,i)for i in range(len(coat))]
 tube(pts,[9,10,11,11,12,13,15,16,18,18,20],'rose',8,X,ws)
 bn=mix('spine','chest',.38)
 tube([(d*x,y,z)for x,y,z in [(78,-146,525),(117,-116,548),(148,-96,566)]],[8,10,8],'deep',7,Z)
 ball((d*85,-151,524),10,'gold',8,4)
bn=mix('spine','chest',.8)
ball((-9,-137,589),(18,8,14),'lemon',10,5)
tube([(4,-137,588),(4,-140,641),(28,-139,633)],[6,7,7],'lemon',7,Y)
for d,side in [(-1,'.R'),(1,'.L')]:
 th,ca,ft,cl,ua,fa,ha=[a+side for a in ('thigh','calf','foot','clavicle','upperarm','forearm','hand')]
 P=V((d*87,0,436));K=V((d*100,-10,265));A=V((d*112,0,92));S=V((d*174,0,673));E=V((d*258,0,525));W=V((d*265,-152,495))
 bind.update({th:(P,K,'pelvis'),ca:(K,A,th),ft:(A,A-Y*135,ca),cl:(Z*675,S,'chest'),ua:(S,E,cl),fa:(E,W,ua),ha:(W,W-Y*84,fa)})
 group='Legs';bn=th
 body([(231,50,48,-8,102*d),(260,58,56,-10,100*d),(285,65,61,-10,98*d),(325,76,75,-6,94*d),(366,79,81,0,90*d),(399,81,82,0,88*d),(436,70,71,0,87*d),(458,55,50,0,85*d)],'pants',12,ws=[ca,mix(ca,th),th,th,th,th,mix(th,'pelvis',.42),'pelvis'])
 bn=ca
 bn=ca
 body([(148,49,46,0,d*108),(174,54,51,0,d*107),(189,56,54,0,d*106),(207,60,56,0,d*105),(235,64,60,-5,d*103),(265,57,55,-10,d*100),(287,52,49,-10,d*99)],['cream','rose','deep','pants','pants','pants'],12)
 group='High tops';bn=ft;offset=X*d*112
 body([(0,65,103,-45),(6,74,111,-45),(14,78,114,-45),(28,80,116,-45),(39,80,116,-45),(44,76,113,-45),(63,74,110,-43),(76,68,101,-39),(92,61,77,-18),(126,54,53),(158,55,54),(166,58,57),(174,57,55)],['ink','teal','cream','white','rose','nylon','nylon','deep','deep','satin','rose','yellow'],14,k=.77,ws=[ft]*9+[mix(ft,ca),ca,ca,ca])
 ball((0,-110,58),(70,51,31),'cream',12,6,k=.72)
 for j in range(4):
  tube([(-44,-78+j*12,83+j*11),(0,-95+j*12,93+j*12),(44,-78+j*12,83+j*11)],6,'lemon' if j==3 else 'mint',6,Y)
 ball((d*62,-21,84),(7,32,32),'rose',10,6)
 disc((d*70,-21,84),d*Y*24,Z*24,2,'deep',12)
 disc((d*73,-21,84),d*Y*11,Z*11,1,'lemon',10)
 offset=Z*0
 group='Sleeves';bn=ua
 tube([S.lerp(E,t) for t in [-.26,-.16,0,.23,.44,.66,.83,.9,1.01,1.12]],[34,54,66,72,71,69,62,60,57,42],'nylon',12,Y,[mix(cl,ua,.5)]+[ua]*7+[mix(ua,fa,.2),mix(ua,fa,.62)])
 tube([S.lerp(E,t) for t in [.24,.32,.46,.53]],[74,75,75,73],['white','satin','white'],12,Y,cap=False)
 bn=fa
 tube([E.lerp(W,t) for t in [-.17,0,.19,.26,.34,.39,.65,.7,.88,.98]],[36,53,59,59,58,50,40,43,45,40],['nylon','nylon','teal','mint','teal','satin','lemon','rose','deep'],12,X,[mix(ua,fa,.25),mix(ua,fa)]+[fa]*8)
 tube([E.lerp(W,t) for t in [.48,.51,.55]],[48,47,46],['rose','deep'],14,X,cap=False)
 group='Gloves';bn=ha
 # grip axis Z at W-57Y
 offset=W-57*Y
 ball((24*d,21,0),(30,39,53),'boot',12,7,k=.88)
 ball((12*d,41,0),(32,29,39),'deep',10,6)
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
  tube(path,[14,14,13,13,12,11,6],['deep','rose','rose','rose','mint','mint'],7,Z,iw if not j else None)
 tn='thumb_01'+side;tt='thumb_02'+side
 bind[tn]=(offset+V((d*11,34,13)),offset+V((-d*21,25,31)),ha)
 bind[tt]=(bind[tn][1],offset+V((-d*32,0,11)),tn)
 tube([(d*17,34,11),(d*4,34,21),(-d*8,29,29),(-d*21,25,31),(-d*27,17,25),(-d*31,8,16),(-d*32,3,10),(-d*32,2,7)],[19,20,19,18,17,17,14,7],['boot','boot','rose','rose','rose','mint','mint'],9,Z,[ha,mix(ha,tn,.7),tn,mix(tn,tt),tt,tt,tt,tt])
 offset=Z*0
for d,side in [(-1,'.R'),(1,'.L')]:
 ua='upperarm'+side;cl='clavicle'+side
 bn=cl;group='Yoke'
 tube([(0,0,681),(d*65,-2,681),(d*115,-4,678),(d*145,0,675),(d*174,0,673)],[34,44,48,46,38],'nylon',9,Z,[mix('neck',cl,.47),cl,cl,cl,mix(cl,ua)])
group='Lining'
bn='pelvis'
ball((0,-2,405),(102,29,29),'pants',12,5)
bn='chest'
tube([(0,-20,665),(0,-18,675),(0,-14,699),(0,-10,713),(0,-8,728)],[35,44,46,44,40],['boot','red','boot','boot'],12,X,['chest','chest',mix('chest','neck'),mix('neck','clavicle.R',.55),'neck'])
# Stretch inserts inside gauntlet & elbow keep seams closed under large bends.
for d,side in [(-1,'.R'),(1,'.L')]:
 ua,fa,ha=[n+side for n in ('upperarm','forearm','hand')]
 W=bind[ha][0];E=bind[fa][0];S=bind[ua][0]
 group='Wrist'
 tube([W.lerp(E,.40),W.lerp(E,.28),W.lerp(E,.15),W.lerp(E,.03),W-Y*12,W-Y*22],[26,32,32,28,26,20],['deep','deep','boot','deep','deep'],10,X,[fa,fa,mix(fa,ha,.23),mix(fa,ha,.63),ha,ha])
 group='Elbow'
 tube([E.lerp(S,.28),E.lerp(S,.14),E,E.lerp(W,.13),E.lerp(W,.30)],[28,34,35,33,26],'boot',10,X,[ua,ua,mix(ua,fa),fa,fa])
