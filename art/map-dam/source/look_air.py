# Trees, far hills, sky, light and cameras. Runs inside look.py.
# Plants are first placed as stand-ins (Name_00_LOD0). At the end the finished meshes from art/plants-dam take their place.
def tree(name,crown,seed,kind):
 r=ran.Random(seed);b=Batch()
 if kind=='fir':
  b.pole((0,0,-.5),(0,0,2.4),.42,'7a4a33',.34,8);n=5
  for i in range(n):
   z=1.6+i*1.75;R=3.1*(1-i/n)**.8+.35;m=11;c=hexmix('1f6f52','3f9a63',i/n);rows=[[V((R*q*(1+.13*(j%2))*cos(tau*j/m+i),R*q*(1+.13*(j%2))*sin(tau*j/m+i),z+w)) for j in range(m)] for q,w in ((1,0),(.62,.95),(.08,2.7))];b.rows(rows,[rgb('f3d071')*.12+c*(.85+.3*k/2) for k in range(3) for j in range(m)],False,True);b.add(rows[0],[tuple(range(m))[::-1]],rgb('17503f'))
 else:
  birch=kind=='birch';t=4.6 if birch else 3.2;b.pole((0,0,-.5),(.25,0,t+1.5),.28 if birch else .5,'fbf6ea' if birch else '8a5638',.16 if birch else .3,8)
  if birch:
   for i in range(6):b.box((.05+.03*i,-.24,.6+i*.68),(.3,.12,.1),'3a3f44',0,.02)
  else:
   for a_ in (0.5,2.6,4.6):b.pole((.1,0,t-.6),(1.6*cos(a_),1.6*sin(a_),t+1.2),.24,'8a5638',.12,6)
  blobs=[(0,0,1.,1.55),(.75,.3,-.2,1.2),(-.7,.45,.2,1.25),(.1,-.8,.1,1.2),(.2,.1,2.5,1.2),(-.25,-.1,3.6,.8)] if birch else [(0,0,1.9,2.5),(2.,.4,.6,1.8),(-1.8,.9,.7,1.9),(.3,-2.,.5,1.8),(-.6,2.1,.5,1.6),(1.1,1.3,2.5,1.6),(-1.1,-1.1,2.4,1.7),(.2,.1,3.7,1.5)]
  for i,(x_,y_,z_,q) in enumerate(blobs):
   n,m=11,8;cc=V((.25+x_,y_,t+z_+.6));c1=rgb(crown[i%len(crown)]);rows=[];cs=[]
   for k,l in enumerate(np.linspace(-1.45,1.45,m)):
    row=[]
    for j in range(n):
     w=q*(1+.13*sin(3*tau*j/n+k*1.7+i)*cos(l)+r.uniform(-.07,.07));p_=V((w*cos(tau*(j+.5*(k%2))/n)*cos(l),w*sin(tau*(j+.5*(k%2))/n)*cos(l),w*.86*sin(l)));row.append(cc+p_);cs.append(c1*(.74+.34*k/(m-1)+r.uniform(-.09,.09)))
    rows.append(row)
   b.rows(rows,cs,True,True,True)
 b.save(name,cloth);return name
red=[tree('MapleRed_%02d_LOD0'%i,['e23b2a','f0602a','c92f2f','f58a32'],i,'maple') for i in range(3)];gold=[tree('MapleGold_%02d_LOD0'%i,['f8bc33','f5a226','ffd65a','ef8a2a'],i+9,'maple') for i in range(3)];birch=[tree('Birch_%02d_LOD0'%i,['ffd44a','f8bc33','ffe37a'],i+20,'birch') for i in range(3)];fir=[tree('Fir_%02d_LOD0'%i,[],i+30,'fir') for i in range(2)]
mixd=red*3+gold*3+birch*3+fir*2
for kind,x,y,z,sc,t in plan['trees']:                                  # the solid trees, exactly where the driving test has their trunks
 n_=rng.choice([m for m in red+gold+birch+fir if m.startswith(kind)]);put(n_,deco,(x,y,z),t,sc)['solid']=0
# golden tufts, thickest near the cameras
for i in range(3):
 q=Batch()
 for j in range(15):a=rng.uniform(0,tau);r=rng.uniform(0,.5);h_=rng.uniform(.35,.85);x,y=r*cos(a),r*sin(a);q.add([V((x-.05,y,0)),V((x+.05,y,0)),V((x+rng.gauss(0,.2),y+rng.gauss(0,.2),h_))],[(0,1,2)],rng.choice(['ffdf7a','e8b84a','cfc05a','f08a3a','8fb24a']))
 q.save('Tuft_%02d_LOD0'%i,cloth)
scatter(['Tuft_%02d_LOD0'%i for i in range(3)],spots(3600,lambda x,y,z:20.9<z<36 and not -72<hypot(x,y-260)-460<66,(-386,386,-330,338),7.5),.8,1.7)
# red bushes: colour you can drive through. In drifts on the meadows, thick at the feet of the groves
for i in range(3):
 q=Batch()
 for j in range(6):a=tau*j/6+rng.uniform(-.3,.3);w_=.55 if j else 0;q.ball((w_*cos(a),w_*sin(a),.42+.1*(j%2)),(rng.uniform(.5,.72),rng.uniform(.48,.7),rng.uniform(.42,.62)),rgb(rng.choice([['e23b2a','c92f2f'],['f0602a','e23b2a'],['f58a32','f5a226']][i]))*rng.uniform(.85,1.12),9,5)
 q.save('Bush_%02d_LOD0'%i,cloth)
drifts=spots(46,lambda x,y,z:21<z<33 and steep(x,y)<.4 and not -70<hypot(x,y-260)-460<64,(-378,378,-322,330),11)
for x,y in drifts+[(t[1],t[2]) for t in plan['trees'][:15]]:
 for j in range(rng.randint(3,7)):
  u,v=x+rng.gauss(0,3.4),y+rng.gauss(0,3.4)
  if abs(u)<388 and -332<v<340 and free(u,v,9) and ht(u,v)>20.6:put('Bush_%02d_LOD0'%rng.randrange(3),deco,(u,v,ht(u,v)-.05),rng.uniform(0,tau),rng.uniform(.75,1.5))['solid']=0
# ferns and moss cushions in the shade, at the feet of the trees and beside wet stones
for i in range(3):
 q=Batch()
 for j in range(9):
  a=tau*j/9+rng.uniform(-.2,.2);l=rng.uniform(.62,.82);c=['cd6a35','8fa83f','e09a3a'][(i+j)%3]
  q.rows([[V((l*t*cos(a)-w*wd*sin(a),l*t*sin(a)+w*wd*cos(a),.05+.85*sin(pi*min(1,t*.78+.05))*(.8+.1*(j%3))-(.05 if w else 0))) for w in (-1,0,1)] for t,wd in ((0,.03),(.25,.15),(.5,.17),(.75,.11),(1,.01))],c,False)
 q.save('Fern_%02d_LOD0'%i,cloth)
 q=Batch()
 for j in range(5):q.ball((rng.gauss(0,.24),rng.gauss(0,.24),.02),(rng.uniform(.22,.4),rng.uniform(.2,.36),rng.uniform(.14,.27)),['4f9a3f','6fae4a','86b84a'][(i+j)%3],8,4)
 q.save('Moss_%02d_LOD0'%i,cloth)
feet=[(t[1],t[2]) for t in plan['trees']]
for x,y in feet:
 for n_,k_,d_ in (('Fern',2,2.6),('Moss',2,1.5)):
  for j in range(k_):
   a=rng.uniform(0,tau);u,v=x+d_*rng.uniform(.5,1.2)*cos(a),y+d_*rng.uniform(.5,1.2)*sin(a)
   if free(u,v,8):put('%s_%02d_LOD0'%(n_,rng.randrange(3)),deco,(u,v,ht(u,v)),rng.uniform(0,tau),rng.uniform(.8,1.3))['solid']=0
# ---- far land: autumn woods that climb into blue mountains with the first snow
b=Batch();n=380;ra=[(0,0),(26,.0),(80,.05),(150,.13),(230,.24),(320,.36),(410,.52),(500,.70),(580,.88),(650,1.),(740,.8),(840,.4)];nr=len(ra);r_=np.random.default_rng(5);ph=r_.uniform(0,tau,12)
for i in range(n):
 t=radians(172)+i*radians(196)/(n-1);c_,s_=cos(t),sin(t);k=min((X1 if c_>0 else -X0)/max(1e-6,abs(c_)),(Y1 if s_>0 else -Y0)/max(1e-6,abs(s_)))
 w_=min(1,i/60,(n-1-i)/60);w_=w_*w_*(3-2*w_)                                 # both ends run out into flat land instead of being cut off
 ridge=100+38*sin(4*t+ph[0])+30*sin(9*t+ph[1])+22*abs(sin(13*t+ph[2]))+16*sin(27*t+ph[3]);ridge*=w_
 for j,(d_,f) in enumerate(ra):
  x,y=c_*(k+d_),s_*(k+d_);e=ht(x,y)-.3;rib=1+(.16*sin(31*t+ph[4]+j*.5)+.09*sin(67*t+ph[5]+j*.9))*(1 if j>3 else .3);z=e if j==0 else e*(1-min(1,d_/170))+21*min(1,d_/170)+ridge*f*rib+(r_.uniform(-3,3)*w_ if j>4 else 0);b.v.append(V((x,y,z)))
  snow=122+10*sin(i*.37)+7*sin(i*.9);q=.5+.5*sin(i*.21+j)
  c=hexmix('e0bb52','d9793a',q) if z<44 else hexmix('d98a45','8fa05a',min(1,(z-44)/40)) if z<84 else hexmix('7f9fb4','9dbccd',min(1,(z-84)/40));c=rgb('f7fbff') if z>snow else c;b.c.append(c)
b.f=[(i*nr+j,i*nr+j+1,(i+1)*nr+j+1,(i+1)*nr+j) for i in range(n-1) for j in range(nr-1)];b.sm=[True]*len(b.f);look('Far mountains',b,shader('Far mountains',0,.95),far)
b=Batch('up');gx2=np.linspace(-1000,1000,80);gy2=np.linspace(Y1,Y1+420,18);b.v=[V((x,y,(ht(x,Y1)-.35)*(1-min(1,(y-Y1)/60))+(2.6+1.6*sin(x*.03)*sin(y*.05) if abs(x)<330 else 19.)*min(1,(y-Y1)/60))) for y in gy2 for x in gx2];b.c=[hexmix('2f8a80','3d6478',.5+.5*sin(p_.x*.02+p_.y*.03)) if p_.z<16 else rgb('d6b04a') for p_ in b.v];b.f=[(j*80+i,j*80+i+1,j*80+81+i,j*80+80+i) for j in range(17) for i in range(79)];b.sm=[True]*len(b.f);look('Far lake floor',b,shader('Far lake floor',0,.8),far)      # the floor under the king's wave
def far_h(x,y):
 best=dg.scene.ray_cast(dg,V((x,y,600)),V((0,0,-1)));return best[1].z if best[0] else 20
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
for i in range(1500):
 t=radians(rng.uniform(175,365));d_=8+300*rng.random()**1.5;c_,s_=cos(t),sin(t);k=min((X1 if c_>0 else -X0)/max(1e-6,abs(c_)),(Y1 if s_>0 else -Y0)/max(1e-6,abs(s_)));x,y=c_*(k+d_),s_*(k+d_);z=far_h(x,y)
 if z<105:put(rng.choice(mixd+fir*4 if z>50 else mixd),far,(x,y,z-.2),rng.uniform(0,tau),rng.uniform(1.,1.7)*(1+d_/500))
# ---- the finished plants from art/plants-dam take the place of the stand-ins, by name. SHAPES=1 keeps the stand-ins
if not os.getenv('SHAPES'):
 old={m.name:m for m in data.meshes if m.name.endswith('_LOD0')}
 for m in old.values():m.name='old '+m.name
 for family in sorted({n.split('_')[0] for n in old}):
  with data.libraries.load(str(Path('../plants-dam/%s.blend'%family).resolve())) as (a,b):b.meshes=[n for n in a.meshes if n in old]
 for n,m in old.items():
  q=data.meshes.get(n);assert q,n+' is missing in art/plants-dam';m.user_remap(q);data.meshes.remove(m)
 print('PLANTS swapped:',len(old))
# ---- clouds, sun, sky: warm light, blue shade, clear air
puff=shader('Trade clouds',0,.8,.5)
for i in range(16):
 q=Batch();r=ran.Random(i)
 for j in range(6):q.ball((j*13-33+r.uniform(-4,4),r.uniform(-8,8),r.uniform(0,5)),(r.uniform(13,21),r.uniform(10,15),r.uniform(6,11)*(1-.12*abs(j-2.5))),'ffffff' if j%2 else 'fff3e2',12,6)
 t=radians(150+i*15.5);look('Cumulus %d'%i,q,puff,far,(1250*cos(t),1250*sin(t),r.uniform(210,420)),t+pi/2).scale=(1.6,)*3
sun=data.objects['Sun'];sun.data.energy=5.2;sun.data.angle=.02;sun.data.color=(1,.86,.62);sun.rotation_euler=V((-.70,.30,.52)).to_track_quat('Z','Y').to_euler()
w=s.world;nt=w.node_tree
for n_ in nt.nodes:
 if n_.type=='VALTORGB':n_.color_ramp.elements[0].color=(1.,.86,.66,1);n_.color_ramp.elements[1].position=.36;n_.color_ramp.elements[1].color=(.10,.40,.88,1);mid=n_.color_ramp.elements.new(.11);mid.color=(.55,.80,.98,1)
nt.nodes['Background'].inputs[1].default_value=1.
for o in data.objects:
 if o.name.startswith('Ultimate wave'):
  o.hide_render=o.name!='Ultimate wave 1';me=o.data;k=len(me.vertices);co=np.empty(k*3,'f');me.vertices.foreach_get('co',co);zz=co[2::3];zz=np.clip(zz/zz.max(),0,1);a=np.empty(k*4,'f');me.color_attributes['Dye'].data.foreach_get('color',a);a=a.reshape(-1,4);white=a[:,:3].min(1)>.7;jade=rgb('08777f')*(1-zz[:,None])+rgb('3fe0bd')*zz[:,None];lum=a[:,1:2]/np.maximum(.05,(rgb('0b5f9e')*(1-zz[:,None])+rgb('35d0d8')*zz[:,None])[:,1:2]);a[:,:3]=np.where(white[:,None],a[:,:3],np.clip(jade*lum,0,1));me.color_attributes['Dye'].data.foreach_set('color',a.ravel())
def shot(name,eye,to,lens,car=None):
 c=data.cameras.new(name);c.lens=lens;c.clip_end=5000;o=data.objects.new(name,c);cams.objects.link(o);o.location=eye;o.rotation_euler=(V(to)-V(eye)).to_track_quat('-Z','Y').to_euler();o['corner']=1
def seat(name,x,y,deg,up,lens=22.2):
 q=radians(deg);a_,b_=x-6.6*cos(q),y-6.6*sin(q);shot(name,(a_,b_,max(ht(x,y)+2.9,ht(a_,b_)+1.6)),(x+9*cos(q),y+9*sin(q),ht(x,y)+up),lens);data.objects[name]['car']=[x,y,q]
shot('look-01-town-and-dam',(-110,190,27.5),(-72,-60,33),33);seat('look-02-square',-34,113,72,3.);seat('look-03-street',-70,110,4,2.3);seat('look-04-boat-jump',-66,122,0,1.2)
seat('look-05-arrival',-186,-244,68,8.5);shot('look-06-guard-house',P(3,-3,48.6),P(15.5,17,47.6),26);seat('look-07-crest',*[float(v) for v in plan['crest'][1080][:2]],16,2.6)
seat('look-08-lake-bed',76,186,30,1.6);seat('look-09-plughole',213,244,196,-.6);seat('look-10-ferry',-150,222,118,2.6);seat('look-11-kings-road',66,236,116,5.4);seat('look-12-back',10,-300,96,8.)
for n_,q_,back,side,up,lens in (('look-13-boat-house',0,-30,-15,4.5,26),('look-14-fish-ladder',1,-32,14,4.5,26),('look-15-gift-shop',2,-21,-7,3.,28),('look-16-lake-gauge',3,-34,10,4.,24)):      # the landmarks, seen from in front of them
 _,x_,y_,z_,t_=plan['landmarks'][q_];c_,s_=cos(radians(t_)),sin(radians(t_));u,v=x_+side*c_-back*s_,y_+side*s_+back*c_;shot(n_,(u,v,max(ht(u,v)+3.2,z_+up)),(x_,y_,z_+(9.5 if q_==3 else 3.2)),lens)
shot('look-overview',(-330,-600,330),(0,-10,0),30);shot('look-finale',(150,-60,75),(10,300,34),30)
for n_,k in {'look-02':4,'look-07':1,'look-08':3,'look-09':4,'look-10':4,'look-11':5,'look-12':1,'look-13':1,'look-14':2,'look-15':1,'look-16':4,'look-overview':1,'look-finale':5}.items():
 for o in cams.objects:
  if o.name.startswith(n_):o['stage']=k
s.view_settings.look='AgX - Punchy';s.view_settings.exposure=1.
