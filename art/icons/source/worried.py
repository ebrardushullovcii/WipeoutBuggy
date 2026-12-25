# The worried face of every driver, for when the car is nearly wrecked. Loaded by cast.py. Everything happens on copies in memory: the driver files stay as they are.
# mouth: centre in the 2048 px paint, size of the healed patch, half width and height of the new mouth. lip: line colour. teeth: none, or a gap position
FEAR={'nana-nitro':dict(m=(1022,610),heal=(240,132),size=(118,74),lip='8a3526',gap=.35,lift=.012,drops=((.86,.60,.15,-8),(.80,.44,.11,-14))),
 'captain-crumbs':dict(jaw=1,lift=.010,drops=((.80,.47,.14,-6),(.76,.30,.10,-12))),
 'big-tuna':dict(m=(1022,585),heal=(215,125),size=(112,70),lip='7a2a1c',gap=.3,lift=.012,wink='R',r=.064,drops=((.86,.40,.14,-8),(.80,.24,.10,-14))),
 'dj-coconut':dict(m=(1030,590),heal=(200,125),size=(110,74),lip='5e2118',lift=.012,wink='LR',r=.066,drops=((.83,.52,.14,-8),(.76,.23,.10,-14))),
 'pinchy':dict(up=190,m=(1020,470),heal=(215,190),size=(140,98),lip='7a120c',gap=.2,lift=.012,drops=((.735,.37,.13,-8),(.28,.42,.10,12))),
 'professor-puddle':dict(small=((.71,.62,.14,-8),(.25,.57,.10,12)),m=(1018,610),heal=(225,125),size=(108,68),lip='8a3526',gap=0,lift=.008,drops=((.92,.38,.13,-8),(.655,.29,.065,10))),
 'tina-torque':dict(small=((.84,.62,.15,-8),(.82,.36,.10,-10)),m=(1020,595),heal=(205,118),size=(108,70),lip='54190f',lift=.010,drops=((.87,.39,.14,-8),(.81,.245,.10,-14))),
 'sir-floats':dict(m=(1021,593),heal=(225,130),size=(116,72),lip='54190f',lift=.008,drops=((.85,.37,.13,-8),(.55,.36,.09,12)),small=((.735,.55,.15,-8),(.15,.44,.10,12))),
 'kevin-the-intern':dict(m=(1027,612),heal=(205,110),size=(108,70),lip='9a3f2c',lift=.012,drops=((.90,.48,.14,-8),(.52,.40,.09,12)),small=((.86,.62,.15,-8),(.14,.42,.10,12))),
 'lucky-lou':dict(small=((.90,.60,.15,-8),(.16,.36,.10,12)),m=(1025,612),heal=(220,128),size=(112,72),lip='7d1f14',gap=-.3,lift=.010,drops=((.90,.36,.14,-8),(.48,.27,.10,12))),
 'brrnard':dict(small=((.88,.6,.15,-8),(.1,.52,.1,12)),m=(1024,628),heal=(250,112),size=(120,60),lip='2f5f92',gap=.3,lift=.012,drops=((.80,.52,.14,-8),(.22,.44,.10,12))),
 'scaredy-crow':dict(small=((.84,.52,.15,-8),(.13,.38,.1,12)),m=(1024,625),heal=(270,95),size=(116,60),lip='5b2c1b',lift=.012,drops=((.80,.52,.14,-8),(.27,.42,.10,12))),
 'bella-forte':dict(small=((.77,.47,.13,-8),(.29,.36,.09,12)),m=(1024,640),heal=(200,118),size=(116,62),lip='c4123a',lift=.012,drops=((.76,.50,.14,-8),(.25,.40,.10,12))),
 'captain-jetlag':dict(small=((.8,.55,.15,-8),(.16,.33,.1,12)),m=(1060,640),heal=(190,100),size=(108,58),lip='a34a3a',lift=.010,drops=((.80,.48,.14,-8),(.17,.40,.10,12))),
 'auntie-gravity':dict(small=((.9,.52,.15,-8),(.17,.5,.1,12)),m=(1024,622),heal=(170,90),size=(96,56),lip='a81f7c',lift=.012,drops=((.80,.52,.14,-8),(.27,.36,.10,12)))}
def fear_mouth(im,c):
 # heal the smile, then an open, trembling frown: dark inside, tongue, a few upper teeth, thin lip line. Clear skin all around it
 import numpy as np
 w,h=im.size;k=w/2048;a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);old=a.copy();a=a.reshape(h,w,4)[::-1].copy();mx,my=c['m'];hx,hy=c['heal'];pad=190
 y0,y1,x0,x1=[int(q*k) for q in(max(0,my-hy-pad),min(766,my+hy+pad),mx-hx-pad,mx+hx+pad)];P=a[y0:y1,x0:x1,:3].copy();y,x=np.mgrid[y0:y1,x0:x1].astype(np.float32)/k
 e=1-np.sqrt(((x-mx)/hx)**2+((y-my)/hy)**2);hole=e>0
 # corners of the old smile that stick out of the patch: dark lines and teeth close by
 lum=P.max(2);bit=((lum<.36)|(P.min(2)>.80))&(abs(x-mx)<185)&(y>my-c.get('up',150))&(y<my+130);r_=int(9*k);soft=np.zeros(bit.shape,np.float32);z=np.pad(bit,r_).astype(np.float32)
 for dy in range(-r_,r_+1,2):
  for dx in range(-r_,r_+1,2):
   if dx*dx+dy*dy<=r_*r_:soft=np.maximum(soft,z[r_+dy:r_+dy+bit.shape[0],r_+dx:r_+dx+bit.shape[1]])
 hole=hole|(soft>0)
 # diffuse the surrounding skin inwards on a small copy
 s=4;q=P[::s,::s].copy();H=hole[::s,::s];q[H]=P[~hole].reshape(-1,3).mean(0)
 for _ in range(900):
  z=np.pad(q,((1,1),(1,1),(0,0)),'edge');z=(z[:-2,1:-1]+z[2:,1:-1]+z[1:-1,:-2]+z[1:-1,2:])/4;q[H]=z[H]
 yi=np.clip((y*k-y0)/s,0,q.shape[0]-1.001);xi=np.clip((x*k-x0)/s,0,q.shape[1]-1.001);i,j=yi.astype(int),xi.astype(int);f,g=(yi-i)[...,None],(xi-j)[...,None]
 F=(q[i,j]*(1-g)+q[i,j+1]*g)*(1-f)+(q[i+1,j]*(1-g)+q[i+1,j+1]*g)*f;t=np.maximum(np.clip(e*14,0,1),soft)[...,None];P=P*(1-t)+F*t
 W,T=c['size'];u=(x-mx)/W;b=np.sqrt(np.clip(1-u*u,0,1));ins=abs(u)<1
 top=my+34-(T+34)*b**.8+5*np.sin(u*9+.6)*b;low=my+34+T*.42*b**.7-7*np.cos(u*9.5+.5)*b-4*(1-u*u)
 low=np.maximum(low,top+6*b);cov=lambda d:np.clip(d*k+.5,0,1)[...,None];put=lambda P,col,m:P*(1-m)+np.array([int(col[n:n+2],16)/255 for n in(0,2,4)],np.float32)*m
 d=np.where(ins,np.minimum(y-top,low-y),-9);P=put(P,c['lip'],cov(np.where(ins,np.minimum(y-top+8*b**.5,low+10*b**.5-y),-9)));P=put(P,'431424',cov(d))
 P=put(P,'ff6d72',cov(np.minimum(d-6,1*(46-np.hypot((x-mx)/1.35,y-(my+34+T*.42+14))))))
 if 'gap' in c or 1:
  teeth=np.minimum(np.minimum(d-8,top+8+20*np.sqrt(np.clip(1-(u/.62)**2,0,1))-y),(.60-abs(u))*W);P=put(P,'fff8e4',cov(teeth))
  if 'gap' in c:P=put(P,'431424',cov(np.minimum(np.minimum(d-8,top+34-y),9-abs(x-mx-c['gap']*W))))
 a[y0:y1,x0:x1,:3]=np.clip(P,0,1);im.pixels.foreach_set(a[::-1].ravel());im.update();return old
def worry(n,M,v):
 c=FEAR[base(n)];c=dict(c,drops=c['small']) if n!=base(n) else c;n=base(n);im=next(i for i in bpy.data.images if ('Paint' in i.name or i.name==n+'_paint') and i.users and not i.name.startswith('Arsenal') and any(i==t.image for o in M for m in o.data.materials for t in m.node_tree.nodes if t.type=='TEX_IMAGE'))
 old=fear_mouth(im,c) if 'm' in c else None;dg=bpy.context.evaluated_depsgraph_get();new=[]
 for o in M:
  me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);q=bpy.data.objects.new('worried',me);bpy.context.scene.collection.objects.link(q);q.matrix_world=o.matrix_world;o.hide_render=True;new.append(q)
  names=[g.name for g in o.vertex_groups];G={}
  for w in me.vertices:
   for g in w.groups:
    if g.weight>.5:G.setdefault(names[g.group],[]).append(w.index)
  B_={s:G.get('brow.'+s,[]) for s in 'LR'}
  if not B_['L']:
   # Nana's brows have no bones: find them by their paint
   f_=ART+'/drivers/'+n+'/source/regions.json'
   if not os.path.exists(f_):break   # no brows at all: Captain Jetlag sleeps behind a mask
   R_=json.load(open(f_));R_=R_[0] if isinstance(R_,list) else R_;x,y,w,h=R_['brow'];uv=me.uv_layers.active.data;I=set()
   for p in me.polygons:
    U=[uv[l].uv for l in p.loop_indices]
    if all(x-.002<=t.x<=x+w+.002 and y-.002<=t.y<=y+h+.002 for t in U):I|=set(p.vertices)
   hd=[me.vertices[i].co.x for i in I];mid=(min(hd)+max(hd))/2;B_={'L':[i for i in I if me.vertices[i].co.x>mid],'R':[i for i in I if me.vertices[i].co.x<=mid]}
  hx=sum(sum(me.vertices[i].co.x for i in B_[s])/len(B_[s]) for s in 'LR')/2
  for s in 'LR':
   # turn each brow until its inner end is up, and lift it
   I=B_[s];C=sum((me.vertices[i].co for i in I),V((0,0,0)))/len(I);D=[me.vertices[i].co-C for i in I];xx,zz,xz=sum(d.x*d.x for d in D),sum(d.z*d.z for d in D),sum(d.x*d.z for d in D);ang=.5*atan2(2*xz,xx-zz)
   side=1 if C.x>hx else -1;want=-side*radians(c.get('tilt',24));R3=Matrix.Rotation(-(want-ang),3,'Y')
   for i,d in zip(I,D):me.vertices[i].co=C+R3@d+V((0,-.006,c['lift']))
  if c.get('jaw') and 'jaw' in G:
   b=next(a for a in obs if a.type=='ARMATURE').pose.bones['jaw'];h=o.matrix_world.inverted()@next(a for a in obs if a.type=='ARMATURE').matrix_world@b.head;R3=Matrix.Rotation(radians(16),3,'X')
   for i in G['jaw']:me.vertices[i].co=h+R3@(me.vertices[i].co-h)
  for s in c.get('wink',''):
   # shut eyes open wide: a new eyeball where the lid was
   I=G.get('eye.'+s,[]);co=[me.vertices[i].co for i in I]
   if not co:continue
   C=V([(min(p[k] for p in co)+max(p[k] for p in co))/2 for k in range(3)]);C.y=min(p.y for p in co);print('EYE',n,s,[round(a,3) for a in C],round(max(p.x for p in co)-min(p.x for p in co),3),round(max(p.z for p in co)-min(p.z for p in co),3))
   r=c.get('r',.078);b=B();b.ball(C+V((0,.035,.012)),(r,.055,r*1.12),'white',22,14);b.eye(C+V((0,-.012,.010)),(r*.62,r*.66),(0,-1,.03),look=(0,.05),rim=None,flat=.32);e=b.make('eye',col=bpy.context.scene.collection);e.matrix_world=o.matrix_world;new.append(e)
 b=B()
 prof=[(0,1.05),(.05,.92),(.13,.68),(.25,.38),(.36,.08),(.40,-.16),(.36,-.38),(.24,-.54),(.10,-.61),(0,-.62)];b.lathe(prof[::-1],'aqua',24);b.tube([(-.17,-.33,.12),(-.21,-.33,-.08),(-.16,-.33,-.26)],[.02,.055,.02],'white',8,sm=3);dm=b.make('drop',col=bpy.context.scene.collection);dm.hide_render=True;new.append(dm)
 def pre(cam):
  near=min((cam.matrix_world.inverted()@(q.matrix_world@V(k))).z*-1 for q in new[:-1] for k in q.bound_box)*.97;f=near*36/85
  for fx,fy,sz,rot in c['drops']:
   d=bpy.data.objects.new('drop',dm.data);bpy.context.scene.collection.objects.link(d);new.append(d);d.matrix_world=cam.matrix_world@Matrix.Translation(((fx-.5)*f,(fy-.5)*f,-near))@Matrix.Rotation(radians(rot),4,'Z')@Matrix.Rotation(radians(-90),4,'X')@Matrix.Scale(sz*f*.62,4)
 def post():
  for q in new:bpy.data.objects.remove(q,do_unlink=True)
  for o in M:o.hide_render=False
  if old is not None:im.pixels.foreach_set(old);im.update()
 return pre,post
