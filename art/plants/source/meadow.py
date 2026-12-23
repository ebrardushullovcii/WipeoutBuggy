"""Meadow clumps. One mesh per existing patch, including the flowers."""
from random import Random
from forms import *

petals=[
    ['f6ab36','fff5be','fffff0'],['ff7618','ffc721','ffe979'],
    ['f06118','ffb514','ffdf37'],['d93019','ff6b19','ffa232'],
    ['ffc663','fff2cb','ffffff'],['c6232c','ff5255','ff9275'],
    ['e46414','ff9812','ffdb46'],['bd1e43','ff4372','ff99ab']]
grasses=[['24602d','67a327','c5dd3b'],['28662a','7bab20','ebdc52'],
         ['145632','399032','a1db42'],['385e1d','8bb82e','d6e759']]

def ribbon(f,p,t,h,l,w,colors,lod):
    # One soft bend at medium distance. Very far patches keep a single sail per shoot.
    side=ray(t+pi/2)
    d=ray(t)
    prev=None
    for u in [[0,.42,.76,1],[0,.58,1],[0,1],[0,1]][lod]:
        m=p+d*l*u**1.85+Z*(h*u+sin(pi*u)*l*.34)
        c=ramp(colors,u)
        if u==1:
            row=[f.v(m,c,1)]*2
        else:
            spread=w*(.88+.14*sin(pi*u)-.51*u**2)*(1+.134*lod)
            row=[f.v(m+side*k*spread,c*(1+k*.21),u*.91) for k in [-1,1]]
        if prev:f.join(row,prev,False)
        prev=row

def bloom(f,p,t,h,r,colors,lod,small=False):
    d=ray(t)
    q=p+Z*h+d*h*.25
    turn=Z.rotation_difference(Z+d*.56)
    u,v,n=turn@X,turn@Y,turn@Z
    if lod==0 and not small:
        f.stem(p,q,.016,.012,['2d6b27','9cb52d'],3,0,.71)
    else:
        side=ray(t+1.18)*.027
        for j in range(2 if lod<2 else 1):
            line=side if j==0 else d*.022
            f.face(*[f.v(a,paint(c),w) for a,c,w in [(p-line,'356823',0),(p+line,'60942a',0),
                                                    (q+line*.55,'a5c72f',.71),(q-line*.55,'77a528',.71)]])
    center=f.v(q,paint(colors[0]),.71)
    step=1 if small else 0
    mode=min(3,lod+step)
    if mode<=1:
        for j in range(5):
            a=t+j*tau/5
            e=u*cos(a)+v*sin(a)
            side=u*(-sin(a))+v*cos(a)
            rim=[]
            for x,y,z in ([(-.48,.5,.11),(-.46,.87,.31),(0,1,.42),(.46,.87,.31),(.48,.5,.11)]
                          if mode==0 else [(-.49,.61,.15),(-.28,.96,.38),(.28,.96,.38),(.49,.61,.15)]):
                rim.append(f.v(q+(side*x+e*y+n*z)*r,ramp(colors,y),.89))
            for i in range(len(rim)-1):
                f.face(center,rim[i],rim[i+1])
        seed=['b64412','ff9811','ffdc26'] if colors!=petals[1] else ['893420','b04911','ff8211']
        if mode==0:
            f.egg(q+n*r*.21,(r*.32,r*.32,r*.227),seed,.74,6,3,n)
        else:
            f.lathe([(q+n*r*.16,r*.33,paint(seed[1]),.74),(q+n*r*.39,0,paint(seed[2]),.77)],5,u,v,cap=False)
    else:
        count=10 if mode==2 else 5
        rim=[]
        for j in range(count):
            a=t+j*tau/count
            w=.64 if j%2 and count==10 else 1
            rim.append(f.v(q+r*((u*cos(a)+v*sin(a))*w+n*.32),paint(colors[-1]),.88))
        for j in range(count):f.face(center,rim[j-1],rim[j])

def patch(idx,lod,bounds,kind):
    f=Form()
    dune=kind=='Dune'
    oat=kind=='Oats'
    count=7 if dune else 3
    radius=1.12 if dune else .42
    flowers=(3 if idx%2 else 0) if dune else (3 if idx==2 else 0) if oat else 3+idx%3
    color=petals[(7 if idx%4==3 else 1) if dune else 0 if oat else idx]
    for j in range(count):
        rng=Random(824*idx+31*j+int(oat))
        t=j*2.4+.47*idx
        p=ray(t)*radius*(rng.uniform(.68,1) if j!=3 else .17)-Z*.117
        blades=([5,3,3,2] if dune else [9,6,6,3] if oat else [6,5,4,3])[lod]
        for k in range(blades):
            a=k*2.4+t+rng.uniform(-.28,.28)
            leaf=p+ray(a)*rng.uniform(.02,.093)
            height=rng.uniform(.41,.66) if k else rng.uniform(.49,.65)
            spread=rng.uniform(.19,.42) if k else .12
            ribbon(f,leaf,a,height,spread,rng.uniform(.033,.058) if oat else rng.uniform(.053,.092),grasses[(idx+j+k)%4],lod)
        if j<flowers:
            bloom(f,p,t,.68+.076*sin(j*4+idx),.181 if dune else .143 if oat else .182,
                  color,lod,dune or oat)
        if not dune and not oat and j+3<flowers:
            bloom(f,p-ray(t)*.15,t+2,.57,.156,color,lod)
        if oat and not flowers and (j<2 or idx==3):
            # Bent seed heads with a toasted base and a pale sunlit crown.
            q=p+ray(t)*.13+Z*(.78+.048*cos(t))
            d=(ray(t)*.63+Z).normalized()
            if lod<2:
                f.stem(p,q,.016,.011,['617f25','dbc449'],3,0,.71)
                if lod==0:
                    for k in range(4):
                        u=ray(t+1.56)*(-1)**k
                        f.egg(q+d*.065*k+u*.024,(.047,.047,.098),['a65b14','e4a014','ffe062'],.71+.07*k,4,2,d+u*.47)
                else:
                    f.egg(q+d*.08,(.07,.07,.158),['bb7820','f6bd35','ffed8b'],.81,4,2,d)
            else:
                ribbon(f,p,t,.883,.26,.047,['3a7228','ad9c23','ffdf6a'],lod)
    f.fit(bounds)
    return f,[]
