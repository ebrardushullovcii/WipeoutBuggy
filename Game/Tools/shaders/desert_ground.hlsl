// Redwater's ground: dunes with ripples, red rock in layers, cracked hard ground. Worked out from the place, the slope and the paint,
// so a dune or a road can move and the look follows. The same recipe as art/map-redwater/look/ground.py.
// Pos: world, cm. N: vertex normal. Paint: painted colour in linear light. Sandy: the paint's alpha, 1 sand, 0 rock or hard ground. PixelZ: distance, cm.
struct FDesert
{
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
float3 Dune = 0;
[branch] if (Sand > .001)
{
	float Ripple = smoothstep(-.75, .95, sin(Phase));
	float T = saturate(.12 + Paint.g * .62 + (Stroke - .5) * 1.15 + (Big - .5) * .35);
	// Pre-linearized pow(rgb/255, 2.2) constants: avoids 14 per-pixel pow() calls.
	const float3 S0 = float3(.70117, .27158, .13902), S1 = float3(.87514, .44232, .16364);
	const float3 S2 = float3(1.00000, .65237, .25903), S3 = float3(1.00000, .84337, .49951);
	Dune = T < .34 ? lerp(S0, S1, T / .34) : T < .63 ? lerp(S1, S2, (T - .34) / .29) : lerp(S2, S3, (T - .63) / .37);
	Dune *= (1 - (1 - Ripple) * Calm * .17) * (.93 + Fine * .14);
}

// ---- Rock: ten layers, the same order all over the map, bent and chipped by the noise.
float Up = .5;
float3 Stone = 0;
[branch] if (Sand < .999 && Rock > .001)
{
	static const float Thick[10] = { 2.3, .75, 1.7, .42, 2.5, .95, 1.5, .5, 2.0, .9 };
	static const float3 Layer[10] = {
		float3(.51740, .05637, .02095), float3(.92399, .40983, .13321), float3(.70117, .11392, .03423), float3(.26317, .02537, .03288), float3(.81996, .19752, .04778),
		float3(1.00000, .60548, .24280), float3(.57316, .06973, .02655), float3(.21576, .02422, .03995), float3(.86714, .27158, .07593), float3(.65922, .08919, .03995) };
	const float3 RockDark = float3(.10363, .01188, .02899), RockLite = float3(1.00000, .75190, .41515), RockFlat = float3(.68002, .12199, .04145);
	float H = frac((M.z + (Big - .5) * 6.5 + (Mid - .5)) / 13.52 + 40) * 13.52, Low = 0;
	for (int i = 0; i < 10; i++)
	{
		float Into = H - Low;
		if (Into >= 0 && Into < Thick[i])
		{
			float3 C = Layer[i];
			Up = Into / Thick[i];
			Stone = lerp(lerp(C, RockDark, .22), C, smoothstep(0, .2, Into));
			Stone = lerp(Stone, lerp(C, RockLite, .28), Up);
		}
		Low += Thick[i];
	}
	Stone = lerp(RockFlat, Stone, Layers);
	float Stain = Noise.Sample(NoiseSampler, float2(dot(M.xy, float2(.9, -.7)), M.z * .1) / 8).r;
	Stone *= (.72 + Stain * .52) * (.9 + Fine * .2);
}

// ---- Hard ground: the painted colour, cracks, grit and a film of blown sand.
float3 Hard = 0;
[branch] if (Sand < .999 && Rock < .999)
{
	float CrackMask = smoothstep(.5, .6, Mid) * (1 - smoothstep(25, 70, Far)) * Cracks;
	float Crack = 0;
	[branch] if (CrackMask > .001)
	{
		float Crackle = D.At(Noise, NoiseSampler, M.xy + 31, .42).r;
		Crack = (1 - smoothstep(.002, .013, abs(Crackle - .5))) * CrackMask;
	}
	const float3 HardCrack = float3(.26736, .04615, .02899), HardGrit = float3(1.00000, .65922, .29322), HardDust = float3(.89938, .51740, .20471);
	Hard = lerp(Paint * (.62 + Mid * .72), HardCrack, saturate(Crack * .38));
	Hard = lerp(Hard, HardGrit, smoothstep(.64, .72, Fine) * .38);
	Hard = lerp(Hard, HardDust, smoothstep(.47, .66, Stroke) * .6);
}

// ---- Small tilts instead of real bumps.
float Close = saturate(18 / max(Far, 1));
float2 Tilt = (FineN.gb - .5) * .30 * Close * (1 - Sand * .6);
Tilt += (MidN.gb - .5) * lerp(.10, .45, Rock) * (1 - Sand);
Tilt -= Wind * cos(Phase) * .17 * Calm * Sand;
float3 Bent = N + float3(Tilt.x, -Tilt.y, 0);
Bent.z += Rock * (1 - Sand) * (Up - .45) * .55 * Layers * (1 - smoothstep(120, 320, Far));  // the top of a layer looks up, its foot looks down
Normal = normalize(Bent);
return lerp(lerp(Hard, Stone, Rock), Dune, Sand) * (1 - Sand * (1 - Sand) * .8);
