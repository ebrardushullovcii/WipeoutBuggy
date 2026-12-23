"""Collision and mesh checks. blender -b --factory-startup -P check.py -- sweep-0 | sweep-1 | spin | mix | mesh"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,build,lib,bmesh
from math import *
from mathutils import Matrix,Vector as V
from mathutils.bvhtree import BVHTree as BV
P=lib.PARTS;up=build.upgrades;mode=sys.argv[-1];T0={}
def tree(names,M=Matrix()):
    v=[];f=[]
    for n in names:
        o=P[n];b=len(v);v+=[M@(o.matrix_world@q.co) for q in o.data.vertices];f+=[[b+i for i in p.vertices] for p in o.data.polygons]
    return (BV.FromPolygons(v,f),v,f)
def where(a,b):
    ov=a[0].overlap(b[0])
    if not ov:return None
    c=[sum((a[1][i] for i in a[2][x]),V())/len(a[2][x]) for x,_ in ov];return len(ov),[tuple(round(fn(p[k] for p in c),1) for k in range(3)) for fn in(min,max)]
def under(o,root):
    while o:
        if o is root:return True
        o=o.parent
    return False
yaw,tl=P['GF_Yaw'],P['GF_Tilt']
if mode.startswith('sweep'):
    # every head part against every static part it can ever share a tier with, once per head height
    S=[f'h{i}t{j}' for i in range(7) for j in range(7) if min(i,j)<=2];half=int(mode[-1])
    for lifted in(0,1):
        co={};R=0
        for s in S:
            if (build.parse(s)[1]>=2)!=bool(lifted):continue
            on=up.state(*build.parse(s))
            for n in on:
                if under(P[n],yaw) and n not in('GF_Yaw','GF_Scarf'):co.setdefault(n,set()).update(m for m in on if not under(P[m],yaw))
        yaw.location.z=build.YZ+up.RISE*lifted;bpy.context.view_layer.update();hp=tl.matrix_world.translation.copy();hits=0;cache={}
        for n in sorted(co)[half::2]:
            k=frozenset(co[n]);st=cache.get(k) or cache.setdefault(k,tree(k))
            for nod in(-8,-4,0,4,8,12) if under(P[n],tl) else (0,):
                N=Matrix.Translation(hp)@Matrix.Rotation(radians(nod),4,'X')@Matrix.Translation(-hp)
                if min(q.z for q in tree([n],N)[1])>8.3:continue      # nothing static is that tall
                for y in range(0,360,15):
                    w=where(st,tree([n],Matrix.Rotation(radians(y),4,'Z')@N))
                    if w:
                        hits+=1
                        if hits<6:print('  HIT',n,'lifted',lifted,'nod',nod,'yaw',y,w)
        print('SWEEP half',half,'lifted',lifted,'head parts',len(sorted(co)[half::2]),'contacts',hits,'tallest static %.2f'%max(q.z for t in cache.values() for q in t[1]),flush=True)
if mode=='spin':
    build.pose(0,0);bpy.context.view_layer.update()
    def spin(names,axis,others,label,step=15):
        c=P[names[0]].matrix_world.translation;A=P[names[0]].matrix_world.to_3x3()@V(axis);o=tree(others);bad=[]
        for a in range(0,360,step):
            w=where(o,tree(names,Matrix.Translation(c)@Matrix.Rotation(radians(a),4,A)@Matrix.Translation(-c)))
            if w:bad.append((a,w))
        print('SPIN',label,'clear' if not bad else f'{len(bad)} contacts e.g. {bad[0]}')
    g=lambda s:['GF_'+x for x in s.split()]
    front=g('Shroud Cage H1_LongNozzle Moustache')
    spin(g('Rotor'),(0,1,0),front,'Rotor');spin(g('H2_Rotor'),(0,1,0),front,'H2_Rotor');spin(g('H3_RotorFront'),(0,1,0),g('H3_Shroud H1_LongNozzle H3_Jaw Moustache H3_RotorBack H3_BeachBall H3_FloatBoard'),'H3_RotorFront')
    spin(g('H3_RotorBack'),(0,1,0),g('H3_Shroud'),'H3_RotorBack');spin(g('H6_RotorFront'),(0,1,0),g('H6_Shroud H1_LongNozzle H6_Jaw'),'H6_RotorFront')
    spin(g('T6_Carousel'),(0,0,1),g('Face T6_Brows Moustache T6_CircusShroud H2_Engines T6_TriplaneWings'),'T6_Carousel')
    spin(g('H6_Hurricane'),(0,0,1),g('Face H6_Brows H2_Engines H6_StormGear'),'H6_Hurricane');spin(g('H6_Debris'),(0,0,1),g('Face H6_Brows H2_Engines H6_StormGear H6_Jaw Moustache H5_Tornado_L H5_Tornado_R'),'H6_Debris')
    spin(g('H4_Tornado'),(0,0,1),g('Face H3_Brows H2_Engines H3_Shroud'),'H4_Tornado')
    for q in'LR':spin(g('H5_Tornado_'+q),(0,0,1),g('Face H3_Brows H2_Engines H6_StormGear H6_Brows'),'H5_Tornado_'+q);spin(g('T4_Blower_'+q),(1,0,0),g('T4_WindTunnel'),'T4_Blower_'+q);spin(g('H3_Updraft_'+q),(0,0,1),g('H1_LongNozzle H3_Jaw'),'H3_Updraft_'+q)
    for q in'1234':spin(g('T5_Pinwheel_'+q),(0,1,0),g('T5_CompassArms T4_WindTunnel T1_BoostStation T2_JumpSprings T6_Bunting'),'T5_Pinwheel_'+q)
    # hero buggy box driven through the tunnel: 2.52 wide, 2.15 tall body + 2.75 antenna
    t=tree(g('T4_WindTunnel'));bad=0
    for y in range(-60,61,2):
        for w,h in((1.262,2.15),(.6,2.75)):
            q=[V((x,y/10+b,z)) for x in(-w,w) for b in(-1.87,1.87) for z in(.16,h)];b=BV.FromPolygons(q,[(0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5)]);bad+=len(t[0].overlap(b))
    print('TUNNEL buggy drive-through contacts',bad)
OK=[{'H1_LongNozzle','H3_Jaw'},{'H1_LongNozzle','H6_Jaw'},{'H2_Engines','H5_Launcher_L'},{'H2_Engines','H5_Launcher_R'},{'H5_Tornado_L','H6_Hurricane'},{'H5_Tornado_R','H6_Hurricane'},{'T1_BoostStation','T4_WindTunnel'},{'T1_BoostStation','T5_CompassArms'},{'T2_JumpSprings','T5_CompassArms'},{'T5_CompassArms','T6_Bunting'}]   # bolted together, or twisters feeding the storm
if mode=='mix':
    # does an upgrade from one path cut into an upgrade from the other, or into a leftover part of its own path?
    for lifted in(0,1):
        yaw.location.z=build.YZ+up.RISE*lifted;build.pose(0,0);bpy.context.view_layer.update();T={n:tree([n]) for n in P};pairs={}
        for h in range(7):
            for t in range(7):
                if min(h,t)>2 or (t>=2)!=bool(lifted):continue
                on=sorted(n for n in up.state(h,t) if n[4].isdigit() or n=='GF_ScarfTail')
                for i,a in enumerate(on):
                    for b in on[i+1:]:pairs.setdefault((a,b),[]).append(f'H{h}T{t}')
        for (a,b),st in pairs.items():
            w=where(T[a],T[b])
            mount=('Shroud' in a+b and not('Bunting' in a+b)) or a[:5]==b[:5] or {a[3:],b[3:]} in OK
            if w and not mount:print('MIX',a,'x',b,w[0],w[1],'in',st[0],'..',st[-1])
    print('MIX done')
if mode=='mesh':
    for n,o in P.items():
        bm=bmesh.new();bm.from_mesh(o.data);seen=set();neg=opn=0;bad=sum(1 for f in bm.faces if f.calc_area()<1e-7)
        for f in bm.faces:
            if f in seen:continue
            st=[f];seen.add(f);isl=[]
            while st:
                a=st.pop();isl.append(a)
                for e in a.edges:
                    for b in e.link_faces:
                        if b not in seen:seen.add(b);st.append(b)
            if all(len(e.link_faces)==2 for a in isl for e in a.edges):
                vol=0
                for a in isl:
                    v=[x.co for x in a.verts]
                    for i in range(1,len(v)-1):vol+=v[0].dot(v[i].cross(v[i+1]))
                neg+=vol<-1e-6
            else:opn+=1
        uv=o.data.uv_layers[0].data;oob=sum(1 for l in uv if not(-.001<=l.uv.x<=1.001 and -.001<=l.uv.y<=1.001))
        if neg or bad or oob:print('MESH',n,'inside-out shells',neg,'zero-area faces',bad,'uv outside',oob,'open',opn)
    print('MESH done',len(P),'parts; scales applied',all(tuple(o.scale)==(1,1,1) for o in P.values()))
