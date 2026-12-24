// The moon's ground: the paint, with every hard edge drawn sharp on top. The same colours and sizes as art/map-moon/look/paint.py.
// The paint's own features end about 1.5 m further inside, so its soft edge always lies under the sharp one.
// Pos: world, cm. N: vertex normal. Paint: painted colour in linear light. PixelZ: distance, cm. Holey: the paint's alpha, 1 where small holes may be.
// Lines: metres to the middle of the nearest road, and to the line of the grin. Spots: metres to the nearest eyebrow, and to the edge of the nearest hole, less than 0 inside.
// EyeA, EyeB: middle and radius. Ramp: end and direction. Grin: middle and radius of its circle. Tooth…: middle and direction. All in metres, north up, as in Blender.
struct FMoon
{
	float Dice(float2 P) { float3 Q = frac(float3(P.xyx) * float3(.1031, .1030, .0973)); Q += dot(Q, Q.yzx + 33.33); return frac((Q.x + Q.y) * Q.z); }
	float3 Lin(float3 C) { return pow(C / 255, 2.2); }
	// How much of this pixel lies inside, X less than 0. The edge is always one pixel wide.
	float In(float X) { return saturate(.5 - X / max(abs(ddx(X)) + abs(ddy(X)), .004)); }
	// The same for a pixel that covers W metres, for places where X jumps
	float Is(float X, float W) { return saturate(.5 - X / W); }
	void Eye(inout float3 C, float3 E, float2 M, float W)
	{
		float2 To = M - E.xy; float D = length(To), Up = To.y / max(D, 1);
		float Brow = Is(D - E.z - 4.25 - 3 * clamp(Up, -.4, 1), W);
		if (Brow <= 0) return;
		float2 P = To + normalize(E.xy) * 8; float R = length(P);          // he looks at the tank on his nose
		float3 White = lerp(Lin(float3(255, 250, 240)), Lin(float3(207, 223, 234)), .75 * smoothstep(.72 * E.z, E.z, D) * smoothstep(-.3, .9, Up));
		float3 Iris = lerp(Lin(float3(31, 163, 154)), Lin(float3(95, 224, 200)), .75 * smoothstep(22, 15, R) * (.5 + .5 * sin(atan2(P.y, P.x) * 26)));
		float3 I = lerp(Lin(float3(143, 66, 20)), White, Is(D - E.z + .1, W));
		I = lerp(I, Lin(float3(13, 100, 104)), Is(R - 23.8, W)); I = lerp(I, Iris, Is(R - 21.8, W)); I = lerp(I, Lin(float3(29, 36, 54)), Is(R - 13.3, W));
		I = lerp(I, Lin(float3(255, 250, 240)), max(Is(length(P + float2(7, -9)) - 4.8, W), Is(length(P + float2(-7, 7)) - 2.2, W)));
		C = lerp(C, I, Brow);
	}
	void Tooth(inout float3 C, float4 T, float2 M, float Rim, float W)
	{
		float2 To = M - T.xy; float U = abs(dot(To, T.zw)), V = abs(To.y * T.z - To.x * T.w);
		float On = min(Is(U - 10.1, W), Is(V - 29, W)) * Is(Rim - 23.9, W);
		float3 I = lerp(Lin(float3(185, 203, 214)), Lin(float3(255, 250, 240)), Is(U - 8.4, W)); I = lerp(I, Lin(float3(223, 234, 240)), .8 * Is(abs(U - 3.4) - .5, W));
		C = lerp(C, I, On);
	}
};
FMoon D;
float2 M = Pos.xy * .01; M.y = -M.y;                   // metres, north up, as in Blender
float W = max(max(length(ddx(M)), length(ddy(M))), .004);
float Road = Lines.x, Rim = 1 - Lines.y, Brow = Spots.x, Hole = 1 - Spots.y;     // the export turns the second one over
float4 Fine = Noise.Sample(NoiseSampler, Pos.xy * .02);
float Wave = Noise.Sample(NoiseSampler, M / 14).r - .5;
float3 C = Paint;

// ---- Small holes in the cheese, one in every square of 16 m
float2 Cell = floor(M / 16);
float Pore = length(M - (Cell + .22 + .56 * float2(D.Dice(Cell + float2(40, 60)), D.Dice(Cell + float2(190, 60)))) * 16) - .9 - 1.7 * pow(D.Dice(Cell + float2(40, 310)), 2);
C = lerp(C, D.Lin(float3(194, 111, 18)), D.Is(Pore, W) * smoothstep(.35, .55, Holey));
// ---- The big holes get a dark line round their edge
C = lerp(C, D.Lin(float3(194, 111, 18)), D.In(Hole) * smoothstep(-1.9, -.9, Hole));
// ---- Eyebrows
float Hair = Brow - 14.5 - Wave * 1.6;
C = lerp(C, D.Lin(float3(143, 66, 20)), D.In(Hair) * smoothstep(-2.6, -1.6, Hair));
// ---- The grin: lips, mouth, tongue, three teeth
float WRim = max(abs(ddx(Rim)) + abs(ddy(Rim)), .004);
if (Rim < 33)
{
	float Lip = Rim - 29.7 - Wave;
	C = lerp(C, D.Lin(float3(212, 102, 31)), D.Is(Lip, WRim) * smoothstep(-3, -1.8, Lip));
	float Mouth = Rim - 22.7;
	C = lerp(C, lerp(D.Lin(float3(212, 102, 31)), D.Lin(float3(125, 26, 51)), D.Is(Mouth, WRim)), smoothstep(2.4, 1.3, Mouth) * smoothstep(-2.6, -1.5, Mouth));
	float2 G = M - Grin.xy; float Out = length(G) - Grin.z, Along = abs((atan2(G.y, G.x) + 1.68424) * Grin.z);
	float Tongue = length(float2(max(Along - 26, 0), Out - 5)) - 10.2;
	C = lerp(C, lerp(D.Lin(float3(255, 127, 134)), D.Lin(float3(232, 95, 112)), .8 * D.Is(abs(Out - 5) - .7, W) * smoothstep(24, 20, Along)), D.Is(Tongue, W) * D.Is(Mouth, WRim));
	D.Tooth(C, ToothA, M, Rim, W); D.Tooth(C, ToothB, M, Rim, W); D.Tooth(C, ToothC, M, Rim, W);
}
// ---- Eyes
D.Eye(C, EyeA.xyz, M, W); D.Eye(C, EyeB.xyz, M, W);
// ---- The ski jump: a white run with red edges, and lines that show how far you came
float U = Ramp.x - M.x, V = M.y - Ramp.y;
float Run = max(max(abs(V) - 11.9, -27 - U), U - 1.1);
if (Run < 1)
{
	float3 Snow = lerp(D.Lin(float3(244, 247, 251)), D.Lin(float3(159, 195, 224)), .8 * D.Is(.55 - sin(V * 1.6), W * 1.6));
	C = lerp(C, lerp(Snow, D.Lin(float3(224, 65, 58)), D.Is(min(9.8 - abs(V), -2.5 - U), W)), D.Is(Run, W));
}
// ---- Roads and the square round the tank: pale dust with a clean edge, and two tracks
float Dust = Road - 7.3 + Wave * .8, Square = length(M) - 23 + Wave * 1.4;
float On = max(D.In(Dust) * smoothstep(-3.4, -2.2, Dust), D.Is(Square, W) * smoothstep(-4, -2.6, Square));
C = lerp(C, D.Lin(float3(255, 243, 204)), On);
float Track = abs(Road - 1.9) - .42 - Fine.r * .25;
C = lerp(C, D.Lin(float3(220, 183, 124)), .7 * D.In(Track) * smoothstep(23, 25, length(M)));

// Small bumps from the noise, faded out with distance so the ground stays calm
Normal = normalize(N + float3(Fine.gb - .5, 0) * Bump * saturate(1800 / PixelZ));
return lerp(Paint, C, Sharp);
