"""Picture strip of moves. blender -b --factory-startup -P sheet_moves.py -- out.png "a,s,Clip,seconds,phi;..." width samples height_m"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));A_=sys.argv[sys.argv.index('--')+1:]
from stage import *
import moves
g=model();sc=bpy.context.scene;gpu(sc,int(A_[3]));simple(sc);L=[q.split(',') for q in A_[1].split(';')];gap=float(A_[5]) if len(A_)>5 else 15;h=float(A_[4])
for i,q in enumerate(L):
 a,s=int(q[0]),int(q[1]);p,show,hide=moves.pose(g,q[2],float(q[3]),float(q[4]) if len(q)>4 else 0,s>=3);tower(g,a,s,((i-(len(L)-1)/2)*gap,0,0),0,p,show,hide)
w=len(L)*gap;W=int(A_[2]);shoot(A_[0],(0,-190,16),(0,0,h/2-1.5),36*190/w,(W,int(W*h/w)))
