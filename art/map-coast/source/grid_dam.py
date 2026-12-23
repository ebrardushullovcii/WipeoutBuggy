"""The dam's solid shapes for grid.py, straight from its own scripts. From art/map-dam, after source/land.py: python ../map-coast/source/grid_dam.py"""
import sys;sys.path[:0]=['source','../map-redwater/source','../map-coast/source'];import json,numpy as np,parts
z=np.load('work/map.npz');Z=z['z'];p=json.load(open('work/map.json'));X0,X1,Y0,Y1=p['extent'];T=[];I=[];N=[]
for n,v,f,c in parts.solids(p):t=np.asarray(v)[parts.triangles(f)];T.append(t.astype('f4'));I.append(np.full(len(t),len(N),'i4'));N.append(n)
np.savez('work/collision-grid.npz',tri=np.vstack(T),id=np.concatenate(I),names=np.array(N),gx=np.arange(X0,X1+1.),gy=np.arange(Y0,Y1+1.),H=Z,water=-50.);print('dam solids',len(N),sorted(set(N))[:14])
