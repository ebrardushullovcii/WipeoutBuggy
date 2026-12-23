# The melon that flies (0.8 m), the splat it makes, and the eleven that roll away when he loses his basket. Real size: only melons_fall is drawn 1.1 times as big, like him
FLY=.40;N_=6
def rig(name,bones):
 a=bpy.data.armatures.new(name);o=bpy.data.objects.new(name,a);COL.objects.link(o);bpy.context.view_layer.objects.active=o;bpy.ops.object.mode_set(mode='EDIT')
 for n,h,p in bones:e=a.edit_bones.new(n);e.head=h;e.tail=V(h)+V((0,0,.2));e.parent=a.edit_bones[p] if p else None
 bpy.ops.object.mode_set(mode='OBJECT')
 for p in o.pose.bones:p.rotation_mode='QUATERNION'
 return o
def fly(d):
 # pivot in the middle, stalk along Z. It turns over while it flies
 b=B();k=1 if WHERE=='Dam' else 1/1.06;melon(b,(0,0,0),FLY*k,(0,0,0),d,det=-1 if d==0 else d);return b.make('melon_LOD%d'%d,None,sharp=60)
def wedge(b,i,d):
 # a sixth of a melon, standing on its end like in the whole one. Bone rind_n sits in the middle of its back
 n,l=((4,8),(2,6),(1,4))[d];w=tau/N_;a0=w*i-w/2;R=FLY*.97;H=FLY*1.0;reg='melonA'
 if WHERE=='Dam':R,H=FLY*1.04,FLY*.84
 P=lambda a,t:V((R*cos(t)*sin(a),-R*cos(t)*cos(a),H*sin(t)));ts=[-pi/2+pi*k/l for k in range(l+1)];ang=[a0+w*k/n for k in range(n+1)];g=[[b.vt(P(a,t)) for a in ang] if 0<k<l else [b.vt(P(0,t))]*(n+1) for k,t in enumerate(ts)]
 for k in range(l):
  for j in range(n):
   ids=[g[k][j],g[k][j+1],g[k+1][j+1],g[k+1][j]];uv=[((i+(j+x)/n)/N_,(k+y)/l) for x,y in((0,0),(1,0),(1,1),(0,1))];z=[q for q in range(4) if ids[q] not in ids[:q]];m=P((ang[j]+ang[j+1])/2,(ts[k]+ts[k+1])/2);quad(b,[ids[q] for q in z],reg,[uv[q] for q in z],m)
 # two wet sides. Dented a little towards the middle, nobody cuts that straight
 for e,a in((0,a0),(n,a0+w)):
  o=V((cos(a),sin(a),0))*(-1 if e==0 else 1);cols=(1,.80,0) if d<2 else (1,0);q=[[b.vt(P(a,t)*c+Z*H*sin(t)*(1-c) if c else V((0,0,H*sin(t)*.96)))  if 0<k<l else b.vt(P(a,t)) for c in cols] for k,t in enumerate(ts)]
  for k in range(l):
   for j in range(len(cols)-1):
    ids=[q[k][j],q[k][j+1],q[k+1][j+1],q[k+1][j]];uv=[(1-c,(k+y)/l) for c,y in((cols[j],0),(cols[j+1],0),(cols[j+1],1),(cols[j],1))]
    if k==0:ids,uv=ids[1:] if j else ids[1:],uv[1:]
    elif k==l-1:ids,uv=ids[:3],uv[:3]
    quad(b,ids,'flesh',uv,o)
SPLASH_R=1.18
def splash(b,d):
 # a flat star with drops. The edge is a little thicker, like something that is still wet
 L=((0,.60),(.30,.74),(.36,.90),(.50,1.03),(.64,.90),(.70,.74)) if d==0 else ((0,.62),(.34,.92),(.66,.92)) if d==1 else ((0,.68),(.5,1.0));m=(9,8,6)[d];n=m*len(L);rng=random.Random(5);out=[];D_=[]
 for i in range(m):
  k=.86+.28*rng.random();q=.10*(rng.random()-.5)
  for u,x in L:t=tau*(i+u+(q if u else 0))/m;out.append(SPLASH_R*(x if u==0 else .62+(x-.62)*k));D_.append(V((sin(t),-cos(t),0)))
 rows=[(.50,.018),(.93,.026),(1.0,.004)] if d<2 else [(1.0,.012)];c=b.vt((0,0,.016));g=[[b.vt(D_[i]*out[i]*(k if k>.6 else k*SPLASH_R*.62/out[i])+Z*z) for i in range(n)] for k,z in rows];uv=lambda i:(lambda p:(.5+p.x/(2.3*SPLASH_R),.5-p.y/(2.3*SPLASH_R)))(b.v[i] if isinstance(b.v[i],V) else V(b.v[i]))
 for i in range(n):
  j=(i+1)%n;quad(b,[c,g[0][i],g[0][j]],'splash',[uv(c),uv(g[0][i]),uv(g[0][j])],Z)
  for a,q in zip(g,g[1:]):I=[a[i],q[i],q[j],a[j]];quad(b,I,'splash',[uv(x) for x in I],Z)
 for i in range((7,4,0)[d]):
  a=tau*(i+.37)/7*(1 if d==0 else 7/4);r=SPLASH_R*(1.05+.16*rng.random());s=.055+.045*rng.random();b.on(T((r*sin(a),-r*cos(a),0),(0,0,0),(1,1.0,1)));m=(8,5)[d];c=b.vt((0,0,s*.35));g=[b.vt((s*sin(tau*q/m),s*cos(tau*q/m),.003)) for q in range(m)];[quad(b,[c,g[q],g[(q+1)%m]],'splash',[(.5,.5),(.45,.5),(.45,.55)],Z) for q in range(m)];b.M=b.stack.pop()
SPLAT_N=25
def splat_rig():return rig('MelonSplatRig',[('root',(0,0,0),None),('juice',(0,0,0),'root')]+[('rind_%d'%(i+1),(0,0,FLY),'root') for i in range(N_)])
def splat(d,arm):
 b=B();b.bone='juice';splash(b,d)
 for i in range(N_):
  b.bone='rind_%d'%(i+1);b.on(T((0,0,FLY)));wedge(b,i,d);b.M=b.stack.pop()
 return b.make('melon_splat_LOD%d'%d,None,rig=arm,sharp=40)
LAY=[(.62,8,96,18),(.80,-34,-84,-12),(.55,22,92,40),(.84,-6,-94,-26),(.60,-20,88,10),(.76,30,-90,24)]       # how far, how much it turns away, which cut side is up, twist
def d_splat(arm,f):
 # frame 1 is the whole melon as it touches the ground, frame 25 is flat and stays
 t=f-1;q=keys([(0,.16),(3,1.06),(6,.97),(9,1.0),(24,1.0)],t)
 M={'root':I4,'juice':Matrix.Diagonal((q,q,1,1))}
 for i in range(N_):
  r,dr,roll,tw=LAY[i];a=tau*i/N_;u=1-(1-min(1,t/13))**1.7;out=V((sin(a),-cos(a),0));spin=smoothstep(0,12,t);back=keys([(12,0),(15,9),(18,-5),(21,2),(24,0)],t);h=keys([(0,0),(13,0)],t)+4*(.42+.10*(i%3))*u*(1-u)
  # lying: its axis on the ground, one cut side turned up, resting on the rind
  # its own way: x along its axis, z out of the cut side between flat and leaning
  ax=(E3(0,0,degrees(a)+tw)@V((1,0,0)));mid=30 if i%2 else -30
  R1=Matrix.Rotation(a+radians(tw),3,'Z')@Matrix.Rotation(radians(90),3,'Y')@Matrix.Rotation(radians((62 if i%2 else -62)+back),3,'Z')@Matrix.Rotation(-a,3,'Z')
  Q=I3.to_quaternion().slerp(R1.to_quaternion(),spin).to_matrix()@Matrix.Rotation(sin(pi*spin)*.8,3,out.cross(Z));low=min((Q@p).z for p in WP[i]);c=out*(r*u)+Z*(h+(FLY if t==0 else lerp(FLY,-low,smoothstep(0,5,t))));c.z=max(c.z,-low+.004)
  M['rind_%d'%(i+1)]=Matrix.Translation(c)@Q.to_4x4()@Matrix.Translation((0,0,-FLY))
 for n,m in M.items():arm.pose.bones[n].matrix=m@arm.data.bones[n].matrix_local;upd()
WP=[]
def wedge_points():
 WP.clear()
 for i in range(N_):
  b=B();wedge(b,i,0);WP.append([V(p) for p in b.v])
# ---------------------------------------------------------------- the eleven
LAST=9                         # the melon he ends up sitting on: PILE[9], from the back of the pile
def fall_rig():return rig('MelonsFallRig',[('root',(0,0,0),None)]+[('melon_%d'%(i+1),V(PILE[i][0])+PACK,'root') for i in range(11)])
def fall(d,arm):
 b=B()
 for i,(c,r,rot,reg) in enumerate(PILE):b.bone='melon_%d'%(i+1);melon(b,V(c)+PACK,SEAT_R if i==LAST else r,rot,d,reg,0,i>6,det=d if d>1 or i>6 else d)
 return b.make('melons_fall_LOD%d'%d,None,rig=arm,sharp=60)
def simulate(arm,frames):
 """Rolls them out. Returns one matrix per melon and frame, in his space. The basket and he himself push them away"""
 rest=[V(c)+PACK for c,*_ in PILE];R=[SEAT_R if i==LAST else c[1] for i,c in enumerate(PILE)];G=9.81;SUB=24;dt=1/30/SUB;board=[];body=[]
 for f in range(1,frames+1):
  DAD['Dad_Down'][1](arm,f);upd();board.append(delta(arm,'board').copy());c=arm.pose.bones['pelvis'].head;body.append((c.x,c.y,.40,1.5))
 out=[[board[f]@Matrix.Translation(p) for p in rest] for f in range(SPILL)];P=[m.translation.copy() for m in out[-1]];Q=[m.to_quaternion() for m in out[-1]];rng=random.Random(11);v=[]
 for i,p in enumerate(P):
  w=(p-(board[SPILL-2]@rest[i]))*30;o=V((rest[i].x*2.6,(rest[i].y-PACK.y)*2.2,0));v.append(w*.55+o+V((rng.uniform(-.4,.4),rng.uniform(-.4,.4),.9 if i>6 else .3)))
 v[7]+=V((-1.9,-3.6,1.2));v[8]+=V((2.0,-3.4,1.4));v[10]+=V((.9,-4.4,2.2));v[1]+=V((1.3,-1.8,.6));v[2]+=V((-1.5,-1.6,.5))
 for f in range(SPILL,frames):
  t=f+1;bx,by,br,bh=body[f];B0,B1=[board[f]@V(q) for q in((0,.60,.86),(0,.85,1.30))];pull=smoothstep(26,40,t)
  for _ in range(SUB):
   for i in range(11):
    v[i].z-=G*dt;on=P[i].z<R[i]+.004
    if on:v[i].x*=1-1.15*dt;v[i].y*=1-1.15*dt
    if i==LAST:
     g=V((SEAT.x,SEAT.y,0))-V((P[i].x,P[i].y,0))
     if pull:v[i].x+=(g.x*26-v[i].x*8.5)*pull*dt;v[i].y+=(g.y*26-v[i].y*8.5)*pull*dt
    elif t>24:
     g=V((P[i].x-SEAT.x,P[i].y-SEAT.y+.15,0))
     if g.length<1.45:v[i]+=g.normalized()*5.0*dt
    v0=P[i].copy();P[i]+=v[i]*dt;mv=P[i]-v0
    if on and mv.length>1e-7:ax=Z.cross(mv);Q[i]=mathutils.Quaternion(ax.normalized(),mv.length/R[i])@Q[i] if ax.length>1e-9 else Q[i]
    else:Q[i]=mathutils.Quaternion(V((1,.3*(i%3-1),0)).normalized(),-dt*(2.0+i*.25))@Q[i]
    if P[i].z<R[i]:P[i].z=R[i];v[i].z=-.38*v[i].z if v[i].z<-.5 else 0
    # him
    if not(i==LAST and t>34):
     g=V((P[i].x-bx,P[i].y-by,0));m=br+R[i]-g.length
     if m>0 and P[i].z<bh+R[i]:
      g=g.normalized() if g.length>1e-4 else V((1,0,0));P[i]+=g*min(m,.9*dt*8);s=v[i].dot(g);v[i]+=g*max(0,-1.2*s)
    # his basket
    if t>13 and i!=LAST or t>13 and t<30:
     ab=B1-B0;k=max(0,min(1,(P[i]-B0).dot(ab)/ab.length_squared));g=P[i]-(B0+ab*k);m=.50+R[i]-g.length
     if m>0:g.z=max(g.z,.0) if P[i].z>R[i]+.02 else 0;g=g.normalized() if g.length>1e-4 else Y;P[i]+=g*min(m,dt*4);s=v[i].dot(g);v[i]+=g*max(0,-1.2*s)
   for i in range(11):
    for j in range(i):
     g=P[i]-P[j];m=R[i]+R[j]-g.length
     if m>0:
      g.normalize();wi,wj=(.08,.92) if i==LAST and t>30 else (.92,.08) if j==LAST and t>30 else (.5,.5);P[i]+=g*m*wi*.5;P[j]-=g*m*wj*.5;s=(v[i]-v[j]).dot(g)
      if s<0:v[i]-=g*s*1.2*wi;v[j]+=g*s*1.2*wj
  out.append([Matrix.Translation(P[i])@Q[i].to_matrix().to_4x4() for i in range(11)])
 return out
def squash(t):
 # what is left of the height of the last one while he sits on it
 return keys([(62,1),(67,.90),(70,.95),(74,.93),(BURST-2,.88)],t)
def d_fall(arm,f,way):
 for i in range(11):
  n='melon_%d'%(i+1);m=way[f-1][i];h=arm.data.bones[n].head_local;p=arm.pose.bones[n];k=1
  if i==LAST:
   q=squash(f-1);c=m.translation.copy();c.z=SEAT_R*q if f>60 else c.z;S_=Matrix.Diagonal((1/sqrt(q),1/sqrt(q),q)).to_4x4() if f<BURST else Matrix.Diagonal((.001,.001,.001,1));c.z=c.z if f<BURST else .02;m=Matrix.Translation(c)@S_@m.to_3x3().to_4x4()
  p.matrix_basis=arm.data.bones[n].matrix_local.inverted()@m@Matrix.Translation(-h)@arm.data.bones[n].matrix_local
