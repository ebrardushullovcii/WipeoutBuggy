# Fire tornado: a flamenco dancer in a skirt of flames. She is so hot that she has to fan herself. Flip-flops for castanets, chilies in her hair.
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/sharknado.py',encoding='utf8').read())
SHEET='Super_Fire'
at=lambda c,M,o=V((0,0,0)):Matrix.Translation(V(c)+V(o))@M@Matrix.Translation(-V(c))
def ev(k):return Matrix.Scale(max(.002,k),4)
FT=[(0,1.05),(.10,.98),(.28,1.18),(.50,1.62),(.72,2.05),(.88,2.20),(1,1.95)];F0,F1=4.7,10.6
def fr(z):return interp(FT,(z-F0)/(F1-F0))
def ruffle(b,z0,z1,r0,r1,waves,amp,sw,n=48,l=3,phase=0,flames=None):
 # one tier of the skirt: falls outwards and ripples at the hem
 v0,f0=len(b.v),len(b.f);G=[]
 def pt(j,t,o=0):a=tau*j/n;k=cos(waves*a+phase);r=r0+(r1-r0)*t**1.35+amp*k*t**1.6+o;return V((r*sin(a),-r*cos(a),z0+(z1-z0)*t+.34*amp*sin(waves*a+phase+.8)*t))
 for i in range(l+1):G.append([b.vt(pt(j,i/l)) for j in range(n)])
 for i in range(l):
  for j in range(n):k=(j+1)%n;u=(j%12)/12;b.fc([G[i][j],G[i][k],G[i+1][k],G[i+1][j]],sw,[(u,1-i/l),(u+1/12,1-i/l),(u+1/12,1-(i+1)/l),(u,1-(i+1)/l)])
 b.close(v0,f0);b.tube([pt(j,1,.03) for j in range(0,n)],[(.13,.10)]*n,'cream' if not flames else flames[0],5,closed=True,up=Z)
 if flames:
  b.mat='glow'
  for i in range(waves*2):
   j=n*i/(waves*2);a=tau*j/n;p=pt(j,1);o=V((sin(a),-cos(a),0));tn=V((cos(a),sin(a),0));h=(1.15+.5*((i*5)%3)/2)*flames[2];c=flames[1][i%len(flames[1])];b.tube([p-Z*.10-o*.05,p+o*.26+Z*h*.28,p+o*.30+Z*h*.65-tn*.18*h,p+o*.05+Z*h-tn*.45*h],[(.30*flames[2],.13),(.36*flames[2],.17),(.20*flames[2],.12),0],c,5,up=o,sm=2)
  b.mat='paint'
def flop(b,M,k):
 with b.on(M@Matrix.Scale(k,4)):
  b.prism([(.17*sin(t)*(1.12 if cos(t)>0 else .92),.42*cos(t)) for t in [tau*i/16 for i in range(16)]],.10,'yellow','coral',.02,FRONT())
  for s in(-1,1):b.tube([(0,-.06,.22),(s*.10,-.15,.10),(s*.16,-.05,-.04)],.035,'teal',5,sm=2)
def dancer():
 root=empty('FireTornado');bn={'root':((0,0,0),None),'hips':((0,0,4.7),'root'),'skirt_1':((0,0,4.7),'hips'),'skirt_2':((0,0,3.7),'hips'),'skirt_3':((0,0,2.7),'hips'),'shoe':((.55,-1.3,1.0),'root'),'wind_1':((0,0,5.4),'root'),'wind_2':((0,0,7.6),'root'),'wind_3':((0,0,9.8),'root'),'face':((0,0,8.4),'root'),'eyes':((0,-1.9,8.9),'face'),'brows':((0,-2.2,9.7),'face'),'tongue':((0,-2.15,7.35),'face'),'hair':((0,0,10.3),'face'),'hair_tip':((0,.3,12.0),'hair'),
  'arm_L':((1.75,-.2,8.0),'root'),'hand_L':((3.7,-.5,8.9),'arm_L'),'arm_R':((-1.75,-.2,8.0),'root'),'hand_R':((-3.6,-.5,9.4),'arm_R'),'clap':((-3.6,-.7,10.1),'hand_R'),'sweat':((0,-1.6,9.4),'face')}
 rig=armature('FireTornado_Rig',bone_table(bn),root);b=B();SP=[('wind_1',5.4),('wind_2',7.6),('wind_3',9.8)]
 helix(b,F0,F1,fr,3,2,26,wt=lambda z:lerpw(z,SP))
 # tight waist, then three tiers of polka dots with fire along every hem
 b.bone='hips';b.lathe([(1.02,4.45),(1.16,4.55),(1.18,4.85),(1.08,4.98),(.98,4.9)],['gold','coral','gold','gold'],24,cap=False);b.prism(star(.42,.5),.10,'gold','orange',.03,FRONT((0,-1.20,4.72)))
 b.bone='skirt_1';ruffle(b,4.7,3.35,1.05,2.55,7,.20,'dotred',phase=0,flames=('coral',('flame','ember','flamelt'),.72))
 b.bone='skirt_2';ruffle(b,3.75,2.05,1.75,3.85,9,.26,'dotred',phase=1,flames=('coral',('flame','ember','flamelt'),.92))
 b.bone='skirt_3';ruffle(b,2.6,.75,2.7,5.25,11,.32,'dotred',phase=2,n=66,flames=('coral',('flame','ember','flamelt'),1.15))
 b.bone='hips';b.lathe([(1.5,3.6),(2.6,2.0),(3.9,1.05)],'maroon',22,cap=False)
 # a dancing shoe under the hem
 b.bone='shoe';b.tube([(.55,-.9,2.0),(.55,-1.1,1.2),(.55,-1.2,.75)],[.34,.30,.30],'hearts',10,uv=lambda u,v:(u*.5,v*.4));b.tube([(.55,-.95,.42),(.55,-1.5,.36),(.55,-2.15,.24),(.55,-2.45,.20)],[(.34,.40),(.36,.32),(.30,.22),(.08,.10)],'red',10,up=Z,sm=2,ends=True);b.lathe([(.16,0),(.24,.36)],'maroon',10,T((.55,-.85,0)));b.ball((.55,-1.75,.62),.17,'gold',8,5)
 # face: proud, sweating, tongue out
 fy=lambda x,z:-(sqrt(max(.05,(fr(z)*1.13)**2-x*x))+.10)
 for s in(-1,1):
  b.bone='eyes';z=8.92;c=V((s*.62,fy(s*.62,z)+.06,z));d=(s*.30,-1,-.05);b.eye(c,(.55,.62),d,look=(-.12*s,.10),art='eye',n=18,flat=.55,rim='maroon');b.lid(c,(.55,.62),d,Z,'red',.50,roll=-12*s,n=12)
  for k in range(3):e=V((s*(.42+.16*k),-.10,.30-.20*k));b.tube([c+e+V((0,-.12,.10)),c+e+V((s*.16,-.18,.22)),c+e+V((s*.34,-.12,.40-.08*k))],[.06,.05,0],'ink',5)
  b.bone='brows';z=9.78;b.tube([(s*x,fy(s*x,z)-.24,z+h) for x,h in((.14,-.22),(.44,.14),(.80,.24),(1.2,.0))],[(.09,.11),(.13,.17),(.11,.14),(.03,.03)],'maroon',7,up=Z,sm=2,ends=True)
  b.bone='face';b.ball((s*1.26,fy(s*1.26,8.35)+.05,8.32),(.24,.14,.20),'ember',8,5)
 b.bone='face';b.ball((0,fy(0,8.45)-.02,8.45),(.15,.13,.12),'coral',8,5);c=V((0,fy(0,7.60)+.02,7.62));b.ball(c,(.66,.18,.46),'mouth',18,8);b.ring((0,0,0),(.67,.47),.085,'red',20,6,M=FRONT(tuple(c+V((0,-.05,0)))));b.box((.62,.09,.14),'tooth',.04,Matrix.Translation(c+V((0,-.13,.33))),1);b.ball((.52,fy(.52,7.12)-.03,7.06),.055,'maroon',6,4)
 b.bone='tongue';b.tube([(0,-1.75,7.40),(0,-2.15,7.36),(0,-2.42,7.05),(.02,-2.44,6.60),(.03,-2.50,6.42)],[(.32,.09),(.36,.10),(.40,.11),(.36,.10),(.14,.05)],'tongue',10,up=Z,sm=2,ends=True)
 b.bone='sweat'
 for x,z in((-1.25,9.75),(1.35,9.55),(1.0,10.15)):b.lathe([(0,-.18),(.13,-.09),(.135,.0),(.075,.13),(0,.27)],'aqua',8,T((x,fy(x*.8,9.2)-.35,z),(0,x*24,0)))
 # hair of flames, a bun and two chilies
 b.bone='hair';b.mat='glow'
 for i in range(11):
  a=tau*i/11;h=1.5+.9*((i*4)%3)/2;p=V((1.55*sin(a),-1.45*cos(a)+.05,10.35));o=V((sin(a),-cos(a),0));tn=V((cos(a),sin(a),0))
  b.tube([p-Z*.25,p+o*.38+Z*h*.35,p-o*.10+Z*h*.8+tn*.25,p-o*.75+Z*h*1.15+tn*.15],[(.46,.20),(.52,.28),(.30,.18),0],('flame','ember','flamelt')[i%3],6,up=o,sm=2)
 b.tube([(0,.1,10.3),(.0,.25,11.3),(.0,.35,12.2),(-.35,.2,13.1),(.35,.0,13.9)],[(1.25,1.15),(1.05,.95),(.62,.58),(.34,.32),0],'flame',10,up=Y,sm=2,ws=['hair','hair',{'hair':.5,'hair_tip':.5},'hair_tip','hair_tip']);b.tube([(.1,-.55,10.5),(.05,-.55,11.3),(-.05,-.25,12.1),(-.2,.0,12.7)],[(.70,.35),(.62,.35),(.34,.22),0],'flamelt',8,up=Y,sm=2,ws=['hair','hair',{'hair':.5,'hair_tip':.5},'hair_tip']);b.mat='paint'
 b.bone='hair'
 with b.on(Matrix.Translation((1.35,-1.35,10.35))@rot('Z',-30)@rot('X',-15)):
  for i in range(6):a=tau*i/6;b.ball((.40*cos(a),-.08,.40*sin(a)),(.30,.13,.30),'red' if i%2 else 'coral',9,5)
  b.ball((0,-.22,0),(.22,.16,.22),'flamelt',8,5)
  for s in(-1,1):b.tube([(s*.45,.10,-.15),(s*.85,.02,-.35),(s*1.2,.0,-.25),(s*1.45,0,.05)],[.13,.17,.11,0],'red',8,sm=2);b.tube([(s*.45,.10,-.15),(s*.28,.05,-.05)],[.12,.05],'dino',6)
 # arms of wind and fire. Left: the fan. Right: flip-flops that clap
 b.mat='glow'
 for s,n,E_,Hd in((1,'L',(2.75,-.45,7.55),(3.7,-.5,8.9)),(-1,'R',(-2.85,-.35,8.0),(-3.6,-.5,9.4))):
  S0=(s*1.62,-.2,8.05);b.tube([S0,E_,Hd],[.44,.36,.26],'ember',10,sm=4,ends=True,ws=['arm_'+n,'arm_'+n,'hand_'+n]);b.bone='arm_'+n
  for i in range(3):t=.25+.22*i;p=V(S0).lerp(V(E_),t*1.2);b.tube([p-Z*.2,p-Z*.75+X*s*.05,p-Z*1.15+X*s*-.25],[(.26,.12),(.20,.12),0],('flame','flamelt')[i%2],6,up=X)
 b.mat='paint'
 for s,n,Hd in((1,'L',(3.7,-.5,8.9)),(-1,'R',(-3.6,-.5,9.4))):b.bone='hand_'+n;b.ball(Hd,(.36,.34,.38),'coral',10,7);[b.tube([V(Hd)+V((x*.2,-.18,.15)),V(Hd)+V((x*.24,-.36,.36)),V(Hd)+V((x*.16,-.40,.54))],[.10,.10,.07],'coral',6,ends=True) for x in(-1,0,1)]
 b.bone='hand_L';FM_=Matrix.Translation((3.75,-.75,9.15))@rot('Z',-14)@rot('Y',-20)
 with b.on(FM_):
  m=9;R_=2.35
  for i in range(m):
   a0,a1=radians(-72+144*i/m),radians(-72+144*(i+1)/m);z=(.10,-.10);q=[(.55*sin(a0),z[0],.55*cos(a0)),(.55*sin(a1),z[1],.55*cos(a1)),(R_*sin(a1),z[1],R_*cos(a1)),(R_*sin(a0),z[0],R_*cos(a0))]
   v0,f0=len(b.v),len(b.f);A=[b.vt((x,y-.03,w)) for x,y,w in q];C=[b.vt((x,y+.03,w)) for x,y,w in q];b.fc(A,'dotred',[(i/m,.05),((i+1)/m,.05),((i+1)/m,.95),(i/m,.95)]);b.fc(C[::-1],'maroon')
   for k in range(4):b.fc([A[(k+1)%4],A[k],C[k],C[(k+1)%4]],'gold')
   b.close(v0,f0);b.tube([(.0,z[0]-.05,.0),(R_*1.03*sin(a0),z[0]-.05,R_*1.03*cos(a0))],.045,'gold',5)
  b.tube([(R_*sin(radians(-72+144*i/18)),0,R_*cos(radians(-72+144*i/18))) for i in range(19)],(.10,.09),'cream',6,ends=False);b.ball((0,-.08,0),.13,'gold',8,5)
 for bnm,s in(('hand_R',1),('clap',-1)):b.bone=bnm;flop(b,Matrix.Translation((-3.6,-.78-.16*s,10.15))@rot('X',90 if 0 else 0)@rot('Z',0 if s>0 else 180),1.75)
 b.make('FireTornado_Mesh',rig=rig,sharp=58)
 def dance(f,N=48,amt=1):
  # twelve beats of six frames are too many for a tornado, so four proud stomps: turn, clap, fan, turn
  a=tau*(f-1)/N;D={'root':I4};H_=13.0;off=lambda z:V((.95*(z/H_)*sin(a),.18*(z/H_)*cos(a),0))*amt;til=lambda z:rot('Y',degrees(.95/H_*sin(a))*amt*2.4);st=abs(sin(2*a));hop=.22*st*amt;lift=lambda z:off(z)+Z*hop
  D['hips']=at((0,0,4.7),rot('Y',-10*sin(a)*amt)@rot('Z',14*sin(2*a)*amt),lift(4.7)+Z*.30*abs(sin(a))*amt)
  for i,(n,z,s,w) in enumerate((('skirt_1',4.7,1,.05),('skirt_2',3.7,1,.10),('skirt_3',2.7,1,.13))):q=1+w*sin(2*a*2+i*1.1)*amt;D[n]=D['hips']@at((0,0,z),rot('Z',-360*(f-1)/N*s)@rot('X',(6,5,3)[i]*sin(a*2-i*.7)*amt)@scl(q,q,1/q))
  D['shoe']=Matrix.Translation(off(1)+Z*.55*max(0,sin(4*a))*amt)@at((.55,-1.3,1.0),rot('X',-16*max(0,sin(4*a))))
  for n,z in SP:D[n]=at((0,0,z),til(z)@rot('Z',-720*(f-1)/N),lift(z))
  Fc=at((0,0,8.4),til(8.4)@rot('Y',11*sin(a+.5)*amt)@rot('Z',24*sin(a)*amt)@rot('X',-5+4*sin(2*a)),lift(8.4));D['face']=Fc;D['eyes']=Fc@Matrix.Translation((.05*sin(a),0,0));D['brows']=Fc@Matrix.Translation(Z*.14*sin(2*a+.6)*amt);D['tongue']=Fc@at(bn['tongue'][0],rot('X',12*sin(4*a))@rot('Z',10*sin(2*a)))
  D['hair']=Fc@at((0,0,10.3),rot('Y',-9*sin(a+.2)*amt));D['hair_tip']=D['hair']@at((0,.3,12.0),rot('Y',26*sin(2*a-.6)));u=((f-1)/16)%1;D['sweat']=Fc@at(bn['sweat'][0],ev(max(.05,sin(pi*u))*1.15),(0,-.2*u,.75*u))
  L=at(bn['arm_L'][0],rot('Y',-8+34*sin(a))@rot('Z',-16*sin(a)),lift(8));D['arm_L']=L;D['hand_L']=L@at(bn['hand_L'][0],rot('Y',-22+10*sin(a))@rot('Z',26*sin(6*a)))
  R_=at(bn['arm_R'][0],rot('Y',6+36*sin(a+.3)),lift(8));D['arm_R']=R_;D['hand_R']=R_@at(bn['hand_R'][0],rot('Y',26*sin(2*a)));D['clap']=D['hand_R']@at((-3.6,-.78,9.45),rot('X',34*max(0,sin(8*a))));return D
 clip(rig,'FireTornado_Loop',49,lambda f:move(rig,dance(f)),1)
 def change(f,out):
  # in: the skirt opens like a flower and she shoots up out of it. out: a deep curtsy, and she goes out like a match
  t=f-1;D=dance(1+t if not out else 1+t*.6,48,.8);S_=lambda c,x,z:at(c,scl(max(.002,x),max(.002,x),max(.002,z)));top=('wind_1','wind_2','wind_3','face','eyes','brows','tongue','hair','hair_tip','arm_L','arm_R','hand_L','hand_R','clap','sweat')
  if not out:sk=keys(t,[(0,.02),(7,1.28),(11,.92),(15,1.03),(20,1)]);up=keys(t,[(5,.02),(13,1.16),(18,.95),(23,1.02),(28,1)]);dz=0
  else:sk=keys(t,[(0,1),(8,1.0),(13,1.20),(22,1.12),(30,.002)]);up=keys(t,[(0,1),(5,1.05),(14,.62),(18,.62),(26,.002)]);dz=0
  e=lambda k:at((0,0,.4),ev(k));T_=at((0,0,4.2 if out else 2.0),ev(up),Z*(keys(t,[(0,0),(14,-1.9),(26,-2.8)]) if out else 0));R={'root':I4}
  for n,m in D.items():
   if n!='root':R[n]=(T_ if n in top else e(sk))@m
  if out:
   bow=keys(t,[(3,0),(13,34),(18,34)])
   for n in top:R[n]=at((0,0,4.6),rot('X',bow))@R[n]
  return R
 clip(rig,'FireTornado_Appear',31,lambda f:move(rig,change(f,False)),1);clip(rig,'FireTornado_Vanish',31,lambda f:move(rig,change(f,True)),1);rest(rig);return root
# ------------------------------------------------------------------ car part: the hot sauce cannot stand still either
def sauce():
 root=empty('SauceDancer');bn={'root':((0,0,0),None),'body':((0,0,.24),'root'),'skirt':((0,0,.36),'body'),'head':((0,0,.78),'body'),'arm_L':((.15,0,.62),'body'),'arm_R':((-.15,0,.62),'body'),'clap_L':((.24,-.0,.90),'arm_L'),'clap_R':((-.24,0,.90),'arm_R')};UPZ=.18;UPV=V((-.08,.03,UPZ));rig=armature('SauceDancer_Rig',bone_table({n:(V(p)+(UPV if n!='root' else V((0,0,0))),q) for n,(p,q) in bn.items()}),root);b=B();b.bone='root'
 # clamp round the exhaust and a little stage on it
 b.ring((0,0,0),.165,.035,'navy',20,6,M=aim((0,0,0),Y));b.box((.07,.09,.30),'navy',.012,T((0,0,.10)));b.lathe([(.19,.20),(.20,.215),(.20,.245),(.18,.25)],['wood','gold','wood'],20);[bulb(b,(.20*cos(a),.20*sin(a),.225),.018,'glowgold' if i%2 else 'glowwhite',6,4) for i,a in enumerate([tau*k/12 for k in range(12)])]
 b.bone='body';b.lathe([(.10,.25),(.125,.27),(.130,.40),(.130,.62),(.115,.69),(.06,.74)],'sauce',20);b.lathe([(.1325,.44),(.1325,.62)],'label',20,uv=lambda u,v:(u,v),cap=False)
 # face towards the player
 for s in(-1,1):b.eye((s*.05,.127,.575),(.040,.046),(s*.22,1,.05),look=(.05*s,.02),art='eye',n=12,flat=.55,rim='maroon');b.tube([(s*.015,.150,.632),(s*.055,.148,.645),(s*.095,.120,.628)],[.006,.010,.004],'maroon',5,ends=True)
 b.ball((0,.128,.50),(.034,.016,.026),'mouth',10,5);b.ball((0,.140,.487),(.020,.012,.012),'tongue',7,4)
 b.bone='skirt'
 for z0,z1,r0,r1,w,am in((.47,.37,.128,.20,8,.012),(.40,.275,.15,.255,10,.016)):
  n=40;v0,f0=len(b.v),len(b.f);G=[[b.vt(((r0+(r1-r0)*t+am*cos(w*tau*j/n)*t)*sin(tau*j/n),-(r0+(r1-r0)*t+am*cos(w*tau*j/n)*t)*cos(tau*j/n),z0+(z1-z0)*t)) for j in range(n)] for t in(0,.5,1)]
  for i in(0,1):
   for j in range(n):k=(j+1)%n;u=(j%10)/10;b.fc([G[i][j],G[i][k],G[i+1][k],G[i+1][j]],'dotred',[(u,1-i/2),(u+.1,1-i/2),(u+.1,.5-i/2),(u,.5-i/2)])
  b.close(v0,f0);b.tube([b.v[q].copy() for q in G[2]],.010,'cream',4,closed=True)
 b.bone='head';b.lathe([(.062,.735),(.072,.75),(.068,.80),(.03,.86),(.018,.93),(.0,.94)],['dino','dino','dino','lime','lime'],14);b.ball((.055,.045,.80),.032,'red',8,5);[b.ball((.055+.032*cos(a),.055,.80+.032*sin(a)),.020,'coral',6,4) for a in [tau*k/5 for k in range(5)]]
 for s,n in((1,'L'),(-1,'R')):
  b.bone='arm_'+n;b.tube([(s*.125,0,.62),(s*.215,.0,.66),(s*.255,.0,.78),(s*.235,0,.88)],[.026,.024,.022,.024],'sauce',7,sm=3,ends=True);flop(b,T((s*.24,-.022,.95),(0,s*-14,0)),.26);b.bone='clap_'+n;flop(b,T((s*.24,.022,.95),(0,s*-14,180)),.26)
 for i,p in enumerate(b.v):   # a taller stand, so the skirt clears the tail light
  if not(b.w[i]=='root' and (p.z<.19 or abs(p.x)<.05 and abs(p.y)<.05)):p+=UPV
  elif abs(p.x)<.05 and abs(p.y)<.05 and p.z>.2:p.z=.21+UPZ;p.x-=.08;p.y+=.03
 b.make('SauceDancer_Mesh',rig=rig,sharp=50);U_=Matrix.Translation(UPV);UI=U_.inverted();move_=lambda r,D:move(r,{n:(m if n=='root' else U_@m@UI) for n,m in D.items()})
 def groove(f,N,go):
  a=tau*(f-1)/N;w=2*a if go else a;st=abs(sin(w));D={'root':I4};bo=at((0,0,.24),rot('Y',(6 if go else 4)*sin(w))@rot('Z',(24 if go else 8)*sin(w+.5)),Z*(.035 if go else .006)*st);D['body']=bo;D['skirt']=bo@at((0,0,.36),rot('Z',(-46 if go else -10)*sin(w+.2))@scl(1+(.10 if go else .02)*st,1+(.10 if go else .02)*st,1));D['head']=bo@at((0,0,.78),rot('Y',-(16 if go else 6)*sin(w)))
  for s,n in((1,'L'),(-1,'R')):D['arm_'+n]=bo@at(bn['arm_'+n][0],rot('Y',s*(-9+(9 if go else 4)*sin(w+(s<0)*pi))));D['clap_'+n]=D['arm_'+n]@at((s*.24,0,.86),rot('X',(-34 if go else -8)*max(0,sin((4 if go else 2)*a+(s<0)*pi))))
  return D
 clip(rig,'SauceDancer_Idle',49,lambda f:move_(rig,groove(f,48,0)),2);clip(rig,'SauceDancer_Dance',25,lambda f:move_(rig,groove(f,24,1)),1);rest(rig);return root
LODS={'FireTornado_Mesh':(.30,.09),'SauceDancer_Mesh':(.33,.11)}
def build_fire_tornado(layout=True):
 for n,fn,p in(('01 Fire tornado',dancer,(0,0,0)),('02 Dancing hot sauce',sauce,(9,0,0))):
  collection(n);r=fn()
  if layout:r.location=p
