"""The art for the car's weapons and loot, baked by bake_props.py and bake_reactions.py. Part of build_content.py, run by build_round.py with its helpers."""
import paint_recipe

PROP_KINDS = ('M_Prop', 'M_PropGlass', 'M_PropWater', 'M_PropShade')
PAINTED = []  # the paints this run made or changed, for the line it ends with


def prop_materials(bones, name='M_Prop', near=(170, 230), kinds=PROP_KINDS):
    """The four looks of prop_looks(). One whose recipe is still the last import's is left alone, because Unreal saves every paint again that a script touched, also when nothing about it changed.
    The recipe is everything prop_looks() does and uses, see paint_recipe.py, with the names, the distances and the picture of movements. WB_ANEW=1 makes all four again."""
    out, todo = {}, {}
    for kind in kinds:
        full = MATS + '/' + kind.replace('M_Prop', name); made = paint_recipe.fingerprint(prop_looks, kind, name, tuple(near), bones.get_path_name())
        if kept(full, made): out[kind] = EAL.load_asset(full)
        else: todo[kind] = full, made
    if todo:
        out.update(prop_looks(bones, name, near, tuple(todo)))
        # Saved first and remembered after, so that a crash in between never leaves an old look that counts as new.
        for kind, (full, _) in todo.items():
            if not EAL.save_loaded_asset(out[kind], False): raise RuntimeError('cannot save ' + full)
        remember(dict(todo.values())); PAINTED.extend(full.rsplit('/', 1)[-1] for full, _ in todo.values())
    return out


def paint_from(name, dest, parent, pictures, numbers=None, tint=None):
    """A paint that takes its recipe from another one and only brings its own pictures, numbers and colour. If it has exactly these already, it is left alone and the import doesn't save it again.
    Otherwise all of them are set, as before. WB_ANEW=1 sets them in any case. pictures, numbers: by the name they have in the parent."""
    mi = fresh(name, dest, ue.MaterialInstanceConstant, ue.MaterialInstanceConstantFactoryNew()); numbers = {k: float(v) for k, v in (numbers or {}).items()}
    has = lambda field: {str(v.get_editor_property('parameter_info').get_editor_property('name')): v.get_editor_property('parameter_value') for v in mi.get_editor_property(field)}
    rgba = lambda c: (c.r, c.g, c.b, c.a)
    if not ANEW and mi.get_editor_property('parent') == parent and all(has('texture_parameter_values').get(k) == t for k, t in pictures.items()) and paint_recipe.same_numbers(has('scalar_parameter_values'), numbers) \
            and (tint is None or paint_recipe.same_numbers({k: rgba(c) for k, c in has('vector_parameter_values').items()}, dict(Tint=rgba(tint)))): return mi
    MEL.set_material_instance_parent(mi, parent)
    for k, t in pictures.items(): MEL.set_material_instance_texture_parameter_value(mi, k, t)
    for k, v in numbers.items(): MEL.set_material_instance_scalar_parameter_value(mi, k, v)
    if tint is not None: MEL.set_material_instance_vector_parameter_value(mi, 'Tint', tint)
    MEL.update_material_instance(mi); PAINTED.append(name); return mi


def prop_looks(bones, name, near, kinds):
    """Four looks for everything the weapons throw: solid, see-through, flowing water, and see-through without light for what is only dark. All bend with the bones in one shared picture.
    Every picture of movements needs looks of its own, so the items bring another name. Near: from how far in front of the camera they start to show, and over how many cm. Four numbers per piece: the frame, the frame before, how solid it is, and how much it flashes."""
    white, out = EAL.load_asset('/Engine/EngineResources/WhiteSquareTexture'), {}
    for kind in kinds:
        m = fresh(kind.replace('M_Prop', name), MATS, ue.Material, ue.MaterialFactoryNew()); g = Graph(m)
        m.set_editor_property('used_with_instanced_static_meshes', True); m.set_editor_property('tangent_space_normal', False); m.set_editor_property('two_sided', True)
        per = lambda i: g.node('PerInstanceCustomData', data_index=i)
        tex = g.node('TextureObject', texture=bones, sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        pos = g.node('TransformPosition', transform_source_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD, transform_type=ue.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE)
        g.link(g.node('WorldPosition', world_position_shader_offset=ue.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS), pos)
        nor = g.node('Transform', transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_WORLD, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_INSTANCE)
        g.link(g.node('VertexNormalWS'), nor)
        now = g.node('PreviousFrameSwitch'); g.link(per(0), now, 'Current Frame'); g.link(per(1), now, 'Previous Frame')
        move = custom(g, BONES, [('Bones', tex), ('FrameA', now), ('FrameB', now), ('Blend', g.num(1)), ('AB', g.node('TextureCoordinate', coordinate_index=1)), ('W', g.node('TextureCoordinate', coordinate_index=2)),
                                 ('C', g.node('TextureCoordinate', coordinate_index=3)), ('Pos', pos), ('Normal', nor)], 3, 'Bones', [('Turned', 3)])
        back = lambda src: (lambda t: (g.link(src, t), t)[1])(g.node('Transform', transform_source_type=ue.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_INSTANCE, transform_type=ue.MaterialVectorCoordTransform.TRANSFORM_WORLD))
        g.out(back((move, 'return')), 'WORLD_POSITION_OFFSET')
        through = g.node('VertexInterpolator'); g.link(back((move, 'Turned')), through); g.out(g.op('Normalize', through), 'NORMAL')

        base = g.node('TextureSampleParameter2D', parameter_name='Base', texture=white)
        orm = g.node('TextureSampleParameter2D', parameter_name='ORM', texture=plain_white(), sampler_type=ue.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
        if kind == 'M_PropWater':
            flow = g.node('Panner', speed_x=0.22, speed_y=0.0); g.link(flow, base, 'UVs')
        fade, flash = per(2), per(3)
        col = g.lerp(g.mul((base, 'RGB'), g.vector('Tint', (1, 1, 1, 1))), g.node('Constant3Vector', constant=ue.LinearColor(1, 1, 1)), g.mul(flash, g.num(.7)))
        g.out(col, 'BASE_COLOR')
        g.out(g.mul((orm, 'G'), g.scalar('Rough', .5)), 'ROUGHNESS'); g.out(g.mul((orm, 'B'), g.scalar('Metal', 0)), 'METALLIC'); g.out(g.num(.4), 'SPECULAR')
        glow = g.scalar('Glow', .22 if kind == 'M_PropWater' else 0)
        if kind == 'M_Prop':  # what join_paints.py has moved 8 pictures to the right shines on its own
            right = g.mask(g.node('TextureCoordinate', coordinate_index=0), 'r')
            glow = g.add(glow, g.mul(g.scalar('GlowMore', 0), g.op('Saturate', g.op('Subtract', right, g.num(4)))))
        g.out(g.mul(col, g.add(glow, g.mul(flash, g.num(1.2)))), 'EMISSIVE_COLOR')
        if kind in ('M_PropGlass', 'M_PropShade'):
            m.set_editor_property('blend_mode', ue.BlendMode.BLEND_TRANSLUCENT)
            # A black picture only darkens what lies behind it, so no light has to be worked out for it. On the card that is a tenth of the pixel shader.
            if kind == 'M_PropShade': m.set_editor_property('shading_model', ue.MaterialShadingModel.MSM_UNLIT)
            else: m.set_editor_property('translucency_lighting_mode', ue.TranslucencyLightingMode.TLM_SURFACE)
            g.out(g.mul(g.mul(g.lerp(g.num(1), (base, 'A'), g.scalar('AlphaPainted', 0)), g.scalar('Alpha', .3)), fade), 'OPACITY')
        else:
            m.set_editor_property('blend_mode', ue.BlendMode.BLEND_MASKED)
            g.out(near_fade(g, *near, fade), 'OPACITY_MASK')
        MEL.recompile_material(m); out[kind] = m
    return out


def weapon_pieces(src, dest, parts):
    """All models of a folder that bake_props.py wrote, with their looks. Returns how many there are, how many were new, and the looks."""
    kinds = prop_materials(texture(os.path.join(src, 'props.exr'), dest, 'data')); mats = {}
    # Models with their glowing part joined to the painted one, if join_paints.py has been here since the last bake
    joined = os.path.join(src, 'joined', 'lit.json'); lit = json.load(open(joined)) if os.path.exists(joined) else {}
    files = sorted(glob.glob(os.path.join(src, 'joined' if lit else 'pieces', '*.glb')))
    for name, s in json.load(open(os.path.join(src, 'materials.json'))).items():
        low = name.lower(); water = 'water' in low or 'wind' in low or name == 'Splash'; see = s.get('see') or 'glass' in low and 'lit' not in low
        dark = name == 'M_BurpShadow_Picture'  # a shadow has to darken the ground: no glow of its own, and black
        # A dark picture gets a twin without light, MI_W_..._Flat. The switch FlatShadowPictures (FlatPaint.cpp) draws that one in its place.
        made = [(kinds['M_PropGlass' if see else 'M_PropWater' if water else 'M_Prop'], '')] + ([(kinds['M_PropShade'], '_Flat')] if dark and see else [])
        file = lambda k: next(p for p in (os.path.join(src, 'pictures', s[k] + e) for e in ('.png', '.jpg')) if os.path.exists(p))
        pictures = {}
        if s.get('base'): pictures['Base'] = texture(file('base'), parts, max_size=2048)
        if s.get('orm'): pictures['ORM'] = texture(file('orm'), parts, 'orm', max_size=1024)
        # A picture with holes brings its own transparency. Plain glass is thin everywhere.
        painted = s.get('see') and s.get('base') and 'glass' not in low
        values = dict(Rough=s['rough'], Metal=s['metal'] if s.get('orm') else min(s['metal'], .2), Glow=min(s['glow'], 5) if s['glow'] else .22 if water else .25 if painted else 0, Alpha=s['color'][3] if name == 'M_Mirage' else .92 if painted else min(s['color'][3], .32), AlphaPainted=1 if painted else 0)
        if dark: values.update(Glow=0, Rough=1, Alpha=1.3)  # as dark as what the sun casts
        if name in lit: values['GlowMore'] = lit[name] - values['Glow']
        tint = ue.LinearColor(0, 0, 0, 1) if dark else ue.LinearColor(*s['color'][:3], 1)
        mats[clean(name)] = [paint_from('MI_W_' + clean(name) + end, dest, parent, pictures, values, tint) for parent, end in made][0]
    return len(files), plain_meshes(files, dest, mats, True), mats


def make_weapons():
    src = os.path.join(CACHE, 'weapons', 'baked'); count, new, mats = weapon_pieces(src, '/Game/Art/Props', '/Game/Art/Parts/weapons')
    # The surfers' reactions and the ball they get stuffed into
    crowd = '/Game/Art/Crowd'; old = os.path.join(CACHE, 'crowd', 'bones.exr'); own = os.path.join(CACHE, 'crowd', 'Surfer', 'bones_Surfer.exr'); own = own if os.path.exists(own) else old
    bones = texture(own, crowd, 'data')
    # What the surfers wear and carry: the crowd's paint with a picture of its own, and the surfers' bones where every kind has its own.
    crowd_paint = lambda name, base: paint_from(name, crowd, EAL.load_asset(MATS + '/M_Crowd'), dict(Base=texture(base, crowd), **(dict(Bones=bones) if own != old else {})))
    breaker = os.path.join(CACHE, 'crowd', 'TowerBreaker', 'bones_TowerBreaker.exr')
    if os.path.exists(breaker): texture(breaker, crowd, 'data')
    # The new crowd.json also indexes private moves after the shared reactions.
    # Refresh those sheets even for a weapons-only import. Twins have independent halves.
    manifest = os.path.join(CACHE, 'crowd', 'crowd.json')
    if os.path.exists(manifest):
        with open(manifest, encoding='utf8') as stream:
            kinds = json.load(stream)['kinds']
        for kind, info in kinds.items():
            if kind in ('Surfer', 'Twins') or not any(c.get('added') == 'enemies' for c in info['clips'].values()): continue
            sheet = os.path.join(CACHE, 'crowd', kind, f'bones_{kind}.exr')
            texture(sheet, crowd, 'data')
    for f in ('crowd.json', 'surfer_clips.json'):
        if os.path.exists(os.path.join(CACHE, 'crowd', f)): os.makedirs(DATA, exist_ok=True); shutil.copy(os.path.join(CACHE, 'crowd', f), DATA)
    suit = os.path.join(CACHE, 'weapons', 'suit')
    if os.path.exists(suit):
        mi = crowd_paint('MI_Suit', os.path.join(suit, 'T_Suit_Base.png')); plain_mesh(os.path.join(suit, 'Suit_0.glb'), crowd, dict(Crowd=mi))
    # The giant ice pop of Popsicle, on the surfers' bones like the ball
    pop = os.path.join(CACHE, 'weapons', 'pop')
    if os.path.exists(pop):
        mi = crowd_paint('MI_Pop', os.path.join(pop, 'T_Pop_Base.png')); plain_meshes(sorted(glob.glob(os.path.join(pop, 'Pop_*.glb'))), crowd, dict(Crowd=mi))
    # Socks, notes and spines that enemies wear, on the surfers' bones like the ball
    worn = os.path.join(CACHE, 'weapons', 'worn')
    if os.path.exists(worn):
        mi = crowd_paint('MI_Worn', os.path.join(worn, 'T_Worn_Base.png'))
        plain_meshes(sorted(glob.glob(os.path.join(worn, 'Worn_*.glb'))), crowd, dict(Crowd=mi))
    # Tank Topps's team. Every kind has its own bones, so the game puts the wearer's own into the material and only takes the picture from this one.
    shirts = os.path.join(CACHE, 'weapons', 'shirts')
    if os.path.exists(shirts):
        mi = crowd_paint('MI_Shirts', os.path.join(shirts, 'T_Shirts_Base.png'))
        plain_meshes(sorted(glob.glob(os.path.join(shirts, '*_[0-9].glb'))), crowd, dict(Crowd=mi))
    # Sandwiches and hard hats, each with a picture of its own
    more = os.path.join(CACHE, 'weapons', 'lunch-and-hats')
    for paint, base, pieces in (('MI_Sandwich', 'T_surfer-lunch_Base.png', 'Sandwich*_[0-9].glb'), ('MI_HardHat', 'T_surfer-hat_Base.png', 'HardHat_[0-9].glb')):
        if not os.path.exists(os.path.join(more, base)): continue
        mi = crowd_paint(paint, os.path.join(more, base))
        plain_meshes(sorted(glob.glob(os.path.join(more, pieces))), crowd, dict(Crowd=mi))
    charms = os.path.join(ART, 'effect-charms', 'places.json')
    if os.path.exists(charms): shutil.copy(charms, os.path.join(DATA, 'aerial_places.json'))
    big = os.path.join(CACHE, 'weapons', 'chest-big.png'); shutil.copy(os.path.join(ART, 'screens', 'img', 'props', 'chest.png'), big); texture(big, '/Game/Art/Screens', 'ui')
    shutil.copy(os.path.join(src, 'props.json'), DATA)
    # Two lists of places on the car, and the weapons that came later, see extra_places.py.
    places = extra_places.buggy(ART)
    json.dump(places, open(os.path.join(DATA, 'weapon_places.json'), 'w', encoding='utf8'), separators=(',', ':'))
    say('weapons', count, 'pieces,', new, 'new,', len(mats), 'materials,', len(PAINTED), 'paints made or changed:', ' '.join(PAINTED[:12]) + (' ...' if len(PAINTED) > 12 else ''))


ROUND_STAGES += (('weapons', make_weapons),)
