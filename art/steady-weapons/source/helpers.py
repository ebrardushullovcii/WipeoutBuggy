# What the three weapons need in a picture. The numbers are the ones from the game's code. Run by shot.py.
MORE_ACTIONS=[]
def toward(d,p=(0,0,0),s=1):
 # a matrix whose front (-Y) looks along d
 y=-V(d).normalized();x=y.cross(Z).normalized();z=x.cross(y);M=Matrix((x,y,z)).transposed().to_4x4();return Matrix.Translation(V(p))@M@(Matrix.Diagonal((s,s,s,1)) if not isinstance(s,tuple) else Matrix.Diagonal((*s,1)))
def flat_yaw(d):return Matrix.Rotation(atan2(d.y,d.x)+pi/2,4,'Z')
def lob(a,b,u,h):return a.lerp(b,u)+Z*4*h*u*(1-u)
def car(at,ang,place,make):
 # make(place matrix in the world) puts the weapon there
 M=buggy(at,ang);make(M@T(place,(0,0,180)) if len(place)==3 else M@T(place[:3],(0,0,place[3])));return M
def chest(q,h=.95):return V(q)+Z*h
def stand(q,act,ang=None,look=None,big=False):
 put(ACTS[act],Matrix.Translation(on(q))@T(r=(0,0,ang if ang is not None else yaw(V(look)-V(q)))))
def piece(r,clipname=None,f=1):return still([r,*r.children_recursive],clipname,f,r)   # here the skeleton itself is the piece
