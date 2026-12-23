# the dog on his chain in the grip of one arm, everything else left out
f=still('KrakenArm_Mesh','Kraken_WalkTheDog',22,I4);src=O['KrakenArm_Mesh'];gn=[g.name for g in src.vertex_groups];bm=bmesh.new();bm.from_mesh(f.data);bm.verts.ensure_lookup_table();dm=[gn[max(v.groups,key=lambda a:a.weight).group] for v in src.data.vertices]
# shorter dog with a bigger head, so he still reads at 64 pixels
dg=[v for v in bm.verts if dm[v.index].startswith('dog')];HD=('dog_head','dog_jaw','dog_tongue','dog_ear_L','dog_ear_R');hv=[v for v in dg if dm[v.index] in HD];y0=max(v.co.y for v in dg);nk=max(v.co.y for v in hv)-.5;zk=sum(v.co.z for v in hv)/len(hv)-.5
for v in dg:
 if v in hv:continue
 v.co.y=y0-(y0-v.co.y)*.60
ny=y0-(y0-nk)*.60
for v in hv:v.co=V((v.co.x*1.5,ny+(v.co.y-nk)*1.5,zk+(v.co.z-zk)*1.5))
arm_=[v for v in bm.verts if dm[v.index].startswith('arm')]
for v in arm_:v.co.x*=1.15
bmesh.ops.delete(bm,geom=[v for v in bm.verts if dm[v.index]=='pool'],context='VERTS');bm.to_mesh(f.data);bm.free();obs=[f];az,el=52,8
