"""Modelling tools for Redwater's finished look: chunky painted shapes, one colour layer called Dye, no textures.

Every face carries its own paint. Edges are chamfered and a little brighter, which gives the hand-painted look of the coast."""
import bpy,numpy as np
from math import *
from random import Random
from mathutils import Vector as V,Matrix
X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1))
def rgb(h):return np.array(list(bytes.fromhex(h)))/255. if isinstance(h,str) else np.asarray(h,float)
def mix(a,b,t):return rgb(a)*(1-t)+rgb(b)*t
def rot(axis,deg):return Matrix.Rotation(radians(deg),4,axis)
def at(x,y,z=0.):return Matrix.Translation((x,y,z))
class Batch:
 def __init__(s,seed=1):s.v=[];s.f=[];s.c=[];s.sm=[];s.r=Random(seed)
 def add(s,pts,faces,col,smooth=False,M=None,jit=.03,middle=None):
  """col: one colour, one per face, or a function of the point (then it runs smoothly over the face).
  middle: faces are turned to look away from this point."""
  k=len(s.v);P=[V(p) for p in pts]
  if middle is not None:middle=V(middle)
  for i,f in enumerate(faces):
   f=[q for n,q in enumerate(f) if q!=f[n-1]]
   if len(f)<3:continue
   if middle is not None:
    n=(P[f[1]]-P[f[0]]).cross(P[f[2]]-P[f[1]])
    if n.length<1e-12 and len(f)>3:n=(P[f[2]]-P[f[1]]).cross(P[f[3]]-P[f[2]])
    if n.dot(sum((P[q] for q in f),V())/len(f)-middle)<0:f=f[::-1]
   j=1+s.r.uniform(-jit,jit);s.f.append(tuple(k+q for q in f));s.sm.append(smooth)
   k0=col[i] if isinstance(col,(list,tuple)) else col
   if callable(k0):s.c.append([np.clip(rgb(k0(P[q]))*j,0,1) for q in f])
   else:c=np.clip(rgb(k0)*j,0,1);s.c.append([c]*len(f))
  s.v+=[M@p for p in P] if M else P
 def box(s,p,d,col,M=None,ch=.05,edge=1.16):
  """Chamfered box: middle, size."""
  a,b,c=d[0]/2,d[1]/2,d[2]/2;e=min(ch,a*.9,b*.9,c*.9);pts=[];idx={}
  for i in (-1,1):
   for j in (-1,1):
    for k in (-1,1):
     for n,(x,y,z) in enumerate([(a,b-e,c-e),(a-e,b,c-e),(a-e,b-e,c)]):idx[i,j,k,n]=len(pts);pts.append((p[0]+i*x,p[1]+j*y,p[2]+k*z))
  F=[];C=[];base=col if callable(col) else rgb(col);hi=col if callable(col) else np.clip(base*edge+.02,0,1);q=(-1,1)
  for i in q:
   F+=[[idx[i,-1,-1,0],idx[i,1,-1,0],idx[i,1,1,0],idx[i,-1,1,0]],[idx[-1,i,-1,1],idx[1,i,-1,1],idx[1,i,1,1],idx[-1,i,1,1]],[idx[-1,-1,i,2],idx[1,-1,i,2],idx[1,1,i,2],idx[-1,1,i,2]]];C+=[base]*3
   for j in q:
    F+=[[idx[i,j,-1,0],idx[i,j,1,0],idx[i,j,1,1],idx[i,j,-1,1]],[idx[i,-1,j,0],idx[i,1,j,0],idx[i,1,j,2],idx[i,-1,j,2]],[idx[-1,i,j,1],idx[1,i,j,1],idx[1,i,j,2],idx[-1,i,j,2]]];C+=[hi]*3
    for k in q:F.append([idx[i,j,k,0],idx[i,j,k,1],idx[i,j,k,2]]);C.append(hi)
  s.add(pts,F,C,False,M,.02,p)
 def lathe(s,prof,n,col,M=None,smooth=True,cap=(True,True),turn=0.,squash=1.):
  """prof: (radius, height) from the bottom up. col: one colour, or one per ring."""
  pts=[(r*cos(tau*i/n+turn),r*squash*sin(tau*i/n+turn),z) for r,z in prof for i in range(n)];F=[];C=[]
  for k in range(len(prof)-1):
   for i in range(n):
    j=(i+1)%n;F.append([k*n+i,k*n+j,(k+1)*n+j,(k+1)*n+i]);C.append(col[k%len(col)] if isinstance(col,list) else col)
  s.add(pts,F,C,smooth,M)
  for e,k in ((0,0),(1,len(prof)-1)):
   if cap[e] and prof[k][0]>1e-3:
    f=list(range(k*n,k*n+n));s.add(pts,[f[::-1] if not e else f],(col[0 if not e else -1] if isinstance(col,list) else col),False,M)
 def tube(s,path,r,n,col,M=None,smooth=True,cap=True):
  """Round bar along points. r: one radius or one per point. col may be a list with one colour per piece."""
  P=[V(p) for p in path];R=r if isinstance(r,(list,tuple)) else [r]*len(P);pts=[];side=None
  for i,p in enumerate(P):
   t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized()
   side=(side-t*side.dot(t)).normalized() if side is not None else t.orthogonal().normalized();up=t.cross(side)
   pts+=[p+(side*cos(tau*k/n)+up*sin(tau*k/n))*R[i] for k in range(n)]
  F=[];C=[]
  for i in range(len(P)-1):
   for k in range(n):j=(k+1)%n;F.append([i*n+k,i*n+j,i*n+n+j,i*n+n+k]);C.append(col[i%len(col)] if isinstance(col,list) else col)
  s.add(pts,F,C,smooth,M)
  if cap:c0=col[0] if isinstance(col,list) else col;c1=col[(len(P)-2)%len(col)] if isinstance(col,list) else col;s.add(pts,[list(range(n))[::-1]],c0,False,M);m=len(pts)-n;s.add(pts,[list(range(m,m+n))],c1,False,M)
 def ribbon(s,a,b,col,M=None,smooth=False):
  """Strip between two lines of points, seen from the side where a runs left of b going up."""
  n=len(a);s.add(list(a)+list(b),[[i,i+1,n+i+1,n+i] for i in range(n-1)],col,smooth,M)
 def text(s,word,size,col,M,depth=.05,align='CENTER',bold=.018):
  """Chunky letters in the XY plane of M, looking along its +Z."""
  cu=bpy.data.curves.new('t','FONT');cu.body=word;cu.size=size;cu.align_x=align;cu.align_y='CENTER';cu.extrude=depth/2;cu.offset=bold*size;cu.resolution_u=2;cu.space_character=1.06;cu.space_line=.92
  o=bpy.data.objects.new('t',cu);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
  s.add([v.co.copy() for v in me.vertices],[list(p.vertices) for p in me.polygons],col,False,M,0);bpy.data.objects.remove(o);bpy.data.curves.remove(cu)
 def shade(s,low,high,dark=.72,power=1.):
  """Painted shadow near the foot: darkens everything towards height `low`."""
  for f,c in zip(s.f,s.c):
   for i,q in enumerate(f):t=min(max((s.v[q].z-low)/(high-low),0),1)**power;c[i]=c[i]*(dark+(1-dark)*t)
 def save(s,name,mat):
  me=bpy.data.meshes.new(name);me.from_pydata([tuple(v) for v in s.v],[],s.f);me.materials.append(mat)
  me.polygons.foreach_set('use_smooth',s.sm);a=me.color_attributes.new(name='Dye',type='BYTE_COLOR',domain='CORNER')
  c=np.ones((len(me.loops),4),'f');c[:,:3]=np.concatenate([np.array(q) for q in s.c])**2.2;a.data.foreach_set('color',c.ravel());me.color_attributes.active_color=a;me.color_attributes.render_color_index=0;me.update();return me
class E:
 """Shader maths as plain formulas, so the same lines can be read next to ground.hlsl."""
 nt=None
 def __init__(s,k):s.k=k
 @classmethod
 def node(c,kind,**p):
  n=c.nt.nodes.new(kind)
  for k,v in p.items():setattr(n,k,v)
  return n
 @classmethod
 def put(c,sock,v):
  if isinstance(v,E):c.nt.links.new(v.k,sock)
  else:sock.default_value=v
 @classmethod
 def m(c,op,*a):
  n=c.node('ShaderNodeMath',operation=op)
  for i,v in enumerate(a):c.put(n.inputs[i],v)
  return E(n.outputs[0])
 def __add__(s,o):return E.m('ADD',s,o)
 def __radd__(s,o):return E.m('ADD',o,s)
 def __sub__(s,o):return E.m('SUBTRACT',s,o)
 def __rsub__(s,o):return E.m('SUBTRACT',o,s)
 def __mul__(s,o):return E.m('MULTIPLY',s,o)
 def __rmul__(s,o):return E.m('MULTIPLY',o,s)
def fsin(a):return E.m('SINE',a)
def smooth(a,b,x):
 n=E.node('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');E.put(n.inputs[0],x);E.put(n.inputs[1],a);E.put(n.inputs[2],b);return E(n.outputs[0])
def vec(x,y,z):
 n=E.node('ShaderNodeCombineXYZ')
 for i,v in enumerate((x,y,z)):E.put(n.inputs[i],v)
 return E(n.outputs[0])
def split(v):n=E.node('ShaderNodeSeparateXYZ');E.put(n.inputs[0],v);return [E(q) for q in n.outputs]
def noise(p,f,detail=3.3):n=E.node('ShaderNodeTexNoise');E.put(n.inputs['Vector'],p);n.inputs['Scale'].default_value=f;n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.68;return E(n.outputs[0])
def lerp(a,b,t,kind='MIX'):
 n=E.node('ShaderNodeMix',data_type='RGBA',blend_type=kind);E.put(n.inputs[0],t)
 for i,v in ((6,a),(7,b)):E.put(n.inputs[i],v if isinstance(v,E) else (*(rgb(v)**2.2),1))
 return E(n.outputs[2])
def times(c,k):return lerp(c,vec(k,k,k),1.,'MULTIPLY')
def ramp(x,stops):
 n=E.node('ShaderNodeValToRGB');E.put(n.inputs[0],x);r=n.color_ramp
 while len(r.elements)<len(stops):r.elements.new(.5)
 for e,(p,c) in zip(r.elements,stops):e.position=p
 for e,(p,c) in zip(r.elements,stops):e.color=(*(rgb(c)**2.2),1)
 return E(n.outputs[0])
def painted(name,freq=0,rough=.64,glow=0,bump=0.):
 """The same painted material as on the coast. The game's import reads its numbers and rebuilds it."""
 m=bpy.data.materials.new(name);m.use_nodes=True;E.nt=m.node_tree;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=rough
 v=E.node('ShaderNodeVertexColor',layer_name='Dye');c=E(v.outputs[0])
 if freq:
  p=E(E.node('ShaderNodeNewGeometry').outputs['Position'])
  for f,lo in ((freq,.55),(freq*16,.71)):q=noise(p,f);k=ramp(q,[(.31,(lo**(1/2.2),)*3),(.69,(1,1,1))]);c=lerp(c,k,1.,'MULTIPLY')
  if bump:n=E.node('ShaderNodeBump');n.inputs['Strength'].default_value=.32;n.inputs['Distance'].default_value=bump;E.put(n.inputs['Height'],q);E.nt.links.new(n.outputs[0],b.inputs['Normal'])
 E.put(b.inputs['Base Color'],c)
 if glow:E.put(b.inputs['Emission Color'],c);b.inputs['Emission Strength'].default_value=glow
 return m
