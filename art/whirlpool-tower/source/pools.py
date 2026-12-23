"""The whirlpool pieces on their own. blender -b --factory-startup -P pools.py -- out.png width samples"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));A_=sys.argv[sys.argv.index('--')+1:]
from stage import *
g=model();sc=bpy.context.scene;gpu(sc,int(A_[2]));simple(sc);P=g['P']
def put(n,loc,k=1,z=1):o=bpy.data.objects.new('W',P[n].data);sc.collection.objects.link(o);o.location=loc;o.scale=(k,k,z)
for x,k in((-13,1),(3,1.7)):
 for q in('Water','Rim','Hole'):put('X_Whirl_'+q,(x,0,0),k,1.2 if k>1 else 1)
for q in('Water','Rim','Hole'):put('X_Maelstrom_'+q,(36,6,0))
put('X_Geyser',(-13,-13,0));buggy((-5.5,-9,0),-70);buggy((14.5,-16,0),-50)
W=int(A_[1]);shoot(A_[0],(8,-62,40),(13,-1,0),34,(W,int(W*.5)))
