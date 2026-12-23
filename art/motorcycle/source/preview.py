"""Open an unsaved bike plus driver preview. Use RIDER=Crumbs to switch."""
import bpy,os
from mathutils import Vector
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
nick=os.getenv('RIDER','Nana')
folder={'Nana':'nana-nitro','Crumbs':'captain-crumbs'}[nick]
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.fps=24;s.frame_end=48
for file in ('motorcycle','../drivers/'+folder+'/'+folder):
 with bpy.data.libraries.load(os.path.abspath(file+'.blend')) as (src,dst):dst.objects=src.objects[:]
 for ob in dst.objects:s.collection.objects.link(ob)
with bpy.data.libraries.load(os.path.abspath('riding-actions.blend')) as (src,dst):
 dst.actions=[nick+'_Ride',nick+'_Saddle']
rig=next(o for o in s.objects if o.type=='ARMATURE')
rig.parent=s.objects['Scorchfin_Lean']
rig.animation_data.action=dst.actions[0]
rig.animation_data.action_slot=dst.actions[0].slots[0]
s.frame_set(1)
for a in bpy.context.screen.areas:
 if a.type=='VIEW_3D':
  sp=a.spaces.active;sp.overlay.show_overlays=False;sp.shading.type='MATERIAL'
  sp.region_3d.view_distance=3.75;sp.region_3d.view_location=(0,0,.95)
  sp.region_3d.view_rotation=Vector((3,4,-1.3)).to_track_quat('-Z','Y')
