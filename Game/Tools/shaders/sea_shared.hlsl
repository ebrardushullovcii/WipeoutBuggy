// Shared by the moving and the coloring part of the sea. Lengths in metres.
// Floor map, made at the start of a level by Sea.cpp: r floor height, g distance to the shore (negative on land), ba flow of the water in m/s.
struct FSea
{
	float4 Floor(Texture2D Map, SamplerState MapSampler, float4 Box, float2 P) { return Map.SampleLevel(MapSampler, saturate((P - Box.xy) * Box.zw), 0); }

	// Height in x, slope in yz. Lengths and headings are picked so the pattern never visibly repeats.
	float3 Swell(float2 P, float T)
	{
		const float4 W[5] = { float4(.93, .37, 27, .125), float4(.62, .78, 17, .08), float4(1, -.05, 11.3, .048), float4(-.35, .94, 7.4, .028), float4(.80, -.60, 4.9, .016) };
		float3 O = 0;
		for (int i = 0; i < 5; ++i)
		{
			float K = 6.2832 / W[i].z, A = dot(P, W[i].xy) * K - T * sqrt(9.8 * K) * .8;
			// Rounder valleys and sharper tops than a plain sine
			float S = sin(A), C = cos(A);
			O.x += W[i].w * (S + .22 * S * S - .11);
			O.yz += W[i].xy * (W[i].w * K * (C + .44 * S * C));
		}
		return O;
	}
	// Calm near the beach and in the river, alive farther out
	float Calm(float4 F) { return lerp(.10, 1, smoothstep(2, 55, F.y)) * (1 - .8 * saturate(length(F.zw))); }
	// How far the surface drops inside the hole of the Plughole. Hole: its middle, how wide and how deep. Zero wide means there is none.
	float Hollow(float4 Hole, float2 P) { return Hole.z > .1 ? Hole.w * (1 - smoothstep(Hole.z, Hole.z + 3, length(P - Hole.xy))) : 0; }
	// Waves that come in and run up the sand
	float Beach(float4 F, float T, float N) { return frac(F.y / 8.5 + T / 5.4 + N); }
	float Near(float4 F) { return smoothstep(18, 5, F.y) * (1 - saturate(length(F.zw) * 1.5)); }
};
FSea Sea;
