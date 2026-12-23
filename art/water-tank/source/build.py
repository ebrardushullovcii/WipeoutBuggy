# High Tide: the water tank. blender -b -t 4 -P build.py -- save
import os,sys
SRC=os.path.dirname(os.path.abspath(__file__));exec(open(SRC+'/lib.py').read())
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;S.unit_settings.system='METRIC';bpy.context.preferences.filepaths.save_version=0
materials();RR=random.Random(5);rnd=RR.uniform
POST=[35,71,109,145,-35,-71,-109,-145]
RG=10.6      # glass radius
G0,G1=11.05,21.6   # glass bottom and top
for f in ['base','garage','vessel','face','damage','burst']:exec(compile(open(SRC+'/'+f+'.py').read(),f+'.py','exec'))
exec(open(SRC+'/states.py').read())
