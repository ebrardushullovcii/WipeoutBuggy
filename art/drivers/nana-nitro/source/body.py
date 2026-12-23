# compact stance and forward-set neck, mm
hip=Z*436;waist=Z*511;chest=Z*599;neck=Z*726;head=Z*750
bind={'root':(Z*0,Z*165,None),'pelvis':(hip,waist,'root'),'spine':(waist,chest,'pelvis'),'chest':(chest,neck,'spine'),'neck':(neck,head,'chest'),'head':(head,Z*H,'neck'),'chignon':(Z*H,Z*H+B,'head')}
for i,a in enumerate(tw):bind[a]=(tail[i]+Z*H,tail[i+1]+Z*H,tw[i-1] if i else 'head')
group='Racing suit';bn='pelvis'
body([(367,74,62),(383,131,90),(408,155,110),(438,166,121),(465,164,120),(506,148,110)],'pants',16,k=.88)
bn='spine'
body([(452,148,119),(484,153,135,-5),(520,160,147,-10),(563,165,152,-11),(606,163,147,-14),(652,157,134,-12),(682,143,109,-5),(708,105,86),(733,65,59)],'suit',20,ws=['pelvis',mix('pelvis','spine'),'spine',mix('spine','chest',.22),mix('spine','chest',.78),*['chest']*4])
body([(451,158,128,-5),(458,163,133,-6),(482,161,139,-7),(489,160,140,-7)],['gold','deep','gold'],18,ws=['pelvis','pelvis','spine','spine'])
ball((0,-145,471),(33,10,23),'gold',10,5,k=.55)
disc((0,-156,471),X*22,Z*18,1,'deep',12)
flash((0,-159,471),X*18,Z*17,'lemon')
bn='chest'
body([(681,61,51),(720,64,57),(755,64,57),(825,71,67)],'tan',12,ws=['chest',mix('chest','neck'),mix('head','neck',.63),'head'])
body([(673,102,86),(697,106,91),(718,94,83),(733,84,74)],['wine','teal','mint'],12)
# cardigan panels, with placket rolled up into shawl collar
group='Cardigan'
coat=[(398,174,128,0,.21),(405,181,133,0,.21),(436,184,144,-2,.215),(450,196,157,-2,.22),(491,205,170,-3,.23),(531,209,178,-4,.26),(575,209,182,-5,.33),(615,204,176,-5,.44),(650,195,157,-5,.58),(685,177,133,-1,.70),(707,149,105,3,.78),(723,111,84,5,.75),(728,76,66,6,.65)]
ws=['pelvis']*3+[mix('pelvis','spine',.32),mix('pelvis','spine',.81),'spine',mix('spine','chest',.35),mix('spine','chest',.86)]+['chest']*5
def panel(t,r):
 z,a,b,y,g=coat[r];a0=t*(tau-2*g)+g
 return V((a*sin(a0),y-b*cos(a0),z))
cc=[[vert(panel(j/26,i),ws[i]) for j in range(27)] for i in range(len(coat))]
for i in range(len(coat)-1):
 for j in range(26):
  pts=[(j,i),(j+1,i),(j+1,i+1),(j,i+1)]
  face([cc[l][h] for h,l in pts],'rib' if i<2 else 'knit',[(h/26,(coat[l][0]-436)/292 if i>=2 else l*.5) for h,l in pts])
for d in [-1,1]:
 edgepath=[panel(0 if d>0 else 1,i) for i in range(len(coat))]
 rims=[(16,11)]*6+[(20,14),(24,17),(27,21),(30,24),(28,22),(25,19),(23,15)]
 tube(edgepath,rims,'rib',8,X,ws,k=.76)
 for i in [3,5,7]:
  bn=ws[i]
  button=edgepath[i]-Y*15
  if d>0:
   ball(button,(13,7,13),'gold',8,5)
   disc(button-Y*8,X*6,Z*6,1,'lemon',8)
 # slanted patch pockets
 bn='spine'
 p=[V((d*x,y,z)) for x,y,z in [(104,-154,522),(132,-138,521),(157,-116,518),(177,-87,516)]]
 tube(p,[(10,8)]*4,'rib',7,Z,[mix('pelvis','spine',.87)]*4)
bn='chest'
pearls=[]
for i in range(15):
 t=(i/14-.5)*2.32
 pearls.append((162*sin(t),-176*cos(t)-21,700-91*cos(t)))
 ball(pearls[-1],12 if i!=7 else 15,'pearl' if (i-1)%4 else 'gold',7,4)
tube(pearls,4,"gold",5,Z)
Q=R('Z',40);pos=V((139,-141,601));disc(pos,Q@X*34,Z*35,1,'gold')
disc(pos-Q@Y*3,Q@X*29,Z*30,1,'deep');flash(pos-Q@Y*5,Q@X*23,Z*25,'lemon')
for d,side in [(-1,'.R'),(1,'.L')]:
 th,ca,ft,cl,ua,fa,ha=[a+side for a in ('thigh','calf','foot','clavicle','upperarm','forearm','hand')]
 P=V((d*87,0,436));K=V((d*100,-10,265));A=V((d*112,0,92));S=V((d*174,0,673));E=V((d*258,0,525));W=V((d*265,-152,495))
 bind.update({th:(P,K,'pelvis'),ca:(K,A,th),ft:(A,A-Y*135,ca),cl:(Z*675,S,'chest'),ua:(S,E,cl),fa:(E,W,ua),ha:(W,W-Y*84,fa)})
 group='Legs';bn=th
 body([(231,50,48,-8,102*d),(260,58,56,-10,100*d),(285,62,59,-10,98*d),(325,74,72,-6,94*d),(366,78,81,0,90*d),(399,81,82,0,88*d),(436,70,71,0,87*d),(458,55,50,0,85*d)],'pants',12,ws=[ca,mix(ca,th),th,th,th,th,mix(th,'pelvis',.42),'pelvis'])
 bn=ca
 body([(125,39,38,0,d*112),(180,46,45,0,d*107),(211,53,52,0,d*105),(245,51,47,-8,102*d),(270,52,49,-10,d*100)],'deep',12)
 ball((d*100,-55,263),(45,24,43),'boot',10,6)
 for z,r,c in [(185,48,'cream'),(198,52,'red'),(211,54,'cream')]:
  body([(z-7,r,r-2,0,106*d),(z+7,r+1,r-1,0,d*106)],c,12,cap=False)
 group='Speed boots';bn=ft
 offset=X*(112*d)
 body([(0,65,103,-45),(5,76,112,-45),(16,79,115,-45),(24,80,116,-45),(39,80,116,-45),(44,76,113,-45),(62,74,110,-43),(77,68,101,-39),(91,61,77,-18),(126,54,53),(158,55,54),(166,58,57),(174,57,55)],['ink','ink','gum','cream','deep','teal','teal','teal','teal','deep','gold','red'],12,k=.77,ws=[ft]*9+[mix(ft,ca),ca,ca,ca])
 ball((0,-110,59),(69,50,31),'cream',12,6,k=.78)
 for j in range(3):
  tube([(-48,-78+j*15,84+j*12),(0,-95+j*14,91+j*11),(48,-78+j*15,84+j*12)],7,'cream',6,Y)
 ball((d*62,-21,84),(7,32,32),'deep',10,6)
 disc((d*70,-21,84),d*Y*24,Z*24,2,'gold',12)
 flash((d*73,-21,84),d*Y*18,Z*20,'rose')
 offset=Z*0
 group='Sleeves';bn=ua
 tube([S.lerp(E,t) for t in [-.26,-.16,0,.23,.44,.66,.83,.9,1.01,1.12]],[34,54,66,72,71,69,62,60,57,42],'plain',12,Y,[mix(cl,ua,.5)]+[ua]*7+[mix(ua,fa,.2),mix(ua,fa,.62)])
 tube([S.lerp(E,t) for t in [.24,.32,.46,.53]],[73,74,73,72],['cream','gold','cream'],12,Y,cap=False)
 bn=fa
 tube([E.lerp(W,t) for t in [-.17,0,.19,.26,.34,.39,.65,.7,.88,.98]],[36,53,59,59,58,50,40,43,45,40],['plain','plain','rib','rib','rib','rose','cream','deep','gold'],12,X,[mix(ua,fa,.25),mix(ua,fa)]+[fa]*8)
 group='Gloves';bn=ha
 # grip axis Z at W-57Y
 offset=W-57*Y
 ball((24*d,21,0),(30,39,53),'teal',12,7,k=.88)
 ball((12*d,41,0),(32,29,39),'deep',10,6)
 ball((47*d,19,0),(9,26,34),'deep',10,6)
 flash((57*d,18,1),Y*d*19,Z*25,'lemon')
 for j in range(4):
  z=34-j*23
  tube([(d*34,4,z),(d*31,-14,z),(d*19,-28,z),(0,-33,z),(-17*d,-27,z),(-27*d,-14,z),(-27*d,-7,z)],[14,14,13,13,12,11,6],['deep','teal','teal','teal','deep','deep'],7,Z)
 tn='thumb_01'+side;tt='thumb_02'+side
 bind[tn]=(offset+V((d*11,34,13)),offset+V((-d*21,25,31)),ha)
 bind[tt]=(bind[tn][1],offset+V((-d*32,0,11)),tn)
 tube([(d*17,34,11),(d*4,34,21),(-d*8,29,29),(-d*21,25,31),(-d*27,17,25),(-d*31,8,16),(-d*32,3,10),(-d*32,2,7)],[19,20,19,18,17,17,14,7],['teal','teal','teal','teal','teal','deep','deep'],9,Z,[ha,mix(ha,tn,.7),tn,mix(tn,tt),tt,tt,tt,tt])
 offset=Z*0
for d,side in [(-1,'.R'),(1,'.L')]:
 ua='upperarm'+side;cl='clavicle'+side
 bn=cl;group='Yoke'
 tube([(0,0,681),(d*65,-2,681),(d*115,-4,678),(d*145,0,675),(d*174,0,673)],[34,44,48,46,38],'plain',9,Z,[mix('neck',cl,.47),cl,cl,cl,mix(cl,ua)])
group='Lining'
bn='pelvis'
ball((0,-2,405),(102,29,29),'pants',12,5)
bn='chest'
tube([(0,-20,665),(0,-18,675),(0,-14,699),(0,-10,713),(0,-8,728)],[35,44,46,44,40],['rose','red','teal','teal'],12,X,['chest','chest',mix('chest','neck'),mix('neck','clavicle.R',.55),'neck'])
# Stretch inserts inside gauntlet & elbow keep seams closed under large bends.
for d,side in [(-1,'.R'),(1,'.L')]:
 ua,fa,ha=[n+side for n in ('upperarm','forearm','hand')]
 W=bind[ha][0];E=bind[fa][0];S=bind[ua][0]
 group='Wrist'
 tube([W.lerp(E,.40),W.lerp(E,.28),W.lerp(E,.15),W.lerp(E,.03),W-Y*12,W-Y*22],[26,32,32,28,26,20],['deep','deep','teal','deep','deep'],10,X,[fa,fa,mix(fa,ha,.23),mix(fa,ha,.63),ha,ha])
 group='Elbow'
 tube([E.lerp(S,.28),E.lerp(S,.14),E,E.lerp(W,.13),E.lerp(W,.30)],[28,34,35,33,26],'rose',10,X,[ua,ua,mix(ua,fa),fa,fa])
