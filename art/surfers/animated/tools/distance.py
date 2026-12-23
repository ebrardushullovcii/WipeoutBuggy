"""Low-poly shells for far crowds. Keep the eyes, crest, board graphic and jersey UVs."""
from math import sin,cos,tau
import numpy as np

def shells(big,rest,mid=False):
    points,weights,faces,mats,uv=[],[],[],[],[]
    def vertex(p,bone):
        points.append(tuple(p))
        weights.append(bone)
        return len(points)-1
    def face(ids,mat,coords=None):
        faces.append(ids)
        mats.append(mat)
        uv.extend(coords if coords is not None else [(.5,.5)]*len(ids))
    def loft(mat,n,rows,cap=False,axis=None):
        rings=[]
        for p,w,d,b,v in rows:
            if axis is None:u,r=np.eye(3)[:2]
            else:
                z=np.array(axis)
                r=np.cross(z,[1.,0,0])
                r/=np.linalg.norm(r)
                u=np.cross(r,z)
                u/=np.linalg.norm(u)
            rings.append([vertex(np.array(p)+w*u*sin(tau*j/n-tau/2)-d*r*cos(tau*j/n-tau/2),b) for j in range(n)])
        for i in range(len(rows)-1):
            for j in range(n):
                k=(j+1)%n
                a,b=rings[i],rings[i+1]
                lo,hi=rows[i][-1],rows[i+1][-1]
                face([a[j],a[k],b[k],b[j]],mat if isinstance(mat,str) else mat[i],
                     [(j/n,lo),((j+1)/n,lo),((j+1)/n,hi),(j/n,hi)])
        if cap:
            face(rings[0][::-1],mat if isinstance(mat,str) else mat[0])
            face(rings[-1],mat if isinstance(mat,str) else mat[-1])
    def band(mat,n,rows,bone,cap=False):
        loft(mat,n,[((x,y,z),w,d,bone,v) for x,y,z,w,d,v in rows],cap)
    skin,hair,jersey,short='Salt tan','Sunlit locks','Breaker club','Aloha'
    a,cy,z,h=(.457,-.27,1.697,.859) if big else (.277,-.095,1.235,.535)
    def p(x,y,t):return np.array([a*x,cy+a*y,z+t*h])
    # UV rings match the approved painted face and preserve the smile.
    profile=[(0,.59,.6),(.25,1,.89),(.63,.99,.88),(.93,.86,.78)]
    if mid:profile=[(0,.49,.56),(.1,.84,.81),(.25,1,.89),(.42,1,.88),(.64,.98,.89),(.8,.98,.89),(.94,.84,.78)]
    loft('Freckles',(16 if big else 14) if mid else 8,[(p(0,-.06 if t<.25 else 0,t),w*a,d*a,'head',t) for t,w,d in profile],True)
    # Front-facing patches use the iris map even at the last LOD.
    def patch(mat,x,y,t,w,d,slope=0,n=4):
        ring=[]
        coords=[]
        for j in range(n):
            angle=tau*j/n+tau/(2*n)
            u,v=cos(angle),sin(angle)
            ring.append(vertex(p(x+w*u,y+.25*abs(x+w*u),t+d*v+slope*u),'head'))
            coords.append((.5+.49*u,.5+.49*v))
        face(ring,mat,coords)
    for j in (-1,1):
        x=j*.37
        t=.54 if big else .56
        patch('Porcelain',x,-1.042,t,.31 if big else .324,.15 if big else .175,n=8 if mid else 6)
        patch('Lagoon iris',x*.92,-1.074,t,.16 if big else .195,.1 if big else .12,n=8 if mid else 6)
        patch('Brow',x,-1.095,t+.112 if big else t+.149,.49,.052,j*(.072 if big else .022))
        if big:patch('Roots',j*.367,-1.119,.363,.55,.089,j*.017,6)
        if mid:
            c=p(j*.99,0,.428)
            band(skin,6,[(c[0],c[1],c[2]+a*u,a*w,a*w*.72,v) for u,w,v in [(-.248,.07,0),(0,.21,.5),(.239,.089,1)]],'head',True)
    patch('Sunburn',0,-1.17,.426,.186,.081,n=6)
    # Oversized swept crest and the bright headband.
    loft(['Racing stripes' if big else 'Aqua',hair,hair],12 if mid else 6,
         [(p(0,0,.708),1.13*a,1.08*a,'head',0),(p(0,0,.82),1.15*a,1.08*a,'head',1),
          (p(-.04,-.09,1.055),1.14*a,1.06*a,'head',.34),
          (p(-.12 if big else -.41,-.14,1.219 if big else 1.235),.65*a,.604*a,'head',1)],True)
    if not big:
        loft(hair,6 if mid else 3,[(p(.61,-.74,.99),.17*a,.14*a,'head',0),
             (p(-.39,-.74,1.035),.33*a,.36*a,'head',.7),
             (p(-1.23,-.65,1.226),.02*a,.02*a,'head',1)],False,(-1.,.1,.31))
    if mid:
        for j in (-1,1):
            loft(hair,6,[(p(.93*j,.22,.29),.18*a,.23*a,'head',0),(p(.79*j,.16,.59),.4*a,.56*a,'head',.5),(p(.68*j,.12,.84),.29*a,.54*a,'head',1)],True)
        loft(hair,9,[(p(-.22,-.74,.827),.51*a,.25*a,'head',0),(p(-.08,-.72,1.014),.96*a,.44*a,'head',.6),(p(-.61,-.48,1.19),.5*a,.25*a,'head',1)],True)
    torso=[(.958,.39,.32,'pelvis',0),(1.298,.47,.39,'spine',.31),(1.8,.78,.49,'chest',.74),(2.055,.44,.35,'chest',1)] if big else [(.708,.186,.148,'pelvis',0),(.945,.154,.13,'spine',.4),(1.19,.225,.163,'chest',.85),(1.321,.115,.103,'neck',1)]
    loft(jersey if big else skin,12 if mid else (6 if big else 5),[((0,-.078*v,z),w,d,b,v) for z,w,d,b,v in torso],True)
    hip=.84 if big else .688
    w=.466 if big else .2
    band([short,'Neoprene' if big else 'Tangerine'],10 if mid else (5 if big else 4),[(0,0,hip-w*.34,w*.84,w*.65,.3),(0,0,hip+w*.41,w,w*.78,.87),(0,0,hip+w*.67,w*.94,w*.74,1)],'pelvis')
    for side,j in [('.L',1),('.R',-1)]:
        names=['thigh'+side,'calf'+side,'foot'+side]
        thigh,calf,foot=names
        A,B,C=[np.array(rest[k]) for k in names]
        r=.25 if big else .112
        rows=[(A,r,r,thigh,.95),(A*.19+B*.81,r*1.03,r*1.03,thigh,0),(B,r*.74,r*.74,{thigh:.5,calf:.5},.33),(C,r*.55,r*.55,calf,1)]
        loft([short,skin,skin],8 if mid else 4,rows,False,C-A)
        scale=1.59 if big else 1
        sole=[(0,.121,.198),(.062,.124,.21),(.167,.091,.143)]
        band(['Neoprene',skin],8 if mid else 4,[(C[0]+j*.02,C[1]-.08*scale,z*scale,w*scale,d*scale,z*5) for z,w,d in sole],foot,True)
        upper,lower,hand=['upperarm'+side,'forearm'+side,'hand'+side]
        A,B,C=[np.array(rest[k]) for k in (upper,lower,hand)]
        r=.317 if big else .094
        loft('High tide' if big and j==1 else skin,(8 if big else 7) if mid else (4 if big else 3),[(A+.16*(A-B),r,r,upper,1),(B,r*.78,r*.78,{upper:.5,lower:.5},.2)],True,B-A)
        guard='Neoprene' if big else skin
        rows=[(B,r*.83,r*.83,{upper:.5,lower:.5},.2),(C,r*.85,r*.85,lower,0)]
        if mid:
            rows=[rows[0],(B*.68+C*.32,r,r,lower,.6),(B*.32+C*.68,r,r,lower,.4),rows[1]]
            guard=['Pollen' if big else skin,guard,'Pollen' if big else 'Aqua']
        loft(guard,(8 if big else 7) if mid else (4 if big else 3),rows,True,C-B)
        if mid and j==-1 and not big:
            for direction in [-1,1]:
                loft(skin,4,[(C+np.array([direction*.058,-.055,.074]),.042,.042,hand,0),
                             (C+np.array([direction*.142,-.064,.209]),.014,.014,hand,1)],True)
        palm=C+np.array((0,-.208,-.131) if big else (.034*j,-.058,.039))
        r=.327 if big else .106
        palm_rows=[(-.79,.95),(.78,.92)] if not mid else [(-.94,.44),(-.48,.95),(.37,.98),(.89,.58)]
        band(skin,(8 if big else 7) if mid else (4 if big else 3),[(palm[0],palm[1],palm[2]+z*r,r*w,r*w,(z+1)/2) for z,w in palm_rows],hand,True)
    if not big:
        # Board foil. Warp only the geometry, retaining the deck illustration on both sides.
        profile=[(-.9,.105),(-.61,.22),(-.12,.28),(.35,.26),(.73,.15),(.926,.009)]
        if not mid:profile.pop(1)
        if mid:profile=[(-.9,.12),(-.79,.18),(-.55,.23),(-.35,.26),(-.13,.279),(.08,.279),(.322,.26),(.51,.224),(.68,.171),(.81,.106),(.927,.008)]
        rows=[]
        for t,w in profile:
            row=[]
            for x,y in [(-w,-.035),(w,-.035),(w,.035),(-w,.035)]:
                row.append(vertex((.634+x*cos(.178)+t*sin(.178),-.271+y+.061*(abs(t)/.93)**3,1.074+t*cos(.178)-x*sin(.178)),'board'))
            rows.append(row)
        for i,(lo,hi) in enumerate(zip(rows,rows[1:])):
            for j in range(4):
                k=(j+1)%4
                coords=[]
                for idx,sgn in [(i,-1),(i,1),(i+1,1),(i+1,-1)]:
                    t,w=profile[idx]
                    coords.append((.5+sgn*w/.57,(t+.905)/1.84))
                face([lo[j],lo[k],hi[k],hi[j]],'Canvas' if j%2 else 'Riptide • wax',coords)
        for row in [rows[0][::-1],rows[-1]]:face(row,'Canvas')
    return points,weights,faces,mats,uv
