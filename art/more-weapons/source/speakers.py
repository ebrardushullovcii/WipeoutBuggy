# Loud speakers. A largemouth bass trampolines on an upturned woofer, wearing headphones and a gold chain, bored out of his mind.
# Every time he lands, the bass drops, and a ring of level lights rolls out through the crowd.
SET=3
from regions3 import R as REG
def ring():
 # eight metres across the beat: 32 stacks of level lights in four groups, so neighbours jump at different times
 root=empty('BeatRing');G=[];n=32;R_=8
 for g in range(4):
  b=B()
  for i in range(g,n,4):
   a=360*i/n;k=3+(i*5)%2
   with b.at((0,0,0),(0,0,a)):
    for j in range(k):b.box((1.22-.10*j,.70-.05*j,.42),('eqteal','eqlime','eqyel','eqcor')[j+(4-k if j==k-1 else 0)],.07,T((0,-R_+.05,.23+.48*j)),1)
  o=b.make('BeatRing_Bars_%d'%(g+1),root,sharp=30);G.append(o)
 b=B()
 for i in range(6):
  a=60*i+20
  with b.at((0,0,0),(0,0,a)):
   with b.at((0,-R_+1.1,2.6),(0,(-14,12)[i%2],0),2.0):
    c=('coral','teal','yellow')[i%3]
    if i%2:
     b.ball((-.26,0,-.42),(.24,.12,.18),c,10,6,rot=(0,-20,0));b.box((.09,.12,1.0),c,.03,T((-.06,0,.06)),1);b.prism([(-.10,.56),(.34,.34),(.36,.02),(.24,.20),(-.02,.26)],.12,c,c,.02,FRONT())
    else:
     for x in(-.34,.26):b.ball((x,0,-.42),(.21,.12,.16),c,10,6,rot=(0,-20,0));b.box((.08,.12,.92),c,.03,T((x+.17,0,.02)),1)
     b.box((.70,.13,.17),c,.03,T((.13,0,.44),(0,-6,0)),1)
 nt=b.make('BeatRing_Notes',root);parts=G+[nt]
 def pulse(f):
  t=f-1;k=ease([(0,.10),(2,.22),(14,1.0),(20,1.12)],t)
  for i,o in enumerate(G):
   h=ease([(0,.2),(3,1.25),(8,.85),(14,1.0),(20,.001)],t)*(1+.38*sin(t*1.5+i*1.57)*(t<19));o.scale=(k,k,max(.001,h*min(1,k*1.6)))
  q=ease([(0,.05),(5,.6),(14,1),(17,1.05),(20,.001)],t);nt.scale=(max(.001,k*min(1,q*2)) if t<20 else .001,)*2+(max(.001,q),);nt.rotation_euler=(0,0,radians(3*t));nt.location.z=.35*sin(t*.8)
 clip(parts,'BeatRing_Pulse',21,pulse,1);return root
def speakers():
 cb=empty('Speakers');cb['socket']='flat';b=B()
 b.box((.60,.52,.035),'navy',.012,T((0,0,.0175)));[b.ball((x,y,.036),.02,'gold',6,3) for x in(-.26,.26) for y in(-.22,.22)]
 b.box((.54,.46,.36),'coral',.05,T((0,0,.225)),2);b.box((.55,.47,.045),'cream',.015,T((0,0,.075)),1)
 for s in(-1,1):
  for t in(-1,1):b.box((.09,.09,.09),'steel',.025,T((s*.245,t*.205,.375)),1)
 b.make('Speakers_Box',cb);b=B()
 # only on the roof: two arms that reach the roof bar
 for y in(-.16,.16):b.tube([(-.10,y,-.012),(-.42,y,-.012)],.022,'steel',8,ends=True);b.ring((0,0,0),.045,.02,'chrome',12,6,M=frame(X,Z,-Y,(-.445,y,-.012)))
 b.make('Speakers_RoofArms',cb);b=B()
 # woofer rim on top
 b.lathe([(.236,.39),(.236,.445),(.225,.458),(.200,.458),(.192,.445),(.190,.408),(0,.4075)],['navy','chrome','chrome','chrome','ink','ink'],28)
 for i in range(8):t=tau*i/8+.2;b.ball((.212*cos(t),.212*sin(t),.460),.012,'navy',6,3)
 # back (+Y): plate and volume knob that goes to eleven. Front: two tweeters. Sides: grilles and handles
 for s in(-1,1):
  b.disc((s*.13,-.237,.25),-Y,.088,'cone',18,bulge=.012);b.ring((0,0,0),.090,.013,'chrome',18,5,M=FRONT((s*.13,-.234,.25)))
  b.prism([(-.15,-.10),(.15,-.10),(.15,.10),(-.15,.10)],.02,'grille','navy',.004,frame(Y*s,Z,X*s,(s*.272,0,.215)),art=('grille',-.15,-.10,.15,.10));b.tube([(s*.285,-.09,.345),(s*.325,-.075,.345),(s*.325,.075,.345),(s*.285,.09,.345)],.014,'navy',6,sm=2)
 b.prism([(-.095,-.095),(.095,-.095),(.095,.095),(-.095,.095)],.016,'plate','cream',.004,BACK((-.125,.236,.225)),art=('plate',-.095,-.095,.095,.095))
 b.lathe([(.108,-.01),(.108,.008)],'navy',22,aim((.125,.236,.225),Y));b.disc((.125,.247,.225),Y,.103,'knob',22);b.make('Speakers_Front',cb)
 b=B();b.lathe([(.045,0),(.050,.012),(.044,.040),(.0,.045)],'red',14,T(r=(-90,0,0)));b.box((.012,.012,.058),'cream',.003,T((0,.040,.018)),1);kn=b.make('Speakers_Knob',cb);kn.location=(.125,.248,.225)
 b=B();b.lathe([(.190,.0),(.180,.012),(.155,.004),(.085,-.012)],'rubber',24,cap=False);b.disc((0,0,-.004),Z,.150,'cone',22,bulge=.020);cn=b.make('Speakers_Cone',cb);cn.location=(0,0,.452)
 # the bass
 bones={'root':((0,0,.60),(0,0,.75),None),'head':((0,-.04,.60),(0,-.22,.60),'root'),'jaw':((0,-.16,.545),(0,-.30,.53),'head'),'tail':((0,.10,.60),(0,.22,.60),'root'),'fin':((0,.22,.60),(0,.36,.60),'tail'),'chain':((0,-.04,.66),(0,-.04,.5),'root')}
 rig=armature('Bass_Rig',bones,cb);b=B();z0=.60
 W=[({'jaw':.5,'head':.5}),({'jaw':.45,'head':.55}),'head','head',{'head':.6,'root':.4},'root',{'root':.6,'tail':.4},'tail',{'tail':.5,'fin':.5}]
 RW=[(-.17,.045,.05),(-.268,.082,.088),(-.292,.100,.108),(-.235,.118,.140),(-.13,.138,.168),(0,.140,.172),(.12,.112,.142),(.225,.066,.090),(.305,.036,.056)]
 b.loft([((0,y,z0),X*a,Z*h) for y,a,h in RW],lambda i,j:'mouth' if i==0 else 'lip' if i==1 else 'bass',18,ws=W,uv=lambda u,v:(u,max(0,(v-.2)/.8)))
 b.bone={'jaw':.5,'head':.5};b.tube([(.094*sin(tau*i/20),-.288,z0-.103*cos(tau*i/20)) for i in range(20)],.021,'lip',7,up=Y,closed=True);b.bone='jaw';b.ball((0,-.22,z0-.055),(.045,.065,.018),'tongue',8,4)
 b.bone='root'
 b.prism([(-.10,.155),(-.12,.25),(-.075,.225),(-.05,.275),(-.005,.24),(.03,.275),(.065,.225),(.11,.24),(.14,.11)],.022,'bassfin','bassfin',.006,SIDE((0,0,z0)))
 b.bone='fin';b.prism([(.28,-.045),(.34,-.10),(.45,-.175),(.475,-.15),(.425,-.01),(.475,.14),(.45,.165),(.34,.09),(.28,.045)],.028,'bassfin','bassdk',.008,SIDE((0,0,z0)))
 b.bone='tail';b.prism([(.12,-.12),(.15,-.20),(.21,-.17),(.21,-.08)],.02,'bassfin','bassfin',.005,SIDE((0,0,z0)))
 for s in(-1,1):
  b.bone='root';b.prism([(0,0),(.10,-.02),(.15,-.09),(.06,-.10),(0,-.045)],.018,'bassfin','bassfin',.005,frame(V((s*.6,.75,-.1)).normalized(),Z,V((s*.75,-.6,0)).normalized(),(s*.125,-.045,z0-.035)))
  b.bone='head';c=V((s*.103,-.178,z0+.066));d=V((s*.88,-.50,.16)).normalized();b.eye(c,.052,d,look=(-.10*s,-.12),art='eyemad',n=16,flat=.6,rim='ink')
  # heavy lids, not impressed
  u=(Z-d*Z.dot(d)).normalized();b.prism([(-.060,.004),(.060,.004),(.056,.036),(.032,.056),(0,.062),(-.032,.056),(-.056,.036)],.052,'bassdk','bassdk',.012,Matrix.Translation(c+d*.018)@Matrix((u.cross(d),u,d)).transposed().to_4x4()@T(r=(0,0,-9*s)))
  b.lathe([(.062,-.02),(.074,0),(.070,.032),(.045,.044),(0,.046)],['ink','coral','coral','gold','gold'],16,aim((s*.128,-.062,z0+.050),(s,0,.12)))
 b.bone='head';b.tube([(s*.150,-.062,z0+dz) if 1 else 0 for s,dz in((-1,.06),(-.98,.13),(-.62,.205),(0,.232),(.62,.205),(.98,.13),(1,.06))],[(.022,.013)]*7,'coral',7,up=Y,sm=2)
 b.bone='chain';n=18
 for i in range(n):
  t=tau*i/n;p=V((.150*sin(t),.028+.018*cos(t),z0-.012-.186*cos(t)));b.ball(p,.021,'gold',7,4)
 b.disc((0,-.005,z0-.232),-Y,.046,'five',14);b.lathe([(.050,-.012),(.050,.010)],'gold',14,aim((0,.004,z0-.232),-Y))
 b.make('Speakers_Bass',None,rig=rig,sharp=60);c0=(0,0,z0)
 def beat(f,H=.62,N=24):
  t=(f-1)%N;u=t/N;h=4*H*u*(1-u);D={};cont=max(0,1-t/3.) if t<3 else max(0,(t-22)/2.) if t>22 else 0
  roll=360*smoothstep(.12,.88,u);R0=E3(0,0,0)@E3(0,roll,0)
  D['root']=Matrix.Translation(Z*(h+.012-.030*cont))@about(c0,E3(8*sin(tau*u),0,0)@R0);bd=26*cont-14*sin(pi*u)*(t>2)
  D['tail']=D['root']@about((0,.10,.60),E3(-bd,0,14*sin(tau*2*u)));D['fin']=D['tail']@about((0,.22,.60),E3(-bd*1.2,0,20*sin(tau*2*u-.8)));D['head']=D['root']@about((0,-.04,.60),E3(bd*.8,0,0));D['jaw']=D['head']@about((0,-.16,.545),E3(12*cont-6*sin(pi*u),0,0));D['chain']=D['root']@about((0,0,.70),E3(0,16*sin(tau*u+.4),0))
  cn.location.z=.452+ease([(0,-.030),(2,.030),(4,-.018),(6,.014),(9,0),(23,0),(24,-.030)],t if f<=N else N);q=ease([(0,.5),(2,1.0),(5,.9),(9,1),(23,1),(24,.5)],t if f<=N else N);kn.rotation_euler=(0,radians(-133+7*sin(tau*3*u)),0)
  return D
 def rest_(f):
  a=tau*(f-1)/48;D={};D['root']=about(c0,E3(0,0,0),Z*(-.005+.005*sin(a)));D['tail']=D['root']@about((0,.10,.60),E3(-16+2*sin(a),0,0));D['fin']=D['tail']@about((0,.22,.60),E3(-8,0,16*max(0,sin(a))**6*sin(5*a)));D['head']=D['root']@about((0,-.04,.60),E3(5+2*sin(a),0,0));D['chain']=D['root'];cn.location.z=.440;kn.rotation_euler=(0,radians(-133),0);return D
 for nm,N,fn in(('Speakers_Beat',25,beat),('Speakers_Rest',49,rest_)):
  absclip(rig,nm,N,fn);clip([cn,kn],nm,N,fn,1)
 return cb
SPOTS={'Speakers':[((.89,-.10,2.0),0,'Left edge of the roof'),((0,-1.02,1.045),0,'Hood, middle')]}
INSPECT={'BeatRing':(13,0,0)}
FILE='loud-speakers';LOOPS=('Speakers_Beat','Speakers_Rest');LIMIT={'Speakers_Bass':5000}
def build():
 collection('Loud speakers');return [ring(),speakers()]
def icon_scene():
 # the bass coming down on the whole speaker box
 play('Speakers_Rest');bpy.context.scene.frame_set(1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();out=[]
 def take(n,M):o=bpy.data.objects[n];me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));me.transform(M@o.matrix_world);q=bpy.data.objects.new('icon '+n,me);COL.objects.link(q);out.append(q)
 take('Speakers_Bass',Matrix.Translation((.02,-.05,.93))@T(r=(0,-16,62),s=1.62)@Matrix.Translation((0,0,-.6)))
 for n in('Speakers_Front','Speakers_Cone'):take(n,T(r=(0,0,-22)))
 b=B()
 with b.at((0,0,0),(0,0,-22)):b.box((.54,.46,.36),'coral',.05,T((0,0,.225)),2);b.box((.57,.49,.05),'navy',.015,T((0,0,.05)),1)
 out.append(b.make('icon box'));show(out);return out,0,16
