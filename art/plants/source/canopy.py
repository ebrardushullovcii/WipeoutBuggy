"""Sunbreak palms and shrubs. Every tier samples the same gestures."""
from random import Random
from forms import *

def hull(a,b,r,s):
    f=Form()
    f.lathe([(a,r,X,0),(b,s,X,0)],8)
    return f

def palm(idx,lod,bounds):
    f=Form()
    _,sx,sy,sz,bottom,top=bounds
    h=top*.746
    lean=[2.49,1.37,2.16,1.97,2.46][idx]
    def axis(t):
        return V((lean*(1.5*t*t-.5*t**3),.37*sin(t*4),h*t+bottom*(1-t)))
    def rad(t):
        return .235+.28*max(0,1-t*1.42)**3+.12*t**8
    rows=[]
    # Overlapping leaf scars. One continuous surface, broad warm bands and shallow rims.
    for k in range(12):
        if k%[1,1,2,4][lod]: continue
        for dt,dr,light in [[(.0,.95,.71),(.73,1,1),(.89,1.088,1.18),(.96,1.04,.96)],
                            [(0,.94,.8),(.84,1.05,1.1)],[(0,1,1)],[(0,1,1)]][lod]:
            t=(k+dt)/12
            col=ramp(['79412c','b9703f','dc9955','a05b2c','6a3822'],t)
            rows.append((axis(t),rad(t)*dr,col*light*(1+.055*sin(k*4)),.10*t*t))
    rows.append((axis(1),rad(1),paint('764022'),.1))
    def bark(k,j,t,d):
        return Z*(.048*sin(t+k//4)),1+.10*sin(t*3+.12*k)
    f.lathe(rows,[10,9,7,5][lod],pattern=bark)
    if lod<2:
        for j in range(6):
            d=ray(tau*j/6)
            f.stem(axis(.0)+d*.56-Z*.015,axis(.105)+d*.26,.16,.105,['82402a','b67440'],[6,4][lod])
    palettes=[['17563d','087445','249750','7ebb36'],['20653a','10894d','4eb735','b9dd3f'],
              ['24542b','4d9e26','8dca29','cce851'],['185c39','0a8158','20ac68','86d744']]
    # Two spreading whorls with a short upward flush, each with its own curl and banking.
    for ring,(count,length,arch,end,width) in enumerate([(7,1,1.04,-1.49,.77),(6,.86,1.32,.14,.76),(4,.54,.95,1.82,.52)]):
        for j in range(count):
            rng=Random(191*idx+17*ring+j)
            if j>=[[7,6,4],[7,6,4],[7,5,3],[6,4,2]][lod][ring]: continue
            t=tau*j/count+ring*.61+idx*.54+rng.uniform(-.17,.17)
            d=ray(t)
            side=ray(t+pi/2)
            length0=length*rng.uniform(3.89,4.43)
            bend=arch*rng.uniform(.76,1.21)
            drop=end+rng.uniform(-.58,.42)
            curl=rng.uniform(-.49,.51)
            span=width*rng.uniform(.89,1.11)*(1+lod*.046)
            shade=palettes[rng.choice([[0,0,3],[1,1,3,0],[2,1,2]][ring])]
            def path(u):
                return axis(1)+d*(length0*(u+.045*sin(pi*u)))+side*curl*u*u+Z*(drop*u+bend*4*u*(1-u))
            def breadth(u):
                return span*(.04+sin(pi*u)**.79*(.88+.29*u))
            steps=[[0,.125,.24,.285,.34,.39,.44,.51,.56,.62,.69,.74,.8,.86,.94,1],
                   [0,.18,.31,.39,.5,.58,.7,.79,.88,1],
                   [0,.27,.51,.79,1],[0,.47,1]][lod]
            cuts=[({3,7,11},{5,9,13}),({3,6},{4,7}),(),()][lod]
            f.blade(path,side,breadth,shade,steps,(.10,1),.32,rng.uniform(-.29,.29),
                    .064 if lod==0 else 0,cuts)
    if lod<3:
        for j in range([7,6,4][lod]):
            d=ray(j*2.4+idx)
            p=axis(.97)+d*.49-Z*(.43 if j%2 else .16)
            color=['843526','d47c24','ffbd41'] if j%3 else ['6e331c','b15c1c','ed992a']
            f.egg(p,(.33,.33,.427),color,.12,[8,6,5][lod],[5,4,3][lod],Z-.46*d)
    old=[max(v[i] for v in f.points)-min(v[i] for v in f.points) for i in range(3)]
    f.fit(bounds)
    # Only the main bole. Convex sections meet along their end caps.
    def center(t):
        p=axis(t)
        return V((p.x*sx/old[0],p.y*sy/old[1],bottom+(p.z-bottom)*sz/old[2]))
    return f,[hull(center(a),center(b),r,s) for a,b,r,s in
              [(0,.35,.423,.29),(.35,.70,.29,.228),(.70,1,.228,.262)]]

def heliconia(idx,lod,bounds):
    f=Form()
    palettes=[['073d32','0d7347','43ab35','b5db40'],['123e2c','23793b','84bf20','d3e545'],
              ['0a403a','087355','22ad68','91d842']]
    for ring,(count,reach,high,span) in enumerate([(6,.975,.42,.245),(5,.73,.84,.245),(3,.37,1.1,.195)]):
        for j in range(count):
            if j>=[[6,5,3],[6,5,3],[5,4,2],[4,3,1]][lod][ring]: continue
            rng=Random(181*idx+13*ring+j)
            a=tau*j/count+ring*.68+idx*.81+rng.uniform(-.16,.16)
            d,side=ray(a),ray(a+pi/2)
            h=high*rng.uniform(.81,1.19)
            l=reach*rng.uniform(.86,1.13)
            w=span*rng.uniform(.91,1.14)*(1+lod*.067)
            curl=rng.uniform(-.145,.145)
            def path(t):
                return d*(l*(.054+.946*t**1.44))+side*(curl*sin(t*2))+Z*(-.09+h*t+(.305-ring*.07)*sin(pi*t))
            f.blade(path,side,lambda t:w*(.055+sin(pi*t**1.4)**.66),
                    palettes[(idx+int(ring==2)+int(j==3))%3],
                    [[0,.24,.46,.67,.81,.92,1],[0,.34,.64,.85,1],[0,.56,.81,1],[0,.62,1]][lod],
                    (0,.94),.32,rng.uniform(-.36,.36),.06 if not lod else 0,cup=(Z-d*ring*.6).normalized())
    if idx>=3:
        for j in range(3 if lod<3 else 2):
            a=idx+j*2.4
            d=ray(a)
            p=d*.265+Z*(1.12-.18*j)
            f.stem(-Z*.06,p,.031,.023,['196637','83b826'],[5,4,3,3][lod],0,.42)
            # Lobster claws alternate left and right along a single flower spike.
            if lod<2:
                for k in range(5):
                    u=d*(-1)**k
                    b=p+Z*.082*k
                    size=1-.085*k
                    q=Z.rotation_difference(Z+.76*u)
                    f.lathe([(b-Z*.05,.042,paint('bf2422'),.42),
                             (b+u*.063*size+Z*.049,.094*size,paint('ff2612' if k<3 else 'ff6218'),.46),
                             (b+(u*.169+Z*.102)*size,.042*size,paint('ff7410'),.54),
                             (b+(u*.25+Z*.215)*size,0,paint('ffe344'),.62)],
                             [7,4][lod],q@X,q@Y)
            else:
                f.egg(p+Z*.175,(.151,.151,.25),['c62c19','ff7213','ffda32'],.52,[5,4][lod-2],3,Z+d*.26)
    f.fit(bounds)
    return f,[]

# Scale of a branch tip. The same folded ovals occur singly, in sprays and beside the fruit.
def leaflet(f,p,d,length,w,colors,lod=0,wind=.38):
    side=Z.cross(d).normalized()
    f.blade(lambda t:p+length*(d*t+Z*(.17*sin(pi*t))),side,
            lambda t:w*(.075+sin(pi*t)**.70),colors,
            [[0,.28,.6,.84,1],[0,.55,1]][lod],(wind,.91),.46)

def cloud(f,p,r,palette,seed,lod,tree):
    """Lifted clusters, scalloped at the bottom, with folded outer leaves."""
    def scallop(k,j,t,d):
        wobble=sin(5*t+seed+k*.8)
        return d*.094*wobble+Z*(r*.078*cos(t*3+seed)),.95+.13*wobble
    n,h=([(12,6),(8,4),(7,3),(5,3)] if tree else [(8,4),(7,3),(5,3),(5,2)])[lod]
    f.egg(p,(r,r,r*.84),palette,.24,n,h,pattern=scallop)
    if lod>=2:return
    # Spreading skirts curl down over the silhouette. Each leaf grows out of
    # the mass, with a separate high flush breaking the horizontal line.
    count=8 if tree else 7
    for layer in range(1 if lod else 2):
        for j in range(count if not layer else 4):
            if lod and j%2: continue
            a=seed+tau*j/(count if not layer else 4)+layer*.78
            d=ray(a)
            side=ray(a+pi/2)
            rng=Random(seed*97+j+11*layer)
            tilt=rng.uniform(-.29,.29)
            high=rng.uniform(.15,.6) if not layer else .74
            p0=p+r*(d*(.67 if not layer else .08)+Z*high)
            reach=rng.uniform(.53,.71) if not layer else .94
            sag=rng.uniform(.32,.74) if not layer else rng.uniform(-.14,.22)
            if lod:sag*=.54
            def sweep(t):
                return p0+r*(d*reach*t+side*tilt*t+Z*(.245*sin(pi*t)-sag*t*t))
            width=r*rng.uniform(.29,.42)
            f.blade(sweep,side,lambda t:width*(.09+sin(pi*t)**.68),palette,
                    [0,.3,.65,.86,1] if tree and not lod else [0,.48,.79,1] if not lod else [0,.55,1],
                    (.24,.67),.48,tilt,cup=(Z+d*.67).normalized())

def myrtle(idx,lod,bounds):
    f=Form()
    greens=[['0c453b','146744','299648','8cc93b'],['124e32','268038','61ad2d','b3da41'],
            ['09453f','086b57','249646','89ce39'],['17452c','327a31','79b726','c0dd43']]
    for j in range([8,8,7,6][lod]):
        rng=Random(idx*43+j)
        t=j*2.399+idx
        center=j<3
        p=ray(t)*rng.uniform(*((.17,.41) if center else (.48,.75)))+Z*rng.uniform(*((.65,.91) if center else (.13,.33)))
        r=rng.uniform(.52,.69)
        cloud(f,p,r,greens[(idx+int(j==0 or j==4))%4],idx*14+j,lod,False)
    f.fit(bounds)
    for i,p in enumerate(f.points):
        f.rgba[i]=(*f.rgba[i][:3],min(1,max(0,p.z/bounds[-1]))**.8*(.29+.71*f.rgba[i][3]))
    return f,[]

def citrus(idx,lod,bounds):
    f=Form()
    bark=['5d3023','944426','ba6732','864026','683020']
    def trunk(t):
        return V((.23*sin(4*t),-.21*t,3.65*t-.37))
    rows=[(trunk(t),r,ramp(bark,t),.034*t) for t,r in
          [(0,.61),(.16,.462),(.29,.382),(.54,.315),(.68,.344),(1,.25)]]
    f.lathe(rows,[11,8,6,5][lod],pattern=lambda k,j,t,d:(d*.027*sin(5*t),.95+.19*cos(4*t+.36*k)))
    if lod<2:
        for j in range(6):
            d=ray(j*2.4)
            f.stem(d*.74-Z*.19,trunk(.35)+d*.18,.21,.134,bark[:3],[6,4][lod])
    palettes=[['10452d','267334','67ae21','b3d736'],['104b31','198440','47b320','94d732'],
              ['154229','43832b','80bc24','cce943']]
    for j in range(10):
        rng=Random(100*idx+11*j)
        upper=j>=7
        a=tau*j/(3 if upper else 7)+idx*.71+rng.uniform(-.125,.125)
        d=ray(a)
        p=d*rng.uniform(*((.73,1.16) if upper else (1.48,1.92)))+Z*rng.uniform(*((5.54,6.02) if upper else (3.9,4.71)))
        r=rng.uniform(1.43,1.795)
        if not upper and (lod<2 or j%2==0):
            elbow=d*.88+Z*(2.35+.21*cos(j*3))
            q=trunk(.59)
            f.lathe([(q,.22,paint('704028'),.02),(elbow,.17,paint('a8542c'),.06),
                     (p,.115,paint('733120'),.18)],[7,5,4,3][lod])
        if lod==3 and j in (2,5,9): continue
        cloud(f,p,r,palettes[(j+idx+int(upper))%3],j+idx*19,lod,True)
        if lod==3: continue
        for k in range(1 if upper or lod==2 else 3):
            # Fruit hang from the outside face, leaving open windows between bunches.
            t=a+[.15,-.48,.55][k]
            u=ray(t)
            h=[-.55,-.29,.17][k]+.12*sin(j*4+k)
            q=p+r*(u*(1.065-.65*h*h)+Z*h)
            size=.264+rng.uniform(-.032,.045)
            f.egg(q,(size,size,size*.972),['be4514','ff8012','ffbf18','ffe658'] if k!=1
                  else ['b93a13','fb6912','ff9715','ffda35'],.3,[8,6,5][lod],[5,3,2][lod])
            if lod==0:
                leaflet(f,q+Z*size*.89,ray(t+1.13)+Z*.19,.38,.122,['1a6627','4da423','a8d328'],1,.3)
    # Anchor the pair of collision segments to the fork.
    f.fit(bounds)
    return f,[hull(-Z*.37,V((.18,-.12,1.62)),.47,.34),
              hull(V((.18,-.12,1.62)),V((-.16,-.21,3.21)),.34,.25)]
