"""Mesh helpers. The lathe/slab/pipe vocabulary follows the water cannon's build.py so both towers share one shape language."""
import bpy,os,sys,random
from math import *
from mathutils import Vector as V,Matrix
SRC=os.path.dirname(os.path.abspath(__file__));OUT=os.path.dirname(SRC)
X=V((1,0,0));Y=V((0,1,0));Z=V((0,0,1));F=-Y;O=V((0,0,0))
# enamel atlas (shared swatches + Gusto signs)
aqua,orange,red,ivory,navy,rub,steel,gold,wood,rope,deep,wind,crest,badge,dial,placard=range(16)
# sign atlas
UP,BOOST,STORM,CAT6,KITE,CIRCUS,DOWN,HAZ,ACE,FLY,CLOUD,ENAM,JUMP,KNIT,yellow,storm=range(16,32)
AMBER,CYAN,HOT=32,33,34
MATS=[]
def materials():
    def base(name):
        m=bpy.data.materials.new(name);m.use_nodes=True;return m,m.node_tree.nodes,m.node_tree.links.new,m.node_tree.nodes['Principled BSDF']
    def img(ns,f,nc=False):
        t=ns.new('ShaderNodeTexImage');t.image=bpy.data.images.load(SRC+'/work/'+f);t.image.pack();t.location=(-700,-300 if nc else 250)
        if nc:t.image.colorspace_settings.name='Non-Color'
        return t
    m,ns,ln,b=base('Gusto_Enamel');ln(img(ns,'Gusto_Enamel.png').outputs[0],b.inputs['Base Color'])
    s=ns.new('ShaderNodeSeparateColor');s.location=(-350,-250);ln(img(ns,'Gusto_ORM.png',1).outputs[0],s.inputs[0]);ln(s.outputs[1],b.inputs['Roughness']);ln(s.outputs[2],b.inputs['Metallic']);MATS.append(m)
    m,ns,ln,b=base('Gusto_Signs');ln(img(ns,'Gusto_Signs.png').outputs[0],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.42;b.inputs['Metallic'].default_value=.05;MATS.append(m)
    for n,c,e in [('Gusto_Glow_Amber',(1,.52,.08),3.2),('Gusto_Glow_Cyan',(.05,.75,1),2.4),('Gusto_Glow_Red',(1,.08,.03),3)]:
        m,ns,ln,b=base(n);b.inputs['Base Color'].default_value=(*c,1);b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e;b.inputs['Roughness'].default_value=.25;MATS.append(m)
PARTS={}
def start():
    global vs,fs,uvs,sm,mi
    vs=[];fs=[];uvs=[];sm=[];mi=[]
def face(ids,m,uv=None,smooth=True):
    n=len(ids)
    if uv is None:uv=[(.5+.46*cos(tau*i/n),.5+.46*sin(tau*i/n)) for i in range(n)]
    if m<32:
        k=m%16;uv=[((k%4+.009+.982*u)/4,(3-k//4+.009+.982*v)/4) for u,v in uv]
    fs.append(list(ids));uvs.append(uv);sm.append(smooth);mi.append(0 if m<16 else 1 if m<32 else m-30)
class outward:
    """flip everything added inside the block if it came out inside-out (closed shells only)"""
    def __enter__(self):self.n=len(fs)
    def __exit__(self,*a):
        vol=0
        for f in fs[self.n:]:
            for i in range(1,len(f)-1):vol+=vs[f[0]].dot(vs[f[i]].cross(vs[f[i+1]]))
        if vol<0:
            for k in range(self.n,len(fs)):fs[k].reverse();uvs[k]=uvs[k][::-1]
def finish(name,origin,parent=None,sharp=50):
    me=bpy.data.meshes.new(name);me.from_pydata([p-origin for p in vs],[],fs)
    used=sorted(set(mi))
    for k in used:me.materials.append(MATS[k])
    me.polygons.foreach_set('material_index',[used.index(k) for k in mi]);me.polygons.foreach_set('use_smooth',sm)
    l=me.uv_layers.new(name='UVMap');l.data.foreach_set('uv',[c for f in uvs for p in f for c in p]);me.update()
    me.set_sharp_from_angle(angle=radians(sharp))
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    if parent:o.parent=parent;o.location=V(origin)-parent.matrix_world.translation
    else:o.location=origin
    bpy.context.view_layer.update();me.calc_loop_triangles();PARTS[name]=o
    print(f'{name:26}{len(me.loop_triangles):7}',tuple(round(v,2) for v in o.dimensions),flush=True)
    return o
def frame(d):
    w=V(d).normalized();u=Y if abs(w.x)>.93 else X;v=w.cross(u).normalized();return v.cross(w),v,w
def polar(a):return X*cos(a)+Y*sin(a)
def join(rows,m,n,smooth=True,cap=True,closed=False,colors=None,uv=None):
    base=len(vs);k=len(rows);vs.extend([V(p) for r in rows for p in r]);ll=k if closed else k-1
    for j in range(ll):
        for i in range(n):
            a=base+j*n;b=base+((j+1)%k)*n;q=(i+1)%n;c=colors(i,j) if colors else m
            t=uv(i,j) if uv else [(i/n,j/ll),((i+1)/n,j/ll),((i+1)/n,(j+1)/ll),(i/n,(j+1)/ll)]
            face([a+i,a+q,b+q,b+i],c,t,smooth)
    if cap and not closed:
        c0=colors(0,0) if colors else m;c1=colors(0,ll-1) if colors else m
        face(list(range(base,base+n))[::-1],c0,smooth=False);face(list(range(base+(k-1)*n,base+k*n)),c1,smooth=False)
def lat(p,d,pr,m,n=24,cap=True,colors=None,phase=0,closed=False,uv=None):
    u,v,w=frame(d);p=V(p);rg=[u*cos(tau*i/n+phase)+v*sin(tau*i/n+phase) for i in range(n)]
    join([[p+w*h+r*e for e in rg] for h,r in pr],m,n,n>7,cap,closed,colors,uv)
def rod(a,b,r,m,n=12,be=0,r2=None):
    a,b=V(a),V(b);l=(b-a).length;rr=r if r2 is None else r2
    lat(a,b-a,[(0,r-be),(be,r),(l-be,rr),(l,rr-be)] if be else [(0,r),(l,rr)],m,n)
def bolt(p,d,r=.08,m=gold):
    p=V(p);d=V(d).normalized();rod(p-d*.014,p+d*r*.73,r,m,6)
def catmull(p,k=6,closed=False):
    p=list(map(V,p));o=[];n=len(p)
    for i in range(n if closed else n-1):
        g=lambda j:p[j%n] if closed else p[max(0,min(n-1,j))]
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for t in [j/k for j in range(k)]:o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o if closed else o+[p[-1]]
def tube(pts,r,m,n=10,closed=False,colors=None,flute=None,cap=True,flat=1,uv=None):
    """sweep; r is a number, list or f(t). flute(theta) scales radius for ridges"""
    pts=list(map(V,pts));rows=[];N=len(pts)
    for i,p in enumerate(pts):
        w=(pts[(i+1)%N]-pts[i-1]).normalized() if closed or 0<i<N-1 else (pts[1]-pts[0] if not i else pts[-1]-pts[-2]).normalized()
        if not i:u,v,w=frame(w)
        else:v=w.cross(u).normalized();u=v.cross(w)
        rr=r(i/(N-1)) if callable(r) else r[i] if isinstance(r,(list,tuple)) else r
        rows.append([p+rr*(flute(tau*j/n) if flute else 1)*(u*cos(tau*j/n)*flat+v*sin(tau*j/n)) for j in range(n)])
    join(rows,m,n,True,cap and not closed,closed,colors,uv)
def ring(p,d,R,r,m,n=24,k=8,cols=None):
    lat(p,d,[(-r*cos(tau*i/k),R+r*sin(tau*i/k)) for i in range(k)],m,n,False,cols,0,True)
def slab(p,u,v,w,poly,h,m,be=0,smth=False,side=None,top=None,bot=None):
    p=V(p);pts=[V((a,b)) for a,b in poly];rows=[]
    if sum(a.x*b.y-a.y*b.x for a,b in zip(pts,pts[1:]+pts[:1]))<0:pts.reverse()
    for z,e in ([(-h/2,be),(-h/2+be,0),(h/2-be,0),(h/2,be)] if be else [(-h/2,0),(h/2,0)]):
        row=[]
        for i,a in enumerate(pts):
            t=(a-pts[i-1]).normalized();r=(pts[(i+1)%len(pts)]-a).normalized();q=t+r
            x,y=a+e*V((-q.y,q.x))/max(.25,1+t.dot(r));row.append(p+u*x+v*y+w*z)
        rows.append(row)
    n=len(pts)
    with outward():
        join(rows,side if side is not None else m,n,smth,False)
        b=len(vs)-n*len(rows);mx=[max(abs(q[k]) for q in pts) for k in (0,1)]
        t=[(.5+.5*q.x/mx[0]*.98,.5+.5*q.y/mx[1]*.98) for q in pts]
        face(list(range(b,b+n))[::-1],m if bot is None else bot,t[::-1],False);face(list(range(b+n*(len(rows)-1),b+n*len(rows))),m if top is None else top,t,False)
def rect(a,b,r,k=2):
    a/=2;b/=2;r=min(r,a*.96,b*.96)
    if not r:return [(-a,-b),(a,-b),(a,b),(-a,b)]
    return [(i*(a-r)+r*cos(t),j*(b-r)+r*sin(t)) for i,j,t0 in [(1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,pi*1.5)] for t in [t0+q*pi/2/k for q in range(k+1)]]
def box(p,sz,m,b=0,ax=(X,Y,Z),radius=0,**k):
    a,c,h=sz
    poly=rect(a,c,radius) if radius or not b else [(-a/2+b,-c/2),(a/2-b,-c/2),(a/2,-c/2+b),(a/2,c/2-b),(a/2-b,c/2),(-a/2+b,c/2),(-a/2,c/2-b),(-a/2,-c/2+b)]
    slab(p,*ax,poly,h,m,b,radius>0,**k)
def beam(a,b,sz,m,be=0):
    a,b=V(a),V(b);box((a+b)*.5,(*sz,(a-b).length),m,be,frame(b-a))
def upright(d):
    d=V(d).normalized()
    if abs(d.z)>.94:return frame(d)
    u=Z.cross(d).normalized();return u,d.cross(u),d
def sticker(p,d,w,h,m,disc=False,ax=None):
    u,v,d=ax or upright(d);p=V(p)
    poly=[(.5*cos(tau*i/32),.5*sin(tau*i/32)) for i in range(32)] if disc else rect(1,1,0)
    i=len(vs);vs.extend([p+u*w*x+v*h*y for x,y in poly]);face(list(range(i,len(vs))),m,[(x+.5,y+.5) for x,y in poly],False)
def sign(p,d,w,h,m,rim=navy,th=.12,ax=None,r=.12):
    u,v,d=ax or upright(d);box(p,(w+.06,h+.06,th),rim,.03,(u,v,d),r);sticker(V(p)+d*(th/2+.004),d,w-.02,h-.02,m,False,(u,v,d))
def ball(p,r,m,n=12,k=7,ax=(X,Y,Z),colors=None,uv=None):
    u,v,w=ax;a,b,h=r if isinstance(r,tuple) else (r,r,r)
    with outward():join([[V(p)+h*w*sin(t)+(a*u*cos(i*tau/n)+b*v*sin(i*tau/n))*cos(t) for i in range(n)] for t in [pi*(j/k-.5)*.99 for j in range(k+1)]],m,n,colors=colors,uv=uv)
def dome(p,ax,rad,phi,m,n=20,k=6):
    """cap of an ellipsoid around ax[2], used for eyelids"""
    u,v,w=ax;a,b,c=rad
    with outward():join([[V(p)+w*c*cos(t)+(u*a*cos(tau*i/n)+v*b*sin(tau*i/n))*sin(t) for i in range(n)] for t in [phi*(1-j/k)+.02*j/k for j in range(k+1)]],m,n)
def pins(p,d,R,count,r,m=gold,off=.5,skip=()):
    u,v,w=frame(d)
    for i in range(count):
        if i in skip:continue
        t=tau*(i+off)/count;bolt(V(p)+R*(u*cos(t)+v*sin(t)),w,r,m)
def level(z,r,h,m,be=.045,n=32,c=O):rod(c+Z*(z-h/2),c+Z*(z+h/2),r,m,n,min(be,h*.3))
def band(c,d,h,r,w,m,b=.04,n=40):
    d=V(d).normalized();rod(c+d*(h-w/2),c+d*(h+w/2),r,m,n,min(b,w*.3))
def hoop(c,d,h,R,w,m,t=.12,b=.03,n=64,cols=None):
    """open band: a square-section ring you can see through"""
    lat(V(c)+V(d)*h,d,[(-w/2,R-t),(-w/2,R-b),(-w/2+b,R),(w/2-b,R),(w/2,R-b),(w/2,R-t)],m,n,False,cols,0,True)
def candy(z0,z1,r,n,rows,turn,a,b,k):
    """barber-pole column with real spiral edges"""
    join([[polar(tau*i/n+turn*j/rows)*(r if not callable(r) else r(j/rows))+Z*(z0+(z1-z0)*j/rows) for i in range(n)] for j in range(rows+1)],a,n,True,False,False,lambda i,j:a if (i*k*2//n)%2 else b)
def strip(pts,wid,th,colors,side,n=None):
    """ribbon with thickness. wid(t) half width, side(t) width direction"""
    pts=list(map(V,pts));N=len(pts);rows=[]
    for i,p in enumerate(pts):
        t=i/(N-1);w=(pts[min(i+1,N-1)]-pts[max(i-1,0)]).normalized();s=V(side(t));s=(s-w*s.dot(w)).normalized();q=w.cross(s);a=wid(t)
        rows.append([p-s*a-q*th/2,p+s*a-q*th/2,p+s*a+q*th/2,p-s*a+q*th/2])
    with outward():join(rows,0,4,True,True,False,colors,uv=lambda i,j:[(0,j/(N-1)),(1,j/(N-1)),(1,(j+1)/(N-1)),(0,(j+1)/(N-1))])
def arrow(p,u,v,w,L,W,T,m,side=None,be=.05,head=.48,stem=.42):
    """chunky arrow pointing along v"""
    h=L/2;q=h-L*head;s=W*stem/2
    slab(p,u,v,w,[(-s,-h),(s,-h),(s,q),(W/2,q),(0,h),(-W/2,q),(-s,q)],T,m,be,side=side)
def coil(p,d,R,r,L,turns,m,seg=16,n=8,colors=None):
    u,v,w=frame(d);p=V(p);N=int(turns*seg)
    tube([p+w*(L*i/N)+R*(u*cos(tau*i/seg)+v*sin(tau*i/seg)) for i in range(N+1)],r,m,n,colors=colors)
def blade(c,ax,a,r0,r1,chord,pitch,sweep,th,colors,ns=8,sgn=1,nc=10,bow=0):
    """fat cartoon paddle. chord/pitch/sweep are f(t) from root to tip"""
    ax=V(ax).normalized();u,v,_=frame(ax);rows=[]
    for j in range(ns+1):
        t=j/ns;ang=a+sgn*sweep(t);e=u*cos(ang)+v*sin(ang);tn=(ax.cross(e)).normalized()*sgn
        p=pitch(t);cd=tn*cos(p)-ax*sin(p);nm=e.cross(cd).normalized();r=r0+(r1-r0)*t;h=chord(t)/2;k=th*(1-.55*t)
        if j==ns:h*=.72;k*=.6
        rows.append([c+e*(r+(0 if j<ns else -.02)-abs(cos(tau*i/nc))*.0)+cd*h*cos(tau*i/nc)+nm*(k*sin(tau*i/nc)+bow*h*cos(tau*i/nc)**2)+ax*0 for i in range(nc)])
    with outward():join(rows,ivory,nc,True,True,False,colors)
