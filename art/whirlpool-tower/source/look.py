"""Quick looks. blender -b --factory-startup -P look.py -- out.png "a,s a,s ..." [turn] [width] [samples] [closer]"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
A=sys.argv[sys.argv.index('--')+1:];from stage import *
OUT,T=A[0],[tuple(map(int,q.split(','))) for q in A[1].split()];TURN=float(A[2]) if len(A)>2 else 0;W=int(A[3]) if len(A)>3 else 1200;SPP=int(A[4]) if len(A)>4 else 12;Z_=A[5].split(',') if len(A)>5 else None
g=model()
if os.getenv('LOD'):
 with bpy.data.libraries.load(os.path.dirname(HERE)+'/whirlpool-tower-lod%s.blend'%os.environ['LOD']) as(x,y):y.objects=x.objects
 for o in y.objects:g['P'][o.name.split('.')[0]]=o
sc=bpy.context.scene;gpu(sc,SPP);simple(sc);gap=15.5 if len(T)>1 else 0
for i,(a,s) in enumerate(T):tower(g,a,s,((i-(len(T)-1)/2)*gap,0,0),TURN)
if len(T)>1:buggy((-(len(T))/2*gap-0.5 if 0 else -(len(T)-1)/2*gap-7.4,-5,0),24);w=len(T)*gap+3;shoot(OUT,(0,-150,9),(0,0,11.2),36*150/w,(W,int(W*29/w)))
elif Z_:z,h=map(float,Z_[:2]);x=float(Z_[2]) if len(Z_)>2 else 0;d=60;shoot(OUT,(x-d*.22,-d*.95,z+4),(x,0,z),36*d/h,(W,W))
else:shoot(OUT,(-22,-52,7),(0,0,7 if max(T[0])<3 else 9.5 if max(T[0])<4 else 12.5),118 if max(T[0])<3 else 84 if max(T[0])<4 else 68,(W,W))
