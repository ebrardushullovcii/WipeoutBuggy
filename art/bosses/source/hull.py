# save every vertex of both bosses, over whole clips, in their own space
import sys;import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
import anim
out={}
for f,pre,clips in (('surf-van','SV',{'Drive':6,'Ram':6,'Doors_Drop_Loop':24}),('board-giant','BG',{'Walk':4,'Block':8,'Smash':3,'Stunned':8})):
 bpy.ops.wm.open_mainfile(filepath=ROOT+'/%s.blend'%f)
 arm=bpy.data.objects[pre+'_Rig']
 for o in bpy.data.objects:
  if o.type=='MESH':o.hide_set('0' not in o.name.split('_')[1])
 for c,st in clips.items():
  tr=arm.animation_data.nla_tracks[c];P=[]
  for fr in range(0,int(tr.strips[0].frame_end),st):
   anim.use(arm,c,fr+1);dg=bpy.context.evaluated_depsgraph_get()
   for o in bpy.data.objects:
    if o.type!='MESH' or '0' not in o.name.split('_')[1] or not o.name.startswith(pre):continue
    e=o.evaluated_get(dg);n=len(e.data.vertices);a=np.empty(n*3,'f');e.data.vertices.foreach_get('co',a);M=np.array(e.matrix_world);a=a.reshape(-1,3)@M[:3,:3].T+M[:3,3];P.append(a)
  P=np.concatenate(P);P=np.unique(np.round(P/.04).astype(int),axis=0)*.04;out[f+'|'+c]=P.astype('f');print('HULL',f,c,len(P),P.min(0).round(2),P.max(0).round(2),flush=True)
np.savez_compressed(ROOT+'/work/hull.npz',**out)
