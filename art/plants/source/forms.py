"""Small mesh tools. RGB is linear paint, alpha is deflection at full wind."""
from math import sin, cos, pi, tau
from mathutils import Vector as V
from functools import lru_cache
import bpy

O, X, Y, Z = (V(p) for p in [(0,0,0),(1,0,0),(0,1,0),(0,0,1)])
def ray(t):
    return V((cos(t),sin(t),0))

@lru_cache(None)
def paint(code):
    return V([((i/255+.055)/1.055)**2.4 if i>10 else i/3294.6 for i in bytes.fromhex(code)])

def mix(a,b,t):
    return a*(1-t)+b*t

def ramp(colors, t):
    x=max(0,min(.999999,t))*(len(colors)-1)
    i=int(x)
    return mix(paint(colors[i]),paint(colors[i+1]),x-i)

class Form:
    def __init__(self):
        self.points=[]
        self.rgba=[]
        self.faces=[]

    def v(self,p,c,w):
        self.points.append(p.copy())
        self.rgba.append((*[min(1,max(0,x)) for x in c],w))
        return len(self.points)-1

    def face(self,*f):
        # Adjacent rings can end in a single pole.
        f=tuple(dict.fromkeys(f))
        if len(f)>=3:
            self.faces.append(f)

    def join(self,a,b,loop=True):
        for i in range(len(a) if loop else len(a)-1):
            j=(i+1)%len(a)
            self.face(a[i],a[j],b[j],b[i])

    def lathe(self,rows,n,u=X,v=Y,pattern=None,cap=True):
        prev=None
        for k,(p,r,c,w) in enumerate(rows):
            if not r:
                row=[self.v(p,c,w)]*n
            else:
                row=[]
                for j in range(n):
                    th=tau*j/n
                    d=u*cos(th)+v*sin(th)
                    off,tint=pattern(k,j,th,d) if pattern else (O,1)
                    row.append(self.v(p+d*r+off,c*tint,w))
            if prev:
                self.join(prev,row)
            elif cap:
                self.face(*reversed(row))
            prev=row
        if cap:
            self.face(*prev)

    def egg(self,p,r,colors,w,n=7,h=4,tilt=Z,pattern=None):
        q=Z.rotation_difference(tilt)
        rows=[]
        for i in range(h+1):
            t=pi*i/h
            rows.append((p-(q@Z)*(r[2]*cos(t)),sin(t) if 0<i<h else 0,ramp(colors,i/h),w))
        self.lathe(rows,n,(q@X)*r[0],(q@Y)*r[1],pattern)

    def stem(self,a,b,r,s,colors,n=6,wa=0,wb=0):
        q=Z.rotation_difference(b-a)
        self.lathe([(a,r,paint(colors[0]),wa),(b,s,paint(colors[-1]),wb)],n,q@X,q@Y)

    def blade(self,path,side,width,colors,steps,wind=(0,1),fold=.32,roll=0,vein=0,cuts=(),cup=Z):
        """Curved leaf with a separate cut pattern on each margin. Width is half span."""
        last=None
        for i,t in enumerate(steps):
            m=path(t)
            c=ramp(colors,t)
            w=mix(*wind,t**1.4)
            if i==len(steps)-1:
                row=[self.v(m,c,w)]*len(last)
            else:
                row=[]
                for s in ([-1,-vein,0,vein,1] if vein else [-1,0,1]):
                    k=s
                    if cuts and abs(s)==1 and i in cuts[int(s>0)]:
                        k*=.41
                    d=width(t)
                    pt=m+(side*k+cup*(roll*k-fold*abs(k)))*d
                    if abs(s)==1 and abs(k)<1:
                        pt+=path(t-.016)-m
                    f=(.78 if s<0 else .93) if abs(s)==1 else (1.4 if s==0 and vein else 1.06)
                    row.append(self.v(pt,c*f,w))
            if last:
                # Path x side points out of the lit face.
                self.join(row,last,False)
            last=row

    def fit(self,bounds):
        _,sx,sy,sz,bottom,top=bounds
        for i,size in enumerate((sx,sy,sz)):
            lo=min(p[i] for p in self.points)
            hi=max(p[i] for p in self.points)
            for p in self.points:
                p[i]=(p[i]-lo)*size/(hi-lo)+bottom if i==2 else p[i]*size/(hi-lo)

    def mesh(self,name,mat=None):
        m=bpy.data.meshes.new(name)
        m.from_pydata(self.points,[],self.faces)
        assert not m.validate(),name
        if mat:
            m.materials.append(mat)
            m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
            attr=m.color_attributes.new(name='Dye',type='FLOAT_COLOR',domain='POINT')
            attr.data.foreach_set('color',[x for c in self.rgba for x in c])
            m.color_attributes.active_color=attr
            m.color_attributes.render_color_index=0
        m.update()
        return m
