"""Every upgrade part for Gusto 03. H = Hurricane, T = Tailwind. Names are GF_<path><tier>_<Part>."""
from lib import *
import lib
from tower import *
from tower import vs_
def fs_():return lib.fs
RISE=1.9          # Tailwind 2+ lifts the whole head on a spring: GF_Yaw goes up by this much
def P(x,h,z):return C+X*x+F*h+Z*z        # fan space: right, forward, up

# ---------------------------------------------------------------- HURRICANE
def h1(tl):                               # telescope nozzle: longer reach
    start()
    for h0,h1_,R,m in((1.35,2.3,3.06,aqua),(2.18,3.22,2.88,ivory),(3.1,4.05,2.7,aqua)):
        lat(C,F,[(h0,R),(h1_-.05,R),(h1_,R-.03),(h1_,R-.13),(h0,R-.13)],m,42,False,lambda i,j,m=m:deep if j==3 else m,0,True)
        hoop(C,F,h1_-.1,R+.07,.16,navy,.12,.03,48);hoop(C,F,h1_-.3,R+.03,.06,gold,.06,.01,40)
    ring(C+F*4.08,F,2.68,.27,ivory,48,8,lambda i,j:orange if i%12<6 else ivory)
    for a in(-.12,pi+.12,-.75,pi+.75):
        d=ring3(a);t=F.cross(d)
        for q,(h,R) in enumerate(((1.78,3.1),(2.62,2.92),(3.5,2.74))):arrow(C+F*h+d*(R+.03),t,F,d,.62-.05*q,.62,.13,yellow,orange,.03,.62,.4)
    return finish('GF_H1_LongNozzle',C,tl)

def h2(tl):                               # hot-rod engines and fatter blades: stronger push
    start()
    for s in(-1,1):
        k0=len(vs_());a=pi/2-s*.92;d=ring3(a);t=F.cross(d)*(-s if False else 1);dn=-s*F.cross(d)      # dn points down the rim
        c=C+d*4.12+F*.05
        box(C+d*3.76+F*.05,(1.35,1.9,.22),navy,.05,(t,F,d));box(c,(.92,1.72,.62),steel,.07,(t,F,d))
        for q in(-1,1):
            w=(d+t*q*.75).normalized();u=F.cross(w);box(c+w*.5+t*q*.12,(.44,1.62,.3),red,.06,(u,F,w))
            for k in range(4):box(c+w*.67+t*q*.12+F*(k-1.5)*.36,(.3,.09,.07),ivory,.015,(u,F,w))
        box(c+d*.66,(.46,1.3,.46),gold,.06,(t,F,d))
        for k in range(5):box(c+d*.66+F*(k-2)*.22,(.54,.07,.5),navy,.01,(t,F,d))
        # scoop
        slab(c+d*1.1,F,d,t,[(-.55,-.22),(.52,-.22),(.62,.34),(.1,.3),(-.55,.0)],.74,red,.05)
        for q in(-1,1):rod(c+d*1.12+F*.55+t*q*.17,c+d*1.12+F*.64+t*q*.17,.15,navy,14,.02);sticker(c+d*1.12+F*.645+t*q*.17,F,.2,.2,steel,True)
        # exhaust stacks
        for k in range(3):
            o=c+F*(.55-.5*k);pts=catmull([o+dn*.4-d*.02,o+dn*.75+d*.05,o+dn*.98+d*.38,o+dn*(1.02+.05*k)+d*.95-F*.12,o+dn*(1.08+.06*k)+d*1.32-F*.3],4)
            tube(pts,lambda t:.13+.09*max(0,t-.8)/.2,steel,10,colors=lambda i,j:gold if j in(5,6) else steel)
            e=pts[-1];w=(pts[-1]-pts[-2]).normalized();ring(e,w,.2,.05,navy,12,6);rod(e-w*.02,e+w*.03,.17,HOT,10)
            tube([e,e+w*.3,e+w*.7],[.15,.13,.01],AMBER,7)
        o=C+d*3.62
        for q in range(k0,len(vs_())):vs_()[q]=o+(vs_()[q]-o)*1.3
    finish('GF_H2_Engines',C,tl)
    start();spinner(.75,.92,yellow,red,1.2)
    for k in range(7):
        blade(C+F*.45,F,tau*k/7,.7,3.02,lambda t:.85+1.25*sin(min(1,t*1.1)*pi*.6),lambda t:radians(56-22*t),lambda t:.5*t*t,.15,lambda i,j:yellow if j==5 else navy if j>5 else red,9)
        d=ring3(tau*k/7);rod(C+F*.45+d*.6,C+F*.45+d*1.08,.23,gold,10,.03)
    return finish('GF_H2_Rotor',C+F*.45,tl)

def contra(name,h,n,cols,hub,sp,tl,sgn,nose=True,R=3.02):
    start()
    if nose:spinner(h+.3,.95,hub,sp,1.25)
    else:band(C,F,h,1.06,.5,hub,.05,28);ring(C+F*h,F,1.05,.07,sp,28,6)
    for k in range(n):
        blade(C+F*h,F,tau*k/n,.85,R,lambda t:.72+.75*sin(min(1,t*1.1)*pi*.6),lambda t:radians(46-18*t),lambda t:.62*t*t,.12,cols,8,sgn)
    return finish(name,C+F*h,tl)

def petals(skin,tile,knuckle,pin):
    for k in range(16):
        a=tau*(k+.5)/16;g=degrees(a)
        if 55<g<125 or 232<g<308:continue
        d=ring3(a);t=F.cross(d);o=C+F*1.02+d*3.72;v=(d*.88+F*.47).normalized();w=t.cross(v)
        if w.dot(F)<0:w=-w
        slab(o+v*.72,t,v,w,[(-.52,-.7),(.52,-.7),(.68,.35),(.5,.66),(0,.78),(-.5,.66),(-.68,.35)],.16,skin,.04)
        sticker(o+v*.76+w*.086,w,.86,1.02,tile,ax=(v.cross(w),v,w));box(o+v*.02,(.8,.3,.34),knuckle,.05,(t,v,w));rod(o+v*.02-t*.5,o+v*.02+t*.5,.13,pin,8)
        beam(C+F*.2+d*3.75,o+v*.8-w*.05,(.11,.11),steel,0)
def h3(tl):                               # the big updraft: jaw scoop, jet petals, contra rotors
    start()
    duct(lambda i,j:navy if j<2 else yellow if j==2 else red if (i//4)%2 or j>6 else orange)
    hoop(C,F,1.13,3.8,.24,navy);hoop(C,F,-.55,3.8,.16,yellow);lip(lambda i,j:yellow if (i//4)%2 else navy,1.45,3.42,.4)
    side_marks(ACE);crown(badge)
    petals(red,UP,navy,gold)
    finish('GF_H3_Shroud',C,tl)
    contra('GF_H3_RotorFront',.95,7,lambda i,j:navy if j==5 else yellow if j>5 else red,yellow,red,tl,1)
    contra('GF_H3_RotorBack',-.05,7,lambda i,j:ivory if j>5 else aqua,navy,gold,tl,-1,False)
    jaw('GF_H3_Jaw',tl,red,aqua,ivory,navy,ENAM,yellow)
    float_(tl)
    start();lid(-1,.1,.0,red);lid(1,.1,.0,red);brow(-1,.98,.38,1.05,fat=.21);brow(1,.98,.38,1.05,fat=.21)
    return finish('GF_H3_Brows',C+F*.98+Z*4.0,tl)
def jaw(name,tl,skin,in1,in2,trim,tooth,mark,fang=False):
    start();N=26;M=12;w0=radians(68)
    path=catmull([(1.25,-3.3),(2.3,-3.54),(3.7,-3.54),(4.8,-3.08),(5.45,-2.25),(5.62,-1.4)],3);path=[(p.x,p.y) for p in path];M=len(path)-1
    def pt(i,j,off=0):
        u=i/N*2-1;a=-pi/2+u*w0;ext=max(.02,(1-abs(u)**2.6));h,z=path[j];h0,z0=path[0]
        k=j/M;hh=h0+(h-h0)*ext;rr=-z0+(-z+z0)*ext*(1 if True else 0);r=rr+off
        return C+F*hh+X*sin(u*w0)*(3.3+off+.25*k*ext)+Z*(-cos(u*w0)*r)
    with outward():
        rows=[[pt(i,j) for i in range(N+1)]+[pt(i,j,.17) for i in range(N,-1,-1)] for j in range(M+1)]
        nn=2*(N+1);join(rows,red,nn,True,True,False,lambda i,j:(in2 if (j//2)%2 else in1) if i<N else trim if i in(N,nn-1) else (mark if j in(2,3) else skin))
    edge=[pt(i,M,.08) for i in range(N+1)];tube(edge,.17,ivory,9,colors=lambda i,j:trim if j%6==0 else in2)
    if fang:
        for i in(6,9,12,14,17,20):
            p=pt(i,M,.02);d=(p-C-F*5).normalized();lat(p+Z*.05,Z-F*.1,[(0,.27),(.35,.2),(.62,.09),(.74,.01)],tooth,8)
    else:
      for i in(N//2-3,N//2+3):                 # two proud bottom teeth
        p=pt(i,M,.02);box(p+Z*.3+F*.02,(.9,.9,.26),tooth,.07,(X,Z,F),.2)
    for i in(5,9,13,17,21):
        j=M//2-1;p=(pt(i,j)+pt(i,j+1)+pt(i,j+2))/3;v=(pt(i,j+3)-pt(i,j-1)).normalized();t=(pt(i+1,j)-pt(i-1,j)).normalized();w=v.cross(t)
        if w.z<0:w=-w
        t=v.cross(w);arrow(p+w*.05,t,v,w,1.15,.8,.12,yellow,orange,.03,.6,.42)
    for s in(-1,1):
        a=-pi/2+s*w0*.93;d=ring3(a);rod(C+F*1.35+d*3.3,C+F*1.35+d*4.02,.36,navy,16,.04);bolt(C+F*1.35+d*4.0,d,.2,gold)
        b=ring3(-pi/2+s*w0*.55);beam(C+F*.2+b*3.8,C+F*2.6+b*3.72,(.2,.2),steel,.03);rod(C+F*.2+b*3.85,C+F*1.5+b*3.8,.17,orange,10,.03)
    return finish(name,C,tl)
def float_(tl):
    """two columns of rising air with things bobbing on top"""
    for s,nm in((-1,'L'),(1,'R')):
        ax=P(s*2.4,5.0,-1.5);start()
        for q in range(2):
            pts=[ax+Z*(.12+1.95*t)+(X*cos(q*pi+s*t*8.6)+Y*sin(q*pi+s*t*8.6))*(.2+.42*t) for t in [i/28 for i in range(29)]]
            tube(pts,lambda t:.015+.105*sin(pi*min(1,.04+t*.95))**.7,ENAM if q else wind,7)
        finish('GF_H3_Updraft_'+nm,ax,tl)
    b=P(-2.45,5.25,1.45);start()
    ball(b,.8,red,24,12,(X,(Y+Z*.5).normalized(),(Z-Y*.5).normalized()),colors=lambda i,j:ENAM if j in(0,11) else (red,ENAM,yellow,ENAM,aqua,ENAM)[i//4]);finish('GF_H3_BeachBall',b,tl)
    b=P(2.4,5.0,1.6);start();board(b,(X*.55+Z*.8+Y*.1),F+X*.5+Z*.15,2.7,orange,aqua);return finish('GF_H3_FloatBoard',b,tl)
NAMES={'H':['Longer reach','Stronger push','Lifts surfers','Tornado','Twin tornadoes','CATEGORY 6'],'T':['Fills boost','Higher jumps','Pulls flyers down','Wind tunnel','Towers reach farther','FLYING CIRCUS']}
def board(p,d,n,L=2.0,m1=orange,m2=aqua):
    d=V(d).normalized();u=V(n).cross(d).normalized();w=d.cross(u)
    slab(p,u,d,w,[(.30*L/2*sin(pi*q)**.6*sg,(q-.5)*L) for sg,qs in((1,[i/9 for i in range(1,9)]),(-1,[i/9 for i in range(8,0,-1)])) for q in qs],.1,m1,.02,True,side=ivory)
    for g in(-1,1):box(p+w*g*.055,(.1,L*.86,.03),m2,0,(u,d,w));box(p+w*g*.056+d*L*.16,(.3*L*.92,.2,.03),red,0,(u,d,w))
    slab(p-w*.17-d*L*.36,d,w,u,[(-.14,.1),(.14,.1),(-.1,-.2)],.05,red)

def seat(k):
    """where a twister stands: k=0 on the crown, -1/+1 as a pair of horns. returns foot point and sideways lean"""
    return (P(0,-.75,3.72),0) if not k else (P(k*2.0,-.85,3.08),radians(15)*k)
def twister(name,k,tl,L=3.9,W=1.45):
    b,lean=seat(k);start();n=24;M=17;s=k or 1
    b0=b+Z*.3
    def R(t):return .24+W*t**1.3
    def c(t):return b0+Z*L*t+(X*cos(t*9)+Y*sin(t*9))*.15*(1-t)*sin(pi*min(1,t*2.2)/2)
    g=lambda i,t:tau*i/n+s*9*t
    f=lambda i:1+.12*sin(3*tau*i/n)
    cc=lambda i,j:(ENAM,ENAM,wind,wind,aqua,aqua,deep,wind)[i%8]
    row=lambda t,q=1,z=0:[c(min(t,1))+(X*cos(g(i,t))+Y*sin(g(i,t)))*R(min(t,1))*f(i)*q+Z*(z+.09*sin(3*tau*i/n)) for i in range(n)]
    join([row(j/M) for j in range(M+1)]+[row(1.03,1.07,.11),row(1.06,.95,.14),row(1.1,.7,-.2),row(1.16,.35,-.8),row(1.2,.1,-1.2)],wind,n,True,True,False,cc)
    for q in range(3):
        t0=.3+.22*q;pts=[c(t0+.1*v)+polar(q*2.1+s*v*4.4)*(R(t0+.1*v)*1.25+.06)+Z*.1*v for v in [i/18 for i in range(19)]]
        tube(pts,lambda v:.02+.09*sin(pi*v),ENAM,6)
    for q in range(6):
        t0=.2+.12*q;p=c(t0)+polar(q*2.4)*(R(t0)*1.35+.14);box(p,(.17,.26,.06),wood if q%2 else orange,.0,frame(polar(q)+Z*.4))
    o=finish(name,b,tl);o.rotation_euler.y=lean;return o
def launcher(name,k,tl):
    b,lean=seat(k);start()
    lat(b,Z,[(-.45,.62),(-.05,.62),(.02,.52),(.14,.52),(.3,.78),(.44,.82),(.46,.7),(.24,.4)],orange,24,True,lambda i,j:navy if j<2 or j>4 else gold if j==2 else red)
    for q in range(10):ball(b+polar(tau*q/10)*.83+Z*.35,.085,AMBER,7,4)
    o=finish(name,b,tl);o.rotation_euler.y=lean;return o
def tface(name,k,tl):
    """hungry faces, so the twisters look like they hunt"""
    b,lean=seat(k);start();c=b+Z*.3
    for q in(-1,1):
        n=(F+X*q*.18-Z*.05).normalized();w0=Z.cross(n).normalized();w=n.cross(w0);p=c+Z*2.75+F*1.2+X*q*.43
        ball(p,(.5,.55,.3),navy,18,9,(w0,w,n));ball(p+n*.09,(.43,.48,.27),ENAM,18,9,(w0,w,n));ball(p+n*.3-w0*q*.08-w*.07,(.22,.26,.1),rub,14,7,(w0,w,n));ball(p+n*.39-w0*q*.0+w*.05,.07,ENAM,7,4)
        a=q*.42;U=w0*cos(a)+w*sin(a);e=p+w*.42+n*.2;tube([e+U*v*.6 for v in(-1,-.5,0,.5,1)],[.05,.12,.14,.12,.05],navy,8)
    p=c+Z*1.98+F*1.02;fw=(F-Z*.35).normalized();slab(p,X,Z,fw,[(-.5,.2),(-.3,-.14),(0,-.24),(.3,-.14),(.5,.2),(0,.08)],.14,navy,.02)
    for q in(-1,1):box(p+X*q*.18+Z*.02+F*.08,(.15,.09,.17),ENAM,.01)
    o=finish(name,b,tl);o.rotation_euler.y=lean;return o

def bolt3(p,d,L,m=yellow):
    """chunky lightning bolt pointing along d in the fan plane"""
    d=V(d).normalized();t=F.cross(d)
    slab(p+d*L/2,t,d,F,[(-.17*L,-.5*L),(.1*L,-.5*L),(.02*L,-.12*L),(.2*L,-.1*L),(-.05*L,.5*L),(-.02*L,.06*L),(-.2*L,.04*L)],.2,m,.03,side=orange)
def stormgear(tl):
    start()
    for a,L in((.0,1.5),(-.39,1.4),(pi,1.5),(pi+.39,1.4)):bolt3(C+F*.75+ring3(a)*4.3,ring3(a+.06),L)
    p=C+Z*5.98+F*-.3
    for s in(-1,1):rod(p+X*s*.55-Z*2.1,p+X*s*.55,.08,navy,8)
    sign(p,(F+Z*.12),1.9,1.9,CAT6,navy,.2,r=.16)
    for s in(-1,1):
        q=p+X*s*.92-Z*1.05+F*.1;rod(q,p-Z*.35,.07,navy,7);level(0,.3,.2,navy,.04,16,q);lat(q+Z*.08,Z,[(0,.28),(.3,.28),(.46,.18),(.52,.02)],HOT,14);ring(q+Z*.2,Z,.29,.03,steel,14,5)
    finish('GF_H6_StormGear',C,tl)
def debris(tl):
    # everything he has already swallowed
    c=P(0,-.35,6.55);start()
    def at(a,r=5.1,h=0):return c+polar(a)*(r+.35)+Z*(h+.35*sin(a*3))
    board(at(.35,5.05,.2),polar(.35+1.2),Z+Z*.3);board(at(2.55,5.2,.1),polar(2.55-1.0),Z-X*.4,1.9,ENAM,red);board(at(4.35,4.95,.0),polar(4.35+.9),Z+X*.5,1.8,yellow,deep)
    # beach umbrella
    p=at(1.35,5.25);d=(polar(1.35)+X*.4+Z*.35).normalized();lat(p,d,[(0,.95),(.18,.82),(.36,.5),(.46,.05)],red,12,False,lambda i,j:ENAM if i%2 else red);lat(p,d,[(.44,.05),(.3,.5),(.13,.8),(0,.95)],orange,12,False);rod(p-d*1.1,p+d*.55,.045,gold,7)
    # lifebuoy, cooler, palm frond, road sign, duck
    q=at(1.95,5.0,.2);ring(q,Z+X*.6+Z*.3,.42,.15,red,24,8,lambda i,j:ENAM if i%6<3 else red)
    q=at(3.2,5.1,.1);ax=frame(polar(.6)+Z*.4);box(q,(.8,.55,.5),aqua,.05,ax);box(q+ax[2]*.3,(.86,.6,.14),ENAM,.04,ax);tube([q+ax[0]*.42*x+ax[2]*(.36+.28*y) for x,y in((-1,0),(-.9,.7),(0,1),(.9,.7),(1,0))],.035,red,6)
    q=at(5.45,5.1,.1);d=polar(5.2);rod(q-d*.8,q+d*.6,.05,steel,7);sign(q+d*.75,Z,.72,.72,DOWN,navy,.07,ax=(d.cross(Z),d,Z))
    q=at(3.8,5.2,.1);d=(polar(3.4)+Z*.2).normalized();u=Z.cross(d)
    for k in range(9):
        t=k/8;z=q+d*(t*1.6-.8);
        for sg in(-1,1):slab(z+u*sg*.28*sin(pi*(.15+t*.8)),u*sg,d,Z,[(-.28,-.07),(.34,.1),(-.28,.09)],.04,aqua if k%2 else deep)
    rod(q-d*.9,q+d*.8,.045,wood,7)
    q=at(5.9,5.15,.15);ball(q,(.42,.34,.3),yellow,12,7);ball(q+X*.26+Z*.36,(.24,.23,.23),yellow,10,6);slab(q+X*.54+Z*.32,X,Y,Z,[(-.1,-.12),(.14,-.07),(.14,.07),(-.1,.12)],.07,orange)
    for sg in(-1,1):ball(q+X*.38+Z*.44+Y*sg*.15,.05,rub,6,4)
    # his own scarf went too
    pts=[at(4.75+.55*t,5.2+.2*sin(t*8),.3*sin(t*6)) for t in [i/16 for i in range(17)]];strip(pts,lambda t:.26,.08,lambda i,j:ENAM if j%4==0 else KNIT,lambda t:Z+Z*.4*sin(t*5))
    finish('GF_H6_Debris',c,tl)
def h6(yw,tl):                            # Category 6
    start()
    duct(lambda i,j:yellow if j==2 else storm if (i//2)%4 else navy,lambda i,j:navy)
    lip(lambda i,j:yellow if (i+j//3)%8<4 else navy,1.47,3.42,.45);hoop(C,F,1.08,3.86,.26,steel);hoop(C,F,-.6,3.86,.2,red);hoop(C,F,.2,3.8,.14,yellow)
    side_marks(STORM);crown(STORM);petals(storm,HAZ,red,yellow)
    finish('GF_H6_Shroud',C,tl)
    contra('GF_H6_RotorFront',.95,9,lambda i,j:HOT if j>6 else yellow if j==6 else storm,red,yellow,tl,1)
    jaw('GF_H6_Jaw',tl,storm,navy,yellow,navy,steel,red,True)
    # the storm itself: a spiral hurricane turning over his head, open in the eye
    c=P(0,-.35,7.75);start();random.seed(6)
    def shade(n0,lo,hi):                 # dark belly, sunlit top
        for q in range(n0,len(fs_())):
            f=fs_()[q];lib.uvs[q]=[((2+.3+.4*(e%2))/4,(1+.03+.94*max(0,min(1,(vs_()[v].z-lo)/(hi-lo))))/4) for e,v in enumerate(f)]
    lat(c,Z,[(-.5,1.7),(-.75,2.3),(-.55,3.2),(.0,3.6),(.7,3.1),(1.05,2.4),(.75,1.75),(.0,1.4)],CLOUD,40,False,None,0,True)
    A=6
    for k in range(A):
        big=k%2==0;L=3.4 if big else 2.4;N=15;pts=[]
        for i in range(N+1):
            t=i/N;a=tau*k/A+t*(1.7 if big else 1.35);pts.append(c+polar(a)*(2.75+L*t**.85)+Z*(.12-.3*t*t))
        rr=lambda t,b=big:(1.2 if b else .92)*(1-t)**.6+.03
        tube(pts,rr,CLOUD,10)
        for i in range(1,N-2,2 if big else 3):
            t=i/N;r=rr(t);d=polar(random.uniform(0,tau));ball(pts[i]+Z*r*.36+d*r*.42,(r*.92,r*.84,r*.86),CLOUD,10,6)
    for k in range(11):
        a=tau*k/11;r=.62+.2*(k%3);ball(c+polar(a)*(2.45+.45*(k%2))+Z*(.5+.22*(k%3)),(r*1.4,r*1.25,r*1.2),CLOUD,12,7)
    shade(0,c.z-.95,c.z+1.2)
    for k in range(A):                   # white wind streaks riding the arms
        big=k%2==0;L=3.4 if big else 2.4;N=14
        tube([c+polar(tau*k/A+.3+t*(1.7 if big else 1.35))*(3.05+L*t**.85)+Z*(1.12-1.25*t) for t in [i/N for i in range(N+1)]],lambda t:.02+.13*sin(pi*t),ENAM if big else wind,6)
    for k in range(5):                   # lightning dropping out of the belly
        a=tau*k/5+.5;d=polar(a);p=c+d*4.1-Z*.45
        slab(p-Z*.85,Z.cross(d),-Z,d,[(-.17*1.9,-.95),(.1*1.9,-.95),(.02*1.9,-.23),(.2*1.9,-.19),(-.05*1.9,.95),(-.02*1.9,.11),(-.2*1.9,.08)],.2,yellow,.03,side=orange)
    finish('GF_H6_Hurricane',c,tl)
    debris(tl)
    stormgear(tl)
    start()
    start()
    for s in(-1,1):
        lid(s,.06,0,red);e=EYE[0 if s<0 else 1];u,w,n=eyeax(s);a=-s*.42;U=u*cos(a)-w*sin(a);W=u*sin(a)+w*cos(a)
        for k in range(5):
            t=(k-2)/2;ball(e+W*(.86+.12*(1-t*t))+U*t*.95+n*.42,(.34,.33,.32) if k%2 else (.44,.38,.42),CLOUD,8,5,uv=lambda i,j:[(.3,.55+j*.09),(.5,.55+j*.09),(.5,.64+j*.09),(.3,.64+j*.09)])
        q=e+n*.5-u*s*.15-w*.06;ring(q+n*.17,n,.3,.035,yellow,18,5);ring(q+n*.2,n,.17,.03,yellow,14,5)
    return finish('GF_H6_Brows',C+F*.98+Z*4.0,tl)

# ---------------------------------------------------------------- TAILWIND
def t1(root):                             # boost station: two tall glowing tanks you can spot across the map
    start();c=V((-3.32,-1.98,0))
    box(c+Z*.12,(1.16,1.1,.24),navy,.05);box(c+Z*.98,(1.02,.86,1.5),aqua,.08,radius=.18);box(c+Z*1.78,(1.14,.98,.2),orange,.05,radius=.18);box(c+Z*.36,(1.1,.94,.2),orange,.04,radius=.18)
    sign(c+F*.44+Z*1.08,F,.92,.92,BOOST,navy,.08)
    tube(catmull([c+V((-.5,.05,1.5)),c+V((-.59,-.05,1.2)),c+V((-.58,-.15,.6)),c+V((-.55,-.35,.5)),c+V((-.54,-.42,1.0))],4),.075,rub,8);box(c+V((-.55,-.46,1.12)),(.16,.26,.34),red,.03);rod(c+V((-.55,-.55,1.2)),c+V((-.55,-.86,1.04)),.05,steel,7)
    def tank(q,z0,z1,r):
        lat(q,Z,[(z0,r*.9),(z0+.06,r),(z1-.35,r),(z1-.12,r*.8),(z1,r*.35)],CYAN,20)
        for z in(z0+.06,(z0+z1)/2-.1,z1-.4):level(z,r+.06,.15,navy,.03,20,q)
        for k in range(4):e=q+polar(tau*k/4+.78)*(r+.05);rod(e+Z*z0,e+Z*(z1-.35),.045,gold,6)
        level(z1,r*.5,.16,gold,.03,14,q);rod(q+Z*z1,q+Z*(z1+.3),.08,navy,8);level(z1+.34,.2,.07,red,.02,12,q)
    tank(c,1.88,4.1,.46)
    c=V((3.32,-1.98,0));box(c+Z*.12,(1.16,1.1,.24),navy,.05);level(.5,.56,.55,orange,.06,20,c);tank(c,.78,3.75,.46);sign(c+F*.56+Z*1.62,F,.74,.74,BOOST,navy,.08)
    for s in(-1,1):tube(catmull([V((s*3.32,-1.55,3.05)),V((s*2.9,-1.2,3.1)),V((s*2.2,-1.0,3.35)),V((s*1.35,-.6,3.98))],5),.085,CYAN,8);
    return finish('GF_T1_BoostStation',O,root)

def t2(root,yw):                          # springs: much higher jumps
    start()
    z0=4.3;z1=TT.z+RISE;rod(Z*(TT.z-.15),Z*(z1+.02),.5,steel,18);rod(Z*(TT.z-.1),Z*(TT.z+.45),.62,navy,20,.04)
    coil(Z*z0,Z,1.12,.17,z1-z0-.12,4.2,red,20,9,colors=lambda i,j:yellow if (j//5)%2 else red);level(z1-.05,1.22,.14,navy,.04,28);level(z0+.0,1.3,.12,gold,.03,28)
    for s in(-1,1):
        c=V((s*3.2,1.85,0));level(.12,.68,.24,navy,.05,20,c);level(.28,.58,.1,gold,.03,20,c)
        coil(c+Z*.36,Z,.44,.1,1.3,3.6,red,14,8);rod(c+Z*.3,c+Z*1.6,.14,steel,10);level(1.72,.66,.14,navy,.04,20,c);level(1.82,.6,.08,yellow,.02,20,c)
        level(1.89,.34,.06,red,.01,18,c)
        arrow(c+Z*3.15,X,Z,F,2.5,1.5,.38,yellow,orange,.07,.52,.42)
        for q in(-1,1):arrow(c+Z*3.25+F*q*.2,X,Z,F*q,1.75,.95,.04,red,None,0,.52,.36)
    return finish('GF_T2_JumpSprings',O,root)

def t3(tl):                               # sky vacuum: pulls flyers down
    start()
    duct(lambda i,j:gold if j<2 else yellow if j==2 else ivory if (i//4)%4==0 else aqua)
    hoop(C,F,1.13,3.79,.22,navy);hoop(C,F,-.55,3.79,.14,yellow);lip(lambda i,j:aqua if (i+4)%16<8 else ivory,1.42,3.43,.37);latches()
    side_marks(DOWN);p=C+F*.0;crown(DOWN);finish('GF_T3_Shroud',C,tl)
    start()
    def horn(path,d,L,r1,n,lobes,base,arrowL):
        """petalled gramophone horn. path is the bent neck, d where the mouth looks"""
        d=V(d).normalized();N_=catmull(path,5);tube(N_,lambda t:base*(1-.12*sin(pi*t)),navy,18)
        o=V(path[-1]);u,v,_=frame(d);k=n//lobes
        def rw(z,r,e):return [o+d*(L*z+.14*r1*e*abs(cos(pi*i/k))*0)+(u*cos(tau*i/n)+v*sin(tau*i/n))*r*(1+e*(abs(sin(pi*i/k))-.6)) for i in range(n)]
        prof=[(-.04,base),(.2,base*1.02),(.42,r1*.30),(.6,r1*.45),(.76,r1*.65),(.9,r1*.86),(1.0,r1)]
        rows=[rw(z,r,.16*max(0,q-1)/5) for q,(z,r) in enumerate(prof)]+[rw(z-(.0 if q>3 else .02),r*.95,.16*max(0,q-1)/5) for q,(z,r) in list(enumerate(prof))[:2:-1]]+[rw(.3,base*.8,0)]
        join(rows,aqua,n,True,True,False,lambda i,j:(aqua if (i//k)%2 else ivory) if j<6 else gold if j==6 else (aqua if (i//k)%2 else ivory) if j<9 else red if (i//k)%2 else orange)
        lip_=[o+d*(L*.985)+(u*cos(tau*i/n)+v*sin(tau*i/n))*r1*.985*(1+.16*(abs(sin(pi*i/k))-.6)) for i in range(n)];tube(lip_,.035*r1+.03,gold,8,True)
        for q in range(2):lat(o,d,[(L*(.02+.16*q),base+.04),(L*(.02+.16*q)+.05,base+.09),(L*(.02+.16*q)+.12,base+.04)],gold,20,False)
        sd=d.cross(X).normalized() if abs(d.x)<.5 else d.cross(Y).normalized();side=d.cross(sd)
        arrow(o+d*(L*.98),side,-d,sd,arrowL,arrowL*.72,arrowL*.2,navy,yellow,.05,.52,.42);arrow(o+d*(L*.98)+sd*arrowL*.105,side,-d,sd,arrowL*.8,arrowL*.52,.05,yellow,None,0,.52,.4);arrow(o+d*(L*.98)-sd*arrowL*.105,side,-d,sd,arrowL*.8,arrowL*.52,.05,yellow,None,0,.52,.4)
    rod(C+Z*3.5+Y*.6,C+Z*4.0+Y*.6,.85,navy,24,.05);level(0,.7,.12,gold,.03,24,C+Z*4.02+Y*.6)
    horn([P(0,-.6,3.7),P(0,-.75,4.5),P(0,-.85,5.2),P(0,-.62,5.75)],Z*.8+F*.6,2.55,2.95,48,8,.55,2.5)
    for s in(-1,1):horn([P(s*3.5,-.12,-.25),P(s*3.9,-.1,-.27),P(s*4.2,.0,-.25)],X*s*.88+F*.47,1.5,1.32,32,8,.3,1.15)   # below the Hurricane 2 engines
    finish('GF_T3_SkyVacuum',C,tl)
    # anchors: what goes up comes down
    start()
    for s in(-1,1):
        k0=len(vs_());o=C+X*s*3.85+Z*-1.5+F*.12;q=o-Z*1.05;beam(C+X*s*3.2+Z*-1.42+F*.12,o,(.2,.24),navy,.03);k0=len(vs_());rod(q+Z*1.05-X*s*.1,q+Z*1.05+X*s*.14,.2,gold,12,.03)
        for k in range(5):ring(q+Z*(.86-k*.2),X if k%2 else Y,.09,.032,steel,9,5)
        w=q-Z*1.0;ring(w+Z*.78,X,.2,.06,gold,16,6);rod(w-Z*.75,w+Z*.62,.13,gold,10,.02);rod(w+Z*.42-Y*.42,w+Z*.42+Y*.42,.08,gold,8,.02)
        tube([w+Y*.85*sin(t)-Z*(.1+.72*cos(t)) for t in [(i/10*2-1)*1.25 for i in range(11)]],lambda t:.07+.09*sin(pi*t),gold,9)
        for g in(-1,1):e=w+Y*g*.8-Z*.28;slab(e,Y*g,Z,X,[(-.3,-.12),(.12,-.16),(.06,.36)],.22,gold,.03)
        for k in range(k0,len(vs_())):vs_()[k]=o+(vs_()[k]-o)*.72
    finish('GF_T3_Anchors',C,tl)
    # snagged kite
    start();c=P(1.9,-.2,6.9);ax=[V(q).normalized() for q in((.62,.0,-.78),(-.35,.85,-.3))];ax.append(ax[0].cross(ax[1]));u,v,w=ax
    N=16;R=2.3;rows=[]
    for i in range(N+1):
        t=i/N*2-1;a=t*1.45;e=u*sin(a)+w*cos(a);ch=1.55*(1-abs(t)**2.4*.72);rows.append([c+e*R+v*(-ch*.5),c+e*(R+.16)+v*(-ch*.15),c+e*(R+.05)+v*ch*.5,c+e*(R-.0)+v*ch*.5,c+e*(R+.1)-v*ch*.15,c+e*(R-.05)-v*ch*.5])
    with outward():join(rows,KITE,6,True,True,False,None,lambda i,j:[(i%3/3,j/N),(i%3/3+.33,j/N),(i%3/3+.33,(j+1)/N),(i%3/3,(j+1)/N)])
    tube([r[0] for r in rows],lambda t:.04+.09*sin(pi*t),ENAM,8)
    for i in(2,5,8,11,14):tube([rows[i][0]+(rows[i][0]-c).normalized()*.03,rows[i][1]+(rows[i][1]-c).normalized()*.05,rows[i][2]+(rows[i][2]-c).normalized()*.03],.05,ENAM,6)
    bar=P(3.3,-1.9,4.6)
    for r in(rows[0][0],rows[0][3],rows[-1][0],rows[-1][3]):tube([r,(r+bar)/2-Z*.15,bar],.018,ivory,4)
    rod(bar-X*.4,bar+X*.4,.055,navy,8);rod(bar-X*.38,bar-X*.16,.07,red,8);rod(bar+X*.16,bar+X*.38,.07,red,8)
    finish('GF_T3_CaughtKite',C,tl)
    start();lid(-1,.32,-.22);lid(1,.32,-.22);brow(-1,.86,-.3,1.05);brow(1,.86,-.3,1.05)
    return finish('GF_T3_Brows',C+F*.98+Z*4.0,tl)

def horseshoe(w,top,floor=.06,k=12):
    """outline of the tunnel mouth, left foot over the arch to right foot"""
    zc=top-w;return [(-w,floor),(-w,zc*.5+floor*.5)]+[(-w*cos(pi*i/k),zc+w*sin(pi*i/k)) for i in range(k+1)]+[(w,zc*.5+floor*.5),(w,floor)]
def t4(root):                             # drive-through wind tunnel
    start();n=len(horseshoe(1,2));L=3.42;M=14
    def loop(y,w,top,t):return [V((a,y,b)) for a,b in horseshoe(w,top)]+[V((a,y,b)) for a,b in horseshoe(w+t,top+t)[::-1]]
    with outward():
        rows=[loop(-L+2*L*j/M,1.86,3.5,.34) for j in range(M+1)]
        join(rows,aqua,2*n,True,True,False,lambda i,j:(ivory if j%2 else aqua) if i<n-1 else navy if i in(n-1,2*n-1) else (ivory if j in(3,10) else orange if j in(4,9) else aqua))
    box(Z*.05,(3.75,2*L+.7,.1),navy,.03)
    for s in(-1,1):
        for y in(-2.6,-.9,.9,2.6):
            p=[(a,b) for a,b in horseshoe(2.24,3.9)];tube([V((a,y,b)) for a,b in p],.09,navy if abs(y)>1 else gold,7)
        # bell mouths
        for d,(w,tp,r,m) in enumerate(((2.05,3.7,.24,red),(2.28,3.93,.17,yellow))):
            P_=[V((a,s*(L+.08+(.2 if d==0 else -.08)),b)) for a,b in horseshoe(w,tp,.1,16)];tube(P_,r,m,10,colors=(lambda i,j:ivory if j%4<2 else red) if d==0 else None)
        for a in(-2.06,2.06):box(V((a,s*(L+.18),.2)),(.72,.62,.4),navy,.07)
    for q in range(6):                      # chevrons all point the way you get shot out (forward, -Y)
        y=2.75-q*1.1
        sticker(V((0,y,.106)),Z,1.5,.95,UP,ax=(-X,-Y,Z))
    for q in range(3):
        y=2.1-q*2.1;p=horseshoe(1.8,3.44,.3,12);tube([V((a,y,b)) for a,b in p],.05,CYAN if q!=1 else AMBER,6)
    # saddle up to the neck
    slab(Z*3.62,X,Y,Z,[(1.55*cos(tau*i/24),1.55*sin(tau*i/24)) for i in range(24)],.66,navy,.06);level(3.86,1.6,.12,orange,.03,32)
    for s in(-1,1):
        for y in(-1,1):beam(V((s*1.25,y*1.1,3.75)),V((s*2.3,y*1.75,1.9)),(.24,.24),wood,.03);bolt(V((s*2.3,y*1.75,1.95)),X*s,.1,gold)
    # front marquee arrow + name
    sign(V((0,-3.45,4.5)),F,1.3,1.3,badge,navy,.18)
    for i in range(4):
        c=corner(i);a=c*3.38+Z*.93;b=V((c.x*2.3,c.y*2.62,1.7));tube([a.lerp(b,t/6)-Z*.08*sin(pi*t/6) for t in range(7)],.06,rope,7);ring(c*3.38+Z*.95,Z,.23,.06,rope,14,6)
    # blower housings on the flanks
    for s in(-1,1):
        q=V((s*2.62,0,1.75));lat(q-X*s*.42,X*s,[(0,1.0),(.62,1.0),(.86,1.12),(.95,1.02),(.9,.86),(.3,.84),(.3,.2)],red,32,False,lambda i,j:navy if j in(4,5) else ivory if j==1 else yellow if j in(2,3) else red)
        for k in range(3):beam(q+X*s*.05,q+X*s*.05+(Y*cos(k*tau/3+.5)+Z*sin(k*tau/3+.5))*.9,(.1,.1),steel)
    finish('GF_T4_WindTunnel',O,root)
    for s,nm in((-1,'L'),(1,'R')):
        c=V((s*2.62,0,1.75))+X*s*.28;start();lat(c,X*s,[(-.14,.24),(.06,.24),(.2,.15),(.26,.02)],red,16)
        for k in range(6):blade(c,X*s,tau*k/6,.18,.8,lambda t:.24+.3*t,lambda t:radians(40),lambda t:.3*t,.05,lambda i,j:yellow if j>2 else ENAM,4,1,8)
        finish('GF_T4_Blower_'+nm,c,root)

def pin_at(k):return polar(pi/4+k*pi/2)*4.05+Z*4.75
def t5(root):                             # compass arms: towers around him reach farther
    start()
    lat(O,Z,[(4.02,1.5),(4.08,1.78),(4.24,1.82),(4.34,1.7),(4.34,1.4)],yellow,40,True,lambda i,j:navy if j in(0,) else yellow)
    for k in range(16):box(polar(tau*k/16)*1.82+Z*4.17,(.06,.12,.1),red,0,(Z.cross(polar(tau*k/16)),polar(tau*k/16),Z))
    for k in range(4):
        d=polar(pi/4+k*pi/2);u=Z.cross(d);a=d*1.65+Z*4.2;b=pin_at(k);v=(b-a).normalized();w=u.cross(v)*-1
        if w.z<0:w=-w
        beam(a,b-v*.1,(.24,.2),navy,.04)
        for q in range(3):box(a+v*(.55+q*.55),(.62,.16,.08),ivory if q%2 else red,.02,(u,v,w))
        # signal arcs rippling outwards
        for q in range(3):
            r=.95+.36*q;tube([b+Z*.12+d*(r*cos(g)-.1)+u*r*sin(g) for g in [radians(-52+104*i/10) for i in range(11)]],.055,CYAN,6)
        rod(b-Z*.24,b+Z*1.5,.12,red,10,.02);ball(b+Z*1.52,.17,navy,9,5)
        arrow(b+d*.72+Z*.0,u,d,Z,1.6,1.4,.26,yellow,orange,.06,.62,.42)
    finish('GF_T5_CompassArms',O,root)
    for k in range(4):
        d=Y if k<2 else -Y;c=pin_at(k)+Z*1.52+d*.42;start();rod(c-d*.24,c+d*.16,.14,gold,10,.02);ball(c+d*.18,.2,red,10,6);u=Z.cross(d)
        for q in range(8):
            a=q*tau/8;e=u*cos(a)+Z*sin(a);t=u*cos(a+pi/2)+Z*sin(a+pi/2);m=(red,ENAM,yellow,ENAM,aqua,ENAM,orange,ENAM)[q]
            with outward():
                b=len(vs_());top=[c+e*.12,c+e*1.27-t*.1,c+e*1.17+t*.54+d*.1,c+e*.62+t*.56+d*.32];vs_().extend(top);vs_().extend([p-d*.06 for p in top])
                for f in((0,1,2),(0,2,3),(6,5,4),(7,6,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)):face([b+x for x in f],m,None,False)
        finish('GF_T5_Pinwheel_%d'%(k+1),c,root)

def toy(c,f,up,k=1.):
    """the hero buggy as a winged fairground car"""
    f=V(f).normalized();s=f.cross(V(up)).normalized();w=s.cross(f);p=lambda x,y,z:c+(s*x+f*y+w*z)*k
    B=lambda q,sz,m,b=.03,r=0:box(p(*q),tuple(v*k for v in sz),m,b*k,(s,f,w),r*k)
    slab(c,f,w,s,[(a*k,b*k) for a,b in((-.72,-.12),(.78,-.12),(.86,.08),(.7,.24),(.2,.32),(-.45,.34),(-.75,.22))],.66*k,orange,.07*k)
    B((0,.42,.29),(.2,.66,.05),aqua,.01);B((0,-.12,.36),(.5,.5,.08),navy,.02);B((0,-.3,.5),(.44,.12,.34),navy,.03)
    for x in(-1,1):
        tube([p(x*.3,-.42,.3),p(x*.28,-.38,.74),p(x*.28,.08,.74),p(x*.3,.26,.34)],.045*k,navy,6)
        for y in(-.5,.55):rod(p(x*.34,y,-.12),p(x*.62,y,-.12),.27*k,rub,12,.05*k);rod(p(x*.6,y,-.12),p(x*.645,y,-.12),.13*k,gold,8)
        n=(f+w*.35).normalized();ball(p(x*.22,.8,.2),(.15*k,.15*k,.1*k),ENAM,10,6,(s,s.cross(n),n));ball(p(x*.2,.88,.22),.07*k,rub,7,4)
        for z,l in((.02,.98),(.8,.9)):
            box(p(x*(.3+l/2),-.05,z),(l*k,.56*k,.07*k),red if z<.5 else ENAM,.02*k,(s,f,w),.12*k);box(p(x*(.3+l*.72),-.05,z),(.14*k,.575*k,.085*k),ENAM if z<.5 else red,.0,(s,f,w))
        for y in(-.22,.14):rod(p(x*.98,y,.02),p(x*.98,y,.8),.025*k,navy,5)
    B((0,-.05,.8),(.7,.56,.07),ENAM,.02);B((0,-.78,.42),(.06,.3,.4),red,.02);B((0,-.8,.3),(.8,.26,.05),yellow,.01)
    rod(p(0,.84,.05),p(0,1.02,.05),.09*k,gold,8);box(p(0,.98,.05),(.82*k,.05*k,.12*k),yellow,.01,(s*.8+w*.6,f,(s*-.6+w*.8)))
def t6(root,tl):                          # Flying Circus
    start()
    duct(lambda i,j:gold if j<2 else red if (i//4)%2 else ivory,lambda i,j:navy)
    hoop(C,F,1.1,3.84,.3,gold);hoop(C,F,-.6,3.84,.24,gold);lip(lambda i,j:red if (i//4)%2 else ivory,1.45,3.43,.4)
    for k in range(32):
        d=ring3(tau*(k+.5)/32);ball(C+F*1.12+d*3.92,.125,AMBER,8,5)
    side_marks(ACE);finish('GF_T6_CircusShroud',C,tl)
    start()
    for s in(-1,1):
        for z,x1 in((1.05,5.65),(-.28,5.85),(-1.6,5.65)):
            x0=sqrt(3.7**2-z*z)-.12;w=x1-x0;c=P(s*(x0+x1)/2,.25,z)
            slab(c,X,F,Z,[(a,b) for a,b in rect(w,2.05,.42,4)],.24,red,.07,True,top=red,bot=ENAM)
            for q in range(1,3):box(c+X*s*(-w/2+w*q/3),(.16,2.07,.27),ENAM,.02,(X,F,Z))
            tube([P(s*(x1-.02),y,z) for y in(-.55,.25,1.05)],.09,gold,7)
            ball(P(s*(x1+.03),.25,z),.12,AMBER if z!=-.28 else HOT,8,5)
        for y in(-.35,.85):
            for x in(4.35,5.3):rod(P(s*x,y,-1.6),P(s*x,y,1.05),.06,wood,7)
        for z in(-.94,.385):
            for q in(-1,1):rod(P(s*4.35,.85,z-q*.6),P(s*5.3,.85,z+q*.6),.022,steel,5)
        sticker(P(s*4.95,.25,1.05)+Z*.126,Z,1.12,1.12,ACE,True)
        # propeller pods on the middle wing
        c=P(s*4.85,1.25,-.28);lat(c,F,[(-.5,.2),(-.3,.3),(.25,.3),(.45,.18),(.5,.02)],yellow,14)
        box(c+F*.32,(1.5,.05,.2),ENAM,.02,((X+Z*.5*s).normalized(),F,(Z-X*.5*s).normalized()));
    finish('GF_T6_TriplaneWings',C,tl)
    # big-top carousel: the tent spins and the flying buggies swing under it
    o=P(0,-.6,3.75);start();level(0,.75,.4,navy,.05,28,o);level(.24,.6,.12,gold,.03,24,o);rod(o,o+Z*3.1,.3,ivory,16);
    candy(o.z+.3,o.z+2.75,.31,16,8,2.2,red,ENAM,2);
    for q in range(len(vs_())-16*9,len(vs_())):vs_()[q]=vs_()[q]+V((o.x,o.y,0))
    finish('GF_T6_Mast',C,tl)
    hub=o+Z*3.0;start();n=48;top=hub+Z*.75
    aw=lambda i,r,z:top+polar(tau*i/n)*r+Z*z
    sc=lambda i:.27*abs(sin(i*pi/4))
    with outward():join([[aw(i,.07,2.3) for i in range(n)],[aw(i,.62,1.5) for i in range(n)],[aw(i,1.75,.74) for i in range(n)],[aw(i,3.0,.17) for i in range(n)],[aw(i,3.7,0) for i in range(n)],[aw(i,3.76,-.42-sc(i)) for i in range(n)],[aw(i,3.66,-.42-sc(i)) for i in range(n)],[aw(i,3.58,-.07) for i in range(n)],[aw(i,.3,.1) for i in range(n)]],red,n,True,True,False,lambda i,j:(red if (i//4)%2 else ENAM) if j<6 else orange)
    ring(top+Z*.0,Z,3.73,.1,gold,44,6)
    for k in range(18):ball(top+polar(tau*(k+.5)/18)*3.87-Z*.02,.14,AMBER,8,4)
    rod(top+Z*2.2,top+Z*3.4,.06,gold,7);ball(top+Z*2.34,.2,gold,10,6);slab(top+Z*3.05+X*.6,X,Z,Y,[(-.57,.33),(-.57,-.33),(.7,0)],.05,yellow)
    rod(hub-Z*.1,top+Z*.2,.38,navy,18,.05)
    for k in range(3):
        a=tau*k/3+.5;d=polar(a);t=Z.cross(d);e=hub+d*4.05-Z*.75
        for g in(-1,1):rod(top+d*3.45+t*g*.5-Z*.05,e+t*g*.35-d*.15+Z*.95,.035,gold,6)
        beam(hub+d*.3+Z*.1,top+d*3.5-Z*.12,(.15,.15),red,.02)
        toy(e,t,(Z-d*.38),1.38)
    finish('GF_T6_Carousel',hub,tl)
    # bunting swagged between the compass arms
    start()
    for k in range(4):
        a=pin_at(k)+Z*.1;b=pin_at((k+1)%4)+Z*.1;m=(a+b)/2;out=V((m.x,m.y,0)).normalized();N=12
        pts=[a.lerp(b,i/N)-Z*.3*sin(pi*i/N)+out*.15*sin(pi*i/N) for i in range(N+1)];tube(pts,.03,ivory,5)
        for i in range(1,N):
            p=pts[i];t=(pts[i+1]-pts[i-1]).normalized();slab(p-Z*.2,t,Z,t.cross(Z),[(-.2,.19),(0,-.22),(.2,.19)],.035,(red,yellow,ENAM,aqua)[i%4])
    finish('GF_T6_Bunting',O,root)
    start();lid(-1,.12,.0);lid(1,.12,.0);brow(-1,1.0,.12,1.1,fat=.2);brow(1,1.0,.12,1.1,fat=.2)
    return finish('GF_T6_Brows',C+F*.98+Z*4.0,tl)

def build(b,y,t):
    h1(t);h2(t);h3(t)
    launcher('GF_H4_Launcher',0,t);twister('GF_H4_Tornado',0,t)
    for k,nm in((-1,'L'),(1,'R')):launcher('GF_H5_Launcher_'+nm,k,t);twister('GF_H5_Tornado_'+nm,k,t,3.7,1.3);tface('GF_H5_Face_'+nm,k,t)
    h6(y,t);t1(b);t2(b,y);t3(t);t4(b);t5(b);t6(b,t)

CORE='Base Pedestal Yaw Scarf ScarfTail Tilt Shroud Cage Rotor Face Moustache Brows'.split()
TIERS={ # tier: (show, hide)
'H1':('H1_LongNozzle',''),
'H2':('H2_Engines H2_Rotor','Rotor'),
'H3':('H3_Shroud H3_RotorFront H3_RotorBack H3_Jaw H3_Updraft_L H3_Updraft_R H3_BeachBall H3_FloatBoard H3_Brows','Shroud Cage H2_Rotor Brows'),
'H4':('H4_Launcher H4_Tornado',''),
'H5':('H5_Launcher_L H5_Launcher_R H5_Tornado_L H5_Tornado_R H5_Face_L H5_Face_R','H4_Launcher H4_Tornado'),
'H6':('H6_Shroud H6_Jaw H6_RotorFront H6_Hurricane H6_Debris H6_StormGear H6_Brows','H3_Shroud H3_RotorFront H3_RotorBack H3_Jaw H3_Updraft_L H3_Updraft_R H3_BeachBall H3_FloatBoard H3_Brows ScarfTail'),
'T1':('T1_BoostStation',''),
'T2':('T2_JumpSprings',''),
'T3':('T3_Shroud T3_Anchors T3_SkyVacuum T3_CaughtKite T3_Brows','Shroud Brows'),
'T4':('T4_WindTunnel T4_Blower_L T4_Blower_R','Pedestal'),
'T5':('T5_CompassArms T5_Pinwheel_1 T5_Pinwheel_2 T5_Pinwheel_3 T5_Pinwheel_4',''),
'T6':('T6_CircusShroud T6_TriplaneWings T6_Mast T6_Carousel T6_Bunting T6_Brows','T3_Shroud T3_Anchors T3_SkyVacuum T3_CaughtKite T3_Brows'),
}
def state(h,t):
    """visible part names for h tiers of Hurricane and t of Tailwind (one of them must be <= 2)"""
    assert min(h,t)<=2;on=set(CORE)
    for k in [f'H{i}' for i in range(1,h+1)]+[f'T{i}' for i in range(1,t+1)]:
        a,b=TIERS[k];on|=set(a.split());on-=set(b.split())
    return {'GF_'+n for n in on}
