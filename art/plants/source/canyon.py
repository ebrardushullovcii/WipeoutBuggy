"""The blue rosette, the red-flowering saguaro and drive-through debris."""
from random import Random
from forms import *

def agave(idx,lod,bounds):
    f=Form()
    palettes=[['133f46','176864','31a086','96d877','ffd46a'],
              ['163d52','166272','36a7a3','82d5ae','ffba52'],
              ['163e39','187655','60b04d','b6dd59','ffad3a']]
    for layer,(count,length,height,w) in enumerate([(8,1,.33,.215),(7,.77,.72,.21),(5,.43,.99,.173),(3,.14,1.14,.119)]):
        for j in range(count):
            if j>=[[8,7,5,3],[8,7,5,3],[7,6,4,2],[5,4,3,1]][lod][layer]:continue
            rng=Random(idx*97+layer*18+j)
            angle=j*tau/count+layer*.64+idx*.51+rng.uniform(-.16,.16)
            d,side=ray(angle),ray(angle+pi/2)
            l=length*rng.uniform(.88,1.12)
            h=height*rng.uniform(.83,1.18)
            curve=rng.uniform(-.11,.11)
            colors=palettes[(idx+int(layer==3 or j==4))%3]
            face=(Z*l-d*h).normalized()
            last=None
            for u in [[0,.23,.49,.71,.875,.958,1],[0,.33,.65,.88,1],[0,.52,.81,1],[0,.51,1]][lod]:
                mid=d*l*(u*.81+.19*u*u)+Z*(h*(u-.084)+.086*sin(u*tau))+side*curve*u*u
                color=ramp(colors,u*.8 if u<.95 else u)
                span=w*(.46*(1-u)+.81*sin(pi*u)**.84)*(1+lod*.083)
                wind=.34*u**2
                if u==1:
                    row=[f.v(mid,color,wind)]*len(last)
                else:
                    row=[]
                    for k in ([-1,-.85,0,.85,1] if not lod else [-1,0,1]):
                        c=color*(.74+.27*abs(k))
                        if abs(k)==1:
                            c=mix(c,paint('d5e572'),(.55 if not lod else .18)*u)
                        row.append(f.v(mid+span*(side*k+face*.46*abs(k)),c,wind))
                if last:f.join(row,last,False)
                last=row
    f.fit(bounds)
    return f,[]

def cactus(idx,lod,bounds):
    f=Form()
    body=['115242','1e895c','48b458','9ed342']
    def pipe(chain,r):
        last=None
        n=[20,14,9,6][lod]
        for k,(p,tan,scale,shade) in enumerate(chain):
            cross=Y.cross(tan).normalized()
            col=ramp(body,shade)
            wind=.08*max(0,p.z/5)
            if scale==0:
                row=[f.v(p,col,wind)]*n
            else:
                row=[]
                for j in range(n):
                    a=tau*j/n
                    rib=lod<2 and j%2==0
                    out=cross*cos(a)+Y*sin(a)
                    q=p+out*(scale*r*(1.055 if rib else .958))
                    row.append(f.v(q,col*((1.38 if rib else .69) if lod<2 else 1),wind))
            if last:f.join(last,row)
            else:f.face(*reversed(row))
            last=row
    def cap(p,r):
        return [(p+Z*r*sin(a),Z,cos(a),.74+.26*sin(a)) for a in
                [[.45,.91,1.28],[.65,1.13],[.84],[]][lod]]+[(p+Z*r,Z,0,1)]
    def blossom(p,size,angle):
        if lod>1:return
        if lod==1:
            f.egg(p+Z*.087,(.175,.175,.17),['be2640','ff4e34','ffae36'],.12,6,3)
            return
        for i in range(6):
            d=ray(angle+i*tau/6)
            f.egg(p+size*(d*.095+Z*.094),(.079*size,.079*size,.162*size),
                  ['962436','fb3347','ff7840'],.15,5,3,Z+d*.87)
        f.egg(p+Z*.18*size,(.095*size,.095*size,.113*size),['df4a14','ffad18','fff263'],.14,6,3)
    h=4.25+.13*idx
    top=Z*h
    trunk=[(-Z*.68,Z,.86,0),(Z*.21,Z,.93,.17),(Z*(h*.61),Z,1,.47),(top,Z,.98,.74)]
    pipe(trunk+cap(top,.402),.402)
    blossom(top+Z*.376,1.28,.6)
    for sign in [-1,1]:
        d=X*sign
        z=[(1.35,2.03),(2.02,1.2),(1.51,1.09)][idx][int(sign>0)]
        end=[(2.71,3.52),(3.87,2.56),(3.46,3.06)][idx][int(sign>0)]
        p=Z*z
        q=d*.976+Z*end
        chain=[(p,d,.88,.18)]
        for j in range([6,5,4,3][lod]):
            a=pi*.5*j/([6,5,4,3][lod]-1)
            chain.append((p+d*(.483+.493*sin(a))+Z*(.493-.493*cos(a)),d*cos(a)+Z*sin(a),1,.39+.22*sin(a)))
        pipe(chain+[(q,Z,.974,.74)]+cap(q,.298),.298)
        if (sign==1) != (idx==1): blossom(q+Z*.271,.91,idx)
    # A few pale areoles on the sunlit ribs, small enough to disappear by LOD1.
    if lod==0:
        for j in range(10):
            d=ray(tau*j/10)
            for k in range(4):
                z=.74+.842*k+.28*(j%2)
                size=.034
                p=d*(.402*1.055*min(1,.93+.03*z))+Z*z
                side=Z.cross(d)
                f.face(*[f.v(p+size*off,paint('e0e573'),.08*z/5) for off in [side,Z*1.48,-side,-Z*1.48]])
    f.fit(bounds)
    return f,[]

def scatter(idx,lod,bounds):
    from meadow import petals
    f=Form()
    if idx<3:
        c=[['105235','339931','a3d52b'],['0a5347','148755','65c646'],['2b762d','8abd24','efde3a']][idx]
        length=[.36,.51,.29][idx]
        width=[.091,.098,.068][idx]
        f.blade(lambda t:X*length*(t-.5)+Z*.046*sin(pi*t)+Y*.036*t*t,Y,
                lambda t:width*(.13+sin(pi*t)**.67),c,[0,.29,.54,.78,1],(.22,.94),.36)
    else:
        f.blade(lambda t:X*.174*(t-.5)+Z*.044*t*t,Y,lambda t:.017+.057*sin(pi*t**1.6),
                petals[[1,7,0][idx-3]],[0,.35,.68,.9,1],(.3,.98),-.31)
    middle=sum(f.points,O.copy())/len(f.points)
    f.points=[p-middle for p in f.points]
    return f,[]
