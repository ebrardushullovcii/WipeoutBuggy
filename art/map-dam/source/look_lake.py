# The lake bed: wrecks, the Plughole and its plug, lost things, signs, shrines and landings. Runs inside look.py.
# Things called "Drum • ..." stand on their own foot and fly away when the car hits them, as on the coast.
def thing(name,b,x,y,ang=0.,mat=None,dz=0.):return look('Drum • '+name,b,mat or enamel,deco,(x,y,ht(x,y)+dz),ang)
def again(o,x,y,ang,k=1.):
 q=data.objects.new(o.name,o.data);deco.objects.link(q);q.location=(x,y,ht(x,y));q.rotation_euler.z=ang;q.scale=(k,)*3;q['solid']=0;return q
# ================================================================ six ferries. The company was very sure of itself
ferry_names=['UNSINKABLE','UNSINKABLE 2','UNSINKABLE 3','OK, SINKABLE','STILL DRY','ASK KELVIN'];spec=__import__('importlib.util').util.spec_from_file_location('parts',str(Path('source/parts.py').resolve()));parts=__import__('importlib.util').util.module_from_spec(spec);spec.loader.exec_module(parts)
for num,(x,y,z,a,b_) in enumerate(plan['barges']):
 b=Batch('keep');u_=np.array([-a,-b_,1.]);u_/=np.linalg.norm(u_);M_=Matrix(parts.matrix(.3*x,tuple(u_)).tolist());O=lambda p:V((x,y,z))+M_@V(p);up=lambda x_:4.+.5*(abs(x_)/15)**4;hull=['d9482f','2f8fb0','f0a02a','3f9a63','8a5ab0','e2562f'][num];n_=N(300+num,2.1)
 def side(k,X,q,h=.07):return O((X*(1+q*11/15),k*(6+10*q+h*.45),up(X)*(1-q)-q+h*.9))
 def paint_(q,X,k):
  c=rgb('fff1d8') if q<.12 else rgb(hull) if q<.62 else rgb('24404f');r=max(0,n_(X*1.3+q*7+k*31)-.62)*2.2;c=c*(1-min(.8,r))+rgb('a8552f')*min(.8,r);g_=max(0,q-.45)*1.3*n_(X*2+k*9);return c*(1-min(.7,g_))+rgb('4f9a6a')*min(.7,g_)
 for k in (-1,1):
  for i in range(20):
   for j in range(8):
    X0_,X1_=-15+i*1.5+.03,-15+(i+1)*1.5-.03;q0,q1=j/8+.004,(j+1)/8-.004;q_=[side(k,X0_,q0),side(k,X1_,q0),side(k,X1_,q1),side(k,X0_,q1)];b.add(q_ if k<0 else q_[::-1],[(3,2,1,0)],paint_((q0+q1)/2,(X0_+X1_)/2,k))
  words(b,ferry_names[num],lambda u,w:side(k,-k*u*1.02,.52-w/11.2,.12),2.5,'fffaf0',1.2,worn=.1)
  for i in range(6):                                                    # portholes
   xw=-11.2+i*4.5
   if abs(xw)<9.5:continue
   for r,c,h in ((.8,'ffc93a',.16),(.55,'2c5468',.2)):q_=[side(k,xw+r*cos(tau*j/12)*.75,.34+r*sin(tau*j/12)/11.2,h) for j in range(12)];b.add(q_ if k>0 else q_[::-1],[tuple(range(12))],c)
 for k in (-1,1):                                                        # bow and stern ramps with worn arrows
  for i in range(8):
   q0,q1=i/8+.004,(i+1)/8-.004;E_=lambda q,w,h=.07:O((k*(15+11*q+h*.45),w*(6+10*q),4.5*(1-q)-q+h*.9));q_=[E_(q0,-1),E_(q0,1),E_(q1,1),E_(q1,-1)];c=rgb('ffc93a') if i%2 else rgb('24404f') if i<2 else rgb('2f8f8a');b.add(q_ if k<0 else q_[::-1],[(0,1,2,3)],c*(.85+.25*n_(i*3+k)))
 for i in range(44):                                                     # deck planks
  X0_=-14.95+i*.68
  for w0,w1 in ((-5.95,-2.02),(-1.98,1.98),(2.02,5.95)):b.add([O((X0_,w0,up(X0_)+.06)),O((X0_+.62,w0,up(X0_+.62)+.06)),O((X0_+.62,w1,up(X0_+.62)+.06)),O((X0_,w1,up(X0_)+.06))],[(0,1,2,3)],hexmix(['d9b078','c99f6d','b98f63'][(i+int(w0))%3],'6fae7a',max(0,n_(i*1.7+w0)-.6)*1.6))
 for xw in (-9,-3,3,9):
  for f_ in (-1,1):b.add([O((xw+dx,dy*f_,up(xw)+.09)) for dx,dy in ((-.7,1.9),(0,1.9),(1.3,0),(.6,0))][::f_],[(0,1,2,3)],'ff7a2f')
 look('Ferry wreck %d • painted'%(num+1),b,enamel,deco)
 for i in range(3):a_=rng.uniform(0,tau);xx_,yy_=x+30*cos(a_),y+24*sin(a_)
# ================================================================ the Plughole: a tiled bath drain for giants, and its plug
px,py,pr,ph,pf_=plan['plug'];b=Batch('up');c_=Batch()
def rim(r,a_,h):xx_,yy_=px+r*cos(a_),py+r*sin(a_);return V((xx_,yy_,ht(xx_,yy_)+h))
rs=[4.6]+[7+i*2.2 for i in range(8)]+[24.2,25.4,27,28.6,30.2]
for j,(r0,r1) in enumerate(zip(rs,rs[1:])):
 n=56
 for i in range(n):
  a0,a1=tau*(i+.03)/n,tau*(i+.97)/n;c=rgb('ff5aa8')*(.9+.2*tone(i*3)) if r0>=25.4 and r0<28.6 else rgb('fff1d8') if r0>=24.2 else hexmix('dff2ee','9fd6d6',((i//2+j)%2)*.8)*(1-.35*max(0,stain(i*2.2+j*5)-.55));k=.10;b.add([rim(r0+.05,a0,k),rim(r0+.05,a1,k),rim((r0+r1)/2,a1,k),rim(r1-.05,a1,k),rim(r1-.05,a0,k),rim((r0+r1)/2,a0,k)],[(0,1,2,5),(5,2,3,4)],c)
for i in range(6):a_=tau*i/6;c_.pole((px+4.4*cos(a_),py+4.4*sin(a_),pf_+.25),(px+.6*cos(a_),py+.6*sin(a_),pf_+.35),.28,'9fb7c0',n=8)      # the cross in the drain
c_.pole((px,py,pf_+.1),(px,py,pf_+.6),.8,'c9d6d6',n=14)
look('Plughole • tiles',b,concrete,deco);look('Plughole • drain float',c_,enamel,deco)
gx_,gy_,gz_=plan['bigplug'];b=Batch('up');c_=Batch();pf2=[(5.6,.02),(4.65,.45),(3.95,1.),(3.4,1.46),(2.6,1.52),(0.,1.56)]
for i in range(36):
 for j,((r,z),(q,h)) in enumerate(zip(pf2,pf2[1:])):
  a0,a1=tau*i/36,tau*(i+1)/36;v_=[V((gx_+r*cos(t),gy_+r*sin(t),gz_+z)) for t in (a0,a1)]+[V((gx_+q*cos(t),gy_+q*sin(t),gz_+h)) for t in ((a1,a0) if q else (a0,))];b.add(v_,[tuple(range(len(v_)))],['ff4fa0','ff6fb4','ff4fa0','ff86c2','ff6fb4'][j])
words(b,'DO NOT REMOVE',lambda u,w:V((gx_+u,gy_+w-1.2,gz_+1.62)),.55,'fff6e0',1.25);words(b,'K.',lambda u,w:V((gx_+u,gy_+w-2.3,gz_+1.62)),.7,'fff6e0',1.25)
look('Giant plug • painted',b,enamel,deco)
T0,T1=V((gx_+4.6,gy_-1.,0)),V((px-27.5,py+7,0));L=(T1-T0).length;n=int(L/1.25)      # big chain up to the rim
c2=Batch()
for i in range(n):
 t=i/n;p0=T0.lerp(T1,t);d_=(T1-T0).normalized();q0=V((p0.x,p0.y+1.8*sin(t*9),0));q0.z=ht(q0.x,q0.y)+.28;s_=V((-d_.y,d_.x,0));w_=(s_*.36) if i%2 else V((0,0,.30));pts=[q0+d_*(.72*cos(tau*k/10))+w_*sin(tau*k/10) for k in range(10)]
 for k in range(10):c2.pole(pts[k],pts[(k+1)%10],.12,'c9d6d6' if i%7 else 'a8552f',n=5)
look('Plug chain • float',c2,enamel,deco)
# ================================================================ lost things, one model each, with their foot at the origin
def bx(b,p,d,c,r=0,v=.04):b.box(V(p),d,c,r,v)
def lost_tv():
 b=Batch();bx(b,(0,0,.62),(1.3,.8,1.),'c98a52');bx(b,(-.12,-.41,.66),(.86,.06,.72),'24404f');bx(b,(-.12,-.45,.66),(.74,.05,.6),'7fe0d0');fish(b,V((-.12,-.52,.66)),0,.42,'ff8a3d')
 for z in (.86,.62):b.ball((.46,-.43,z),.08,'ffd35a',8,4)
 for f in (-1,1):b.pole((f*.4,.1,0),(f*.35,.1,.14),.05,'24404f');b.pole((0,.1,1.12),(f*.42,.1,1.75),.025,'c9d6d6',n=5)
 return b
def lost_phone():
 b=Batch();b.rows([[V((r*cos(tau*i/16)*1.15,r*sin(tau*i/16),z)) for i in range(16)] for r,z in ((.55,0),(.5,.2),(.3,.42),(.02,.46))],'e2562f',True,True);b.pole((0,-.42,.2),(0,-.47,.3),.2,'fff1d8',n=14);b.pole((-.55,0,.62),(.55,0,.62),.09,'e2562f');[b.ball((f*.55,0,.54),.17,'e2562f',8,5) for f in (-1,1)];return b
def lost_piano():
 b=Batch();bx(b,(0,0,.75),(1.9,.7,1.4),'8a4a33');bx(b,(0,-.5,.78),(1.9,.4,.12),'8a4a33')
 for i in range(14):bx(b,(-.82+i*.126,-.52,.86),(.115,.34,.05),'fff6e0' if i not in (3,9) else '24303a',0,.01)
 for i in range(13):
  if i%7 not in (2,6):bx(b,(-.757+i*.126,-.45,.91),(.06,.2,.05),'24303a',0,.01)
 b.ball((-.5,-.1,1.52),(.3,.22,.16),'6fae4a',8,4);fish(b,V((.35,-.1,1.72)),.4,.5,'ffd35a',up=.6);return b
def lost_toilet():
 b=Batch();b.rows([[V((r*cos(tau*i/16)*.9,r*sin(tau*i/16)-.1,z)) for i in range(16)] for r,z in ((.3,0),(.25,.3),(.5,.62),(.54,.7),(.4,.7),(.3,.5),(.02,.42))],'fffaf0',True,True);bx(b,(0,.55,.95),(.95,.34,.75),'fffaf0',0,.08);b.ball((.3,.36,1.15),.06,'ffc93a',6,4);bx(b,(0,.33,1.06),(.86,.09,.86),'e2562f',Matrix.Rotation(-.15,3,'X'),.04);b.rows([[V((-.2+.25*t+w*.09,-.2-.35*t,.72-.3*t*t+.25*t)) for w in (-1,1)] for t in np.linspace(0,1.3,6)],'7f9a2f',True);return b
def lost_chest():                                                      # looks like treasure, is a fish trap
 b=Batch();bx(b,(0,0,.42),(1.6,1.,.8),'a8683a');[bx(b,(x_,0,.43),(.14,1.06,.86),'ffc93a') for x_ in (-.6,.6)]
 lid=Matrix.Rotation(.75,3,'X');O_=V((0,.5,.84));b.rows([[O_+lid@V((x_,-.5+.5*cos(t),.42*sin(t))) for t in np.linspace(0,pi,8)] for x_ in (-.8,.8)],'c98a52',False);[b.rows([[O_+lid@V((x_+w,-.5+.53*cos(t),.45*sin(t))) for t in np.linspace(0,pi,8)] for w in (-.07,.07)],'ffc93a',False) for x_ in (-.6,.6)]
 for i in range(7):b.pole((-.7+i*.233,-.45,.82),(-.7+i*.233,.45,.95),.025,'fff1d8',n=5)
 for i in range(4):b.pole((-.75,-.36+i*.24,.85),(.75,-.36+i*.24,.85),.025,'fff1d8',n=5)
 fish(b,V((-.2,-.05,.98)),2.6,.62,'ff8a3d',up=.5);fish(b,V((.36,.1,.95)),.5,.5,'5fc3e0',back='2f8fb0',up=.7)
 for i in range(6):b.pole((rng.uniform(-.9,.9),-.75+.1*i%.3,.0),(rng.uniform(-.9,.9),-.7,.05),.11,'ffd35a',n=10)
 return b
def lost_clock():
 b=Batch();bx(b,(0,0,1.1),(.8,.55,2.),'8a4a33');bx(b,(0,0,2.25),(1.,.65,.6),'a8683a');b.pole((0,-.3,2.25),(0,-.38,2.25),.27,'fff6e0',n=18);bx(b,(.05,-.4,2.3),(.05,.03,.24),'24303a');bx(b,(.07,-.4,2.25),(.18,.03,.05),'24303a');bx(b,(0,-.29,1.2),(.46,.05,1.2),'7fe0d0');b.pole((.06,-.33,1.6),(.12,-.33,1.),.03,'ffc93a');b.ball((.12,-.34,.95),.12,'ffc93a',10,5);return b
def lost_bicycle():
 b=Batch()
 for x_ in (-.62,.62):
  for i in range(18):a0,a1=tau*i/18,tau*(i+1)/18;b.pole((x_+.42*cos(a0),0,.44+.42*sin(a0)),(x_+.42*cos(a1),0,.44+.42*sin(a1)),.045,'24303a',n=5)
  for i in range(6):a0=tau*i/6;b.pole((x_,0,.44),(x_+.4*cos(a0),0,.44+.4*sin(a0)),.012,'c9d6d6',n=4)
 for p_,q_ in (((-.62,0,.44),(-.1,0,.42)),((-.1,0,.42),(.42,0,.98)),((-.62,0,.44),(-.25,0,.98)),((-.25,0,.98),(.42,0,.98)),((-.1,0,.42),(-.28,0,1.15)),((.62,0,.44),(.38,0,1.2))):b.pole(p_,q_,.045,'ff7a2f',n=6)
 bx(b,(-.3,0,1.18),(.34,.2,.08),'24303a');b.pole((.38,-.3,1.2),(.38,.3,1.2),.035,'24303a',n=6);bx(b,(.72,0,1.),(.34,.42,.3),'d9b078');b.rows([[V((-.4+.8*t+w*.06,.06*sin(9*t),.95-.7*t+.05)) for w in (-1,1)] for t in np.linspace(0,1,6)],'7f9a2f',True);return b
def lost_fridge():
 b=Batch();bx(b,(0,0,1.),(1.,.9,2.),'bfe6e2',0,.12);bx(b,(.12,-.48,1.52),(.76,.08,.78),'dff6f2',0,.05);d_=Matrix.Rotation(-.9,3,'Z');bx(b,(-.28,-.78,.62),(.95,.1,1.1),'dff6f2',d_,.05);bx(b,(.05,-.44,.62),(.8,.05,1.),'2c5468');fish(b,V((.1,-.5,.45)),0,.55,'ff6f9a');fish(b,V((0,-.5,.85)),pi,.5,'ffd35a');bx(b,(.4,-.55,1.5),(.06,.08,.5),'9fb7c0');return b
def lost_armchair():
 b=Batch();c='d9436f';bx(b,(0,0,.38),(1.3,1.1,.5),c,0,.14);bx(b,(0,.48,.95),(1.3,.34,1.1),c,0,.16);[bx(b,(f*.66,-.02,.66),(.32,1.1,.62),c,0,.14) for f in (-1,1)];bx(b,(0,-.08,.7),(.94,.8,.2),'ff8ab0',0,.09);[b.pole((f*.5,g*.4,0),(f*.5,g*.4,.16),.06,'8a5638') for f in (-1,1) for g in (-1,1)];b.rows([[V((.6*cos(t)+w*.0,-.05+.6*sin(t)*.2+w*.08,.86+.02*sin(8*t))) for w in (-1,1)] for t in np.linspace(0,pi,8)],'7f9a2f',True);return b
def lost_glasses():
 b=Batch()
 for f in (-1,1):
  b.rows([[V((f*.8+.66*cos(tau*i/18)*k,.12*(k<1),.56+.5*sin(tau*i/18)*k)) for i in range(18)] for k in (1.,.84)],'ff7a2f',True,True);b.add([V((f*.8+.56*cos(tau*i/18),.05,.6+.43*sin(tau*i/18))) for i in range(18)],[tuple(range(18))],'24404f');b.pole((f*1.45,.05,.75),(f*1.35,1.75,.06),.07,'ff7a2f',n=6)
 b.pole((-.18,.04,.72),(.18,.04,.72),.08,'ff7a2f',n=6);return b
def lost_trunk():
 b=Batch();r=Matrix.Rotation(.12,3,'Y');bx(b,(0,0,.42),(1.15,.42,.78),'c98a52',r,.08);[bx(b,(x_,0,.43),(.1,.45,.8),'8a4a33',r,.02) for x_ in (-.36,.36)];b.pole((-.16,0,.86),(.16,0,.86),.04,'8a4a33')
 for x_,z,c in ((-.1,.5,'ff7a2f'),(.12,.3,'5fc3e0'),(.02,.66,'ffd35a')):b.pole((x_,-.22,z),(x_,-.245,z),.12,c,n=10)
 return b
def lost_duck():
 b=Batch();b.ball((0,0,.62),(1.05,.82,.62),'ffcf2e',14,8);b.ball((.62,0,1.45),.5,'ffcf2e',12,8);bx(b,(1.14,0,1.38),(.4,.42,.14),'ff7a2f',0,.05);[b.ball((.92,f*.24,1.62),.09,'24303a',8,5) for f in (-1,1)];b.ball((-.95,0,.95),(.3,.24,.26),'ffcf2e',8,5);return b
def lost_gramophone():
 b=Batch();bx(b,(0,0,.24),(.8,.8,.44),'a8683a',0,.06);b.pole((0,0,.46),(0,0,.52),.32,'24303a',n=18);b.rows([[V((.1-.75*t+0,.1,.55+.75*t))+V((r*sin(.7)*cos(tau*i/12),r*sin(tau*i/12),r*cos(.7)*cos(tau*i/12))) for i in range(12)] for t,r in ((0,.05),(.4,.1),(.75,.24),(1.,.55))],'ffc93a',True,True);return b
def lost_boot():
 b=Batch();b.rows([[V((x_+r*1.25*cos(tau*i/12),r*sin(tau*i/12),z)) for i in range(12)] for x_,r,z in ((.18,.3,0),(.18,.32,.18),(.1,.3,.34),(0,.22,.5),(0,.23,1.05),(0,.25,1.1),(0,.2,1.08))],'2fa8b0',True,True,True);b.ball((.42,0,.2),(.34,.26,.2),'2fa8b0',10,5);b.rows([[V((r*cos(tau*i/12),r*sin(tau*i/12),z)) for i in range(12)] for r,z in ((.26,1.),(.26,1.1))],'ffd35a',True,True);bx(b,(-.02,0,1.3),(.1,.3,.45),'ff8a7a',0,.04);[b.ball((-.02,f*.17,1.58),(.1,.15,.13),'ff8a7a',8,5) for f in (-1,1)];return b
def lost_cone():
 b=Batch();bx(b,(0,0,.05),(.8,.8,.1),'24303a');b.rows([[V((r*cos(tau*i/14),r*sin(tau*i/14),z)) for i in range(14)] for r,z in ((.3,.1),(.24,.36),(.18,.62),(.12,.88),(.07,1.08))],[rgb(c) for c in ('ff7a2f','ff7a2f','fff6e0','ff7a2f','ff7a2f') for _ in range(14)],True,True,True);return b
def lost_umbrella():
 b=Batch();m=Matrix.Rotation(.5,3,'Y');n=12;cs=[rgb('ff7a2f' if i%2 else 'fff1d8') for i in range(n)]
 for i in range(n):a0,a1=tau*i/n,tau*(i+1)/n;b.rows([[m@V((r*cos(a_),r*sin(a_),2.+z)) for a_ in (a0,a1)] for r,z in ((.02,.55),(.7,.42),(1.35,.02))],cs[i],False)
 b.pole(m@V((0,0,-.1)),m@V((0,0,2.6)),.045,'c99f6d',n=6);return b
kinds=dict(tv=lost_tv,phone=lost_phone,piano=lost_piano,toilet=lost_toilet,chest=lost_chest,clock=lost_clock,bicycle=lost_bicycle,fridge=lost_fridge,armchair=lost_armchair,glasses=lost_glasses,suitcase=lost_trunk,duck=lost_duck,gramophone=lost_gramophone,boot=lost_boot,cone=lost_cone,umbrella=lost_umbrella)
many=dict(chest=22,suitcase=11,boot=13,cone=15,tv=8,toilet=7,umbrella=10,fridge=7,armchair=6,bicycle=8,phone=6,piano=4,clock=5,glasses=4,duck=5,gramophone=5);bag=[k for k,n in many.items() for _ in range(n)];rng.shuffle(bag);first={};used=[]
near_road=lambda x,y:np.hypot(rd[:,0]-x,rd[:,1]-y).min()
for i,k in enumerate(bag):
 for _ in range(500):                                                    # two thirds beside the roads, where you see them; the rest anywhere on the lake bed
  x,y=rng.uniform(-300,310),rng.uniform(48,334);z=ht(x,y);d_=near_road(x,y)
  if 3<z<19 and steep(x,y)<.26 and free(x,y,10) and (d_<30 or i%3==0) and all(hypot(x-a,y-c)>11 for a,c in used) and hypot(x-px,y-py)>34 and hypot(x-32,y-322)>24 and not (abs(x-58)<26 and 200<y<300):break
 else:continue
 used.append((x,y));ang=rng.uniform(0,tau);size=rng.uniform(1.15,1.5)
 if k not in first:first[k]=thing('lost '+k,kinds[k](),x,y,ang);first[k].scale=(size,)*3
 else:again(first[k],x,y,ang,size)
# four big anchors, a whale of a fish skeleton with a snorkel, a periscope that looks at you
b=Batch()
for x,y,a_ in ((-146,196,.4),(120,168,2.2),(-94,212,1.1),(238,170,3.4),(20,246,5.)):
 o=V((x,y,ht(x,y)+.35));m=Matrix.Rotation(a_,3,'Z')@Matrix.Rotation(.10,3,'Y');q=lambda u,w,h=0:o+m@V((u,w,h));b.pole(q(-3.4,0),q(3.2,0),.32,'31566b',.26,8);b.pole(q(2.5,-1.7),q(2.5,1.7),.2,'8a5638',n=8)
 pts=[(-3.4+2.3*(1-cos(t)),2.5*sin(t)) for t in np.linspace(-1.35,1.35,13)]
 for (u0,w0),(u1,w1) in zip(pts,pts[1:]):b.pole(q(u0,w0),q(u1,w1),.3,'31566b' if abs(w0)<1.6 else 'a8552f',n=8)
 for f in (-1,1):u0,w0=pts[0 if f<0 else -1];b.add([q(u0-.2,w0+f*.7,.1),q(u0+1.,w0-f*.1,.1),q(u0-.5,w0-f*.6,.1)],[(0,1,2)],'a8552f')
 for i in range(12):t0,t1=tau*i/12,tau*(i+1)/12;b.pole(q(3.7+.5*cos(t0),.5*sin(t0)),q(3.7+.5*cos(t1),.5*sin(t1)),.12,'c9d6d6',n=5)
 for i in range(16):t=i/16;xx_,yy_=(o+m@V((4.4+t*7,1.6*sin(t*6),0)))[:2];b.box((xx_,yy_,ht(xx_,yy_)+.12),(.5,.24,.14),'a8552f',a_+cos(t*6)*.8,.05)
x,y=4,206;o=V((x,y,ht(x,y)));m=Matrix.Rotation(.5,3,'Z');q=lambda u,w,h:V(((o+m@V((u,w,0))).x,(o+m@V((u,w,0))).y,ht(*(o+m@V((u,w,0)))[:2])+h))
for i in range(11):
 u=-6+i*1.05;r=1.9*sin(pi*(i+1.6)/13);b.ball(q(u,0,.35),(.42,.34,.34),'fff6e0',8,5)
 for f in (-1,1):
  pts=[q(u,f*r*sin(t),.35+1.25*r*(1-cos(t))*.75) for t in np.linspace(0,1.9,6)]
  for p0,p1 in zip(pts,pts[1:]):b.pole(p0,p1,.12,'fff1d8',n=6)
b.rows([[q(5.4+k*3.,f*.0+r*cos(tau*j/14),.95+r*.8*sin(tau*j/14)) for j in range(14)] for k,r,f in ((0,.9,0),(.3,1.15,0),(.75,.8,0),(1.,.25,0))],'fff6e0',True,True,True);[b.ball(q(6.7,f*.8,1.45),.34,'24404f',10,6) for f in (-1,1)]
b.pole(q(6.2,1.25,.7),q(6.2,1.25,3.),.14,'ff7a2f',n=8);b.pole(q(6.2,1.25,2.8),q(6.2,1.25,3.2),.17,'fff6e0',n=8)
for f in (-1,1):b.add([q(-6.6,0,.4),q(-8.6,f*1.7,.5),q(-8.1,f*.2,.45)],[(0,1,2)],'fff1d8')
x,y=104,222;z=ht(x,y);b.pole((x,y,z-.3),(x,y,z+2.3),.42,'ffc93a',n=12);b.pole((x,y,z+2.3),(x-.9,y-.3,z+2.75),.46,'ffc93a',n=12);b.ball((x-1.,y-.33,z+2.78),.4,'2c5468',10,6);b.ball((x-1.3,y-.46,z+2.86),.13,'ffffff',8,5)
look('Lake bed • float giants',b,enamel,deco)
# ================================================================ the landmarks from pieces/
spec=__import__('importlib.util').util.spec_from_file_location('landmarks',str(Path('source/landmarks.py').resolve()));lm=__import__('importlib.util').util.module_from_spec(spec);spec.loader.exec_module(lm);print('LANDMARKS',len(lm.place(plan,deco)))
_,x,y,z,t_=next(q for q in plan['landmarks'] if q[0]=='lake-gauge');o=data.objects.new('LakeGauge',None);col['11'].objects.link(o);o.location=(x,y,z);o.rotation_euler.z=radians(t_)      # the duck sinks along this
# ================================================================ signs. Whoever paints them has given up on surfers
def sign(x,y,ang,lines,c='ffc93a',ink='24303a',scale=1.):
 b=Batch();L=max(len(t) for t in lines)*.56*scale+.9;hh=len(lines)*1.0*scale+.55;B=1.9
 for f in (-1,1):b.pole((f*L*.32,.0,-.1),(f*L*.32,.0,B+hh),.12,'31566b')
 b.box((0,0,B+hh/2),(L+.24,.2,hh+.24),ink,0,.06);b.box((0,0,B+hh/2),(L,.3,hh),c,0,.05)
 for i,t in enumerate(lines):
  for f in (-1,1):words(b,t,lambda u,w:V((-f*u,f*.165,B+hh-.75*scale-.28-i*1.0*scale+w)),.62*scale,ink,1.15)
 for f in (-1,1):
  for g_ in (-1,1):b.ball((f*(L/2-.2),g_*.15,B+hh-.2),.07,'8f4527',5,3)
 return thing('sign '+lines[0].lower().replace(' ','-'),b,x,y,ang)
def low(x,y,lo,hi):
 """The nearest spot whose ground lies between two heights: signs about the missing lake wait under water until it is missing."""
 best=min(((hypot(u-x,w-y),u,w) for u in np.arange(x-60,x+61,3) for w in np.arange(y-60,y+61,3) if lo<ht(u,w)<hi and free(u,w,9) and steep(u,w)<.3),default=(0,x,y));return best[1:]
for x,y,a_,t,c,ink,k in ((-118,62,-.5,['NO SWIMMING','ALSO, NO LAKE'],'ffc93a','24303a',1.),(-132,112,.5,['LOST: ONE LAKE','CALL THE TANK'],'fff6e0','24404f',1.),(196,104,-.9,['BEACH CLOSED','BEACH MISSING'],'ffc93a','24303a',1.),(108,196,1.3,['DEPTH: 20 M','GIVE OR TAKE'],'fff6e0','24404f',1.),(70,250,1.,['LIFEGUARD ON','LONG BREAK'],'ffc93a','24303a',1.),(-150,150,2.,['BOATS ONLY','WELL, THEY WERE'],'fff6e0','c93a22',1.),(60,150,.7,['SLOW DOWN','KING CROSSING'],'ffc93a','24303a',1.1),(-30,176,.1,['FREE FISH','BRING A LAKE'],'fff6e0','24404f',1.)):
 u,w=low(x,y,5.5 if y>140 else 10.6,15.2);sign(u,w,a_,t,c,ink,k)
for x,y,a_,t,c,ink,k in ((-183,-206,2.1-pi,['DAM AHEAD','PLEASE DO NOT POKE'],'fff6e0','c93a22',1.15),(-128,-118,-2.6+pi,['SURFBOARDS WILL','BE EATEN'],'ffc93a','24303a',1.1),(212,206,.9,['DO NOT PULL PLUG','WE MEAN IT'],'fff6e0','c93a22',1.),(-214,-224,.2,['VISITORS: 0','SURFERS: 9 TONS'],'ffc93a','24303a',1.),(52,-118,.1,['SHORTCUT','ONE WAY: DOWN'],'fff6e0','c93a22',1.1),(210,-206,.8,['LOST? GOOD.','TURN AROUND'],'ffc93a','24303a',1.)):sign(x,y,a_,t,c,ink,k)
f_=Batch()                                                             # the giant wet floor sign, 5.4 m tall
for f in (-1,1):
 q=lambda u,w,t=0.:V((u,f*(1.5*(1-w/5.4)+.12+t),w));tl=Matrix.Rotation(f*atan(1.5/5.4),3,'X')
 g0=[[q(u*(1.45-.6*w/5.4),w) for u in (-1,1)] for w in (0,5.4)];g1=[[q(u*(1.45-.6*w/5.4),w,-.14) for u in (-1,1)] for w in (0,5.4)];v_=[*g0[0],*g0[1],*g1[0],*g1[1]];f_.add(v_,[(0,1,3,2),(5,4,6,7),(4,0,2,6),(1,5,7,3),(4,5,1,0),(2,3,7,6)],'ffd21f')
 g_=(lambda u,w:q(u if f<0 else -u,w,.05));words(f_,'CAUTION',lambda u,w:g_(u,4.5+w),.27,'24303a',1.2);words(f_,'WET LAKE',lambda u,w:g_(u,1.5+w),.35,'24303a',1.2)
 for line in ([(-.2,3.95),(.15,3.35),(.5,2.75)],[(.15,3.35),(-.35,2.75),(-.62,2.35)],[(.0,3.75),(-.55,3.6)],[(.02,3.7),(.6,3.95)]):
  for (x_,y_),(x2,y2) in zip(line,line[1:]):f_.pole(g_(x_,y_),g_(x2,y2),.11,'24303a',n=6)
 f_.ball(g_(-.36,4.2),.2,'24303a',8,5)
o=thing('wet floor sign',f_,-96,121,.35);again(o,140,196,2.4);again(o,-196,236,4.)
# ================================================================ stand-ins for the shrines, the arrival, and where the surfers land
for o in list(data.objects):
 if o.name.startswith(('Duck • float','Wheel of Misfortune','Sandcastle • flag','Duck pond • float')):data.objects.remove(o)
x,y=plan['duck'];z=ht(x,y);b=Batch();b.rows([[V((x+r*cos(tau*i/20),y+r*sin(tau*i/20),z+h)) for i in range(20)] for r,h in ((3.2,-.1),(3.,.25),(2.6,.3),(2.4,.7),(.02,.72))],'fff1d8',False,True)
O=lambda u,w,h:V((x+u,y+w,z+h));b.ball(O(0,0,1.75),(1.7,1.3,1.),'ffc41f',16,9);b.ball(O(1.,0,3.05),.85,'ffc41f',14,9);b.box(O(1.95,0,2.95),(.7,.7,.22),'ff7a2f',0,.08);[b.ball(O(1.5,f*.42,3.35),.17,'24303a',9,6) for f in (-1,1)];b.ball(O(-1.6,0,2.35),(.5,.4,.45),'ffc41f',9,6)
b.rows([[O(1.+r*cos(tau*i/10),r*sin(tau*i/10),h) for i in range(10)] for r,h in ((.42,3.78),(.5,4.25))],[rgb('ffe37a')*(1.15 if i%2 else .9) for _ in (0,1) for i in range(10)],False,True);look('Golden duck • stand-in',b,enamel,cams)
x,y=plan['pond'];sign(x+13.5,y+4,2.2,['DUCKS ONLY','YES, YOU TOO'],'fff6e0','24404f',.9)
x,y=plan['wheel'];z=ht(x,y);b=Batch('up');cs=['ff7a2f','fff1d8','2fa8b0','ffc93a','d9436f','fff1d8','3f9a63','ffd35a']
for i in range(8):
 a0=tau*i/8;pts=[V((x+r*cos(a0+tau/8*k/6),y+r*sin(a0+tau/8*k/6),0)) for r in (1.2,4.5,8.) for k in range(7)]
 for p_ in pts:p_.z=ht(p_.x,p_.y)+.16
 b.add(pts,[(j*7+k,j*7+k+1,j*7+k+8,j*7+k+7) for j in (0,1) for k in range(6)],cs[i]);t_=a0+tau/16;words(b,'?!2X13A!'[i].replace('X','?'),lambda u,w:V((x+(5.2+w)*cos(t_)+u*sin(t_),y+(5.2+w)*sin(t_)-u*cos(t_),z+.24)),1.5,'24404f' if i%2 else 'fff6e0',1.2)
c_=Batch()
for i in range(24):a_=tau*i/24;c_.ball((x+8.35*cos(a_),y+8.35*sin(a_),ht(x+8.35*cos(a_),y+8.35*sin(a_))+.22),.24,'ffe08a' if i%2 else 'ff8a5a',7,4)
c_.pole((x,y,z),(x,y,z+.5),1.2,'ffc93a',n=20);look('Wheel of Misfortune • stand-in',b,enamel,cams);look('Wheel bulbs • stand-in',c_,lamp,cams)
x,y,r=plan['castle'];b=Batch();sand=['ffe0a0','f3cc82']
for i in range(7):
 a_=tau*i/7;xx_,yy_=x+(r-1.2)*cos(a_),y+(r-1.2)*sin(a_);Z0=ht(xx_,yy_);b.pole((xx_,yy_,Z0-.3),(xx_,yy_,Z0+2.3),1.15,sand[i%2],.95,14)
 for k in range(6):t=tau*k/6;b.box((xx_+.8*cos(t),yy_+.8*sin(t),Z0+2.5),(.42,.42,.45),sand[(i+1)%2],t,.05)
 if i%2==0:b.pole((xx_,yy_,Z0+2.3),(xx_,yy_,Z0+4.2),.05,'8a5638',n=5);b.add([V((xx_,yy_,Z0+4.2)),V((xx_+1.1*cos(a_),yy_+1.1*sin(a_),Z0+3.9)),V((xx_,yy_,Z0+3.6))],[(0,1,2)],['ff7a2f','2fa8b0','d9436f','ffc93a'][i//2])
look('Sandcastle • stand-in',b,shader('Wet sand',1.6,.8,0,.03),cams)
for o in list(deco.objects):                                            # the finished shrines come from art/finds and stand on the markers; these are only for pictures
 if o.name.startswith('Hoop •'):deco.objects.unlink(o);cams.objects.link(o)
def stage_board(b,o,m,u,L,c,up=.04):
 """One board of a landing stage. Surfers and cars stand on the ground, not on the wood, so the board follows the ground and shows only `up` of itself."""
 n=ceil(L);side=[(-.32,-.1),(-.32,up-.02),(-.3,up),(.3,up),(.32,up-.02),(.32,-.1)];k=len(side);v=[]
 for i in range(n+1):
  for w,z in side:P=o+m@V((u+w,L*(i/n-.5),0));v.append(V((P.x,P.y,ht(P.x,P.y)+z)))
 b.add(v,[(i*k+a,i*k+(a+1)%k,(i+1)*k+(a+1)%k,(i+1)*k+a) for i in range(n) for a in range(k)]+[tuple(range(k))[::-1],tuple(range(n*k,n*k+k))],c)
def dry_stages(starts,r=7.6):
 """Takes out the puddles that reach under a landing stage. They lie as high as the boards, and the two would flicker."""
 import bmesh
 me=data.objects['Lake bed puddles • float'].data;bm=bmesh.new();bm.from_mesh(me);wet=lambda f:any(hypot(p.x-x,p.y-y)<r for x,y in starts for e in f.edges for p in (e.verts[0].co.lerp(e.verts[1].co,t/6) for t in range(7)))
 gone=[f for f in bm.faces if wet(f)];n=len(gone);bmesh.ops.delete(bm,geom=gone,context='FACES');bm.to_mesh(me);bm.free();me.update();return n
dry_stages([q[0][:2] for q in plan['roads']])
for i,q in enumerate(plan['roads']):                                    # landing stages: planks, two flags and a rack of spare boards
 q=np.array(q);p0=q[0];d_=q[8]-q[0];a_=atan2(d_[1],d_[0]);m=Matrix.Rotation(a_,3,'Z');b=Batch();o=V((*p0[:2],0))
 for j in range(20):
  u=-7+j*.7;stage_board(b,o,m,u,2*sqrt(max(.5,52-u*u)),rng.choice(['d9b078','c99f6d','b98f63']))
 for f in (-1,1):
  P0=o+m@V((-3,f*9.5,0));z=ht(P0.x,P0.y);b.pole((P0.x,P0.y,z-.3),(P0.x,P0.y,z+5.2),.14,'31566b');c=['ff7a2f','2fa8b0','ffc93a','c8213f'][i];n_=m@V((1,0,0));b.rows([[V((P0.x,P0.y,z+5-h))+n_*u_+V((0,.25*sin(u_*2),0)) for u_ in np.linspace(0,2.6,7)] for h in (0,.75,1.5)],[rgb(c if j!=1 else 'fff6e0') for j in range(3) for _ in range(7)],True)
  words(b,str(i+1) if i<3 else 'K',lambda u,w:V((P0.x,P0.y,z+3.7+w))+n_*(1.3+u*-f)+V((-n_.y,n_.x,0))*(.32*f),.9,'24303a',1.3)
 for k in range(5):P0=o+m@V((3+k*.55,-10.5,0));z=ht(P0.x,P0.y);b.rows([[V((P0.x,P0.y,z+.1))+m@V((r*.0+.05*s1,.32*r*s1,2.4*t)) for s1 in (-1,1)] for t,r in ((0,.2),(.2,.85),(.55,1),(.85,.75),(1,.08))],['ff7a2f','fff1d8','2fa8b0','ffd35a','d9436f'][k],True)
 look('Landing %d • float'%(i+1),b,enamel,deco)
for o in [o for o in data.objects if o.name.startswith('Wayfinder')]:data.objects.remove(o)   # the layout's flat plates would stick out of the boards
b=Batch();x,y=plan['gate']                                               # the arch where the race from the canyon ends
for f in (-1,1):words(b,'THE GIANT DAM',lambda u,w:V((x+f*1.62,y+f*u,35.25+w)),1.,'fff6e0',1.2)
look('Arrival • float letters',b,enamel,deco)
