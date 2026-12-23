# How a hole can be seen in ground that is never cut. Used by shots/black-hole-drain.py, hole_check.py and, word for word, by the game: see hole.hlsl.
# Everything that is below the opening is pulled along the line of sight until it lies in a thin layer right under the opening, above the ground.
# From the camera every point stays on the same pixel, and what was behind stays behind, so it looks exactly like the real thing.
import numpy as np
SQUASH=.02          # a point 1 m below the opening ends up 2 cm below it
class Hole:
 # M: place of the drain, size included. radius and height: X and Z of Drain_Mouth in this frame
 def __init__(s,M,radius,height):
  s.M=np.array(M,float);s.I=np.linalg.inv(s.M);s.r=radius;s.h=height
 def local(s,P):return P@s.I[:3,:3].T+s.I[:3,3]
 def world(s,P):return P@s.M[:3,:3].T+s.M[:3,3]
 def pull(s,P,eye):
  # P: points in the world. Gives back where to draw them, and which were moved
  p=s.local(np.asarray(P,float));e=s.local(np.asarray(eye,float)[None])[0];d=p[:,2]-s.h
  low=(d<0)&(np.hypot(p[:,0],p[:,1])<s.r*1.03)&(e[2]>s.h)
  k=(SQUASH*d-(e[2]-s.h))/np.minimum(d-(e[2]-s.h),-1e-9)      # part of the way from the eye to the point
  q=np.where(low[:,None],e+(p-e)*k[:,None],p);return s.world(q),low
def seen(t,hole,moved=None):
 # shader nodes that say 1 where a pixel stays. For pulled pieces: inside the opening. For the ground (moved=None): outside it
 import bpy
 N=t.nodes;L=t.links
 def m(op,a,b=None):
  n=N.new('ShaderNodeMath');n.operation=op
  for i,v in enumerate((a,b)):
   if v is None:continue
   if isinstance(v,(int,float)):n.inputs[i].default_value=v
   else:L.new(v,n.inputs[i])
  return n.outputs[0]
 g=N.new('ShaderNodeNewGeometry').outputs['Position'];ax=[]
 for i in range(3):
  d=N.new('ShaderNodeVectorMath');d.operation='DOT_PRODUCT';L.new(g,d.inputs[0]);d.inputs[1].default_value=hole.I[i,:3];ax.append(m('ADD',d.outputs['Value'],float(hole.I[i,3])))
 r=m('SQRT',m('ADD',m('MULTIPLY',ax[0],ax[0]),m('MULTIPLY',ax[1],ax[1])));low=m('LESS_THAN',ax[2],hole.h+(.001 if moved is None else 0))
 if moved is None:return m('SUBTRACT',1,m('MULTIPLY',m('LESS_THAN',r,hole.r),m('GREATER_THAN',ax[2],-4)))
 return m('SUBTRACT',1,m('MULTIPLY',m('MULTIPLY',low,m('GREATER_THAN',moved,.001)),m('GREATER_THAN',r,hole.r)))
def mask(mat,holes,moved=None):
 # makes a material see-through where seen() says 0
 import bpy
 t=mat.node_tree;o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output);src=o.inputs[0].links[0].from_socket
 for h in holes:
  f=seen(t,h,moved(t) if moved else None);x=t.nodes.new('ShaderNodeMixShader');c=t.nodes.new('ShaderNodeBsdfTransparent');t.links.new(f,x.inputs[0]);t.links.new(c.outputs[0],x.inputs[1]);t.links.new(src,x.inputs[2]);src=x.outputs[0]
 t.links.new(src,o.inputs[0])
def cut(objects,holes):
 # Blender pictures only: the same opening in a copy of the paint of the ground and of the road on top of it, because these pictures don't use the trick
 for obj in objects:
  for s in obj.material_slots:
   if s.material:s.material=s.material.copy();mask(s.material,holes)
def settle(height,x,y,yaw=0,size=1,up=None):
 # Where to put a drain on bumpy ground: the best flat fit through 25 heights, then up until no bump pokes through the opening. The bank around it goes 0.75 m into the ground and hides the rest.
 # height(x,y) -> ground. Gives the place as a matrix, and if it is flat enough here. If not, roll another place
 P=[(0,0)]+[(r*np.cos(a),r*np.sin(a)) for r in(1.05,MOUTH_,4.2) for a in np.arange(8)*np.pi/4]
 Q=np.array([(x+a*size,y+b*size,height(x+a*size,y+b*size)) for a,b in P]);A=np.c_[Q[:,0]-x,Q[:,1]-y,np.ones(len(Q))];(gx,gy,z0),*_=np.linalg.lstsq(A,Q[:,2],rcond=None)
 n=np.array([-gx,-gy,1.]);n/=np.linalg.norm(n);off=(Q[:,2]-A@[gx,gy,z0])*n[2]/size;up_=max(0,off[:17].max()-(RIM_-.08));ok=up_<.12 and off[17:].min()-up_>-.42 and n[2]>.9;up_*=size
 c,s=np.cos(yaw),np.sin(yaw);f=np.array([c,s,0]);f-=n*f.dot(n);f/=np.linalg.norm(f);M=np.eye(4);M[:3,0]=f*size;M[:3,1]=np.cross(n,f)*size;M[:3,2]=n*size;M[:3,3]=np.array([x,y,z0])+n*up_;return M,ok
MOUTH_,RIM_=2.1,.20
