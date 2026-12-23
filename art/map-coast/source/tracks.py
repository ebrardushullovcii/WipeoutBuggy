# Signed distance and travel embedded in the road. Noise and tyre lug impressions
# modulate negative bump on that same shader; no geometry above the running surface.
def tracks(o,offset,travel):
 me=o.data;co=np.empty(len(me.vertices)*3,dtype='f');me.vertices.foreach_get('co',co)
 uv=co.reshape(-1,3);i=np.searchsorted(gx,uv[:,0]);j=np.searchsorted(gy,uv[:,1])
 a=me.attributes.new(name='Tread',type='FLOAT_VECTOR',domain='POINT')
 uv[:,0]=offset[j,i];uv[:,1]=travel[j,i];uv[:,2]=0
 a.data.foreach_set('vector',uv.ravel())
 m=soil.copy();m.name='Compressed sand • '+o.name;me.materials[0]=m
 nt=m.node_tree;link=nt.links.new;new=nt.nodes.new
 def calc(op,*args):
  n=new('ShaderNodeMath');n.operation=op
  for k,arg in enumerate(args):
   if isinstance(arg,(float,int)):n.inputs[k].default_value=arg
   else:link(arg,n.inputs[k])
  return n.outputs[0]
 attr=new('ShaderNodeAttribute');attr.attribute_name='Tread';sp=new('ShaderNodeSeparateXYZ');link(attr.outputs['Vector'],sp.inputs[0])
 side,distance=sp.outputs[:2]
 def add(a,b):return calc('ADD',a,b)
 def mul(a,b):return calc('MULTIPLY',a,b)
 def abs0(a):return calc('ABSOLUTE',a)
 def sat(a):return calc('MINIMUM',1,calc('MAXIMUM',0,a))
 def wave(a,b):return calc('SINE',mul(a,b))
 noise0=new('ShaderNodeTexNoise');noise0.inputs['Scale'].default_value=4.6
 link(attr.outputs['Vector'],noise0.inputs[0]);grain=add(noise0.outputs[0],-.5)
 delta=add(abs0(add(side,add(mul(wave(distance,.23),.37),mul(wave(distance,.45),.12)))),-1.04)
 q=add(abs0(delta),mul(grain,.16))
 pressure=sat(add(1.38,mul(q,-5.83)))
 lug=sat(add(.52,mul(wave(add(distance,mul(abs0(delta),.66)),23.4),1.6)))
 intensity=mul(mul(pressure,add(.57,mul(lug,.43))),sat(add(.76,add(mul(grain,.55),mul(wave(distance,.31),.2)))))
 bs=nt.nodes['Principled BSDF']
 mix0=new('ShaderNodeMixRGB');mix0.blend_type='MULTIPLY'
 link(bs.inputs[0].links[0].from_socket,mix0.inputs[1]);link(intensity,mix0.inputs[0]);mix0.inputs[2].default_value=(.46,.36,.27,1);link(mix0.outputs[0],bs.inputs[0])
 bump0=new('ShaderNodeBump');bump0.invert=True;bump0.inputs['Strength'].default_value=.61;bump0.inputs['Distance'].default_value=.034
 link(bs.inputs['Normal'].links[0].from_socket,bump0.inputs['Normal']);link(intensity,bump0.inputs['Height']);link(bump0.outputs[0],bs.inputs['Normal'])
 # Space the shader graph out by distance from the material output
 layers={}
 def visit(n,k):
  if layers.get(n,-1)>=k:return
  layers[n]=k
  for socket in n.inputs:
   for edge0 in socket.links:visit(edge0.from_node,k+1)
 visit(nt.nodes['Material Output'],0);counts={}
 for n,k in layers.items():
  n.location=(-226*k,counts.get(k,0));counts[k]=n.location.y-476
tracks(road,T,A);tracks(trailObj,U,B)
