"""Read the ground of the two maps this race connects, so both ends of the track meet them exactly.
python source/neighbours.py writes work/neighbours.npz"""
import bpy,os
import numpy as np
from pathlib import Path
Path('work').mkdir(exist_ok=True);out={}
for key,file,name in (('red','../map-redwater/map-redwater.blend','Redwater • ground'),('dam','../map-dam/map-dam.blend','Dam • ground')):
 with bpy.data.libraries.load(os.path.abspath(file)) as (a,b):b.objects=[name]
 me=b.objects[0].data;p=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',p);p=p.reshape(-1,3)
 at=me.color_attributes['Dye'];c=np.empty(len(at.data)*4,'f');at.data.foreach_get('color',c);c=c.reshape(-1,4)[:,:3];assert len(c)==len(p)
 X=np.unique(p[:,0].round(2));Y=np.unique(p[:,1].round(2));n=(len(Y),len(X));assert n[0]*n[1]==len(p)
 o=np.lexsort((p[:,0],p[:,1].round(2)));out.update({key+'_z':p[o,2].reshape(n),key+'_c':c[o].reshape(*n,3).astype('f2'),key+'_x':X.astype('f'),key+'_y':Y.astype('f')});print(key,n,X[[0,-1]],Y[[0,-1]])
np.savez_compressed('work/neighbours.npz',**out)
