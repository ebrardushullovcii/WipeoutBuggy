// The bed of the Road Trip in the light of an afternoon: a quilt of 24 m squares, each from another old pyjama, sewn together with thread as thick as an arm. The road is a tape measure.
// EndlessLandNew.cpp has the same squares for the height of the ground. Everything is drawn from the place alone, so it is sharp from any distance.
// Pos, Eye: world, cm. N: vertex normal. Dye: painted cloth in linear light. Piste.x: metres to the middle of the road, 90 where there is none. PixelZ: distance, cm. T: seconds.
// Detail: 0 leaves only the soft paint. Roads: 0 hides the tape. Lamps: how bright the stars on some of the squares glow.
struct FNap
{
	float2 Hash(float2 P) { float3 Q = frac(float3(P.xyx) * float3(.1031, .1030, .0973)); Q += dot(Q, Q.yzx + 33.33); return frac((Q.xx + Q.yz) * Q.zy); }
	float3 Lin(float3 C) { return pow(C / 255, 2.2); }
	float In(float X, float W) { return saturate(.5 - X / W); }
	// Six kinds of cloth, all of them pale, so that everybody on it stands out
	float3 Cloth(float K) { return K < 1 ? Lin(float3(214, 128, 140)) : K < 2 ? Lin(float3(226, 188, 112)) : K < 3 ? Lin(float3(122, 168, 204)) : K < 4 ? Lin(float3(222, 206, 174)) : K < 5 ? Lin(float3(160, 140, 200)) : Lin(float3(136, 182, 144)); }
	float Box(float2 P, float2 Half, float W) { float2 D = abs(P) - Half; return In(max(D.x, D.y), W); }
	// A digit of seven bars, 1.2 m wide and 2.2 m tall
	float Digit(float2 P, int D, float W)
	{
		int Bars = D == 0 ? 119 : D == 1 ? 36 : D == 2 ? 93 : D == 3 ? 109 : D == 4 ? 46 : D == 5 ? 107 : D == 6 ? 123 : D == 7 ? 37 : D == 8 ? 127 : 111;
		float S = 0; float2 Flat = float2(.56, .17), Tall = float2(.17, .5);
		if (Bars & 1) S = max(S, Box(P - float2(0, 1), Flat, W));
		if (Bars & 2) S = max(S, Box(P - float2(-.5, .5), Tall, W));
		if (Bars & 4) S = max(S, Box(P - float2(.5, .5), Tall, W));
		if (Bars & 8) S = max(S, Box(P, Flat, W));
		if (Bars & 16) S = max(S, Box(P - float2(-.5, -.5), Tall, W));
		if (Bars & 32) S = max(S, Box(P - float2(.5, -.5), Tall, W));
		if (Bars & 64) S = max(S, Box(P - float2(0, -1), Flat, W));
		return S;
	}
};
FNap Nap;
float2 Q = Pos.xy * .01;
float2 PxA = float2(ddx(Q.x), ddy(Q.x)), PxB = float2(ddx(Q.y), ddy(Q.y));
float W = max(max(length(PxA), length(PxB)), .004), Far = PixelZ * .01;
float4 Broad = Noise.Sample(NoiseSampler, Q * .11 / 8), Close4 = Noise.Sample(NoiseSampler, Q * 1.3 / 8), Fine = Noise.Sample(NoiseSampler, Q * 6.1 / 8);
float3 Shine = 0; float R = .88, Lumpy = .8; float2 Lean = 0;
const float B = 24;
float2 Cell = floor(Q / B), H = Nap.Hash(Cell + 3.1), In2 = Q - (Cell + .5) * B, Edge2 = B * .5 - abs(In2); float Edge = min(Edge2.x, Edge2.y); bool AlongY = Edge2.x < Edge2.y;

// ---- The cloth of this square and what is printed on it
float Kind = frac(H.x * 7.7 + H.y) * 6, Print = H.y * 7;
// Never the same one twice beside each other, along x at least
Kind = fmod(floor(H.x * 3) * 2 + fmod(Cell.x + floor(Cell.y * .5), 2) + 6, 6);
float3 One = Nap.Cloth(Kind), Two = lerp(One, float3(.92, .86, .76), .42), C;
float Turn = H.x > .5 ? 1 : 0; float2 P = Turn ? In2.yx : In2; float Mark = 0, Glow = 0;
if (Print < 1) { float2 G = (frac(P / 3 + (fmod(floor(P.y / 3) + 40, 2) * float2(.5, 0))) - .5) * 3; Mark = Nap.In(length(G) - .72, W); }                                        // dots
else if (Print < 2) Mark = Nap.In((abs(frac(P.x / 2.4) - .5) - .25) * 2.4, W);                                                                                         // pyjama stripes
else if (Print < 3) Mark = .5 * Nap.In((abs(frac(P.x / 3) - .5) - .25) * 3, W) + .5 * Nap.In((abs(frac(P.y / 3) - .5) - .25) * 3, W);                                      // checks
else if (Print < 4) Mark = Nap.In((abs(frac((P.x + abs(frac(P.y / 4) - .5) * 4) / 3) - .5) - .22) * 2.3, W);                                                               // zigzag
else if (Print < 5) { float2 G = (frac(P / 4) - .5) * 4; float A = atan2(G.y, G.x), L = length(G); Mark = Nap.In(L - (.72 + .42 * cos(A * 5)), W); Mark *= 1 - .8 * Nap.In(L - .26, W); }   // flowers
else if (Print < 6) { float2 K = floor(P / 4), J = Nap.Hash(K + Cell * 9); float2 G = (frac(P / 4) - .5) * 4 - (J - .5) * 1.4; float A = atan2(G.y, G.x) + J.x * 6, L = length(G); Glow = Nap.In(L - (.5 + .26 * cos(A * 5)), W); Mark = Glow; }       // stars that glow in the dark
else { float2 G = P / 6; Mark = .8 * Nap.In((abs(frac((P.x + P.y) / 6) - .5) - .07) * 4.2, W) + .8 * Nap.In((abs(frac((P.x - P.y) / 6) - .5) - .07) * 4.2, W); }               // diamonds
C = lerp(One, Two, saturate(Mark) * .8);
C = lerp(Dye, C, Detail);
// Threads up close, where it has been washed thin, and where somebody spilled the cocoa
float Near = saturate(1.2 - W * 16) * Detail; float2 Th = Q * 6.2832 / .22; float Weave = .5 + .25 * (sin(Th.x) * step(0, sin(Th.y * .5)) + sin(Th.y) * step(sin(Th.y * .5), 0)); C *= 1 + (Weave - .5) * .28 * Near;
C *= (.80 + .30 * Broad.r) * (.88 + .24 * Close4.r);
C = lerp(C, C * float3(.72, .56, .44), smoothstep(.66, .72, Broad.b * .7 + Close4.g * .3) * .55);
Shine += float3(.55, .95, .45) * Glow * .16;

// ---- The seam: a deep fold, and a row of thread on both sides of it. The cloth puckers towards it.
{
	float Along = AlongY ? Q.y : Q.x, Side = AlongY ? sign(In2.x) : sign(In2.y);
	float Pull = smoothstep(4.5, .4, Edge), Ripple = sin(Along * 2.9 + 2.2 * Close4.b + H.x * 6); C *= 1 - .20 * Pull * saturate(Ripple) - .34 * smoothstep(.55, 0, Edge);
	Lean += (AlongY ? float2(0, 1) : float2(1, 0)) * cos(Along * 2.9 + 2.2 * Close4.b + H.x * 6) * .22 * Pull * saturate(30 / max(Far, 1));
	float2 S = float2((frac(Along / 2.3) - .5) * 2.3, Edge - 1.15); float L = length(float2(max(abs(S.x) - .62, 0), S.y)), On = Nap.In(L - .17, W), Under = smoothstep(.5, .1, L) * (1 - On);
	C *= 1 - .35 * Under; C = lerp(C, Nap.Lin(float3(246, 232, 204)) * (.78 + .3 * sin(S.x * 24 + S.y * 30) * Near + .1), On);
	// Where four squares meet, a button holds them together
	float2 M = frac(Q / B + .5) * B - B * .5; float D = length(M); [branch] if (D < 3)
	{
		float2 J = Nap.Hash(floor(Q / B + .5) + 11); float3 Color = J.x < .33 ? Nap.Lin(float3(196, 66, 92)) : J.x < .66 ? Nap.Lin(float3(54, 148, 140)) : Nap.Lin(float3(232, 168, 48));
		float Disc = Nap.In(D - 1.5, W); C *= 1 - .45 * smoothstep(2.3, 1.4, D) * (1 - Disc);
		float Rim = smoothstep(1.5, 1.35, D) * smoothstep(1.0, 1.15, D); Color *= .74 + .5 * Rim; float Hole = Nap.In(length(abs(M) - .34) - .15, W); Color = lerp(Color, .03, Hole); Color = lerp(Color, float3(.9, .82, .65), Nap.In(max(abs(abs(M.x) - abs(M.y)) * .7 - .09, D - .5), W));
		C = lerp(C, Color, Disc); R = lerp(R, .35, Disc); Lean += M / max(D, .01) * (smoothstep(1.2, 1.5, D) * .6 - smoothstep(.8, 1.05, D) * step(D, 1.2) * .3) * Disc;
	}
}

// ---- The road: a tape measure, a little worn in the middle. It counts every ten metres, and nobody has found its end.
{
	float Off = Piste.x, A = abs(Off), Show = saturate(Roads) * step(A, 40);
	[branch] if (A < 9)
	{
		float DX = ddx(Off), DY = ddy(Off), Det = PxA.x * PxB.y - PxA.y * PxB.x; float2 G = abs(Det) > 1e-9 ? float2(DX * PxB.y - DY * PxB.x, DY * PxA.x - DX * PxA.y) / Det : float2(1, 0);
		bool UpY = abs(G.x) > abs(G.y); float Along = UpY ? Q.y : Q.x, Right = Off * (UpY ? sign(G.x) : -sign(G.y)), On = Nap.In(A - 5, W) * Show;
		float3 Tape = Nap.Lin(float3(232, 184, 78)) * (.84 + .22 * Broad.g) * (.88 + .22 * Close4.r) * (1 - .10 * Nap.In(A - 2.6, 2)); float3 Ink = Nap.Lin(float3(58, 50, 78));
		float M1 = (frac(Along + .5) - .5), M5 = (frac(Along / 5 + .5) - .5) * 5, M10 = (frac(Along / 10 + .5) - .5) * 10;
		float Tick = Nap.In(abs(M1) - .07, W) * step(3.9, A) * saturate(1.5 - W * 4); Tick = max(Tick, Nap.In(abs(M5) - .11, W) * step(3.1, A)); Tick = max(Tick, Nap.In(abs(M10) - .16, W) * step(2.2, A));
		Tick = max(Tick, Nap.In(abs(A - 4.72) - .07, W));
		float Count = fmod(abs(floor(Along / 10 + .5)), 100); float2 D = float2(Right, M10 - 2.4);
		if (A < 2 && abs(D.y) < 1.5) Tick = max(Tick, max(Nap.Digit(D - float2(-.85, 0), int(Count / 10), W), Nap.Digit(D - float2(.85, 0), int(fmod(Count, 10)), W)));
		Tape = lerp(Tape, Ink, Tick * (.62 + .3 * Close4.g));
		C *= 1 - .4 * Show * smoothstep(5.9, 5, A) * step(5, A); C = lerp(C, Tape, On); R = lerp(R, .55, On); Lumpy *= 1 - .75 * On; Lean *= 1 - On; Shine *= 1 - On;
	}
}
float2 Bend = (float2(Close4.g, Close4.b) - .5) * .42 * Lumpy * saturate(18 / max(Far, 1)) + (Fine.gb - .5) * .2 * Lumpy * saturate(8 / max(Far, 1)) + Lean;
Normal = normalize(N + float3(Bend, 0)); Rough = R; Glint = Shine * Lamps;
return saturate(C);
