"""The four trees of the dam: red and gold maple, birch and fir."""
from crowns import *

REDS=[['5e0f28','bc2026','dc3022','ea4a1e'],['7c1522','d42e1e','ea521c','f0761f'],
      ['4f0d28','a81c28','c62828','de3220'],['94260f','e04c14','ee761e','f59628']]
GOLDS=[['a04a0c','ee9a18','f5b01e','fcc93a'],['963c0e','e8801c','f09a18','f5b01e'],
       ['ae5e08','f4aa1c','fac22e','ffd658'],['8a340e','dc6c16','e8801c','f09a18']]
BIRCHES=[['a8640c','eea416','f5b21e','fcc930'],['b87410','f5b21e','fcc930','ffd85a'],['98580c','e69812','f5b21e','fcc930']]
BARK=['4a2a26','74432f','93593a','8a5638','5e3429']

# Middle of each cluster from the trunk, its radius, flatness and palette. One list per variant.
MAPLES=[
    [(0,0,5.3,2.1,.9,0),(2.0,.35,4.7,1.62,.86,1),(.70,2.0,4.5,1.58,.86,0),(-1.5,1.5,4.85,1.62,.86,3),(-2.0,-.75,4.55,1.56,.86,2),
     (-.35,-2.05,4.7,1.62,.86,1),(1.6,-1.5,5.0,1.50,.86,0),(1.20,.80,6.35,1.62,.88,3),(-1.20,.50,6.45,1.60,.88,0),(.1,-1.20,6.4,1.62,.88,2),(.05,.05,7.45,1.42,.86,1)],
    [(.1,0,5.4,2.1,.95,2),(1.95,-.6,4.8,1.66,.88,0),(1.4,1.5,4.5,1.52,.86,1),(-.5,2.0,4.8,1.60,.86,2),(-2.0,.75,4.5,1.56,.86,0),
     (-1.6,-1.3,4.95,1.64,.86,3),(.35,-2.05,4.5,1.54,.86,2),(1.15,-.60,6.4,1.66,.9,1),(-1.0,-.65,6.55,1.58,.9,0),(-.05,1.25,6.3,1.56,.88,3),(-.12,.1,7.55,1.38,.88,0)],
    [(0,.1,5.1,2.1,.9,1),(2.05,.0,4.85,1.64,.84,3),(1.0,1.85,4.85,1.58,.86,0),(-1.0,1.9,4.5,1.54,.86,2),(-2.05,.1,4.9,1.62,.86,1),
     (-.95,-1.9,4.5,1.58,.86,0),(1.15,-1.75,4.6,1.58,.86,2),(1.35,.15,6.35,1.58,.88,0),(-.55,1.15,6.4,1.60,.88,1),(-.65,-1.1,6.45,1.62,.88,3),(.25,-.05,7.45,1.42,.86,0)]]

def bole(f,axis,rad,colors,lod,rings,n,toes=0,reach=.66,swirl=.10):
    """Trunk with a flared foot. The first ring is under the ground."""
    ts=rings[lod]
    def bark(k,j,t,d): return O,1+swirl*sin(3*t+k*1.3)
    f.lathe([(axis(t),rad(t),ramp(colors,t),.10*t*t) for t in ts],n[lod],pattern=bark,cap=False)
    if lod<2:
        for j in range(toes):
            d=ray(tau*j/toes+.4)
            f.stem(axis(0)+d*reach,axis(.22)+d*rad(.22)*.45,rad(0)*.42,rad(.22)*.5,[colors[1],colors[2]],[6,4][lod])

def maple(idx,lod,bounds,palettes,seed):
    f=Form()
    plan=[(V(c[:3]),*c[3:]) for c in MAPLES[idx]]
    top=V((.12,.05,4.2))
    axis=bent([V((0,0,-.52)),V((.02,0,.5)),V((-.10,.04,1.9)),V((.05,.04,3.1)),top])
    rad=lambda t:.30+.32*max(0,1-t*2.3)**2
    bole(f,axis,rad,BARK,lod,[[0,.11,.24,.42,.64,1],[0,.14,.38,1],[0,.25,1],[0,1]],[10,7,5,3],5)
    # Forked arms carry the lower clusters.
    for j,k in enumerate([1,3,5] if idx!=1 else [2,4,6]):
        if lod>2: break
        goal=plan[k][0]
        a=axis(.60+.06*j)
        mid=a+(goal-a)*.5-Z*.22+V((goal.x,goal.y,0))*.10
        rows=[(a,.21,paint('6a3c2c'),.04),(mid,.17,paint('8a5638'),.10),(goal,.11,paint('5e3429'),.22)]
        q=Z.rotation_difference(goal-a)
        f.lathe(rows if lod<2 else rows[::2],[7,5,3][lod],q@X,q@Y,cap=False)
    crown(f,plan,lod,'maple',.98,17,palettes,seed+idx,[(9,5),(8,4),(6,4),(4,3)])
    return f,pinned(f,bounds,[(axis(0),axis(.5),.44,.42),(axis(.5),axis(1),.42,.36)])

def red(idx,lod,bounds): return maple(idx,lod,bounds,REDS,3)
def gold(idx,lod,bounds): return maple(idx,lod,bounds,GOLDS,23)

BIRCH_PLANS=[
    [(0,0,4.6,1.25,1.1,0),(.66,.40,3.95,.98,1.05,1),(-.72,.32,4.35,1.00,1.05,2),(.05,-.76,4.15,.98,1.05,0),(.46,-.12,5.55,1.12,1.1,1),(-.38,.14,6.05,1.05,1.1,0),(.10,.05,6.95,1.02,1.25,2),(.0,0,7.9,.74,1.5,1)],
    [(0,0,4.7,1.24,1.1,1),(-.64,-.46,4.0,1.00,1.05,0),(.72,-.14,4.45,1.00,1.05,2),(-.10,.74,4.2,.98,1.05,1),(-.40,-.05,5.6,1.10,1.1,2),(.38,.14,6.2,1.03,1.1,0),(-.05,-.02,7.0,1.00,1.25,1),(.06,0,7.95,.72,1.5,0)],
    [(0,0,4.5,1.25,1.1,2),(.60,-.52,4.0,.99,1.05,0),(-.46,-.58,4.55,.98,1.05,1),(-.60,.52,3.95,.98,1.05,0),(.62,.44,4.7,.99,1.05,1),(.05,-.05,5.8,1.15,1.15,0),(-.12,.10,6.9,1.02,1.25,1),(.02,0,7.9,.74,1.5,2)]]

def birch(idx,lod,bounds):
    f=Form()
    plan=[(V(c[:3]),*c[3:]) for c in BIRCH_PLANS[idx]]
    bend=[.16,-.14,.10][idx]
    axis=bent([V((0,0,-.51)),V((0,0,.5)),V((bend,.05,2.1)),V((bend*.4,0,3.9)),V((0,0,5.4))])
    rad=lambda t:.20+.12*(1-t)+.17*max(0,1-t*3.2)**2
    white=['b9ad9f','fbf6ea','fffaf0','f4ead8','cbb592']
    if lod>1: white=['e9dfd0','fbf6ea','fffaf0','f4ead8']
    bole(f,axis,rad,white,lod,[[0,.09,.2,.4,.62,1],[0,.12,.3,1],[0,.2,1],[0,1]],[10,7,5,3],4,.52,.04)
    # Dark scars, wide and short, all around the white bark.
    if lod<3:
        for j in range([15,9,4][lod]):
            rng=Random(idx*53+j)
            t=.155+.036*j if lod==0 else .165+.058*j if lod==1 else .19+.11*j
            a=j*2.4+idx
            p=axis(t)
            high=rng.uniform(.06,.11)*(1,1.15,1.5)[lod]
            wide=rng.uniform(.42,.75)*(1,1.1,1.4)[lod]
            r=rad(t)*(1.035,1.07,1.12)[lod]
            c=paint('34343c')
            spots=[f.v(p+ray(a+x*wide)*(r if x else r*1.02)+Z*z*high,c,.1*t*t) for x,z in [(-1,.2),(-.1,-1),(1,-.1),(.15,1)]]
            f.face(spots[0],spots[1],spots[3])
            f.face(spots[1],spots[2],spots[3])
    crown(f,plan,lod,'birch',.68,38,BIRCHES,51+idx,[(8,5),(7,4),(6,3),(4,3)],.26,.45,-.8)
    return f,pinned(f,bounds,[(axis(0),axis(.5),.42,.38),(axis(.5),axis(.9),.38,.32)])

FIRS=['12483d','1f6f52','2f8559','3f9a63','6cb878']
def fir(idx,lod,bounds):
    f=Form()
    tiers=[[(1.15,3.25,2.9),(2.95,2.75,2.75),(4.7,2.2,2.55),(6.4,1.62,2.35),(8.0,1.15,2.2)],
           [(1.0,3.2,2.5),(2.5,2.85,2.4),(3.95,2.42,2.3),(5.35,1.95,2.2),(6.7,1.45,2.05),(8.05,1.1,2.1)]][idx]
    top=11.3
    axis=bent([V((0,0,-.5)),V((0,0,1.5)),V((.04,0,4.5)),V((.0,.02,8.))])
    bole(f,axis,lambda t:.36+.24*max(0,1-t*3)**2,BARK,lod,[[0,.1,.2,.5],[0,.13,.4],[0,.35],[0,.3]],[9,7,5,3],5,.7)
    for i,(z,r,h) in enumerate(tiers):
        lift=i/(len(tiers)-1)
        lean=ray(i*2.2+idx)*.07
        tone=.80+.28*lift
        n=[[11,10,9,8,7,7],[11,10,9,8,7,7],[9,8,7,6,6,5],[6,6,5,5,4,4]][lod][i]
        turn=i*.71+idx*.4
        # A closed skirt underneath, with the shadow painted on.
        peak=top if i==len(tiers)-1 else z+h
        dark=.62 if lod<2 else 1
        w0,w1=.14+.22*lift,.12+.30*lift
        if lod<2:
            base=[f.v(lean+ray(turn+tau*(j+.5)/n)*r*.80+Z*(z+.34),ramp(FIRS,.12)*tone*dark,w0) for j in range(n)]
            ring=[f.v(lean+ray(turn+tau*(j+.5)/n)*r*.40+Z*(z+h*.56),ramp(FIRS,.28)*tone,w0) for j in range(n)]
            tip=f.v(lean*.5+Z*peak,ramp(FIRS,.6)*tone,w1)
            under=f.v(lean+Z*(z+.75),paint('0d332e')*tone,w0)
            f.join(base,ring)
            for j in range(n):
                f.face(ring[j],ring[(j+1)%n],tip)
                f.face(base[(j+1)%n],base[j],under)
            # Broad boughs hang over it like roof tiles, with snow-light tips.
            for layer in range(2 if lod==0 and i<len(tiers)-1 else 1):
                m=n
                for j in range(m):
                    rng=Random(idx*301+i*37+j+layer*9)
                    a=turn+tau*(j+.5*layer)/m+rng.uniform(-.08,.08)
                    d,side=ray(a),ray(a+pi/2)
                    far=r*rng.uniform(.93,1.09)*(1 if not layer else .66)
                    foot=z+rng.uniform(-.10,.12)+(h*.34 if layer else 0)
                    head=z+h*(.72 if not layer else .95)*(1.12 if i==len(tiers)-1 else 1)
                    def path(t): return lean+d*(far*(.12+.88*t))+Z*(mix(head,foot,t**.80)+(.20 if i<len(tiers)-1 else .04)*sin(pi*t)+.17*max(0,t-.72)*3)
                    span=tau*r/m*(.60 if not layer else .44)
                    f.blade(path,side,lambda t:span*(.20+.92*sin(pi*min(1,t*.98+.02)**1.12)**.85),
                            [FIRS[0],FIRS[1],FIRS[2],FIRS[3],FIRS[4]] if (j+i)%3 else [FIRS[0],FIRS[1],FIRS[2],FIRS[3]],
                            [[0,.34,.62,.84,1],[0,.55,1]][lod],(w0,.62+.3*lift),.30,rng.uniform(-.12,.12))
        else:
            # The far versions keep the zigzag edge and the light tips.
            spike=[]
            for j in range(n):
                a=turn+tau*j/n
                spike.append(f.v(lean+ray(a)*r*1.10+Z*z,ramp(FIRS,.74)*tone,.62+.3*lift))
                if lod==2 or i<3: spike.append(f.v(lean+ray(a+pi/n)*r*.80+Z*(z+.40),ramp(FIRS,.24)*tone,w0))
            tip=f.v(lean*.5+Z*peak,ramp(FIRS,.55)*tone,w1)
            m=len(spike)
            for j in range(m): f.face(spike[j],spike[(j+1)%m],tip)
            if lod==2 or i==0:
                under=f.v(lean+Z*(z+.7),paint('0d332e'),w0)
                for j in range(m): f.face(spike[(j+1)%m],spike[j],under)
    if lod<2:
        # Fat cones under the upper boughs.
        for j in range([7,4][lod]):
            rng=Random(idx*7+j)
            z,r,h=tiers[1+j%3]
            a=j*2.4+idx
            p=ray(a)*r*.80+Z*(z+.05)
            f.egg(p,(.135,.135,.29),['6b3a22','a8622f','d08a44'],.6,[7,5][lod],[4,3][lod])
    return f,pinned(f,bounds,[(axis(0),axis(.45),.44,.42),(axis(.45),axis(1),.42,.30)])
