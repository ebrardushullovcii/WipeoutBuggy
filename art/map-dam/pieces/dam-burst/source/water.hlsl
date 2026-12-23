// The running water of the bursting dam, for a Custom node in Unreal. The same sums as running() in kit.py: change both together.
// Inputs:  Flow  = TexCoord[0]        Foam = TexCoord[1]        Dye = Vertex Color (RGB)
//          Map   = Texture Object of maps/burst-flow.png: no sRGB, compression Masks, wraps both ways
//          Now   = Time, or a time you can stop. In seconds
//          Tiles = 2 for "Burst water", 3 for "Burst jet": pictures that run past in 1.6 s
//          Torn  = 0 for "Burst water", 1 for "Burst jet"
// Returns: the base colour. Extra output Mask (float 1): Opacity Mask, clip at 0.5. Only "Burst jet" needs it, masked and two sided.
// V counts from the top in glTF and in Unreal and from the bottom in Blender, that's why it's turned round here.
float along = 1 - Flow.y, white = Foam.x, torn = 1 - Foam.y, t = frac(Now / 1.6);
float2 a = float2(Flow.x, 1 - (along - t * Tiles)), b = float2(Flow.x + 0.37, 1 - (along - t * (Tiles + 1)));
float3 one = Map.SampleGrad(MapSampler, a, ddx(Flow), ddy(Flow)).rgb;      // slow layer. SampleGrad, because frac() jumps
float3 two = Map.SampleGrad(MapSampler, b, ddx(Flow), ddy(Flow)).rgb;      // fast layer, so the foam boils and doesn't just slide

float3 deep = float3(0.0002, 0.1193, 0.1573), jade = float3(0.0008, 0.2428, 0.2310), mint = float3(0.0097, 0.4591, 0.3440);
float3 pale = float3(0.2801, 0.7969, 0.6524), shade = float3(0.5542, 0.8751, 0.7969), foam = float3(0.9406, 1.0000, 0.9828);

float3 c = lerp(deep, jade, smoothstep(0.28, 0.32, one.r));
c = lerp(c, mint, smoothstep(0.60, 0.64, one.r));
c = lerp(c, Dye, 0.35);

float flakes = lerp(two.g, one.g, 0.66), holes = lerp(two.b, one.b, 0.60), edge = 1.02 - white;
c = lerp(c, pale, smoothstep(edge - 0.105, edge - 0.075, flakes));         // a pale rim round every flake
float f = smoothstep(edge - 0.015, edge + 0.015, flakes);
if (Torn > 0.5 && torn > 0.02) f = max(f, 1 - smoothstep(torn + 0.08, torn + 0.12, holes));      // white where it tears
Mask = Torn > 0.5 ? step(torn, holes) : 1;
return lerp(c, lerp(shade, foam, smoothstep(0.40, 0.44, 0.5 * (one.b + two.r))), f);
