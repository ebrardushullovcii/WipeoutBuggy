# Rest landmarks and contact surfaces follow the approved human rig (mm).
hip=Z*436;waist=Z*511;chest=Z*599;neck=Z*726;head=Z*750
bind={'root':(Z*0,Z*165,None),'pelvis':(hip,waist,'root'),'spine':(waist,chest,'pelvis'),'chest':(chest,neck,'spine'),'neck':(neck,head,'chest'),'head':(head,Z*H,'neck')}
group='Racing suit';bn='pelvis'
body([(367,74,62),(383,131,90),(408,155,110),(438,166,121),(465,164,120),(506,148,110)],'pants',16,k=.88)
ws=['pelvis',mix('pelvis','spine'), 'spine',mix('spine','chest',.22),mix('spine','chest',.78),*['chest']*4]
body([(452,164,119),(484,178,146,-5),(520,185,161,-10),(563,189,166,-11),(606,185,156,-14),(652,173,141,-12),(682,161,115,-5),(708,118,86),(733,68,59)],'suit',26,ws=ws)
# Belt, shirt pocket with a leaking pen, long sleeves
body([(439,167,127,-4),(451,175,142,-6),(483,184,155,-7),(490,180,154,-7)],['belt','belt','belt'],20,ws=['pelvis','pelvis',mix('pelvis','spine'),mix('pelvis','spine')])
ball((0,-161,467),(35,13,23),'gold',10,5,k=.42)
ball((0,-171,467),(23,5,12),'belt',9,5,k=.47)
bn='chest'
body([(679,74,70),(720,64,57),(755,64,57),(825,71,67)],'skin',14,ws=['chest',mix('chest','neck'),mix('head','neck',.63),'head'])
group='Desk things';bn='gear'
bind['gear']=(V((0,-150,600)),V((0,-230,600)),'chest')
P=V((106,-130,604));Q=R('Z',33)@R('X',7)
rings([(P+Q@V((0,y,z)),Q@X*a,Q@Y*b) for z,a,b,y in [(-39,24,7,-2),(-34,32,11,-3),(20,35,12,-3),(26,37,13,-3),(36,37,12,-3)]],['cuff','suit','cuff','cuff'],12,k=.55)
for x,c in ((-13,'pen'),(4,'gold')):
 tube([P+Q@V((x,-6,z)) for z in (18,42,57,66)],[5,5,5,3],['pen',c,c],7)
 tube([P+Q@V((x,-15,z)) for z in (59,38,30)],[2,2.5,2.5],'steel',5)
for x,z,a,b in ((-13,-10,13,12),(-3,-19,8,8),(-21,-24,6,9),(-14,-36,3.4,4.5)):ball(P+Q@V((x,-12.5,z)),(a,3.4,b),'pen',9,5,Q)
# Collar, tie knot and the cord around his neck
group='Collar';bn='collar'
bind['collar']=(Z*705,Z*747,'chest')
for d in [-1,1]:
 tube([(d*4,86,733),(d*52,66,734),(d*82,16,729),(d*76,-46,716),(d*48,-88,702),(d*19,-108,695)],[(8,26),(8,26),(8,25),(8,24),(8,23),(7,17)],'cuff',10,Z,k=.7)
 tube([(d*20,-104,700),(d*41,-117,677),(d*60,-128,650)],[(24,8),(23,7),(2,2)],'cuff',8,X,k=.7)
 tube([(d*3,92,712),(d*60,70,713),(d*94,14,709),(d*92,-56,694),(d*78,-106,672),(d*62,-136,648)],[(4,10)]*6,'cord',7,Z,['collar']*5+[mix('collar','cord')],k=.6)
ball((0,-124,682),(27,20,21),'red',10,6,k=.62)
group='Tie';bn='tie'
bind['tie']=(V((0,-128,676)),V((0,-128,600)),'chest')
tube([(0,-130,676),(0,-143,652),(-1,-165,612),(-3,-178,560),(-6,-181,505),(-12,-178,458),(-15,-172,437),(-17,-166,402)],[(17,9),(24,9),(31,9),(39,9),(45,9),(49,8),(50,8),(2,3)],'tie',12,X,k=.55)
for d,side in [(-1,'.R'),(1,'.L')]:
 th,ca,ft,cl,ua,fa,ha=[a+side for a in ('thigh','calf','foot','clavicle','upperarm','forearm','hand')]
 P=V((d*87,0,436));K=V((d*100,-10,265));A=V((d*112,0,92));S=V((d*174,0,673));E=V((d*258,0,525));W=V((d*265,-152,495))
 bind.update({th:(P,K,'pelvis'),ca:(K,A,th),ft:(A,A-Y*135,ca),cl:(Z*675,S,'chest'),ua:(S,E,cl),fa:(E,W,ua),ha:(W,W-Y*84,fa)})
 group='Legs';bn=th
 body([(236,56,55,-9,102*d),(262,62,61,-10,100*d),(285,67,64,-10,98*d),(325,76,75,-6,94*d),(366,79,81,0,90*d),(399,81,82,0,88*d),(436,70,71,0,87*d),(458,55,50,0,85*d)],'pants',18,ws=[ca,mix(ca,th),th,th,th,th,mix(th,'pelvis',.42),'pelvis'])
 bn=ca
 body([(150,49,47,0,d*110),(153,60,58,0,d*110),(163,61,59,0,d*109),(186,59,57,0,d*107),(215,58,55,0,d*105),(245,57,53,-8,102*d),(270,53,50,-10,d*100)],['pants','lace','pants','pants','pants','pants'],18)
 a,b=('sock','stripe') if d>0 else ('odd','spot')
 body([(62,40,40,2,d*112),(96,42,41,1,d*112),(109,43,42,0,d*112),(120,43,42,0,d*112),(133,43,42,0,d*111),(144,43,42,0,d*111),(166,42,41,0,d*110)],[a,b,a,b,a,a],14,ws=[ft,mix(ft,ca)]+[ca]*5)
 group='Office shoes';bn=ft;offset=X*(d*112)
 body([(0,60,111,-48),(6,69,121,-48),(20,71,123,-48),(27,70,122,-48),(33,65,117,-48),(55,64,114,-46),(72,59,101,-38),(86,53,76,-18),(97,50,55,0),(103,46,48,3)],['sole','sole','lace','sole','leather','leather','leather','leather','shoe'],20,k=.74,ws=[ft]*8+[mix(ft,ca,.3)]*2)
 tube([(-52,-108,48),(-34,-116,70),(0,-119,78),(34,-116,70),(52,-108,48)],[(6,3)]*5,'shoe',6,Y)
 for k,y in enumerate([-86,-68,-50]):
  tube([(-23,y,86+k*5),(0,y-3,92+k*5),(23,y,86+k*5)],[4.5,5,4.5],'lace',6,Y)
 for q in (-1,1):
  # one bow has come undone
  path=[(0,-92,88),(q*17,-104,96),(q*33,-103,88),(q*20,-95,82),(0,-90,86)] if d>0 else [(0,-92,88),(q*24,-110,74),(q*52,-126,38),(q*63,-150+q*9,7),(q*(79+q*8),-178,6)]
  tube(path,4,'lace',6,Z)
 offset=Z*0
 group='Sleeves';bn=ua
 tube([S.lerp(E,t) for t in [-.26,-.16,0,.18,.32,.45,.66,.83,.9,1.01,1.12]],[34,54,66,70,71,70,68,63,61,58,42],'suit',18,Y,[mix(cl,ua,.5)]+[ua]*8+[mix(ua,fa,.2),mix(ua,fa,.62)])
 bn=fa
 tube([E.lerp(W,t) for t in [-.17,0,.19,.30,.42,.52,.55,.60,.74,.78,.80,.98]],[36,53,58,56,51,47,45,48,47,44,40,38],['suit']*5+['cuff','cuff','cuff','cuff','skin','skin'],18,X,[mix(ua,fa,.25),mix(ua,fa)]+[fa]*10)
 ball(E.lerp(W,.67)+V((d*46,0,6)),(6,10,10),'gold',7,4)
 group='Hands';bn=ha
 # grip axis Z at W-57Y
 offset=W-57*Y
 ball((24*d,21,0),(30,39,53),'skin',14,8,k=.88)
 ball((12*d,41,0),(32,29,39),'skin',10,6)
 for j in range(4):
  z=34-j*23
  path=[(d*34,4,z),(d*31,-14,z),(d*19,-28,z),(0,-33,z),(-17*d,-27,z),(-27*d,-14,z),(-27*d,-7,z)]
  if not j:
   ix=['index'+str(i)+side for i in range(6)]
   for i,b in enumerate(ix):
    bind[b]=(offset+V(path[i]),offset+V(path[i+1]),ix[i-1] if i else ha)
   iw=[mix(ha,ix[0],.7)]+[mix(a,b) for a,b in zip(ix,ix[1:])]+[ix[-1]]
  tube(path,[14,14,13,13,12,11,6],['skin','skin','skin','skin','blush','blush'],7,Z,iw if not j else None)
 tn='thumb_01'+side;tt='thumb_02'+side
 bind[tn]=(offset+V((d*11,34,13)),offset+V((-d*21,25,31)),ha)
 bind[tt]=(bind[tn][1],offset+V((-d*32,0,11)),tn)
 tube([(d*17,34,11),(d*4,34,21),(-d*8,29,29),(-d*21,25,31),(-d*27,17,25),(-d*31,8,16),(-d*32,3,10),(-d*32,2,7)],[19,20,19,18,17,17,14,7],['skin','skin','skin','skin','skin','blush','blush'],9,Z,[ha,mix(ha,tn,.7),tn,mix(tn,tt),tt,tt,tt,tt])
 offset=Z*0
for d,side in [(-1,'.R'),(1,'.L')]:
 ua='upperarm'+side;cl='clavicle'+side
 bn=cl;group='Yoke'
 tube([(0,0,681),(d*65,-2,681),(d*115,-4,678),(d*145,0,675),(d*174,0,673)],[34,44,48,46,38],'suit',9,Z,[mix('neck',cl,.47),cl,cl,cl,mix(cl,ua)])
group='Lining'
bn='pelvis'
ball((0,-2,405),(102,29,29),'pants',12,5)
bn='chest'
tube([(0,-20,665),(0,-18,675),(0,-14,699),(0,-10,713),(0,-8,728)],[35,44,46,44,40],'skin',12,X,['chest','chest',mix('chest','neck'),mix('neck','clavicle.R',.55),'neck'])
# Stretch inserts inside gauntlet & elbow keep seams closed under large bends.
for d,side in [(-1,'.R'),(1,'.L')]:
 ua,fa,ha=[n+side for n in ('upperarm','forearm','hand')]
 W=bind[ha][0];E=bind[fa][0];S=bind[ua][0]
 group='Wrist'
 tube([W.lerp(E,.40),W.lerp(E,.28),W.lerp(E,.15),W.lerp(E,.03),W-Y*12,W-Y*22],[26,32,32,28,26,20],['cuff','skin','skin','skin','skin'],10,X,[fa,fa,mix(fa,ha,.23),mix(fa,ha,.63),ha,ha])
 group='Elbow'
 tube([E.lerp(S,.28),E.lerp(S,.14),E,E.lerp(W,.13),E.lerp(W,.30)],[28,34,35,33,26],'suit',10,X,[ua,ua,mix(ua,fa),fa,fa])
# Somebody else's coffee, in the right hand. It is getting cold
group='Coffee';C=bind['hand.R'][0]-57*Y;bn='cup'
bind['cup']=(C,C+Z*90,'hand.R')
offset=C
cup=[(-66,25),(-62,27),(38,35),(41,37),(96,42),(98,40),(116,42)]
rings([((0,0,z),X*r,Y*r)for z,r in cup],['paper','paper','paper','cup','paper','paper'],26,vs=[0,0,0,0,1,1,1])
rings([((0,0,z),X*r,Y*r)for z,r in [(113,45),(119,47),(125,45),(127,39),(138,37),(141,33),(135,30),(135,0)]],'lid',26)
ball((20,-13,136),(8,4,3),'ink',7,4)
tube([(32,-10,137),(46,-13,128),(48,-14,112),(44,-13,98),(43,-13,84)],[4,6,5,5,0],'coffee',7)
offset=Z*0
