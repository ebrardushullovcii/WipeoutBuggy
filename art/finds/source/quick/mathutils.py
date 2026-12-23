"""A small stand-in for Blender's vectors, so the finds can be built and measured without Blender. Only what our scripts use."""
import math
class Vector:
    __slots__=('c',)
    def __init__(s,c=(0,0,0)): s.c=[float(a) for a in c]
    def __iter__(s): return iter(s.c)
    def __len__(s): return len(s.c)
    def __getitem__(s,i): return s.c[i]
    def __setitem__(s,i,v): s.c[i]=v
    def __add__(s,o): return Vector([a+b for a,b in zip(s.c,o)])
    __radd__=__add__
    def __sub__(s,o): return Vector([a-b for a,b in zip(s.c,o)])
    def __rsub__(s,o): return Vector([b-a for a,b in zip(s.c,o)])
    def __neg__(s): return Vector([-a for a in s.c])
    def __mul__(s,k): return Vector([a*k for a in s.c])
    __rmul__=__mul__
    def __truediv__(s,k): return Vector([a/k for a in s.c])
    def dot(s,o): return sum(a*b for a,b in zip(s.c,o))
    def cross(s,o): a,b=s.c,list(o); return Vector((a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]))
    @property
    def length(s): return math.sqrt(sum(a*a for a in s.c))
    def normalized(s): l=s.length; return Vector([a/l for a in s.c]) if l else Vector(s.c)
    def copy(s): return Vector(s.c)
    def lerp(s,o,t): return s*(1-t)+Vector(o)*t
    def to_track_quat(s,track='-Y',up='Z'):
        assert (track,up)==('-Y','Z'); y=-s.normalized(); w=Vector((0,0,1)) if abs(y.z)<.999 else Vector((0,1,0)); z=(w-y*w.dot(y)).normalized(); x=y.cross(z)
        class Q:
            def to_matrix(q): return Matrix(((x.x,y.x,z.x),(x.y,y.y,z.y),(x.z,y.z,z.z)))
        return Q()
    def _p(i): return property(lambda s:s.c[i],lambda s,v:s.c.__setitem__(i,float(v)))
    x,y,z=_p(0),_p(1),_p(2)
    xy=property(lambda s:Vector(s.c[:2]))
class Matrix:
    def __init__(s,r=None): s.r=[Vector(q) for q in (r or [[i==j for j in range(4)] for i in range(4)])]
    @staticmethod
    def Identity(n): return Matrix([[i==j for j in range(n)] for i in range(n)])
    @staticmethod
    def Translation(v): m=Matrix.Identity(4); [m.r[i].__setitem__(3,list(v)[i]) for i in range(3)]; return m
    @staticmethod
    def Diagonal(v): v=list(v); return Matrix([[v[i] if i==j else 0 for j in range(len(v))] for i in range(len(v))])
    @staticmethod
    def Rotation(a,n,ax):
        c,q=math.cos(a),math.sin(a); m=Matrix({'X':[[1,0,0],[0,c,-q],[0,q,c]],'Y':[[c,0,q],[0,1,0],[-q,0,c]],'Z':[[c,-q,0],[q,c,0],[0,0,1]]}[ax] if isinstance(ax,str) else rod(ax,a)); return m if n==3 else m.to_4x4()
    def __getitem__(s,i): return s.r[i]
    def __len__(s): return len(s.r)
    def __iter__(s): return iter(s.r)
    def __matmul__(s,o):
        n=len(s.r)
        if isinstance(o,Matrix): return Matrix([[sum(s.r[i][k]*o.r[k][j] for k in range(n)) for j in range(n)] for i in range(n)])
        v=list(o); v4=v+[1.] if n==4 and len(v)==3 else v; q=[sum(a*b for a,b in zip(r,v4)) for r in s.r]; return Vector(q[:len(v)])
    def transposed(s): return Matrix(list(zip(*s.r)))
    def to_4x4(s): return Matrix([[*r,0] for r in s.r]+[[0,0,0,1]]) if len(s.r)==3 else s
    def to_3x3(s): return Matrix([list(r)[:3] for r in list(s.r)[:3]])
    @property
    def col(s): return [Vector(q) for q in zip(*s.r)]
def rod(ax,a):
    x,y,z=Vector(ax).normalized(); c,s,t=math.cos(a),math.sin(a),1-math.cos(a); return [[t*x*x+c,t*x*y-s*z,t*x*z+s*y],[t*x*y+s*z,t*y*y+c,t*y*z-s*x],[t*x*z-s*y,t*y*z+s*x,t*z*z+c]]
class Euler:
    def __init__(s,a=(0,0,0),o='XYZ'): s.a=list(a)
    def to_matrix(s): x,y,z=s.a; return Matrix.Rotation(z,3,'Z')@Matrix.Rotation(y,3,'Y')@Matrix.Rotation(x,3,'X')
class Quaternion: pass
