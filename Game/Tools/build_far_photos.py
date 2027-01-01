"""Builds M_FarPhotos, the paint of the far crowd on phones, see Source/WipeoutBuggy/FarPhotos.h. Runs in the Unreal editor without Blender or the art cache, takes seconds:
  UnrealEditor-Cmd WipeoutBuggy.uproject -ExecutePythonScript=<path of this file> -unattended -nosplash -RenderOffscreen
Writes only Content/Art/Phone.
"""
import os
os.environ['WB_STAGES'] = 'none'  # only its helpers
import unreal as ue
exec(compile(open(os.path.join(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()), 'Tools', 'build_content.py'), encoding='utf8').read(), 'build_content.py', 'exec'))

# Four looks into the photo for each dot on the screen. Empty places in it are perfectly black, so half of them hit or it isn't there: a clean edge without dots.
LOOK = '''
const float Dots = 64;
float2 X = ddx(UV) * 0.25, Y = ddy(UV) * 0.25;
float2 Off[4] = { X * 0.5 + Y * 1.5, X * 1.5 - Y * 0.5, -X * 0.5 - Y * 1.5, -X * 1.5 + Y * 0.5 };
float3 Sum = 0; float Hit = 0;
for (int i = 0; i < 4; i++)
{
  float2 At = clamp((UV + Off[i]) * Dots, 0.5, Dots - 0.5);
  float3 C = Photos.Load(int3(int2(round(Cell) * Dots + At), 0)).rgb;
  float Is = dot(C, 1) > 0.0001 ? 1 : 0;
  Sum += C * Is; Hit += Is;
}
return float4(Sum / max(Hit, 1), Hit * 0.25);
'''
OUT = '/Game/Art/Phone'
m = fresh('M_FarPhotos', OUT, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
m.set_editor_property('used_with_instanced_static_meshes', True); m.set_editor_property('two_sided', True)
m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT); m.set_editor_property('blend_mode', ue.BlendMode.BLEND_MASKED); m.set_editor_property('opacity_mask_clip_value', .4)
per = lambda i: g.node('PerInstanceCustomData', data_index=i)
cell = g.node('AppendVector'); g.link(per(0), cell, 'A'); g.link(per(1), cell, 'B')
n = g.node('Custom', code=LOOK, description='FarPhotos', output_type=ue.CustomMaterialOutputType.CMOT_FLOAT4)
def pin(name): c = ue.CustomInput(); c.set_editor_property('input_name', name); return c
n.set_editor_property('inputs', [pin(x) for x in ('Photos', 'UV', 'Cell')])
g.link(g.node('TextureObjectParameter', parameter_name='Photos', texture=EAL.load_asset(MATS + '/T_Noise'), sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR), n, 'Photos')
g.link(g.node('TextureCoordinate'), n, 'UV'); g.link(cell, n, 'Cell')
color = lambda *c: g.node('Constant3Vector', constant=ue.LinearColor(*c))
col = g.mask(n, 'rgb')
bright = g.op('DotProduct', col, color(.4, .5, .3))  # ice and the flash of a hit, as M_Crowd mixes them but in the light of the photo
col = g.lerp(col, g.mul(color(.6, 1.1, 1.4), g.add(bright, g.num(.15))), g.mul(per(3), g.num(.72)))
col = g.lerp(col, g.add(col, g.num(1)), g.mul(per(2), g.num(.75)))
g.out(col, 'EMISSIVE_COLOR'); g.out(g.mask(n, 'a'), 'OPACITY_MASK')
MEL.recompile_material(m)
EAL.save_asset(OUT + '/M_FarPhotos', False)
say('OK far photos')
