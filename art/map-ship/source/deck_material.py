"""The deck's own material for pictures in Blender: planks, tiles and ropes worked out from the place. The game has the same recipe in
Game/Tools/shaders/deck_ground.hlsl, and draws the cake with sharp edges too. The paint's alpha says which: 0 rope net, 1/3 enamel, 2/3 planks, 1 tiles."""
PLANK, LONG, TILE, MESH = .55, 8.4, 1.1, 1.5                              # metres: width and length of a plank, side of a tile, gap between two ropes
def make(m):
    nt = m.node_tree; N = nt.nodes; L = nt.links; bs = N['Principled BSDF']; v = next(n for n in N if n.type == 'VERTEX_COLOR'); pos = N.new('ShaderNodeSeparateXYZ'); geo = N.new('ShaderNodeNewGeometry'); L.new(geo.outputs['Position'], pos.inputs[0]); cam = N.new('ShaderNodeCameraData')
    def f(op, *a):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, x in enumerate(a): n.inputs[i].default_value = x if isinstance(x, (int, float)) else 0; isinstance(x, (int, float)) or L.new(x, n.inputs[i])
        return n.outputs[0]
    def step(a, b, x): n = N.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; n.inputs[1].default_value = a; n.inputs[2].default_value = b; L.new(x, n.inputs[0]); return n.outputs[0]
    def dice(a, b): n = N.new('ShaderNodeTexWhiteNoise'); n.noise_dimensions = '2D'; c = N.new('ShaderNodeCombineXYZ'); L.new(a, c.inputs[0]); L.new(b, c.inputs[1]); L.new(c.outputs[0], n.inputs[0]); return n.outputs[0]
    def scale(c, x): n = N.new('ShaderNodeVectorMath'); n.operation = 'SCALE'; L.new(c, n.inputs[0]); L.new(x, n.inputs['Scale']); return n.outputs[0]
    def mix(a, b, t):
        n = N.new('ShaderNodeMixRGB'); L.new(t, n.inputs[0])
        for i, x in ((1, a), (2, b)): (setattr(n.inputs[i], 'default_value', (*x, 1)) if isinstance(x, tuple) else L.new(x, n.inputs[i]))
        return n.outputs[0]
    x, y = pos.outputs[0], pos.outputs[1]; far = cam.outputs['View Distance']; T = v.outputs[1]
    row = f('FLOOR', f('DIVIDE', y, PLANK)); u = f('DIVIDE', f('ADD', x, f('MULTIPLY', dice(row, row), 60.)), LONG); idx = f('FLOOR', u); tone = dice(row, idx)
    a = f('ABSOLUTE', f('SUBTRACT', f('FRACT', f('DIVIDE', y, PLANK)), .5)); b = f('ABSOLUTE', f('SUBTRACT', f('FRACT', u), .5)); seam = f('MAXIMUM', step(.455, .475, a), step(.4972, .4985, b)); near = f('SUBTRACT', 1., step(20, 95, far)); wide = f('SUBTRACT', 1., f('MULTIPLY', step(60, 260, far), .55))
    grain = N.new('ShaderNodeTexNoise'); c = N.new('ShaderNodeCombineXYZ'); L.new(f('MULTIPLY', x, .7), c.inputs[0]); L.new(f('MULTIPLY', y, 9.), c.inputs[1]); L.new(tone, c.inputs[2]); L.new(c.outputs[0], grain.inputs['Vector']); grain.inputs['Scale'].default_value = 1.
    shade = f('ADD', 1., f('MULTIPLY', f('SUBTRACT', tone, .5), f('MULTIPLY', wide, .30))); shade = f('MULTIPLY', shade, f('ADD', .93, f('MULTIPLY', grain.outputs[0], .14)))
    planks = scale(v.outputs[0], f('MULTIPLY', shade, f('SUBTRACT', 1., f('MULTIPLY', seam, f('ADD', f('MULTIPLY', near, .55), .04)))))
    i, j = f('FLOOR', f('DIVIDE', x, TILE)), f('FLOOR', f('DIVIDE', y, TILE)); e = f('MAXIMUM', f('ABSOLUTE', f('SUBTRACT', f('FRACT', f('DIVIDE', x, TILE)), .5)), f('ABSOLUTE', f('SUBTRACT', f('FRACT', f('DIVIDE', y, TILE)), .5))); check = f('MODULO', f('ABSOLUTE', f('ADD', i, j)), 2.)
    tiles = scale(v.outputs[0], f('MULTIPLY', f('SUBTRACT', 1., f('MULTIPLY', check, .16)), f('SUBTRACT', 1., f('MULTIPLY', step(.455, .475, e), f('MULTIPLY', near, .3)))))
    p, q = (f('ABSOLUTE', f('SUBTRACT', f('FRACT', f('DIVIDE', f(op, x, y), MESH * 1.4142)), .5)) for op in ('ADD', 'SUBTRACT')); rope = f('MAXIMUM', step(.43, .45, p), step(.43, .45, q)); keep = f('SUBTRACT', 1., step(45, 170, far)); rope = f('ADD', f('MULTIPLY', rope, keep), f('MULTIPLY', f('SUBTRACT', 1., keep), .2))
    net = mix((.0, .23, .40), v.outputs[0], rope)
    is_net = f('SUBTRACT', 1., step(.10, .22, T)); is_tile = step(.80, .90, T); is_plank = f('SUBTRACT', step(.44, .56, T), is_tile)
    # Hills: the side away from the sun is darker, the other one lighter
    nor = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], nor.inputs[0]); nx, ny = nor.outputs[0], nor.outputs[1]; side = f('MULTIPLY', f('ADD', f('MULTIPLY', nx, -.64), f('MULTIPLY', ny, -.77)), 3.2)
    hill = f('MULTIPLY', f('ADD', is_plank, f('MULTIPLY', f('SUBTRACT', f('SUBTRACT', f('SUBTRACT', 1., is_plank), is_tile), is_net), .4)), 1.)
    dark = f('ADD', f('MINIMUM', f('MAXIMUM', f('MULTIPLY', side, -1.), 0.), 1.), f('MULTIPLY', step(.12, .34, f('SQRT', f('ADD', f('MULTIPLY', nx, nx), f('MULTIPLY', ny, ny)))), .35)); light = f('MINIMUM', f('MAXIMUM', side, 0.), 1.)
    tint = N.new('ShaderNodeCombineXYZ')
    for i, (a_, b_) in enumerate(((.16, .42), (.22, .52), (.26, .58))): L.new(f('MAXIMUM', f('ADD', 1., f('MULTIPLY', hill, f('SUBTRACT', f('MULTIPLY', light, a_), f('MULTIPLY', dark, b_)))), .1), tint.inputs[i])
    out = mix(mix(mix(v.outputs[0], planks, is_plank), tiles, is_tile), net, is_net); shaded = N.new('ShaderNodeVectorMath'); shaded.operation = 'MULTIPLY'; L.new(out, shaded.inputs[0]); L.new(tint.outputs[0], shaded.inputs[1]); L.new(shaded.outputs[0], bs.inputs['Base Color']); L.new(f('SUBTRACT', .6, f('MULTIPLY', is_tile, .32)), bs.inputs['Roughness'])
