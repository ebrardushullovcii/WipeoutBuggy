"""Collision shapes: simple convex blocks. Runs inside build.py last."""
import gate
def hull(pts,name):
 bm=bmesh.new();[bm.verts.new(p) for p in pts];bmesh.ops.convex_hull(bm,input=bm.verts);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS');bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.verts.index_update()
 G.vs=[v.co.copy() for v in bm.verts];[face([v.index for v in f.verts],teal,smooth=False) for f in bm.faces];bm.free();done(name,O,'LP_Base')['collision']='convex'
for s,n in((1,'L'),(-1,'R')):
 hull([(s*x,y,z) for x,y in gate.side() for z in(-.4,6.1)],'LP_Col_Side_'+n);hull([(s*x,y,z) for x,y in((4.3,-1.5),(8.7,-1.5),(8.7,1.0),(4.3,1.0)) for z in(-.4,3.2)],'P6_Col_Tail_'+n)
hull([(x,y,z) for x in(-3.6,3.6) for y in(-2.9,3.3) for z in(6.1,15.5)],'LP_Col_Body')
