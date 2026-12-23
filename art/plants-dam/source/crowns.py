"""Leafy crowns for the dam's trees and bushes. A crown is a heap of round clusters, shingled with big leaves.
Every distance version uses the same clusters, so a tree keeps its shape and its colours from 5 m to 500 m."""
from math import sqrt
from random import Random
from forms import *

# x to the right, y from the stem to the tip. The first point is the stem. Counterclockwise.
LEAVES={
    'maple':([(0,0),(.44,-.02),(.30,.27),(.66,.56),(.25,.60),(0,1),(-.25,.60),(-.66,.56),(-.30,.27),(-.44,-.02)],
             [(0,0),(.62,.36),(.24,.55),(0,1),(-.24,.55),(-.62,.36)],[(0,0),(.52,.50),(0,1),(-.52,.50)]),
    'birch':([(0,0),(.36,.22),(.33,.52),(0,1),(-.33,.52),(-.36,.22)],[(0,0),(.40,.36),(0,1),(-.40,.36)],[(0,0),(.42,.40),(0,1),(-.42,.40)]),
    'bush':([(0,0),(.30,.26),(.31,.60),(0,1),(-.31,.60),(-.30,.26)],[(0,0),(.36,.45),(0,1),(-.36,.45)],[(0,0),(.42,.45),(0,1),(-.42,.45)]),
}

def sunlit(ramps):
    """Deepens golds, so that they still look like the given colors in the dam's bright morning sun and not like sand."""
    def deep(code):
        c=[x*k for x,k in zip(paint(code),(.82,.70,.20))]
        return bytes(round(255*(1.055*x**(1/2.4)-.055 if x>.0031308 else 12.92*x)) for x in c).hex()
    return [[deep(c) for c in colors] for colors in ramps]

def inside(p,c,k):
    """Is p inside cluster c, shrunk to k?"""
    q,r=c[0],c[1]
    return (p.x-q.x)**2+(p.y-q.y)**2+((p.z-q.z)/c[2])**2<(k*r)**2

def leaf(f,kind,lod,root,out,tip,length,color,wind,droop,twist=0):
    """One big leaf with a raised middle. out is its face, tip is where it points."""
    t=(tip-out*tip.dot(out)*.35).normalized()
    s=t.cross(out).normalized()
    n=s.cross(t)
    if twist: s,n=s*cos(twist)+n*sin(twist),n*cos(twist)-s*sin(twist)
    pts=LEAVES[kind][min(lod,2)]
    def at(x,y,z):
        return root+(s*x+t*y+n*(z-droop*y*y-.30*abs(x)))*length
    ring=[f.v(at(x,y,0),color*(1.13 if y==1 else .80 if y<.05 else .97),mix(wind,.92,max(0,y)**1.3)) for x,y in pts]
    if lod==0:
        mid=f.v(at(0,.36,.055),color*1.17,mix(wind,.92,.3))
        for i in range(len(ring)): f.face(mid,ring[i],ring[(i+1)%len(ring)])
    else:
        # A fold along the middle, from the stem to the tip.
        top=next(i for i,p in enumerate(pts) if p[1]==1)
        for i in range(1,len(ring)-1): f.face(ring[0],ring[i],ring[i+1])

def crown(f,clusters,lod,kind,length,count,palettes,seed,sides,wind=.24,hang=.0,low=-.62,grow=(.98,1.02,1.10,1.17)):
    """clusters: (middle, radius, flatness, palette number). sides: points around and rings of a cluster, per version."""
    lows=min(c[0].z-c[1]*c[2] for c in clusters)
    highs=max(c[0].z+c[1]*c[2] for c in clusters)
    def light(z): return .76+.27*max(0,min(1,(z-lows)/(highs-lows)))
    n,h=sides[lod]
    keep=[.88,.84,.76,.66][lod]
    swell=grow[lod]
    for i,c in enumerate(clusters):
        p,r,flat,pal=c
        others=[o for o in clusters if o is not c]
        colors=palettes[pal%len(palettes)]
        rng=Random(seed*131+i)
        turn=rng.uniform(0,tau)
        start=len(f.points)
        face0=len(f.faces)
        jitter=[rng.uniform(-1,1) for _ in range(64)]
        def lumps(k,j,t,d):
            w=sin(5*t+turn+k*1.9)
            return d*(r*.05*w),.72+.05*jitter[(k*n+j)%64]
        rows=[]
        for k in range(h+1):
            a=pi*k/h
            z=-cos(a)
            q=p+Z*(r*flat*swell*z)
            rows.append((q,r*swell*sin(a) if 0<k<h else 0,ramp(colors,(.5 if lod<2 else .60)+(.5 if lod<2 else .40)*z)*light(q.z),wind))
        if lod<2: f.lathe(rows,n,ray(turn),ray(turn+pi/2),lumps)
        else:
            # Far away: every ring turned by half a step, so few triangles still look round.
            low_,high_=f.v(rows[0][0],rows[0][2],wind),f.v(rows[-1][0],rows[-1][2],wind)
            last=None
            for k,(q,rr,c_,w) in enumerate(rows[1:-1]):
                ring=[f.v(q+ray(turn+tau*(j+.5*(k%2))/n)*rr*(1+.06*jitter[(k*11+j)%64]),c_*(1+.13*jitter[(k*7+j+20)%64]),w) for j in range(n)]
                for j in range(n):
                    x=(j+1)%n
                    if last is None: f.face(low_,ring[x],ring[j])
                    elif k%2: f.face(last[j],last[x],ring[j]); f.face(ring[j],last[x],ring[x])
                    else: f.face(last[j],ring[x],ring[j]); f.face(last[j],last[x],ring[x])
                last=ring
            for j in range(n): f.face(last[j],last[(j+1)%n],high_)
        # Whatever is buried in a neighbour is never seen.
        f.faces[face0:]=[g for g in f.faces[face0:] if not any(all(inside(f.points[x],o,keep) for x in g) for o in others)]
        if lod>2: continue
        total=round(count*r*r)
        for j in range(total):
            rng=Random(seed*977+i*61+j)
            if j%[1,2,6][lod]: continue
            z=1-(1-low)*(j+.5)/total
            a=turn+j*2.39996+rng.uniform(-.25,.25)
            out=(ray(a)*sqrt(1-z*z)+Z*z).normalized()
            root=p+V((out.x*r,out.y*r,out.z*r*flat))*1.0
            down=-Z-out*(-Z).dot(out)
            down=down.normalized() if down.length>.12 else ray(a)
            side=down.cross(out)
            aim=(down+side*rng.uniform(-.5,.5)+out*rng.uniform(.10,.42)*(1-hang)-Z*hang*.5).normalized()
            size=length*rng.uniform(.82,1.18)*[1,1.34,1.75][lod]
            root-=aim*size*.30
            tip=root+aim*size
            if any(inside(root+out*.12*r,o,1.) or inside(tip,o,.92) for o in others): continue
            own=palettes[(pal+(rng.random()<.16))%len(palettes)]
            color=ramp(own,max(0,min(1,.56+.44*z+rng.uniform(-.17,.17))))*light(root.z)*rng.uniform(.93,1.08)
            leaf(f,kind,lod,root+out*size*.05,out,aim,size,color,wind,rng.uniform(.06,.20)+.10*hang,rng.uniform(-.25,.25))

def hull(a,b,r,s):
    f=Form()
    f.lathe([(a,r,X,0),(b,s,X,0)],8)
    return f

def bent(points):
    """A smooth line through a few points."""
    def at(t):
        x=max(0,min(.99999,t))*(len(points)-1)
        i=int(x)
        u=x-i
        p0,p1,p2,p3=[points[max(0,min(len(points)-1,i+k))] for k in (-1,0,1,2)]
        return .5*(2*p1+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u**3)
    return at

def trim(f):
    """Drops points that no face uses, so they can't stretch the size."""
    used=sorted({i for g in f.faces for i in g})
    new={i:k for k,i in enumerate(used)}
    f.points=[f.points[i] for i in used]
    f.rgba=[f.rgba[i] for i in used]
    f.faces=[tuple(new[i] for i in g) for g in f.faces]

def pinned(f,bounds,trunk):
    """Fits the plant to its size on the map. The foot of the trunk stays on the origin, and the trunk colliders follow."""
    trim(f)
    old=[max(p[i] for p in f.points)-min(p[i] for p in f.points) for i in range(3)]
    base=min(p.z for p in f.points)
    _,sx,sy,sz,bottom,top=bounds
    f.fit(bounds)
    k=(sx/old[0],sy/old[1],sz/old[2])
    move=lambda p:V((p.x*k[0],p.y*k[1],bottom+(p.z-base)*k[2]))
    return [hull(move(a),move(b),r,s) for a,b,r,s in trunk]
