# Meteor shower: flaming giant coconuts with a tiny cocktail umbrella for a parachute. They land as cocktails.
# And after 66 million years a T-rex finally gets to throw them.
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/pinball.py',encoding='utf8').read())
at=lambda c,M,o=V((0,0,0)):Matrix.Translation(V(c)+V(o))@M@Matrix.Translation(-V(c))
def ev(k):return Matrix.Scale(max(.002,k),4)
RC=2.1
def umbrella(b,M,r,n=8):
 # paper cocktail umbrella, stick along local +Z, opening at the top
 with b.on(M):
  b.tube([(0,0,-.0),(0,0,r*1.45)],r*.035,'bamboo',6)
  rows=[(r,r*.98),(r*.72,r*1.20),(r*.36,r*1.36),(0,r*1.43)];b.lathe(rows,lambda i,j:('coral','cream','teal','yellow')[(j//1)%4] if i<2 else 'cream',n*2);b.lathe([(r*.97,r*.96),(r*.5,r*1.18),(0,r*1.30)],'coral',n*2,cap=False)
  for i in range(n):t=tau*i/n;b.tube([(r*.99*cos(t),r*.99*sin(t),r*.965),(r*.35*cos(t),r*.35*sin(t),r*1.31),(0,0,r*1.40)],r*.018,'wood',4)
  b.ball((0,0,r*1.46),r*.06,'red',7,4)
def meteor():
 root=empty('CocoMeteor');CZ=1.35    # origin on the ground in the middle of the hit, the bowl sits half buried
 bn={'root':((0,0,0),None),'nut':((0,0,CZ),'root'),'lid':((0,0,CZ+.55),'nut'),'eyes':((0,-1.75,CZ+.15),'nut'),'brows':((0,-1.9,CZ+.75),'nut'),'mouth':((0,-1.95,CZ-.62),'nut'),'arm':((1.55,-.55,CZ+.90),'nut'),'brolly':((2.75,-1.15,CZ+.95),'arm'),'fire':((0,0,CZ),'nut'),'straw':((-.55,.15,CZ+.2),'nut'),'party':((.65,.25,CZ+.2),'nut'),'crater':((0,0,0),'root'),'bits':((0,0,.6),'root')}
 rig=armature('CocoMeteor_Rig',bone_table(bn),root);b=B();C_=V((0,0,CZ));cut=.55
 # husk: lower bowl and lid, cracked along a zigzag. Lava glows out of the cracks
 b.bone='nut';b.mat='paint'
 def husk(z0,z1,bone,sw,n=22,l=6):
  b.bone=bone;rows=[]
  for i in range(l+1):z=z0+(z1-z0)*i/l;r=sqrt(max(0,RC*RC-z*z));rows.append((z,r))
  v0,f0=len(b.v),len(b.f);G=[]
  for i,(z,r) in enumerate(rows):
   edge=(i==l and bone=='nut') or (i==0 and bone=='lid')
   G.append([b.vt(C_+V((r*sin(tau*j/n),-r*cos(tau*j/n),z+(.16 if j%2 else -.16)*edge))) for j in range(n)] if r>.01 else [b.vt(C_+Z*z)])
  for A,Q in zip(G,G[1:]):
   for j in range(n):q=[A[j%len(A)],A[(j+1)%len(A)],Q[(j+1)%len(Q)],Q[j%len(Q)]];q=list(dict.fromkeys(q));b.fc(q,sw)
  b.close(v0,f0);return G
 husk(-RC,cut,'nut','coco',l=8);husk(cut,RC,'lid','coco',l=6)
 # bowl inside, seen once the lid is off: white flesh and a lake of lava punch
 b.bone='nut';ri=sqrt(RC*RC-cut*cut);b.lathe([(ri*.985,CZ+cut-.06),(ri*.90,CZ+cut-.02),(ri*.86,CZ+cut-.22)],['flesh','flesh'],22,cap=False);b.mat='glow';b.disc((0,0,CZ+cut-.20),Z,ri*.875,'lava',22);b.mat='paint'
 b.bone='lid';b.lathe([(ri*.985,CZ+cut+.02),(ri*.55,CZ+cut+.30),(0,CZ+cut+.62)],'flesh',20,cap=False)
 q=random.Random(6)
 for i in range(34):  # husk hairs and glowing cracks
  z=-.8+1.75*i/33;a=i*2.4;r=sqrt(max(0,1-z*z));d=V((r*sin(a),-r*cos(a),z))
  if d.y<-.35 and abs(d.x)<.74 and -.62<d.z<.62:continue
  b.bone='lid' if d.z*RC>cut else 'nut'
  if abs(d.z*RC-cut)<.22:continue
  t=V((-cos(a),-sin(a),.4)).normalized()
  if i%3==0:b.mat='glow';b.tube([C_+(d-t*.20).normalized()*RC*1.0,C_+(d*1.0+Z*.05).normalized()*RC*1.012,C_+(d+t*.13+Z*.10).normalized()*RC*1.0,C_+(d+t*.26).normalized()*RC*1.0],[.0,.085,.07,0],'flamelt',4);b.mat='paint'
  else:b.tube([C_+d*RC*.98,C_+d*RC*1.05+t*.18,C_+d*RC*1.07+t*.46],[.07,.05,0],'cocolt',4)
 # face on the front of the lower bowl: eyes that know exactly what a coconut weighs
 for s in(-1,1):
  c=C_+P(s*22,4,RC*.94);d=P(s*17,6);b.bone='eyes';b.eye(c,(.56,.64) if s<0 else (.50,.57),d,look=(-.12*s,.10),art='eye',n=18,flat=.62,rim='brown');b.bone='brows'
  b.tube([C_+P(s*8,27,RC*1.10),C_+P(s*22,31,RC*1.13),C_+P(s*38,20,RC*1.09)],[(.07,.10),(.12,.16),(.05,.06)],'brown',7,sm=2,ends=True)
 b.bone='mouth';c=C_+P(0,-22,RC*.96);b.ball(c,(.60,.22,.42),'mouth',16,8,rot=(-22,0,0));b.ring((0,0,0),(.60,.42),.075,'brown',18,6,M=aim(c-Y*.10,P(0,-22)));b.box((.52,.10,.13),'tooth',.04,Matrix.Translation(c+V((0,-.20,.27))),1);b.ball(c+V((0,-.13,-.20)),(.30,.14,.12),'tongue',10,5)
 for s in(-1,1):
  b.bone='mouth';b.ball(c+V((s*.86,.10,.10)),(.20,.12,.15),'coral',8,5)
 # one little arm holds on to one little umbrella
 b.bone='arm';b.tube([C_+V((1.60,-1.0,.45)),C_+V((2.35,-1.25,.30)),C_+V((2.75,-1.15,.80))],[.16,.15,.17],'coco',8,sm=3,ends=True);b.ball(C_+V((2.75,-1.17,.95)),.24,'cocolt',9,6)
 b.bone='brolly';umbrella(b,Matrix.Translation(C_+V((2.75,-1.15,.75)))@rot('Y',10)@rot('X',10),1.12)
 # fire that streams off the top while it falls
 b.bone='fire';b.mat='glow'
 for i in range(13):
  a=tau*i/13;h=2.3+1.1*((i*5)%3)/2;p=C_+V((1.86*cos(a),1.86*sin(a),-.15+.4*(i%2)));o=V((cos(a),sin(a),0));tn=V((-sin(a),cos(a),0))
  if cos(a)>.45 and sin(a)<.35:continue
  if sin(a)<-.55:h*=.75;p.z+=1.0;p-=o*.32
  b.tube([p-o*.15,p+o*.42+Z*h*.3,p+o*.10+Z*h*.68+tn*.25,p-o*.5+Z*h+tn*.05],[(.42,.18),(.50,.26),(.28,.18),0],('flame','ember','flamelt')[i%3],6,up=o,sm=2)
 for i in range(5):a=tau*i/5+.3;p=C_+V((.8*cos(a),.8*sin(a),1.6));b.tube([p,p*1.0+Z*1.4,p*.98+Z*(2.9+.6*(i%2))],[.52,.46,0],'flamelt' if i%2 else 'flame',6,sm=2)
 b.mat='paint'
 # and what is in the drink: straw, party umbrella, slice of orange
 b.bone='straw';b.tube([C_+V((-.45,.1,-.4)),C_+V((-.80,.25,1.9)),C_+V((-.95,.3,2.75)),C_+V((-1.65,.25,3.15))],.17,['coral','cream','coral','cream'],10,sm=3)
 b.bone='party';umbrella(b,Matrix.Translation(C_+V((.62,.30,-.1)))@rot('Y',17)@rot('X',-8),1.75,8)
 b.lathe([(.78,-.09),(.80,0),(.78,.09)],'orange',18,Matrix.Translation(C_+V((-.2,-1.45,1.05)))@rot('X',78)@rot('Y',14));
 for sd in(-1,1):b.lathe([(.68,.095*sd),(0,.10*sd)],lambda i,j:'yellow' if j%3 else 'cream',18,Matrix.Translation(C_+V((-.2,-1.45,1.05)))@rot('X',78)@rot('Y',14),cap=False)
 # crater: cracked rim, coconut milk splash, rubble. The hit reaches 7 m, the rim stays at 3.4 so the road stays visible
 b.bone='crater'
 for i in range(17):
  a=tau*i/17;s=q.uniform(.55,.95)*(.62 if -2.6<a-tau<-.6 else 1);r=3.0+.3*sin(i*2.7);M=T((r*cos(a),r*sin(a),s*.12),(q.uniform(-12,12),q.uniform(-12,12),degrees(a)))@T(r=(0,-32,0));b.box((s*.75,s*1.5,s*1.05),'rock' if i%3 else 'rockdk',s*.16,M,1)
 b.lathe([(2.95,.05),(2.0,.03),(0,.03)],'rockdk',20,cap=False)
 for i in range(11):
  a=tau*(i+.4)/11;l=q.uniform(4.6,6.9);d=V((cos(a),sin(a),0));sd=V((-sin(a),cos(a),0));b.mat='glow';b.prism([tuple((d*3.0-sd*.22)[:2]),tuple((d*3.0+sd*.22)[:2]),tuple((d*(l*.7)+sd*.16+sd*.25*sin(i))[:2]),tuple((d*l+sd*.3*sin(i*2))[:2]),tuple((d*(l*.7)-sd*.10+sd*.25*sin(i))[:2])],.05,'flamelt','flame',0,T((0,0,.03)),back=False);b.mat='paint'
 b.bone='bits'
 for i in range(20):
  a=i*2.4;r=2.2+2.6*((i*7)%13)/13;z=.6+1.8*((i*5)%13)/13;s=q.uniform(.28,.62)
  if i%4==3:b.lathe([(0,-.32*s*2),(.40*s*2,-.12*s*2),(.45*s*2,.12*s*2),(.36*s*2,.10*s*2),(0,-.14*s*2)],['coco','coco','flesh','white'],9,T((r*cos(a),r*sin(a),z),(q.uniform(0,180),q.uniform(0,90),0)))
  else:b.box((s,s*1.25,s*.85),'rock' if i%3 else 'rockdk',s*.2,T((r*cos(a),r*sin(a),z),(q.uniform(0,180),q.uniform(0,180),0)),1)
 b.make('CocoMeteor_Mesh',rig=rig,sharp=45)
 hide=lambda c:at(c,ev(.001))
 def fall(f):
  a=tau*(f-1)/24;N_=at(C_,rot('Y',7*sin(a))@rot('X',-14+5*sin(2*a))@rot('Z',9*sin(a+.7)),V((.10*sin(3*a),0,.06*sin(5*a))));D={'root':I4,'nut':N_,'lid':N_};k=1+.10*sin(3*a);D['fire']=N_@at(C_,scl(1+.03*sin(5*a),1+.03*sin(5*a),k)@rot('Z',9*sin(a)))
  D['eyes']=N_@at((0,-1.75,CZ+.15),Matrix.Scale(1.06+.05*sin(6*a),4),(0,-.05,0));D['brows']=N_@Matrix.Translation(Z*(.20+.05*sin(6*a)));D['mouth']=N_@at(bn['mouth'][0],Matrix.Scale(1.05+.10*sin(4*a),4))
  A=N_@at(bn['arm'][0],rot('Y',-8+10*sin(2*a)));D['arm']=A;D['brolly']=A@at(bn['brolly'][0],rot('Y',14*sin(3*a+.6))@rot('X',10*sin(2*a)))
  for n in('straw','party'):D[n]=N_@hide(C_)
  D['crater']=D['bits']=hide((0,0,-1));return D
 clip(rig,'Coco_Fall',25,lambda f:move(rig,fall(f)),1)
 def land(f):
  # frame 1 is the hit. Flat, a jump, the lid blows off, straw and umbrella spring out, a moment to be admired, then it sinks away
  t=f-1;D=fall(1);sq=keys(t,[(0,.62),(3,1.16),(6,.94),(9,1.02),(12,1)]);w=1/sqrt(sq);sink=keys(t,[(0,0),(48,0),(59,-6.2)]);N_=Matrix.Translation(Z*(-.62*keys(t,[(0,.3),(3,1),(60,1)])+sink))@at((0,0,CZ-RC),scl(w,w,sq)) if t<12 else Matrix.Translation(Z*(-.62+sink))
  ro=N_.copy();D['nut']=N_;hop=N_@Matrix.Translation(Z*0)
  u=max(0,min(1,(t-5)/22));L_=at(bn['lid'][0],rot('X',420*u)@rot('Y',60*u),(2.2*u,4.6*u,11*u-13.5*u*u)) if u else at(bn['lid'][0],rot('X',5*sin(t*3)));D['lid']=(N_ if u==0 else Matrix.Translation(Z*-.62))@L_@at(bn['lid'][0],ev(1 if t<26 else .001))
  dz=keys(t,[(0,1.35),(4,.8),(9,1)]);ec=(N_@V((0,-1.75,CZ+.15)));D['eyes']=Matrix.Translation(ec)@Matrix.Scale(dz,4)@Matrix.Translation(-V((0,-1.75,CZ+.15)))
  bc=N_@V(bn['brows'][0]);D['brows']=Matrix.Translation(bc+Z*keys(t,[(0,-.1),(5,.45),(12,.12),(30,.25)]))@Matrix.Translation(-V(bn['brows'][0]));mc=N_@V(bn['mouth'][0]);D['mouth']=Matrix.Translation(mc)@Matrix.Scale(keys(t,[(0,1.4),(5,1.2),(14,.55),(30,.8)]),4)@Matrix.Translation(-V(bn['mouth'][0]))
  ac=N_@V(bn['arm'][0]);A=Matrix.Translation(ac)@rot('Y',keys(t,[(0,40),(4,-30),(10,8),(14,0)])+4*sin(t*.5))@Matrix.Translation(-V(bn['arm'][0]));D['arm']=A;D['brolly']=A@at(bn['brolly'][0],rot('Y',keys(t,[(0,-50),(5,40),(12,-6),(16,0)])+8*sin(t*.4)))
  D['fire']=N_@at((0,0,CZ+.5),Matrix.Diagonal((1,1,1,1))@ev(keys(t,[(0,1.15),(8,.001)])));st=N_
  D['straw']=st@at(C_+V((-.5,.1,.1)),rot('Y',keys(t,[(8,0),(12,-16),(16,10),(20,-4),(24,0)]))@ev(keys(t,[(7,.001),(11,1.22),(15,.92),(19,1)])));D['party']=st@at(C_+V((.62,.3,.1)),rot('Y',keys(t,[(12,0),(16,14),(20,-8),(25,0)])+3*sin(t*.3))@ev(keys(t,[(11,.001),(15,1.28),(19,.90),(23,1.03),(27,1)])))
  k=keys(t,[(0,.35),(3,1.10),(6,.97),(9,1),(48,1),(59,.9)]);D['crater']=scl(k,k,keys(t,[(0,.2),(3,1.6),(7,.9),(10,1),(48,1),(59,.01)]));u=t/22;D['bits']=Matrix.Translation(Z*(9.5*u-11.5*u*u))@at((0,0,.6),rot('Z',5*t)@scl(*(keys(t,[(0,.35),(6,1.0),(16,1.25)]),)*3)) if t<20 else hide((0,0,-1));return D
 clip(rig,'Coco_Land',60,lambda f:move(rig,land(f)),1);rest(rig);return root
# ------------------------------------------------------------------ car part: the T-rex on the mortar
def rex_gun():
 root=empty('RexMortar');got=borrow('more-weapons','meteor-landing.blend',['Rex_Mesh']);rx=got['Rex_Mesh']
 with bpy.data.libraries.load(ART+'/more-weapons/meteor-landing.blend') as (x,y):y.objects=['Rex_Rig']
 src=y.objects[0];RQ=rot('Z',180);RM=Matrix.Translation((0,.40,.02))@RQ;names=[b.name for b in src.data.bones];hd={b.name:(b.head_local.copy(),b.parent.name if b.parent else None) for b in src.data.bones}
 bn={'root':((0,0,0),None),'gun':((0,-.10,.22),'root'),'load':((0,-.42,.62),'gun'),'fuse':((0,.075,.335),'gun')}
 for n,(p,pa) in hd.items():
  if n!='root':bn['rex_'+n]=(RM@p,'rex_'+pa if pa and pa!='root' else 'root')
 rig=armature('RexMortar_Rig',bone_table(bn),root);b=B();b.bone='root'
 b.lathe([(.31,0),(.32,.04),(.28,.08),(.24,.10)],['navy','steel','navy'],20);[b.ball((.285*cos(tau*i/8),.285*sin(tau*i/8),.078),.022,'gold',6,3) for i in range(8)]
 for x in(-1,1):b.prism([(-.17,.0),(.13,.0),(.08,.22),(.03,.27),(-.05,.27),(-.12,.22)],.05,'teal','navy',.012,SIDE((x*.235,-.10,.08)))
 # a step for short legs
 b.box((.44,.30,.03),'wood',.01,T((0,.33,.005)))
 b.bone='gun';G_=Matrix.Translation((0,-.10,.22))@rot('X',38)
 with b.on(G_):
  b.lathe([(0,-.20),(.11,-.18),(.17,-.11),(.19,0),(.18,.05),(.195,.08),(.18,.11),(.175,.30),(.195,.33),(.18,.36),(.19,.50),(.225,.55),(.24,.62),(.235,.65),(.175,.65),(.165,.50),(0,.30)],['navy','navy','navy','bamboo','bamboo','bamboo','bamboo','bamboo','bamboo','coral','coral','cream','cream','ink','ink','ink'],18)
  for z in(.15,.19,.42):b.ring((0,0,z),.19,.022,'rope',14,5)
 for x in(-1,1):b.lathe([(.045,-.04),(.045,.04),(.02,.05)],'gold',10,aim((x*.225,-.10,.24),(x,0,0)))
 b.bone='fuse';b.tube([(0,.0,.33),(0,.05,.38),(.02,.08,.43),(.05,.08,.47)],.013,'rope',5,sm=2)
 b.mat='glow';b.prism(star(.055,.42,5,.3),.014,'glowgold','orange',.003,T((.05,.08,.475),(60,0,0)));b.mat='paint'
 # next round, looking up at him out of the barrel. It would rather not
 b.bone='load'
 with b.on(G_@T((0,0,.66))@Matrix.Scale(.092,4)):
  b.ball((0,0,0),(2,2,2.1),'coco',14,9)
  for s in(-1,1):b.eye((s*.72,.95,1.45),(.62,.70),(s*.22,.75,.62),look=(0,.05),art='eye',n=12,flat=.6,rim='brown')
  b.ball((0,1.72,.55),(.45,.25,.30),'mouth',9,5)
 g=b.make('gun',rig=rig,sharp=50);m=rx.data;m.transform(RM);[setattr(v,'name','rex_'+v.name if v.name!='root' else 'root') for v in rx.vertex_groups];rx.parent=rig;q=rx.modifiers.new('Rig','ARMATURE');q.object=rig
 # weights on names the rig does not have would freeze, so make sure
 assert all(v.name in bn for v in rx.vertex_groups),[v.name for v in rx.vertex_groups]
 join([g,rx],'RexMortar_Mesh');RP={n:RM@p for n,(p,_) in hd.items()}
 rx_flip=I4
 def body(t,hop,lean,jaw,arms,head,tail):
  tw=lambda c,M,o=V((0,0,0)):at(c,RQ@M@RQ,o);bo=tw(RP['body'],rot('X',lean),Z*hop);D={'rex_body':bo};D['rex_head']=bo@tw(RP['head'],rot('X',head[0])@rot('Z',head[1])@rot('Y',head[2]));D['rex_jaw']=D['rex_head']@tw(RP['jaw'],rot('X',-jaw));D['rex_hat']=D['rex_head']@at(RP['hat'],I4,Z*max(0,hop*.8))
  for s,n in((1,'arm.L'),(-1,'arm.R')):D['rex_'+n]=bo@tw(RP[n],rot('X',arms[0])@rot('Y',s*arms[1]))
  D['rex_tail']=bo@tw(RP['tail'],rot('Z',tail));return D
 def idle(f):
  a=tau*(f-1)/48;D={'root':I4,'gun':at(bn['gun'][0],rot('X',1.5*sin(a)))};D['load']=D['gun']@at(bn['load'][0],rot('Z',9*sin(a+1)),Z*.006*sin(3*a));D['fuse']=D['gun'];D.update(body(0,0,2*sin(2*a),6+5*sin(2*a),(8*sin(4*a),-10+22*sin(4*a)),(4+3*sin(a),10*sin(a),4*sin(2*a)),16*sin(2*a)));return D
 def fire(f):
  # five shots, and he laughs harder at every one
  t=f-1;S0=(4,9,14,19,24);D={'root':I4};r=0;ld=1
  for q in S0:
   if t>=q:r=max(r,max(0,1-(t-q)/4));ld=min(1,max(.001,(t-q-1)/3))
  if t<S0[0]:ld=1
  if t>S0[-1]:ld=min(1,max(.001,(t-26)/5))
  G=at(bn['gun'][0],rot('X',-11*r),V((0,.05*r,-.03*r)));D['gun']=G;D['load']=G@at(bn['load'][0],ev(1.0*ld if not any(t==q for q in S0) else 1.35),V((0,-.05,.06))*(1.6 if any(t==q for q in S0) else 0)+Z*-.10*(1-ld)*0);D['fuse']=G@at(bn['fuse'][0],ev(1 if r<.2 else .001))
  h=.085*r;D.update(body(t,h,-10*r+7*(1-r)*sin(t*1.2),14+26*r+9*abs(sin(t*1.5)),(-34,-46+10*sin(t*1.9)),(-16-14*r+7*sin(t*1.6),7*sin(t),12*sin(t*1.1)),20*sin(t*1.4)))
  w=min(1,(32-t)/4) if t>28 else min(1,t/2)
  if w<1:
   E0=idle(1)
   for n in D:
    A,B_=E0[n],D[n];l=A.to_translation().lerp(B_.to_translation(),w);D[n]=Matrix.LocRotScale(l,A.to_quaternion().slerp(B_.to_quaternion(),w),A.to_scale().lerp(B_.to_scale(),w))
  return D
 clip(rig,'RexMortar_Idle',49,lambda f:move(rig,idle(f)),2);clip(rig,'RexMortar_Fire',33,lambda f:move(rig,fire(f)),1);rest(rig);empty('Meteor_Spawn',root,(0,-.62,.86),(0,0,0),.12,'SPHERE');return root
LODS={'CocoMeteor_Mesh':(.30,.09),'RexMortar_Mesh':(.30,.10)}
def build_meteor_shower(layout=True):
 for n,fn,p in(('01 Coconut meteor',meteor,(0,0,0)),('02 T-rex on the mortar',rex_gun,(9,0,0))):
  collection(n);r=fn()
  if layout:r.location=p
