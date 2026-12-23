"""Gusto 03, the base tower. Front is -Y. All numbers are metres in world space at rest."""
from lib import *
import lib
D=-.42              # neck height trim, literals below 6.5 m in the head were laid out before it
C=Z*(10.1+D)          # centre of the fan
H=Z*(5.95+D)          # nod hinge, right under the shroud
TT=Z*(5.35+D)         # turntable
def ring3(a):return X*cos(a)+Z*sin(a)      # direction inside the fan plane; pi/2 is up
def corner(i):
    a=pi/4+i*pi/2;return V((copysign(1,cos(a)),copysign(1,sin(a)),0))

def base():
    start()
    for i in range(4):
        c=corner(i);p=c*3.38;d=c.normalized();u=Z.cross(d)
        box(p+Z*.16,(1.05,1.05,.32),navy,.07);box(p+Z*.36,(.92,.92,.14),steel,.04)
        for a in(-1,1):
            for b in(-1,1):bolt(p+X*a*.35+Y*b*.35+Z*.43,Z,.07,navy)
        rod(p+Z*.4,p+Z*1.02,.25,wood,12,.03,.22);rod(p+Z*.72,p+Z*.86,.265,red,12,.02);level(1.05,.2,.1,navy,.03,12,p)
        # sandbags so he can't take off
        for s,z,r in ((-1,.26,.33),(1,.24,.3)):
            q=p+u*s*.62-d*.3+Z*z;ball(q,(r*1.15,r*.95,r*.85),ivory if s<0 else rope,10,6,(u,-d,Z));rod(q+Z*r*.7,q+Z*r*1.0,.07,navy,7);ball(q+Z*r*1.12,.11,ivory if s<0 else rope,7,4)
    # collar and neck
    level(3.98,1.52,.16,navy,.04);level(4.12,1.44,.18,gold,.04);level(4.24,1.2,.12,steel,.03)
    candy(4.24,5.34+D,.81,24,6,1.1,red,ivory,3)
    level(4.36,.93,.1,navy,.03,24);level(5.2+D,.95,.14,navy,.04,24);level(5.29+D,1.12,.1,steel,.03,28)
    for j in range(8):bolt(polar(tau*(j+.5)/8)*1.3+Z*4.2,Z,.07,navy)
    return finish('GF_Base',O)

def pedestal(root):
    start()
    level(.17,3.0,.34,rub,.08,36);level(.4,2.9,.14,steel,.04,36)
    lat(O,Z,[(.4,2.55),(1.5,2.55)],navy,28,False)
    for i in range(30):
        a=tau*i/30;d=polar(a);u=Z.cross(d);box(d*2.72+Z*.98,(.5,.2,1.12),wood,.0,(u,-d,Z))
    for z,h,c,r in ((.6,.13,navy,2.86),(1.38,.13,navy,2.86),(1.23,.07,gold,2.85)):level(z,r,h,c,.03,36)
    level(1.58,2.92,.14,orange,.04,36);level(1.68,2.8,.07,deep,.02,36)
    # bell
    lat(O,Z,[(1.7,2.16),(1.86,2.22),(2.1,2.17),(2.45,2.0),(2.85,1.81),(3.25,1.65),(3.6,1.53),(3.95,1.45)],aqua,40)
    level(1.79,2.29,.16,navy,.04,40);level(2.0,2.225,.1,ivory,.02,40);level(3.68,1.565,.16,ivory,.03,36);level(3.83,1.57,.12,orange,.03,36)
    for j in range(16):bolt(polar(tau*j/16)*2.915+Z*1.58,polar(tau*j/16),.06,navy)
    # name plate
    n=(F*.93+Z*.37).normalized();u=X;v=n.cross(u);p=F*1.96+Z*2.86
    sign(p,n,1.62,1.62,badge,navy,.2,(u,v,n),.16)
    for s in(-1,1):rod(p+X*s*.5-n*.6,p+X*s*.5,.11,navy,8)
    # speed-button console, just like a desk fan
    prof=[(2.2,.42),(3.52,.42),(3.62,.6),(3.62,1.16),(3.52,1.3),(2.82,1.98),(2.7,2.02),(2.2,2.02)]
    slab(O,F,Z,X,prof,2.86,orange,.09)
    for s in(-1,1):slab(X*s*1.47,F,Z,X,[(a+.05*(1 if a>3 else 0),b+.05*(1 if b>1 else -.3)) for a,b in prof],.14,navy,.05)
    a=V((0,-3.57,1.26));b=V((0,-2.77,2.03));v=(b-a).normalized();n=X.cross(v);m=(a+b)/2
    box(m+n*.03,(2.66,1.0,.1),navy,.03,(X,v,n),.1)
    for i,(c,h) in enumerate(((ivory,.27),(aqua,.27),(yellow,.11),(red,.27))):
        q=m+X*(i-1.5)*.64+n*(.05+h/2);box(q,(.54,.8,h),c,.06,(X,v,n),.13)
        for k in range(i+1):box(q+n*(h/2)+X*(k-i/2)*.1-v*.2,(.05,.22,.03),navy if i!=3 else ivory,0,(X,v,n))
    # front of the console: gauge and grille
    q=F*3.63+Z*.84
    rod(q+X*.92-F*.1,q+X*.92+F*.07,.36,gold,20,.03);sticker(q+X*.92+F*.075,F,.64,.64,dial,True)
    for k in range(4):box(q-X*.35+Z*(k-1.5)*.13+F*.0,(1.35,.05,.06),navy,.0,(X,F,Z),0)
    # ladder and railing
    la=pi*.27;d=polar(la);u=Z.cross(d)
    for s in(-1,1):
        rod(d*3.02+u*s*.3+Z*.1,d*3.02+u*s*.3+Z*2.55,.045,steel,8);tube(catmull([d*3.02+u*s*.3+Z*2.5,d*2.98+u*s*.3+Z*2.7,d*2.8+u*s*.3+Z*2.7,d*2.72+u*s*.3+Z*2.5,d*2.72+u*s*.3+Z*1.7],3),.045,orange,7)
    for i in range(8):rod(d*3.02-u*.3+Z*(.35+i*.29),d*3.02+u*.3+Z*(.35+i*.29),.036,steel if i%3 else orange,7)
    for a0,a1 in((-pi*.29,la-.18),(la+.18,pi*1.29)):
        N=12
        for k in range(0,N+1,3 if a1-a0<2.2 else 2):
            p=polar(a0+(a1-a0)*k/N)*2.66;rod(p+Z*1.68,p+Z*2.4,.042,navy,7);rod(p+Z*1.7,p+Z*1.82,.075,gold,7)
        for z,r,c in((2.4,.055,orange),(2.08,.026,steel)):tube([polar(a0+(a1-a0)*k/18)*2.66+Z*z for k in range(19)],r,c,7)
    # placard + tie-down ropes
    for i in range(4):
        c=corner(i);a=c*3.38+Z*.93;b=c.normalized()*2.9+Z*1.58
        tube([a.lerp(b,t/6)-Z*.12*sin(pi*t/6) for t in range(7)],.06,rope,7);ring(c*3.38+Z*.95,Z,.23,.06,rope,14,6);ring(b,c.cross(Z),.13,.035,steel,10,5)
    d=polar(-pi*.5+1.02);sign(d*2.92+Z*1.0,d,.98,.78,placard,navy,.1)
    d=polar(-pi*.5-1.02);rod(d*2.7+Z*1.0,d*2.95+Z*1.0,.42,navy,20,.03);sticker(d*2.955+Z*1.0,d,.74,.74,crest,True)
    # rear hatch
    p=Y*2.78+Z*1.0;rod(p,p+Y*.18,.48,navy,20,.04);rod(p+Y*.17,p+Y*.23,.38,steel,20,.02);pins(p+Y*.23,Y,.33,8,.04,navy);ring(p+Y*.36,Y,.2,.035,red,16,6);rod(p+Y*.2,p+Y*.38,.05,gold,8)
    for k in range(3):rod(p+Y*.36-ring3(k*pi/3)*.2,p+Y*.36+ring3(k*pi/3)*.2,.025,red,6)
    return finish('GF_Pedestal',O,root)

def yaw(root):
    start()
    level(5.42+D,1.14,.14,navy,.04,28);level(5.53+D,1.05,.1,aqua,.03,28)
    for s in(-1,1):
        slab(X*s*.68+Z*D,Y,Z,X,[(-.62,5.5),(.62,5.5),(.62,5.72),(.38,6.12),(.2,6.28),(-.2,6.28),(-.38,6.12),(-.62,5.72)],.26,orange,.05)
        rod(H+X*s*.5,H+X*s*.92,.23,navy,16,.03);rod(H+X*s*.9,H+X*s*.98,.15,gold,6,.02)
    return finish('GF_Yaw',TT,root)

def scarf(yaw):
    start()
    pts=[polar(tau*i/42)*(1.13+.05*sin(3*tau*i/42))+Z*(D+5.43+.08*sin(2*tau*i/42+1)) for i in range(42)]
    tube(pts,.3,KNIT,12,True,lambda i,j:ivory if j%7<2 else KNIT,lambda t:1+.07*cos(4*t))
    k=polar(.12)*1.36+Z*(5.42+D);ball(k,(.34,.34,.4),KNIT,10,7,(polar(.12+pi/2),polar(.12),Z))
    finish('GF_Scarf',TT,yaw)
    start()
    d=V((.86,.5,0)).normalized();sd=Z.cross(d)         # streams out to his left and lifts at the end
    for s,L,z0,ph in((0,2.3,.04,0),(1,1.75,-.08,1.4)):
        a=k+d*.12+sd*(.12*s)+Z*z0
        pts=[a+d*L*t+sd*(.3*sin(t*5+ph)*t+.3*s*t)+Z*(.3*sin(t*6.5+ph)*t*(1.1-t*.4)+(1.75-1.1*s)*t*t-.25*t) for t in [i/20 for i in range(21)]]
        strip(pts,lambda t:.24+.24*min(1,t*2.5),.1,lambda i,j:ivory if j in(3,4,9,10,15,16) else KNIT if j<19 else yellow,lambda t:Z*cos(.5*sin(t*5))+X*sin(.5*sin(t*5)))
        e=pts[-1];
        for q in range(4):ball(e+Z*(q-1.5)*.27+d*.1,(.13,.13,.09),yellow,6,4)
    return finish('GF_ScarfTail',k,yaw)

def tilt(yaw):
    start()
    rod(H-X*.5,H+X*.5,.3,steel,18,.03);box(H+Z*.24,(.9,.95,.5),navy,.07);box(H+Z*.45,(1.7,1.5,.2),gold,.05)
    # motor pod: rear half of the desk fan
    pr=[(-.35,.62),(-.3,.82),(.0,.93),(.7,.97),(1.25,.93),(1.7,.78),(2.0,.52),(2.1,.3)]
    lat(C,Y,[(h+.35,r) for h,r in pr],aqua,32)
    band(C,Y,.6,1.0,.16,navy,.03,32);band(C,Y,.76,.985,.07,ivory,.02,32)
    for k in range(4):band(C,Y,1.0+k*.17,1.04-.012*k,.07,deep if k%2 else steel,.02,28)
    band(C,Y,1.74,.93,.12,orange,.03,32);band(C,Y,2.37,.5,.12,navy,.03,20);bolt(C+Y*2.44,Y,.2,gold)
    # stators hold the pod inside the duct
    for k in range(5):
        a=pi/2+tau*k/5;d=ring3(a);t=Y.cross(d)
        slab(C+Y*.62,d,Y,t,[(.7,-.26),(3.3,-.42),(3.3,.42),(.7,.3)],.17,navy,.05);box(C+Y*.62+d*2.98,(.34,.98,.3),gold,.05,(d,Y,t))
    # biplane rudder and pull chain
    pl=[(1.35,.7),(2.35,.42),(2.7,.62),(3.0,1.2),(3.05,1.85),(2.86,2.22),(2.5,2.34),(2.2,2.15)]
    slab(C,Y,Z,X,pl,.22,red,.06)
    for z,h,c in((1.02,.2,ivory),(1.3,.2,aqua)):box(C+Y*(2.52)+Z*z,(.26,.98,h),c,.03)
    for s in(-1,1):sticker(C+Y*2.6+Z*1.82+X*s*.115,X*s,.68,.68,ACE,True)
    slab(C+Y*2.25+Z*.25,X,Y,Z,[(-1.35,.12),(-1.2,-.22),(1.2,-.22),(1.35,.12),(1.2,.42),(-1.2,.42)],.13,orange,.04)
    for i in range(7):ball(C+Y*1.95-Z*(.72+i*.15),.052,gold,6,4)
    ball(C+Y*1.95-Z*1.9,(.13,.13,.2),red,9,6)
    return finish('GF_Tilt',H,yaw)

OUTER=[(-1.2,3.34),(-1.26,3.46),(-1.16,3.6),(-.9,3.66),(-.62,3.7),(-.5,3.71),(.0,3.735),(.5,3.73),(.85,3.7),(1.12,3.62)]
INNER=[(1.12,3.14),(.7,3.1),(-.2,3.1),(-.8,3.14),(-1.08,3.24)]
def duct(col,inner=lambda i,j:deep,n=56):
    k=len(OUTER)
    lat(C,F,OUTER+INNER,red,n,False,lambda i,j:inner(i,j) if j>=k-1 and j<k+len(INNER)-1 else col(i,j),0,True)
def lip(cols,h=1.42,R=3.43,r=.37,n=56,k=10):ring(C+F*h,F,R,r,ivory,n,k,cols)
def latches(m=gold,n=16,skip=lambda a:False):
    for i in range(n):
        a=tau*(i+.5)/n
        if skip(a):continue
        d=ring3(a);t=F.cross(d);box(C+F*1.1+d*3.76,(.2,.46,.13),m,.03,(t,F,d));bolt(C+F*.95+d*3.82,d,.055,navy)
def side_marks(tile):
    for s in(-1,1):
        rod(C+X*s*3.62+Y*.12,C+X*s*3.86+Y*.12,.66,navy,24,.04);sticker(C+X*s*3.866+Y*.12,X*s,1.2,1.2,tile,True)
def crown(tile):
    p=C+Z*3.8+Y*.38;box(p,(1.62,1.42,.22),navy,.05,(X,Y,Z),.2);sticker(p+Z*.115,Z,1.42,1.34,tile,ax=(X,Y,Z))
def shroud(tl):
    start()
    duct(lambda i,j:deep if j<2 else aqua if j==2 else ivory if j in(3,) else red)
    hoop(C,F,1.13,3.77,.2,navy);hoop(C,F,-.52,3.76,.12,ivory)
    lip(lambda i,j:red if (i+4)%14<4 else ivory);latches()
    side_marks(crest);crown(badge)
    for s in(-1,1):
        for q in range(3):
            a=pi/2+s*(1.0-q*.17+.12);d=ring3(a);t=F.cross(d);box(C+Y*.1+d*3.74,(.26,.95,.1),ivory,.03,(t,F,d),.12);box(C+Y*.1+d*3.79,(.14,.8,.06),navy,.01,(t,F,d),.06)
    return finish('GF_Shroud',C,tl)

def cage(tl):
    start()
    def pt(a,r):
        t=(r-.95)/(3.3-.95);return C+ring3(a)*r+F*(1.62+.82*sqrt(max(0,1-t*t)))
    for k in range(14):
        a=tau*(k+.5)/14;tube([pt(a,.95+(3.3-.95)*q/8) for q in range(9)],.05,steel,7)
    ring(C+F*1.62,F,3.24,.075,navy,56,6)
    ring(pt(pi/2,2.2)-Z*2.2,F,2.2,.055,steel,44,6);ring(pt(pi/2,1.05)-Z*1.05,F,1.02,.1,gold,32,8)
    return finish('GF_Cage',C,tl)

def spinner(y,R,cone=red,sp=ivory,L=1.15):
    """nose cone with a hypnotic spiral, like a jet engine"""
    c=C+F*y;pr=[(-.45,R),(.0,R),(L*.3,R*.93),(L*.6,R*.72),(L*.84,R*.42),(L*.97,R*.17),(L,.02)]
    lat(c,F,pr,cone,28,True);band(c,F,-.12,R+.04,.2,navy,.03,28)
    def rr(h):
        for (a,r),(b,q) in zip(pr,pr[1:]):
            if a<=h<=b:return r+(q-r)*(h-a)/(b-a)
        return 0
    N=36;row=[]
    for i in range(N+1):
        t=i/N;h=L*(.04+.93*t);a=t*tau*1.6;w=.13*(1-t*.75);row.append([c+F*(h-w)+ring3(a)*(rr(h-w)+.02),c+F*(h+w*.6)+ring3(a)*(rr(h+w*.6)+.02)])
    b=len(vs_())
    for r in row:vs_().extend(r)
    for i in range(N):face([b+2*i,b+2*i+2,b+2*i+3,b+2*i+1],sp,[(.1,.1),(.9,.1),(.9,.9),(.1,.9)])
def vs_():return lib.vs
def rotor(tl):
    start();spinner(.75,.78)
    for k in range(5):
        blade(C+F*.45,F,tau*k/5,.6,3.0,lambda t:.8+1.4*sin(min(1,t*1.15)*pi*.62),lambda t:radians(50-24*t),lambda t:.38*t*t,.12,lambda i,j:ivory if j==5 else red if j>5 else yellow,9)
        d=ring3(tau*k/5);rod(C+F*.45+d*.55,C+F*.45+d*.98,.2,navy,10,.03)
    return finish('GF_Rotor',C+F*.45,tl)

ER=.88
EYE=[C+X*s*1.08+F*.98+Z*3.98 for s in(-1,1)]
def eyeax(s,up=.2,out=.1):
    n=(F+X*s*out+Z*up).normalized();u=Z.cross(n).normalized();return u,n.cross(u),n     # u, w, n
def face_(tl):
    start()
    for s,p in zip((-1,1),EYE):
        u,w,n=eyeax(s)
        lat(p,n,[(-1.02,.2),(-.94,.54),(-.58,.86),(-.1,.99),(.12,1.01)],wood,28)
        rod(p-n*.12,p+n*.16,1.05,navy,28,.05);ring(p+n*.16,n,.95,.13,gold,32,8)
        ball(p+n*.08,(ER,ER,.55),ENAM,24,12,(u,w,n))
        q=p+n*.5-u*s*.15-w*.06                                  # cross-eyed just enough to look at you
        ball(q,(.5,.53,.17),aqua,20,8,(u,w,n));ball(q+n*.06,(.38,.41,.15),rub,18,8,(u,w,n));ball(q+n*.16+u*.14+w*.17,(.14,.14,.07),ENAM,10,6,(u,w,n))
        for a in(0,pi):bolt(p+n*.16+(u*cos(a)+w*sin(a))*1.09,n,.08,gold)
        # strap
        pts=[C+ring3(pi/2-s*(.36+.95*t))*(3.86+.1*(1-t)**3)+F*(.75-.35*t) for t in [i/12 for i in range(13)]]
        strip(pts,lambda t:.2,.09,lambda i,j:wood,lambda t:F)
        d=ring3(pi/2-s*.8);t=F.cross(d);box(C+d*3.92+F*.6,(.3,.56,.09),gold,.03,(t,F,d));box(C+d*3.95+F*.6,(.16,.4,.08),navy,.02,(t,F,d))
    m=(EYE[0]+EYE[1])/2;rod(m-X*.3+F*.12,m+X*.3+F*.12,.16,gold,12,.03)
    return finish('GF_Face',C,tl)
def moustache(tl):
    start()
    c=C+F*1.75+Z*3.12
    for s in(-1,1):
        g=lambda x,y,z:c+X*s*x+F*y+Z*z
        def hair(pp,rr,m=wood):
            P=catmull([g(*q) for q in pp],4);n=len(P)-1
            def r(t):
                k=t*(len(rr)-1);i=min(int(k),len(rr)-2);return rr[i]+(rr[i+1]-rr[i])*(k-i)
            tube(P,r,m,12,flute=lambda a:1+.1*cos(6*a))
        hair([(.02,.1,.1),(.55,.3,.02),(1.2,.3,-.1),(1.95,.2,0),(2.6,.08,.42),(2.9,.02,.95),(2.72,.02,1.32),(2.42,.05,1.22),(2.46,.08,1.02)],[.24,.46,.47,.36,.25,.18,.13,.1,.05])
        hair([(.05,.05,-.12),(.5,.2,-.3),(1.1,.2,-.42),(1.7,.12,-.36),(2.2,.02,-.16)],[.2,.32,.3,.2,.04])
    ball(c+F*.42+Z*.16,(.25,.2,.19),gold,12,8)
    return finish('GF_Moustache',C+F*1.75+Z*3.12,tl)

def lid(s,cover,roll,m=red,scale=1.06):
    """cover 0..1 how far the lid comes down, roll tilts it (positive = inner end up)"""
    p=EYE[0 if s<0 else 1];u,w,n=eyeax(s);a=s*roll
    U=u*cos(a)-w*sin(a);W=u*sin(a)+w*cos(a);p=p+n*.08
    dome(p,(U,n,W),(ER*scale,.55*scale+.1,ER*scale),acos(1-2*cover),m,24,7)
def brow(s,lift,roll,L=.95,m=wood,fat=.2):
    p=EYE[0 if s<0 else 1];u,w,n=eyeax(s);a=s*roll
    U=u*cos(a)-w*sin(a);W=u*sin(a)+w*cos(a)
    q=p+W*lift+n*.28
    P=[q+U*L*t*s+W*(.2*(1-t*t)-.06)+n*.1*(1-t*t) for t in [-1,-.97,-.88,-.7,-.45,-.2,.05,.3,.55,.76,.9,.975,1]]
    tube(P,lambda t:fat*(.04+1.26*sin(pi*(.008+.984*t))**.62),m,12,flute=lambda a:1+.1*cos(6*a))
def brows(tl):
    start();lid(-1,.2,.05);lid(1,.36,-.12);brow(-1,.93,.16,1.05,fat=.18);brow(1,.7,-.2,1.05,fat=.18)
    return finish('GF_Brows',C+F*.98+Z*4.0,tl)
def build():
    b=base();p=pedestal(b);y=yaw(b);scarf(y);t=tilt(y);shroud(t);cage(t);rotor(t);face_(t);moustache(t);brows(t)
    return b,y,t
