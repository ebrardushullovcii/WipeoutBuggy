"""The animals of art/wildlife, baked by bake_wildlife.py. Run by Import-Wildlife.ps1 inside the Unreal editor.

It borrows the helpers of build_content.py without running any of its stages, so nothing else gets rebuilt.
"""
import os
import unreal as ue

os.environ['WB_STAGES'] = 'none'
HERE = os.path.join(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()), 'Tools')
exec(compile(open(os.path.join(HERE, 'build_content.py'), encoding='utf8').read(), 'build_content.py', 'exec'))


def wildlife_material(bones, opaque=False):
    """Paint from the points, moved by the bones like the surfers. The paint's alpha is shine: eyes, rubber boots and the hard hat.
    Five numbers per animal: the frame it comes from, the frame now, how far it has blended over, the frame now one picture ago, and how solid it is."""
    m = fresh('M_WildlifeFar' if opaque else 'M_Wildlife', MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
    props = dict(used_with_instanced_static_meshes=True, tangent_space_normal=False, two_sided=True)
    if not opaque: props['blend_mode'] = ue.BlendMode.BLEND_MASKED
    for k, v in props.items(): m.set_editor_property(k, v)
    per = lambda i: g.node('PerInstanceCustomData', data_index=i)
    tex = g.node('TextureObject', texture=bones, sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    pos = g.node('TransformPosition', transform_source_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD, transform_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE)
    g.link(g.node('WorldPosition', world_position_shader_offset=ue.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), pos)
    nor = g.node('Transform', transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_INSTANCE)
    g.link(g.node('VertexNormalWS'), nor)
    now = g.node('PreviousFrameSwitch'); g.link(per(1), now, 'Current Frame'); g.link(per(3), now, 'Previous Frame')
    move = custom(g, BONES, [('Bones', tex), ('FrameA', per(0)), ('FrameB', now), ('Blend', per(2)), ('AB', g.node('TextureCoordinate', coordinate_index=1)), ('W', g.node('TextureCoordinate', coordinate_index=2)),
                             ('C', g.node('TextureCoordinate', coordinate_index=3)), ('Pos', pos), ('Normal', nor)], 3, 'Bones', [('Turned', 3)])
    back = lambda src: (lambda t: (g.link(src, t), t)[1])(g.node('Transform', transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_INSTANCE, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_WORLD))
    g.out(back((move, 'return')), 'WORLD_POSITION_OFFSET')
    through = g.node('VertexInterpolator'); g.link(back((move, 'Turned')), through); g.out(g.op('Normalize', through), 'NORMAL')
    col = dye(g); g.out(col, 'BASE_COLOR')
    g.out(g.lerp(g.num(.62), g.num(.12), (g.node('VertexColor'), 'A')), 'ROUGHNESS'); g.out(g.num(.35), 'SPECULAR')
    g.out(g.mul(col, g.num(.10)), 'EMISSIVE_COLOR')  # as much as the seagulls have
    if not opaque: g.out(near_fade(g, 90, 160, per(4)), 'OPACITY_MASK', 'Result')
    MEL.recompile_material(m)
    return m


def make_wildlife():
    # The models live beside the weapons' pieces, because that folder is already on the list of what gets packaged.
    src = os.path.join(CACHE, 'wildlife', 'baked'); dest = '/Game/Art/Props'
    bones = texture(os.path.join(src, 'wildlife.exr'), dest, 'data')
    look, far_look = wildlife_material(bones), wildlife_material(bones, True)
    files = sorted(glob.glob(os.path.join(src, 'pieces', '*.glb')))
    plain_meshes([p for p in files if not p.endswith(('_2.glb', '_3.glb'))], dest, dict(Wildlife=look), True)
    plain_meshes([p for p in files if p.endswith(('_2.glb', '_3.glb'))], dest, dict(Wildlife=far_look), True)
    os.makedirs(DATA, exist_ok=True); shutil.copy(os.path.join(src, 'wildlife.json'), DATA)
    say('wildlife', len(files), 'meshes')


try:
    make_wildlife()
    EAL.save_directory('/Game/Art', only_if_is_dirty=True, recursive=True)
    say('OK', 'wildlife')
except Exception:
    ue.log_error('WB: FAILED wildlife\n' + traceback.format_exc())
