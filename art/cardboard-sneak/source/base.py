# What every script here starts with: the building kit of ../../new-enemies (B, absclip, tris ...), with this folder's layout and pictures.
import bpy,bmesh,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));NE=HERE+'/../../new-enemies/source'
exec(compile(open(NE+'/kit.py').read(),'kit.py','exec'))       # HERE is this folder, so regions.py and maps are ours
ART=os.path.dirname(ROOT);D=bpy.data;MAPS=('coast','desert','dam')
CROWDS={'coast':'surfers/crowd/surfer-crowd.blend','desert':'surfers/crowd-desert/surfer-desert.blend','dam':'surfers/crowd-dam/surfer-dam.blend'}
FILES={'coast':'cardboard-sneak','desert':'cardboard-sneak-desert','dam':'cardboard-sneak-dam'}
def materials(where='coast'):
 def img(n,cs='sRGB'):i=D.images.load(SRC+'/maps/'+n+'.png',check_existing=True);i.colorspace_settings.name=cs;i.pack();return i
 W=where.capitalize();m=D.materials.new('M_CardboardSneak');m.use_nodes=True;m.use_backface_culling=True;t=m.node_tree;b=t.nodes['Principled BSDF'];MAT['paint']=m
 a=t.nodes.new('ShaderNodeTexImage');a.image=img('Sneak_'+W);a.location=(-700,300);t.links.new(a.outputs[0],b.inputs['Base Color'])
 o=t.nodes.new('ShaderNodeTexImage');o.image=img('Sneak_%s_ORM'%W,'Non-Color');o.location=(-700,-50);s=t.nodes.new('ShaderNodeSeparateColor');s.location=(-380,-50);t.links.new(o.outputs[0],s.inputs[0]);t.links.new(s.outputs[1],b.inputs['Roughness']);t.links.new(s.outputs[2],b.inputs['Metallic'])
def start(where='coast'):
 # the crowd's file, with its skeleton and clips. Never saved back
 global ARM,COL
 bpy.ops.wm.open_mainfile(filepath=ART+'/'+CROWDS['coast'],load_ui=False);ARM=next(o for o in D.objects if o.type=='ARMATURE');materials(where);COL=bpy.context.scene.collection;s=bpy.context.scene;s.render.fps=30
 for p in ARM.pose.bones:p.rotation_mode='QUATERNION'
 return s
def n_(n,d,low=3):return max(low,round(n*(1,.60,.38,.24)[d]))
def one(name,obs):
 bpy.ops.object.select_all(action='DESELECT')
 for o in obs:o.hide_set(False);o.select_set(True)
 bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();o=obs[0];o.name=o.data.name=name
 while len(o.modifiers)>1:o.modifiers.remove(o.modifiers[-1])
 return o
