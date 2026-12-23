"""Builds and draws the finds without Blender, for quick looks and measurements. Needs NumPy, Pillow, SciPy and scikit-image. The real files come from ../package.py."""
import sys,types,os,json,struct,io,time
SRC=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ART=os.path.dirname(os.path.dirname(SRC)); sys.dont_write_bytecode=True; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),SRC]
import numpy as np; from PIL import Image; from math import *
class Any:
    def __getattr__(s,k): return Any()
    def __call__(s,*a,**k): return Any()
    def __iter__(s): return iter(())
    def __contains__(s,k): return False
    def __setitem__(s,k,v): pass
for n in('bpy','bmesh','openvdb'): m=types.ModuleType(n); m.__getattr__=lambda k:Any(); sys.modules[n]=m
import mathutils; from mathutils import Vector as V,Matrix,Euler
import base,kit
from skimage.measure import marching_cubes
class Ob:
    def __init__(s,v,f,m,flat,name=''): s.v=np.array([tuple(p) for p in v],float).reshape(-1,3); s.f=[tuple(q) for q in f]; s.m=list(m); s.flat=list(flat); s.name=name; s.parent=None; s.loc=V((0,0,0)); s.rot=(0,0,0); s.sc=(1,1,1); s.data=s; s.users_collection=[]
    def transform(s,M): a=np.array([list(r) for r in M]); s.v=s.v@a[:3,:3].T+a[:3,3]
    location=property(lambda s:s.loc,lambda s,v:setattr(s,'loc',V(v))); rotation_euler=property(lambda s:s.rot,lambda s,v:setattr(s,'rot',tuple(v))); scale=property(lambda s:s.sc,lambda s,v:setattr(s,'sc',tuple(v)))
    def world(s):
        if hasattr(s,'W'): return (s.parent.world()@s.W) if s.parent else s.W
        M=np.eye(4); R=np.array([list(r) for r in Euler(s.rot).to_matrix()]); M[:3,:3]=R*np.array(s.sc); M[:3,3]=list(s.loc); return s.parent.world()@M if s.parent else M
    polygons=property(lambda s:[types.SimpleNamespace(vertices=f) for f in s.f])
def build(s,name,col=None): return Ob(s.v,s.f,[s.mats[i] for i in s.m],s.flat,name)
kit.Mesh.build=build
def dec(v,f,tris):
    return v,f
def solid(name,prims,tris,mat,h=.05,pad=.12,box=None,col=None,smooth=0):
    if box is None: b=[f.box for op,f,k in prims if op=='+']; box=(np.min([q[0] for q in b],0)-pad,np.max([q[1] for q in b],0)+pad)
    n=np.prod((np.array(box[1])-box[0])/h); h=h*max(1,(n/90000)**(1/3)); ax,d=kit.sculpt(prims,box[0],box[1],h); d=np.pad(d,1,constant_values=h); v,f,_,_=marching_cubes(d,0.); v=(v-1)*h+np.array([a[0] for a in ax]); o=Ob(v,f[:,::-1],[mat]*len(f),[False]*len(f),name); o.want=tris
    a,b,c=v[f[:,2]],v[f[:,1]],v[f[:,0]]
    if (a*np.cross(b,c)).sum()<0: o.f=[q[::-1] for q in o.f]
    return o
def join(name,obs):
    v,f,m,fl=[],[],[],[]; k=0; w=0
    for o in obs: v.append(o.v); f+=[tuple(i+k for i in q) for q in o.f]; k+=len(o.v); m+=o.m; fl+=o.flat; w+=getattr(o,'want',sum(len(q)-2 for q in o.f))
    r=Ob(np.concatenate(v),f,m,fl,name); r.want=w; return r
def pivot(o,p): o.v=o.v+np.array(list(o.loc))-np.array(list(V(p))); o.loc=V(p); return o
for mod in(kit,base): mod.solid=solid; mod.join=join; mod.pivot=pivot; mod.tri_count=lambda o:getattr(o,'want',sum(len(q)-2 for q in o.f))
base.M=lambda k:k
class Find(base.Find):
    def __init__(s,name): s.name=name; s.parts={}; s.extra=None; s.col=Any()
    def add(s,name,ob,at=(0,0,0),parent=None,axis=None):
        obs=ob if isinstance(ob,(list,tuple)) else [ob]; obs=[o.build(name) if isinstance(o,kit.Mesh) else o for o in obs]; o=join(name,obs); s.note(name,o,at,parent,axis); o.W=np.eye(4); return o
    def pose(s,q=None,**k):
        for n,m in s.solve(dict(q or {},**k)).items(): s.parts[n]['ob'].W=m
        return s
    def nest(s): return s
    def solve(s,q=None): s.settle(); return super().solve(q)
base.Find=Find
class E(Ob):
    def __init__(s,at=(0,0,0),turn=0,sc=1,rot=None): super().__init__([],[],[],[]); s.location=at; s.rotation_euler=rot or (0,0,radians(turn)); s.scale=(sc,)*3
def hexc(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])
COLS={k:hexc(v[0]) for k,v in base.COL.items()}; COLS.update(glowy=hexc('#ffe27a'),glowr=hexc('#ff6a5a'),gloww=hexc('#fffbe8'))
def glb(path,keep=lambda n:True,flat=False):
    """Triangles and one colour each from a GLB, in Blender axes."""
    b=open(path,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; J=json.loads(b[20:20+n]); B=b[28+n:]; IM={}
    def acc(i):
        a=J['accessors'][i]; v=J['bufferViews'][a['bufferView']]; t={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]; k={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; return np.frombuffer(B,t,a['count']*k,v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,k)
    def img(i):
        if i not in IM: v=J['bufferViews'][J['images'][i]['bufferView']]; o=v.get('byteOffset',0); im=Image.open(io.BytesIO(B[o:o+v['byteLength']])).convert('RGB'); im.thumbnail((1024,1024)); IM[i]=np.asarray(im)/255
        return IM[i]
    def mat(q):
        if 'matrix' in q: return np.array(q['matrix']).reshape(4,4).T
        M=np.eye(4); x,y,z,w=q.get('rotation',(0,0,0,1)); M[:3,:3]=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])*np.array(q.get('scale',(1,1,1))); M[:3,3]=q.get('translation',(0,0,0)); return M
    P,C=[],[]
    def walk(i,M):
        q=J['nodes'][i]; W=M if 'skin' in q else M@mat(q)
        if 'mesh' in q and keep(q['name']):
            for p in J['meshes'][q['mesh']]['primitives']:
                v=acc(p['attributes']['POSITION']); v=v@W[:3,:3].T+W[:3,3]; I=acc(p['indices']).reshape(-1,3); m=J['materials'][p['material']].get('pbrMetallicRoughness',{}) if 'material' in p else {}; c=np.tile(np.array(m.get('baseColorFactor',(1,1,1,1))[:3])**(1/2.2),(len(I),1))
                if 'baseColorTexture' in m: T=img(J['textures'][m['baseColorTexture']['index']]['source']); u=acc(p['attributes'].get('TEXCOORD_%d'%m['baseColorTexture'].get('texCoord',0),p['attributes'].get('TEXCOORD_0')))[I].mean(1)%1; c=c*T[(u[:,1]*(T.shape[0]-1)).astype(int),(u[:,0]*(T.shape[1]-1)).astype(int)]
                P.append(v[I][:,:,[0,2,1]]*[1,-1,1]); C.append(c)
        for k in q.get('children',()): walk(k,W)
    for i in J['scenes'][0]['nodes']: walk(i,np.eye(4))
    return np.concatenate(P),np.concatenate(C)
def place(pc,at=(0,0,0),turn=0,pitch=0,roll=0,sc=1): p,c=pc; R=np.array([list(r) for r in (Matrix.Rotation(radians(turn),3,'Z')@Matrix.Rotation(radians(pitch),3,'X')@Matrix.Rotation(radians(roll),3,'Y'))]); return p*sc@R.T+np.array(at),c
def tri(obs):
    """[Ob] -> triangles, colours, corner normals"""
    P,C,N=[],[],[]
    for o in obs:
        if not o.f: continue
        W=o.world(); v=o.v@W[:3,:3].T+W[:3,3]; I=[];m=[];fl=[]
        for q,a,b in zip(o.f,o.m,o.flat):
            for i in range(1,len(q)-1): I.append((q[0],q[i],q[i+1])); m.append(a); fl.append(b)
        I=np.array(I); t=v[I]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); vn=np.zeros_like(v); [np.add.at(vn,I[:,k],n) for k in range(3)]; vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; cn=vn[I]; bad=((cn*n[:,None]).sum(-1)<.45)|np.array(fl)[:,None]; cn=np.where(bad[...,None],n[:,None],cn); P.append(t); C.append(np.array([COLS[a] for a in m])); N.append(cn)
    return np.concatenate(P),np.concatenate(C),np.concatenate(N)
def zbuf(X,Y,D,w,h,cull):
    zb=np.full((h,w),1e9); id_=np.full((h,w),-1); ar=(X[:,1]-X[:,0])*(Y[:,2]-Y[:,0])-(X[:,2]-X[:,0])*(Y[:,1]-Y[:,0]); ok=np.nonzero(((ar<0) if cull else (ar!=0))&(D.min(1)>.05)&(X.max(1)>0)&(X.min(1)<w)&(Y.max(1)>0)&(Y.min(1)<h))[0]; B=np.zeros((h,w,2))
    for t in ok:
        a,b,d=X[t],Y[t],1/D[t]; x0,x1=max(0,int(a.min()-.5)),min(w-1,int(a.max()+.5)); y0,y1=max(0,int(b.min()-.5)),min(h-1,int(b.max()+.5))
        if x1<x0 or y1<y0: continue
        gx=np.arange(x0,x1+1)[None]+.5; gy=np.arange(y0,y1+1)[:,None]+.5; q=ar[t]; l1=((gx-a[0])*(b[2]-b[0])-(a[2]-a[0])*(gy-b[0]))/q; l2=((a[1]-a[0])*(gy-b[0])-(gx-a[0])*(b[1]-b[0]))/q; l0=1-l1-l2; m=(l0>=0)&(l1>=0)&(l2>=0)
        if not m.any(): continue
        z=1/(l0*d[0]+l1*d[1]+l2*d[2]); Z=zb[y0:y1+1,x0:x1+1]; m&=z<Z
        if m.any(): Z[m]=z[m]; id_[y0:y1+1,x0:x1+1][m]=t; S=B[y0:y1+1,x0:x1+1]; S[m]=np.stack([(l1*d[1]*z)[m],(l2*d[2]*z)[m]],-1)
    return zb,id_,B
def shot(path,sets,eye,tgt,lens,size=(960,640),ground=(.80,.66,.47),ss=1):
    T=time.time(); w,h=size[0]*ss,size[1]*ss; P,C,N=[],[],[]
    for s in sets:
        if len(s)==3: p,c,n=s
        else: p,c=s; n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); n=n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12); n=np.repeat(n[:,None],3,1)
        P.append(p);C.append(c);N.append(n)
    P,C,N=map(np.concatenate,(P,C,N)); e=np.array(eye,float); f=np.array(tgt,float)-e; f/=np.linalg.norm(f); r=np.cross(f,(0,0,1)); r/=np.linalg.norm(r); u=np.cross(r,f); k=w*lens/36; q=P-e; D=q@f; X=w/2+k*(q@r)/np.maximum(D,.05); Y=h/2-k*(q@u)/np.maximum(D,.05); zb,I,B=zbuf(X,Y,D,w,h,True)
    gx,gy=np.meshgrid(np.arange(w)+.5,np.arange(h)+.5); ray=f+r*((gx-w/2)/k)[...,None]-u*((gy-h/2)/k)[...,None]; L=np.array([-.52,-.55,.70]); L/=np.linalg.norm(L); img=np.zeros((h,w,3)); hit=I>=0
    sky=np.clip(ray[...,2]*1.6+.35,0,1)[...,None]; img[:]=np.array([.80,.90,.96])*(1-sky)+np.array([.42,.66,.90])*sky; gt=np.where(ray[...,2]<-1e-4,-e[2]/np.minimum(ray[...,2],-1e-4),1e9); G=(~hit|(gt<zb))&(gt<400) if ground is not None else np.zeros_like(hit); hit&=~G
    W=np.zeros((h,w,3)); W[hit]=e+ray[hit]*zb[hit][:,None]; W[G]=e+ray[G]*gt[G][:,None]; n=np.zeros((h,w,3)); n[G]=(0,0,1); t=I[hit]; b=B[hit]; n[hit]=N[t,0]*(1-b.sum(1))[:,None]+N[t,1]*b[:,:1]+N[t,2]*b[:,1:]; n/=np.linalg.norm(n,axis=-1,keepdims=True)+1e-9; col=np.zeros((h,w,3)); col[hit]=C[t]; 
    if ground is not None: col[G]=ground
    a=np.cross(L,(0,0,1)); a/=np.linalg.norm(a); c=np.cross(a,L); S=900; sx,sy,sd=P@a,P@c,-(P@L); lo=np.array([sx.min(),sy.min()]); sp=max(np.ptp(sx),np.ptp(sy))*1.01; sd0=sd.min()-1; sh,_,_=zbuf((sx-lo[0])/sp*S,(sy-lo[1])/sp*S,sd-sd0,S,S,False); M=hit|G; q=W[M]+n[M]*.02; ix=((q@a-lo[0])/sp*S).astype(int); iy=((q@c-lo[1])/sp*S).astype(int); ok=(ix>=0)&(ix<S)&(iy>=0)&(iy<S); lit=np.ones(len(q)); lit[ok]=(-(q[ok]@L)-sd0<=sh[iy[ok],ix[ok]]+sp/S*2.2)
    d=np.clip(n[M]@L,0,1)*lit; amb=.5+.18*n[M][:,2]; H=L-ray[M]/np.linalg.norm(ray[M],axis=1,keepdims=True); H/=np.linalg.norm(H,axis=1,keepdims=True); spec=np.clip((n[M]*H).sum(1),0,1)**40*lit*.35; img[M]=(col[M]**2.2*(amb[:,None]*np.array([.80,.92,1.06])+d[:,None]*np.array([1.05,.95,.80])*1.05))**(1/2.2)+spec[:,None]
    im=Image.fromarray((np.clip(img,0,1)*255).astype('u1')); im=im.resize(size,Image.LANCZOS) if ss>1 else im; im.save(path); print('SHOT',os.path.basename(path),len(P),'tris drawn',round(time.time()-T,1),'s')
def obs(*fs): return tri([p['ob'] for f in fs for p in f.parts.values()])
def put(f,at=(0,0,0),turn=0,sc=1,rot=None): e=E(at,turn,sc,rot); [setattr(p['ob'],'parent',e) for p in f.parts.values() if p['ob'].parent is None]; return f
def label(img,b,*a,**k): return b
base.label=label
def frame(f,clips,name,t): f.pose(clips[f.name][name].fn(t)); return f
def strip(path,make,clips,name,times,eye,tgt,lens,size=(420,420),extra=None,cols=None):
    ims=[]
    for t in times:
        f=make().nest(); frame(f,clips,name,t); shot(SRC+'/../work/_s.png',[obs(f)]+(extra(t) if extra else []),eye,tgt,lens,size); ims.append(Image.open(SRC+'/../work/_s.png').copy())
    c=cols or len(ims); r=-(-len(ims)//c); m=Image.new('RGB',(size[0]*c,size[1]*r)); [m.paste(i,(k%c*size[0],k//c*size[1])) for k,i in enumerate(ims)]; m.save(path)
