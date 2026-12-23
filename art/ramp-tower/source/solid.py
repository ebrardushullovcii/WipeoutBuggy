"""Collision shapes. Runs inside build.py last. One closed mesh for the wheels, simple convex blocks for the rest."""
def hull(pts,name,parent='KK_Base'):
 bm=bmesh.new();[bm.verts.new(p) for p in pts];bmesh.ops.convex_hull(bm,input=bm.verts);bm.verts.ensure_lookup_table()
 loose=[v for v in bm.verts if not v.link_faces];bmesh.ops.delete(bm,geom=loose,context='VERTS');bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.verts.index_update()
 G.vs=[v.co.copy() for v in bm.verts]
 for f in bm.faces:face([v.index for v in f.verts],teal,smooth=False)
 bm.free();o=done(name,O,parent);o['collision']='convex';return o
def ground(kind,name):
 """Everything the wheels touch, closed at the bottom. Grid lines follow the outline, so the surface has no steps"""
 ys=[-HALF+HALF*j/28 for j in range(57)];R=[]
 for y in ys:
  hi=5.5;lo=DECK                                             # never wider than the guides
  for _ in range(40):
   mid=(hi+lo)/2;lo,hi=(mid,hi) if ramp.height(mid,y,kind)>.004 else (lo,mid)
  xo=lo;xs=[-DECK+.7*i for i in range(11)]
  side=[DECK+(xo-DECK)*i/8 for i in range(1,9)];xs=[-x for x in side[::-1]]+xs+side;R.append([V((x,y,ramp.height(x,y,kind) if 0<i<len(xs)-1 or lo>5.49 else 0)) for i,x in enumerate(xs)])
 n=len(R[0]);strip(R,lime,lambda j,i:(i/(n-1),j/56));low=lambda p:V((p.x,p.y,-.8))
 strip([[p for p in R[0]][::-1],[low(p) for p in R[0]][::-1]],lime,lambda j,i:(0,j));strip([R[-1],[low(p) for p in R[-1]]],lime,lambda j,i:(0,j))
 strip([[r[0] for r in R],[low(r[0]) for r in R]],lime,lambda j,i:(0,j));strip([[r[-1] for r in R][::-1],[low(r[-1]) for r in R][::-1]],lime,lambda j,i:(0,j))
 strip([[low(p) for p in r][::-1] for r in R],lime,lambda j,i:(0,0));bm=bmesh.new();me=bpy.data.meshes.new('t');me.from_pydata(G.vs,[],G.fs);bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5);bmesh.ops.triangulate(bm,faces=bm.faces);bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
 start();bm.verts.index_update();G.vs=[v.co.copy() for v in bm.verts];[face([v.index for v in f.verts],lime) for f in bm.faces];bm.free();o=done(name,O,'KK_Base');o['collision']='mesh'
ground('base','KK_Col_Ramp');ground('springy','S1_Col_Ramp')
for s,n in((1,'L'),(-1,'R')):
 g=[(s*x,y) for x,y in ramp.guide()];hull([(x,y,z) for x,y in g for z in(-.4,2.4)],'KK_Col_Guide_'+n)
 hull([(s*x,y,2.4) for x,y in((3.65,-1.2),(3.65,2.2),(5.4,-1.2),(5.4,2.2))]+[(s*x,y,7.0) for x,y in((4.1,-3.0),(4.1,-.9),(6.0,-3.0),(6.0,-.9))],'KK_Col_Leg_'+n)
hull([(x,y,z) for x in(-2.1,2.1) for y in(-2.4,1.6) for z in(7.95,12.4)],'KK_Col_Body')
hull([(x,y,z) for x,y in((5.35,-1.2),(7.2,-1.4),(8.05,-.9),(7.9,2.9),(7.2,4.9),(5.45,5.3)) for z in(-.4,2.2)],'KK_Col_Tail')
