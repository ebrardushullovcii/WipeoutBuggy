# The pilot on the head of his plane with the fry in front of the beak. The wings stay out and the rod is short, so both faces still read at 64 pixels
src=O['CrabBomber_Mesh'];gn=[g.name for g in src.vertex_groups];dm=[gn[max(v.groups,key=lambda a:a.weight).group] for v in src.data.vertices];f=still('CrabBomber_Mesh','Bomber_Fly',9,I4)
bm=bmesh.new();bm.from_mesh(f.data);bm.verts.ensure_lookup_table();of=lambda *n:[v for v in bm.verts if dm[v.index] in n];mid_=lambda L:V([(min(v.co[k] for v in L)+max(v.co[k] for v in L))/2 for k in range(3)])
def put(L,c,k,to):
 for v in L:v.co=V(to)+(v.co-c)*k
hd=of('head','jaw','tongue','brows');c=mid_(hd);put(hd,c,1.42,c+V((0,-.35,.25)))
for v in of('bib'):v.co=V((v.co.x*1.25,v.co.y-.42,.75+(v.co.z-.75)*.80))
for v in of('body'):v.co.z=.75+(v.co.z-.75)*.72
crab_=[v for v in bm.verts if dm[v.index][:2]=='p_'];c=mid_(of('p_body'));put(crab_,c,1.75,(.08,-1.7,3.10))
for v in of('p_claw_L','p_jaw_L'):v.co+=V((.18,0,-.62))
for v in of('p_claw_R','p_jaw_R'):v.co+=V((-.24,-.1,.16))
fr=of('fry');c=mid_(fr);put(fr,c,1.75,(-1.62,-2.6,1.10))
bmesh.ops.delete(bm,geom=[v for v in bm.verts if dm[v.index][:4] in('wing','prop') or dm[v.index] in('feet','tail','load','line','scarf1','scarf2','rod','rod2') or (dm[v.index]=='body' and v.co.y>-.75)],context='VERTS');bm.to_mesh(f.data);bm.free();obs=[f];az,el=14,4
