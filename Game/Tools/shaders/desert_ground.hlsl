// Redwater's ground: dunes with ripples, red rock in layers, cracked hard ground. Worked out from the place, the slope and the paint,
// so a dune or a road can move and the look follows. The same recipe as art/map-redwater/look/ground.py.
// Pos: world, cm. N: vertex normal. Paint: painted colour in linear light. Sandy: the paint's alpha, 1 sand, 0 rock or hard ground. PixelZ: distance, cm.
struct FDesert
{
	float3 Lin(float3 C) { return pow(C / 255, 2.2); }
	// The shared noise has 8 cells per tile. F: cells per metre.
	float4 At(Texture2D T, SamplerState S, float2 P, float F) { return T.Sample(S, P * F / 8); }
};
FDesert D;
float3 M = Pos * .01; M.y = -M.y;                      // metres, north up, as in Blender
float Far = PixelZ * .01;
float Big = D.At(Noise, NoiseSampler, M.xy, .055).r;
float4 MidN = D.At(Noise, NoiseSampler, M.xy, .5), FineN = D.At(Noise, NoiseSampler, M.xy, 8);
float Mid = MidN.r, Fine = FineN.r;
float2 Wind = float2(.82, .57);
float U = dot(M.xy, Wind), W = M.y * .82 - M.x * .57;
float Stroke = Noise.Sample(NoiseSampler, float2(U * .34 + Big * 2.4, W * .045) / 8).r;

float Sand = smoothstep(.43, .55, Sandy + (Mid - .5) * .55);
float Rock = smoothstep(.05, .115, 1 - N.z + (Mid - .5) * .075);

// ---- Dunes: broad strokes along the wind for speed, ripples up close. They fade out before they can flicker.
float Phase = U * 7.2 + Mid * 8 + Big * 30;
float Calm = smoothstep(.36, .5, Big) * (1 - smoothstep(16, 62, Far)) * Ripples;
float Ripple = smoothstep(-.75, .95, sin(Phase));
float T = saturate(.12 + Paint.g * .62 + (Stroke - .5) * 1.15 + (Big - .5) * .35);
float3 S0 = D.Lin(float3(217, 141, 104)), S1 = D.Lin(float3(240, 176, 112)), S2 = D.Lin(float3(255, 210, 138)), S3 = D.Lin(float3(255, 236, 186));
float3 Dune = T < .34 ? lerp(S0, S1, T / .34) : T < .63 ? lerp(S1, S2, (T - .34) / .29) : lerp(S2, S3, (T - .63) / .37);
Dune *= (1 - (1 - Ripple) * Calm * .17) * (.93 + Fine * .14);

// ---- Rock: ten layers, the same order all over the map, bent and chipped by the noise.
static const float Thick[10] = { 2.3, .75, 1.7, .42, 2.5, .95, 1.5, .5, 2.0, .9 };
static const float3 Layer[10] = { float3(189, 69, 44), float3(246, 170, 102), float3(217, 95, 55), float3(139, 48, 54), float3(233, 122, 64),
	float3(255, 203, 134), float3(198, 76, 49), float3(127, 47, 59), float3(239, 141, 79), float3(211, 85, 59) };
float H = frac((M.z + (Big - .5) * 6.5 + (Mid - .5)) / 13.52 + 40) * 13.52, Low = 0, Up = .5;
float3 Stone = 0;
for (int i = 0; i < 10; i++)
{
	float Into = H - Low;
	if (Into >= 0 && Into < Thick[i])
	{
		float3 C = D.Lin(Layer[i]);
		Up = Into / Thick[i];
		Stone = lerp(lerp(C, D.Lin(float3(91, 34, 51)), .22), C, smoothstep(0, .2, Into));
		Stone = lerp(Stone, lerp(C, D.Lin(float3(255, 224, 171)), .28), Up);
	}
	Low += Thick[i];
}
Stone = lerp(D.Lin(float3(214, 98, 60)), Stone, Layers);
float Stain = Noise.Sample(NoiseSampler, float2(dot(M.xy, float2(.9, -.7)), M.z * .1) / 8).r;
Stone *= (.72 + Stain * .52) * (.9 + Fine * .2);

// ---- Hard ground: the painted colour, cracks, grit and a film of blown sand.
float Crackle = D.At(Noise, NoiseSampler, M.xy + 31, .42).r;
float Crack = (1 - smoothstep(.002, .013, abs(Crackle - .5))) * smoothstep(.5, .6, Mid) * (1 - smoothstep(25, 70, Far)) * Cracks;
float3 Hard = lerp(Paint * (.62 + Mid * .72), D.Lin(float3(140, 63, 51)), saturate(Crack * .38));
Hard = lerp(Hard, D.Lin(float3(255, 211, 146)), smoothstep(.64, .72, Fine) * .38);
Hard = lerp(Hard, D.Lin(float3(243, 189, 124)), smoothstep(.47, .66, Stroke) * .6);

// ---- Small tilts instead of real bumps.
float Close = saturate(18 / max(Far, 1));
float2 Tilt = (FineN.gb - .5) * .30 * Close * (1 - Sand * .6);
Tilt += (MidN.gb - .5) * lerp(.10, .45, Rock) * (1 - Sand);
Tilt -= Wind * cos(Phase) * .17 * Calm * Sand;
float3 Bent = N + float3(Tilt.x, -Tilt.y, 0);
Bent.z += Rock * (1 - Sand) * (Up - .45) * .55 * Layers * (1 - smoothstep(120, 320, Far));  // the top of a layer looks up, its foot looks down
Normal = normalize(Bent);
return lerp(lerp(Hard, Stone, Rock), Dune, Sand) * (1 - Sand * (1 - Sand) * .8);
