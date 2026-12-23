// Redwater's ground for the game: the same formulas as material() in ground.py. Not tried in Unreal yet.
// Pos: world position in metres, Z up, height as in Blender. N: vertex normal. Paint: vertex colour in linear light, its alpha is how sandy the spot is.
// Big, Mid, Fine, Crackle: the shared noise at 0.055, 0.5, 8 and 0.42 cells per metre. Far: distance to the camera in metres.
// Strokes: the shared noise sampled at float2(u * .34 + Big * 2.4, w * .045), see below. Stain: the same at (Pos.x * .9, Pos.y * .9, Pos.z * .1).
// Blender's Y points the other way in Unreal, so flip Pos.y before the call or the wind turns round.
// Returns the colour; Height is for the bump (0.42 m deep at strength 0.6).
struct FRed {
  static float S(float a, float b, float x) { return smoothstep(a, b, x); }
  static float3 Lin(float3 c) { return pow(c / 255., 2.2); }
};
const float Tall = 13.52;
static const float Thick[10] = {2.3, .75, 1.7, .42, 2.5, .95, 1.5, .5, 2., .9};
static const float3 Layer[10] = {float3(189,69,44), float3(246,170,102), float3(217,95,55), float3(139,48,54), float3(233,122,64), float3(255,203,134), float3(198,76,49), float3(127,47,59), float3(239,141,79), float3(211,85,59)};
float Sand = FRed::S(.43, .55, Paint.a + (Mid - .5) * .55);
float Rock = FRed::S(.05, .115, 1 - N.z + (Mid - .5) * .075);
// Sand
float u = Pos.x * .82 + Pos.y * .57;
float Ripple = FRed::S(-.75, .95, sin(u * 7.2 + Mid * 8 + Big * 30));
float Calm = FRed::S(.36, .5, Big) * (1 - FRed::S(16, 62, Far));
float t = saturate(.12 + Paint.g * .62 + (Strokes - .5) * 1.15 + (Big - .5) * .35);
float3 Dune = t < .34 ? lerp(FRed::Lin(float3(217,141,104)), FRed::Lin(float3(240,176,112)), t / .34)
            : t < .63 ? lerp(FRed::Lin(float3(240,176,112)), FRed::Lin(float3(255,210,138)), (t - .34) / .29)
                      : lerp(FRed::Lin(float3(255,210,138)), FRed::Lin(float3(255,236,186)), (t - .63) / .37);
Dune *= (1 - (1 - Ripple) * Calm * .17) * (.93 + Fine * .14);
// Rock in layers
float h = frac((Pos.z + (Big - .5) * 6.5 + (Mid - .5)) / Tall + 40) * Tall, Low = 0;
float3 Stone = 0; float Step = 0;
for (int i = 0; i < 10; i++) {
  float d = h - Low;
  if (d >= 0 && d < Thick[i]) {
    float3 c = FRed::Lin(Layer[i]); float k = d / Thick[i], Out = i % 2 ? 1 : .35;
    Stone = lerp(lerp(c, FRed::Lin(float3(91,34,51)), .22), c, FRed::S(0, .2, d));
    Stone = lerp(Stone, lerp(c, FRed::Lin(float3(255,224,171)), .28), k); Step = lerp(Out * .75, Out, k);
  }
  Low += Thick[i];
}
Stone *= (.72 + Stain * .52) * (.9 + Fine * .2);
// Hardpan: painted colour, cracks, grit and a film of blown sand
float Crack = (1 - FRed::S(.002, .013, abs(Crackle - .5))) * FRed::S(.5, .6, Mid) * (1 - FRed::S(25, 70, Far));
float3 Hard = lerp(Paint.rgb * (.62 + Mid * .72), FRed::Lin(float3(140,63,51)), Crack * .38);
Hard = lerp(Hard, FRed::Lin(float3(255,211,146)), FRed::S(.64, .72, Fine) * .38);
Hard = lerp(Hard, FRed::Lin(float3(243,189,124)), FRed::S(.47, .66, Strokes) * .6);
float3 Col = lerp(lerp(Hard, Stone, Rock), Dune, Sand) * (1 - Sand * (1 - Sand) * .8);
Height = lerp(lerp(Mid * .5 + Fine * .12 - Crack * .16, Step, Rock), Ripple * Calm * .22 + Strokes * .35, Sand);
return Col;
