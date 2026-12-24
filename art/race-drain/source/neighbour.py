"""Read the dam's ground, so the race starts in its own valley. python source/neighbour.py writes work/damground.npz"""
import bpy,os,numpy as np
from pathlib import Path
Path('work').mkdir(exist_ok=True)
with bpy.data.libraries.load(os.path.abspath('../map-dam/map-dam.blend')) as (a,b):b.objects=['Dam • ground']
me=b.objects[0].data;p=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',p);p=p.reshape(-1,3);X=np.unique(p[:,0].round(2));Y=np.unique(p[:,1].round(2));assert len(X)*len(Y)==len(p)
at=me.color_attributes['Dye'];c=np.empty(len(at.data)*4,'f');at.data.foreach_get('color',c);c=c.reshape(-1,4)[:,:3];assert len(c)==len(p)
o=np.lexsort((p[:,0],p[:,1].round(2)));np.savez_compressed('work/damground.npz',X=X,Y=Y,Z=p[o,2].reshape(len(Y),len(X)),C=c[o].reshape(len(Y),len(X),3).astype('f2'));print('dam',len(Y),len(X))
