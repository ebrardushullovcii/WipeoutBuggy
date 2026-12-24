"""How the moving water looks in Blender: the same sums as Game/Tools/shaders/flood.hlsl, at one moment. Only for pictures; the game has its own."""
import bpy,os
def water(at=0.):
 m=bpy.data.materials.get('Flood • moving water')
 if not m:return
 nt=m.node_tree;nt.nodes.clear();N=lambda k,**p:(lambda n:[setattr(n,a,b) for a,b in p.items()] and n or n)(nt.nodes.new('ShaderNode'+k));L=nt.links.new
 pic=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../Game/ArtCache/water.png');im=bpy.data.images.load(pic);im.colorspace_settings.name='Non-Color'
 uv,fo=N('UVMap',uv_map='UVMap'),N('UVMap',uv_map='Foam');fs=N('SeparateXYZ');L(fo.outputs[0],fs.inputs[0]);s=N('SeparateXYZ');L(uv.outputs[0],s.inputs[0])
 def math(op,a,b=None,c=None):
  n=N('Math',operation=op)
  for i,v in enumerate((a,b,c)):
   if v is None:continue
   if isinstance(v,(int,float)):n.inputs[i].default_value=v
   else:L(v,n.inputs[i])
  return n.outputs[0]
 def sm(a,b,x):n=N('MapRange',interpolation_type='SMOOTHSTEP');n.inputs[1].default_value=a;n.inputs[2].default_value=b;L(x,n.inputs[0]);return n.outputs[0]
 def tex(sx,sy,ox=0.,oy=0.,sp=1.):
  c=N('CombineXYZ');L(math('ADD',math('DIVIDE',s.outputs[0],sx),ox),c.inputs[0]);L(math('ADD',math('DIVIDE',math('SUBTRACT',s.outputs[1],at*sp),sy),oy),c.inputs[1]);t=N('TexImage',image=im);L(c.outputs[0],t.inputs[0]);q=N('SeparateColor');L(t.outputs[0],q.inputs[0]);return q.outputs
 A,B,C,W=tex(8,32),tex(4,16,.5,.4),tex(16,64,.3,.1),tex(4,8,.2,.7);foam=fs.outputs[0]
 streak=math('ADD',math('ADD',math('MULTIPLY',A[2],.5),math('MULTIPLY',B[2],.35)),math('MULTIPLY',C[2],.4))
 lace=math('ADD',math('MULTIPLY',W[2],.55),math('MULTIPLY',streak,.75));white=sm(.62,.92,math('ADD',math('MULTIPLY',foam,.95),math('MULTIPLY',lace,.62)))
 v=N('VertexColor',layer_name='Dye');g=N('Gamma');L(v.outputs[0],g.inputs[0]);g.inputs[1].default_value=1.
 br=N('Mix',data_type='RGBA',blend_type='MULTIPLY');br.inputs[0].default_value=1;L(g.outputs[0],br.inputs[6]);k=math('ADD',math('MULTIPLY',streak,.75),.62);cc=N('CombineColor');[L(k,cc.inputs[i]) for i in range(3)];L(cc.outputs[0],br.inputs[7])
 mx=N('Mix',data_type='RGBA');L(white,mx.inputs[0]);L(br.outputs[2],mx.inputs[6]);mx.inputs[7].default_value=(.86,.95,.97,1)
 b=N('BsdfPrincipled');L(mx.outputs[2],b.inputs['Base Color']);L(math('ADD',math('MULTIPLY',white,.45),.12),b.inputs['Roughness']);b.inputs['Specular IOR Level'].default_value=.5
 h=N('Bump');h.inputs['Strength'].default_value=.35;h.inputs['Distance'].default_value=.25;L(math('ADD',math('ADD',A[0],B[1]),white),h.inputs['Height']);L(h.outputs[0],b.inputs['Normal']);o=N('OutputMaterial');L(b.outputs[0],o.inputs[0])
