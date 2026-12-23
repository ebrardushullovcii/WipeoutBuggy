# Shared start of every script here: the kit of ../new-enemies/source, which is only read, with this folder's own picture and layout.
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,HERE);sys.dont_write_bytecode=True
THEIRS=os.path.normpath(HERE+'/../../new-enemies/source')
exec(compile(open(THEIRS+'/kit.py',encoding='utf8').read(),'kit','exec'))
PLACES=('Coast','Desert','Dam')
def materials(where='Coast'):
 def img(n,cs='sRGB'):
  i=bpy.data.images.load(SRC+'/maps/'+n+'.png',check_existing=True);i.colorspace_settings.name=cs;i.pack();return i
 m=bpy.data.materials.new('M_SandcastleBuilder');m.use_nodes=True;m.use_backface_culling=True;t=m.node_tree;b=t.nodes['Principled BSDF'];MAT['paint']=m
 a=t.nodes.new('ShaderNodeTexImage');a.image=img('SandcastleBuilder_'+where);a.location=(-700,300);t.links.new(a.outputs[0],b.inputs['Base Color'])
 o=t.nodes.new('ShaderNodeTexImage');o.image=img('SandcastleBuilder_%s_ORM'%where,'Non-Color');o.location=(-700,-50);s=t.nodes.new('ShaderNodeSeparateColor');s.location=(-380,-50);t.links.new(o.outputs[0],s.inputs[0]);t.links.new(s.outputs[1],b.inputs['Roughness']);t.links.new(s.outputs[2],b.inputs['Metallic'])
exec(compile(open(THEIRS+'/people.py',encoding='utf8').read(),'people','exec'))
