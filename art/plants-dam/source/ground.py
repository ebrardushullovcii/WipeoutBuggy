"""Everything low: reeds, grass, ferns, moss and the bushes you drive through."""
from crowns import *

def strip(f,root,a,high,lean,wide,colors,steps,w1=.95,bend=1.8,face=None):
    """A blade that narrows to a point. It stands straight and bows at the top."""
    d=ray(a)
    s=ray(a+pi/2 if face is None else face)
    last=None
    for u in steps:
        m=root+d*lean*u**bend+Z*(high*(u-.10*lean*u**3))
        c=ramp(colors,u)
        if u==1: row=[f.v(m,c,w1)]*2
        else:
            r=wide*(1-.55*u**1.6)
            row=[f.v(m+s*k*r,c*(1+.16*k),w1*u**1.5) for k in (-1,1)]
        if last: f.join(row,last,False)
        last=row

GOLD=[['8a7a2c','d9a53c','ffdf7a'],['7d8a34','cfc05a','f6dc74'],['9a6a26','e8b84a','ffe796'],['8b5a24','e08a34','f9b553']]

def reed(idx,lod,bounds):
    f=Form()
    heads=[5,4,6][idx]
    reeds=[['6f7a30','c9973a','f3d071'],['7c7f36','e8b84a','ffe08a'],['5f7a34','a9b04a','e6cf62']]
    for j in range([24,17,10,6][lod]):
        rng=Random(idx*71+j)
        a=j*2.4+idx
        root=ray(a*1.7)*rng.uniform(.05,.42)-Z*.10
        strip(f,root,a,rng.uniform(1.25,2.0),rng.uniform(.14,.55),rng.uniform(.052,.078)*[1,1.18,1.55,2.1][lod],reeds[(j+idx)%3],
              [[0,.4,.74,1],[0,.55,1],[0,1],[0,1]][lod],face=rng.uniform(0,pi))
    for j in range([heads,heads,heads,3][lod]):
        rng=Random(idx*31+j+500)
        a=j*tau/heads+idx*.8
        d=ray(a)
        p=d*rng.uniform(.08,.30)-Z*.10
        tilt=(Z+d*rng.uniform(.05,.20 if j else .08)).normalized()
        high=rng.uniform(1.62,2.16) if j else 2.2
        q=p+tilt*(high-.30)
        w=.72
        brown=['4b2618','8f5a2f','b8743c']
        side=ray(a+1.1)
        if lod==0:
            f.stem(p,q,.026,.020,['7c7a34','e0b550'],3,0,w)
            f.egg(q,(.078,.078,.27),['5a2e1b','7a4526','9a6034','b8743c'],w,7,4,tilt)
            f.stem(q+tilt*.24,q+tilt*.42,.020,.006,['c9973a','ffe08a'],3,w,.8)
        elif lod==1:
            f.face(f.v(p-side*.035,paint('8a7a2c'),0),f.v(p+side*.035,paint('8a7a2c'),0),f.v(q,paint('e0b550'),w))
            f.egg(q,(.084,.084,.29),brown,w,4,3,tilt)
            f.face(f.v(q+tilt*.24-side*.02,paint('c9973a'),w),f.v(q+tilt*.24+side*.02,paint('c9973a'),w),f.v(q+tilt*.43,paint('ffe08a'),.8))
        else:
            # Far away: a thin stalk and a fat brown diamond.
            r=[.098,.125][lod-2]
            f.face(f.v(p-side*.035,paint('8a7a2c'),0),f.v(p+side*.035,paint('8a7a2c'),0),f.v(q,paint('e0b550'),w))
            top,low=f.v(q+tilt*.34,paint('b8743c'),w),f.v(q-tilt*.31,paint('5a2e1b'),w)
            for s in ([side,side.cross(tilt)] if lod==2 else [side]):
                l,r_=f.v(q-s*r,paint('7a4526'),w),f.v(q+s*r,paint('8f5a2f'),w)
                f.face(low,r_,top,l)
    f.fit(bounds)
    return f,[]

def tuft(idx,lod,bounds):
    f=Form()
    for j in range([26,18,15,7][lod]):
        rng=Random(idx*83+j)
        a=j*2.39996+idx
        ring=sqrt(((j*[1,1.4,1.7,3.6][lod])%26+.5)/26)
        root=ray(a)*ring*.24-Z*.08
        high=.98-.40*ring+rng.uniform(-.08,.08)
        strip(f,root,a+rng.uniform(-.3,.3),high,.10+.52*ring,rng.uniform(.046,.066)*[1,1.34,1.95,3.2][lod],
              GOLD[(j+idx)%4 if j%7!=5 else 1],[[0,.45,.8,1],[0,.55,1],[0,1],[0,1]][lod],1.)
    if lod<2:
        # A few feathery seed heads.
        for j in range(3):
            a=j*2.1+idx*.9
            q=ray(a)*.20+Z*(.70+.05*j)
            strip(f,ray(a)*.05-Z*.08,a,.80+.05*j,.17,.014,['8a7a2c','d9a53c','d9a53c'],[0,.92],.8)
            f.egg(q,(.042,.042,.14),['c07a2a','f0b84c','ffeaa6'],.85,[5,3][lod],3,Z+ray(a)*.45)
    f.fit(bounds)
    return f,[]

FERNS=[['5a2a1c','b04a26','cd6a35','ec9a4c'],['2f5a2a','6f9034','8fa83f','c7c456'],['6d3a1c','c07a2c','e09a3a','f6c25c']]
def fern(idx,lod,bounds):
    f=Form()
    n=[10,10,10,9][lod]
    for j in range(n):
        rng=Random(idx*47+j)
        a=tau*j/n+rng.uniform(-.18,.18)+idx
        inner=j%3==2
        d,s=ray(a),ray(a+pi/2)
        l=rng.uniform(.68,.84)*(.62 if inner else 1)
        h=rng.uniform(.62,.76)*(1.25 if inner else 1)
        colors=FERNS[(j+idx)%3]
        curl=rng.uniform(-.14,.14)
        def path(t): return d*l*(.05+.95*t**1.15)+s*curl*t*t+Z*(-.06+h*sin(pi*min(1,t*(.70 if inner else .86)+.03))*1.02)
        wide=rng.uniform(.21,.255)*(1,1.05,.66,.72)[lod]
        def span(t): return wide*(sin(pi*min(1,t*.90+.10))**.75)
        if lod<2:
            # A midrib with pairs of leaflets that sweep to the tip.
            pairs=[9,6][lod]
            rib=[(f.v(path(t)-s*.014,ramp(colors,t*.6),.9*t**1.4),f.v(path(t)+s*.014,ramp(colors,t*.6),.9*t**1.4)) for t in ([0,.35,.7] if lod==0 else [0,.6])]
            for x,y in zip(rib,rib[1:]): f.face(x[0],x[1],y[1],y[0])
            tip=f.v(path(1),ramp(colors,1),.95)
            f.face(rib[-1][0],rib[-1][1],tip)
            for k in range(pairs):
                t=.26+.68*k/(pairs-1)
                p=path(t)
                go=(path(t+.02)-path(t-.02)).normalized()
                step=.95*l/pairs
                for side in (-1,1):
                    c=ramp(colors,.25+.72*t)*(1.06 if side>0 else .88)
                    reach=span(t)
                    q0=f.v(p-go*step*.46,c*.78,.85*t**1.4)
                    q1=f.v(p+go*step*.44,c*.95,.88*t**1.4)
                    end=p+s*side*reach+go*reach*.42-Z*reach*.42
                    q2=f.v(end,c*1.16,.95*t)
                    q3=f.v(p+s*side*reach*.60-go*step*.40+go*reach*.12+Z*reach*.02,c,.9*t)
                    f.face(*((q0,q3,q2,q1) if side>0 else (q0,q1,q2,q3)))
        else:
            # A thin stalk and a leaf with one notch on each side. The farthest version is a plain diamond.
            foot=path(0)
            neck=f.v(path(.27),ramp(colors,.35),.15)
            f.face(f.v(foot-s*.022,ramp(colors,.1),0),f.v(foot+s*.022,ramp(colors,.1),0),neck)
            tip=f.v(path(1),ramp(colors,1),.95)
            def edge(t,k,c): return f.v(path(t)+s*k*wide-Z*abs(k)*wide*.45,ramp(colors,c)*(1+.09*(k>0)-.06*(k<0)),t**1.4)
            if lod==3: f.face(neck,edge(.60,1,.7),tip,edge(.60,-1,.7))
            else:
                mid=f.v(path(.62),ramp(colors,.62),.5)
                for k in (-1,1):
                    line=[neck,edge(.50,1.45*k,.66),edge(.56,.62*k,.55),edge(.78,1.15*k,.85),tip]
                    for x,y in zip(line,line[1:]): f.face(*((mid,x,y) if k>0 else (mid,y,x)))
    f.fit(bounds)
    return f,[]

MOSS=[['27603a','4f9a3f','86b84a','c3d65e'],['2c6b38','5da544','8fc04c','cfdc66'],['25593a','4a9040','6fae4a','a9cb55']]
def moss(idx,lod,bounds):
    f=Form()
    plan=[(0,0,.34,.27),(.34,.10,.24,.20),(-.30,.14,.26,.22),(.06,-.24,.23,.17),(-.24,-.17,.18,.14),(.20,.27,.17,.13)]
    for j,(x,y,r,h) in enumerate(plan[:[6,5,4,3][lod]]):
        rng=Random(idx*19+j)
        a=idx*2.1
        p=ray(a)*x*rng.uniform(.9,1.15)+ray(a+pi/2)*y*rng.uniform(.9,1.15)
        n,h_=[(8,3),(7,2),(6,2),(5,1)][lod]
        colors=MOSS[(j+idx)%3]
        rows=[(p-Z*.24,r*.94,ramp(colors,0),0)]
        for k in range(h_):
            t=(k+.35)/h_*pi/2 if h_>1 else .5
            rows.append((p+Z*(h*sin(t)),r*cos(t)**.72,ramp(colors,.25+.7*sin(t)),.10*sin(t)))
        rows.append((p+Z*h,0,ramp(colors,1),.12))
        rows[0]=(p-Z*.24,r*1.0,ramp(colors,0),0)
        f.lathe(rows,n,ray(j),ray(j+pi/2),lambda k,j_,t,d:(d*r*.055*sin(3*t+k+j) if k else O,1+.07*sin(5*t+k*2)),cap=False)
        if lod==0 and j<4:
            # Tiny golden spore pins.
            for k in range(2):
                b=p+ray(k*2.6+j)*r*.36+Z*h*.80
                e=b+Z*.105+ray(k+j)*.025
                f.stem(b,e,.007,.006,['a8622f','e09a3a'],3,.1,.5)
                f.egg(e,(.021,.021,.030),['e09a3a','ffd65a'],.5,4,2)
    f.fit(bounds)
    return f,[]

BUSHES=[[['4f0d28','c02424','dc3022','e8421e'],['420c28','9c1a28','c62828','dc3022']],
        [['7c1522','dc3420','ea521c','f2701f'],['8f2214','e04416','ee5c1e','f5822c']],
        sunlit([['a84812','f58a32','f5a226','ffc04a'],['94400f','e6781f','f58a32','f8b038']])]
def bush(idx,lod,bounds):
    f=Form()
    plan=[(0,0,.42,.62,.86,0)]
    rng=Random(idx*11+4)
    for j in range(6):
        a=tau*j/6+idx*.5+rng.uniform(-.15,.15)
        p=ray(a)*rng.uniform(.56,.68)
        plan.append((p.x,p.y,rng.uniform(.14,.30),rng.uniform(.40,.48),.88,j%2))
    plan=[(V(c[:3]),*c[3:]) for c in plan]
    crown(f,plan,lod,'bush',.37,140,BUSHES[idx],70+idx,[(8,4),(7,3),(6,3),(4,3)],.30,0,-.35,(.98,1.10,1.16,1.18))
    # Nothing below the ground, except the hem.
    f.faces=[g for g in f.faces if not all(f.points[i].z<-.12 for i in g)]
    trim(f)
    f.fit(bounds)
    for i,p in enumerate(f.points):
        f.rgba[i]=(*f.rgba[i][:3],min(1,max(0,p.z/bounds[-1]))**.8*(.29+.71*f.rgba[i][3]))
    return f,[]
