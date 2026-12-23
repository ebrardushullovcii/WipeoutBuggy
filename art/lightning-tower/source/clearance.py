# Sweeps every moving part against everything that can be visible with it. Prints contacts that are not there at rest.
exec(compile(open('build.py').read().split("if 'save' in sys.argv")[0],'build.py','exec'))
from tiers import *
from mathutils.bvhtree import BVHTree as BV
def kids(o):return [o]+[k for c in o.children for k in kids(c)]
bpy.context.view_layer.update();REST={n:o.matrix_world.copy() for n,o in P.items()}
FXN=lambda n:'_FX_' in n
def tree(n,M=None):
 o=P[n];M=(M@REST[n]) if M else REST[n];return BV.FromPolygons([M@v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons])
base={n:tree(n) for n in P if not FXN(n)}
combos=[(s,o) for s in range(7) for o in range(7) if legal(s,o)]
pairs=lambda n:{m for s,o in combos for v in[visible(s,o)] if n in v for m in v if not FXN(m)}
spin=[('O1_Flywheel','Z',range(0,360,12)),('O2_Stars','Z',range(0,360,12)),('S3_Drops','Z',range(0,360,12)),('S5_Clouds','Z',range(0,360,15)),('S6_Storm','Z',range(0,360,15)),('S6_Core','Z',range(0,360,20)),('S6_Ring_A','X',range(0,360,15)),('S6_Ring_B','Y',range(0,360,15)),('O6_Cells','Z',range(0,360,9)),('O5_Arm','Z',range(-55,56,5)),('LW_Lever','X',range(-20,21,5)),('LW_Jaw','X',range(0,6)),('LW_Head','Z',range(0,360,15))]
bad=0
for n,ax,angs in spin:
 grp=[k.name for k in kids(P[n]) if not FXN(k.name)] if n=='LW_Head' else [n]
 piv=REST[n].translation
 for g in grp:
  others=pairs(g)-set(grp)
  rest={m:len(base[g].overlap(base[m])) for m in others};worst={}
  for a in angs:
   M=Matrix.Translation(piv)@Matrix.Rotation(radians(a),4,ax)@Matrix.Translation(-piv);t=tree(g,M)
   for m in others:
    c=len(t.overlap(base[m]))
    if c>rest[m]*1.6+6 and c>worst.get(m,(0,0))[0]:worst[m]=(c,a)
  for m,(c,a) in worst.items():bad+=1;print(f'CONTACT {g} vs {m}: {c} faces at {a} deg (rest {rest[m]})')
# parts that share a tier but belong to different paths must not run through each other
for a in P:
 for b_ in P:
  if a<b_ and a[0]=='O' and b_[0]=='S' and not FXN(a) and not FXN(b_) and b_ in pairs(a):
   c=len(base[a].overlap(base[b_]))
   if c:bad+=1;print('CROSS',a,b_,c)
print('moving parts checked:',len(spin),'legal combinations:',len(combos),'contacts:',bad)
for s,o in combos:
 v=[P[n] for n in visible(s,o)];n=sum(tri(q) for q in v) if 'tri' in globals() else sum(len(p.vertices)-2 for q in v for p in q.data.polygons)
 z=max((q.matrix_world@w.co).z for q in v for w in q.data.vertices);r=max(max(abs((q.matrix_world@w.co).x),abs((q.matrix_world@w.co).y)) for q in v if q.name!='O5_Arm' for w in q.data.vertices if (q.matrix_world@w.co).z<6)
 print(f'S{s} O{o} tris {n} height {z:.2f} half-width below 6 m {r:.2f}')
R=lambda n:max(max(abs(c) for c in (REST[n]@w.co)[:2]) for w in P[n].data.vertices)
for n in('LW_Body','S3_Moat','S3_Umbrella','S5_Clouds','S6_Storm','O3_Legs','O4_Relays','O5_Arm'):print(f'REACH {n} {R(n):.2f}')
