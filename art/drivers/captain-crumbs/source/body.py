group='Chest'
bn='pelvis'
body([(253,22,30,29),(267,103,108,26),(303,155,144,20),(361,187,169,12),(420,199,182,2),(480,193,181,-6),(535,176,170,-8),(590,146,138,-2),(633,104,101,3),(675,87,88,3),(712,68,64)],'breast',24,ws=['pelvis']*3+['waist','keel','breast','chest','chest','neck','neck','neck'])
for key,z,parent in [('waist',361,'pelvis'),('keel',420,'breast'),('chest',535,'breast'),('bib',552,'breast'),('saddle',287,'pelvis')]:
 bind[key]=(Z*z,Z*(z+44),parent)
bn='saddle'
group='Hip'
ball((0,1,287),(116,49,36),'breast',14,6)
group='Tail'
bind['tail']=(V((0,94,355)),V((0,280,417)),'pelvis')
bn='tail'
for i in range(-2,3):
 a=abs(i)
 tube([(i*25,95,346),(i*39,176,370),(i*52,268-a*30,402),(i*54,316-a*31,423),(i*53,335-a*34,433)],[(36,30),(42,39),(36,25),(23,15),0],['shadow','snow','snow','navy'],9,X)
group='Collar'
bn='bib'
def bib(p,t,i):return p-Z*(max(0,cos(t))**6*[100,97,87,80,71,64,24,0][i])
body([(537,180,189,-7),(545,181,192,-7),(551,178,191,-6),(556,176,190,-6),(562,173,188,-6),(566,168,187,-6),(604,141,156,-5),(623,125,123)],['navy','cream','blue','cream','navy','naval','navy'],32,extra=bib)
body([(584,130,159),(593,149,182),(612,153,188),(637,137,172),(650,120,137),(655,93,94)],'silk',24,extra=lambda p,t,i:p-Z*(max(0,cos(t))**4*60))
ball((0,-184,550),(47,41,42),'silk',12,7)
for d in [-1,1]:
 bn='tie'+('.L' if d>0 else '.R')
 bind[bn]=(V((d*11,-173,549)),V((d*76,-181,404)),'bib')
 tube([(d*11,-173,549),(d*23,-202,504),(d*39,-207,461),(d*62,-197,426),(d*76,-181,404) ],[(17,10),(24,12),(28,13),(25,12),0],['wine','silk','red','red'],9,X)
bn="bib"
ball((0,-219,552),(29,12,29),'gold',12,6)
ball((0,-230,552),(20,7,20),'ocean',10,5)
ball((-4,-236,558),(6,2,6),'mint',6,4)
for d,sd in [(-1,'.R'),(1,'.L')]:
 group='Leg'
 hip=V((d*78,24,312));hock=V((d*89,38,171));heel=V((d*94,14,51))
 th,sh,ft=['thigh'+sd,'hock'+sd,'web'+sd]
 bind[th]=(hip,hock,'pelvis');bind[sh]=(hock,heel,th);bind[ft]=(heel,heel-Y*161,sh)
 bn=th
 tube([hip,hip-Z*41,hock+Z*55,hock+Z*37,hock+Z*28],[46,52,44,37,23],'tuft',11)
 tube([hip-Z*59,hock+Z*28,hock+Z*12,hock,hock-Z*15,heel+Z*29,heel,heel-Z*19],[26,21,24,26,23,20,25,19],'boot',12,X,[th,th,th,mix(th,sh),sh,sh,sh,mix(sh,ft)])
 bn=sh
 ball(hock,(25,25,15),'boot',9,5)
 for i in range(3):
  pt=heel.lerp(hock,.24+i*.17)
  tube([pt-Z*4,pt,pt+Z*4],[19,21,18],'orange',9)
 if d>0:
  tube([hock-Z*i for i in [14,17,21,42,47,49]],[22,29,29,29,29,22],['bronze','gold','teal','gold','bronze'],12)
 group='Feet';bn=ft;offset=heel
 # Scalloped webbed feet, broad over the toes
 rows=[]
 for j in range(17):
  t=(j/16-.5)*2;w=cos(2*pi*t)
  r=[]
  for x,y,z in [(33,39,-27),(54,-36,-10),(88,-104,-15),(96,-158-14*w,-25-6*w),(99,-170-13*w,-37-2*w),(95,-160-14*w,-49),(67,-62,-50),(36,32,-49)]:
   r.append(vert((t*x,y+28*t*t,z-abs(t)**4*max(0,z+43))))
  rows.append(r)
  if j:
   for k in range(8):
    face([rows[-2][k],r[k],r[(k+1)%8],rows[-2][(k+1)%8]],'boot',[(j/18,h)for h in [[.66,.66,.9,.9],[.9,.9,.92,.92],[.92,.92,.7,.7],[.7,.7,.55,.55],[.55,.55,.1,.1],[.1,.1,0,0],[0,0,.15,.15],[.15,.15,.66,.66]][k]],flip=True)
 face(rows[0],'orange',flip=True);face(rows[-1],'orange')
 ball((0,6,-25),(43,52,26),'boot',12,6)
 for i in [-1,0,1]:
  tube([(12*i,-9,-17),(37*i,-66,-19),(67*i,-112,-23),(84*i,-141+26*abs(i),-25),(90*i,-161+29*abs(i),-30)],[17,16,13,9,0],'boot',8)
 offset=Z*0
 group='Wing'
 u,f,p,t=[b+sd for b in ('wing','forewing','primaries','tip')]
 S=V((d*156,0,557));E=S+X*d*152;W=E+X*d*133
 bind[u]=(S,E,'breast');bind[f]=(E,W,u);bind[p]=(W,W+X*d*78,f);bind[t]=(W+X*d*78,W+X*d*156,p)
 def armpt(x,y=0,z=0):return S+V((x*d,y,z))
 tube([armpt(i)for i in [-57,-14,18,22,28,39,47,58,64,69,94,133,156,195,252,285,307]],[(42,42),(70,61),(74,63),(79,67),(80,68),(82,70),(83,70),(83,70),(83,70),(78,65),(76,64),(71,55),(65,53),(64,49),(58,39),(54,34),(38,21)],['mantle','mantle','navy','navy','gold','navy','gold','navy','navy']+['mantle']*7,14,Z,[u]*9+[mix(u,f,.05),mix(u,f,.1),mix(u,f,.3),mix(u,f,.55),mix(u,f,.85),f,f,mix(f,p)])
 bn=f
 for i in [-1,0,1]:
  tube([armpt(x,y-i*i*2,i*z) for x,y,z in [(162,-17,27),(208,-32,37),(254,-28,42),(278,-22,39)]],[(19,20),(28,19),(21,14),0],'shadow',8,Z,ws=[mix(u,f,.65),f,f,f])
 bn=p;group='Primaries'
 for i in range(4):
  j=i-1.5;l=147-11*(j+.55)**2
  path=[armpt(285+x,(-6 if i==0 else 0)+y,j*h) for x,y,h in [(-35,0,19),(2,0,26),(42,0,29),(76,-1,32),(.76*l,-2,34),(.91*l,-5,34),(l,-9,34)]]
  tube(path,[(18,20),(23,31),(23,29),(22,25),(19,22),(13,15),0],['slate','slate','navy','ink','silver','snow'],9,Z,[f,mix(f,p),p,mix(p,t),t,t,t])
