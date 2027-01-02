// The amusement park of the Road Trip, at night: mown lawn, a plaza with its own picture every 150 m, straight paths between the plazas, and a wide dark midway with lamps along its kerbs.
// EndlessLandNew.cpp has the same numbers for the height of the ground. Everything is drawn from the place alone, so it is sharp from any distance.
// Pos, Eye: world, cm. N: vertex normal. Dye: painted lawn in linear light. Own: patches where more confetti lies. Piste.x: metres to the middle of the midway, 90 where there is none. PixelZ: distance, cm. T: seconds.
// Detail: 0 leaves only the soft paint. Roads: 0 hides the midway. Lamps: how bright the little lamps are.
struct FPark
{
	float2 Hash(float2 P) { float3 Q = frac(float3(P.xyx) * float3(.1031, .1030, .0973)); Q += dot(Q, Q.yzx + 33.33); return frac((Q.xx + Q.yz) * Q.zy); }
	float3 Lin(float3 C) { return pow(C / 255, 2.2); }
	// How much of a pixel of W metres lies inside, X less than 0
	float In(float X, float W) { return saturate(.5 - X / W); }
	// The nearest plaza
	float2 Plaza(float2 Q)
	{
		const float S = 150, R = 129.9038; float Row = floor(Q.y / R); float2 Best = 0; float Near = 1e9;
		for (int i = 0; i < 2; ++i) { float Shift = frac((Row + i) * .5) > .25 ? .5 : 0; float2 C = float2((floor(Q.x / S - Shift + .5) + Shift) * S, (Row + i) * R); float D = dot(Q - C, Q - C); if (D < Near) { Near = D; Best = C; } }
		return Best;
	}
	float3 Bulb(float K) { K = frac(K / 3) * 3; return K < 1 ? float3(1, .74, .30) : K < 2 ? float3(1, .28, .55) : float3(.25, .80, 1); }
	// A lamp every Step metres beside a line: X across from its own middle, Along the line. Out: its light on the ground around it, and itself.
	void Lamps(float X, float Along, float Step, float W, float T, inout float3 Shine, inout float3 C)
	{
		float K = floor(Along / Step), L = (frac(Along / Step) - .5) * Step, D = sqrt(X * X + L * L);
		float On = .62 + .38 * sin(T * 3.1 - K * 2.094);                                                // a chase runs along them
		float3 Light = Bulb(K);
		float Self = saturate(.5 - (D - .2) / max(W, .03)) * min(1, .4 / max(W, .01));
		Shine += Light * On * (Self * 5 + .16 * exp(-D * D * .55) + .035 * exp(-D * D * .06));
		C = lerp(C, Light, Self);
	}
};
FPark Park;
float2 Q = Pos.xy * .01;
float2 PxA = float2(ddx(Q.x), ddy(Q.x)), PxB = float2(ddx(Q.y), ddy(Q.y));
float W = max(max(length(PxA), length(PxB)), .004);
float Far = PixelZ * .01;
float4 Broad = Noise.Sample(NoiseSampler, Q * .11 / 8), Close4 = Noise.Sample(NoiseSampler, Q * 1.3 / 8), Fine = Noise.Sample(NoiseSampler, Q * 6.1 / 8);
float3 Shine = 0; float R = .8, Lumpy = 1;

// ---- The lawn, mown one way and then the other. Popcorn and torn tickets lie on it.
float Mown = smoothstep(-.04, .04, sin(dot(Q, float2(.80, .60)) * 6.2832 / 11));
float3 C = Dye * lerp(.86, 1.12, lerp(.5, Mown, Detail)) * (.78 + .44 * Broad.r) * (.8 + .4 * Fine.g);
{
	float2 Cell = floor(Q / .8), H = Park.Hash(Cell), P = (frac(Q / .8) - .5) * .8 - (H - .5) * .4; float Turn = H.x * 6.28; P = float2(P.x * cos(Turn) - P.y * sin(Turn), P.x * sin(Turn) + P.y * cos(Turn));
	float Some = step(frac(H.x * 7.13 + H.y * 3.7), .03 + .10 * Own) * saturate(1.4 - W * 9) * Detail, K = frac(H.y * 9.7) * 4;
	float3 Paper = K < 1 ? float3(.85, .16, .20) : K < 2 ? float3(.95, .58, .08) : K < 3 ? float3(.10, .50, .60) : float3(.90, .80, .58);
	C = lerp(C, Paper, Some * Park.In(max(abs(P.x) - .13, abs(P.y) - .07), W) * .85);
}
// ---- Paths: three families of straight lines that all meet in the plazas. Cream tiles with a dark joint, and lamps in the lawn beside them.
float2 Mid = Park.Plaza(Q), To = Q - Mid; float Round = length(To);
{
	const float S = 129.9038; float Best = 1e9, Along = 0; float2 Dir = 0;
	for (int i = 0; i < 3; ++i)
	{
		float2 D = i == 0 ? float2(1, 0) : i == 1 ? float2(.5, .8660254) : float2(-.5, .8660254); float X = dot(Q, float2(-D.y, D.x)), K = floor(X / S + .5), Off = X - K * S;
		if (i && Park.Hash(float2(K, i * 17)).x > .55) continue;                                         // not every one was finished
		if (abs(Off) < abs(Best)) { Best = Off; Along = dot(Q, D); Dir = D; }
	}
	float A = abs(Best), On = Park.In(A - 3.1, W) * step(17, Round) * Detail;
	[branch] if (A < 9 && Round > 17)
	{
		float2 Tile = float2(Along, Best) / float2(1.55, 1.55), H = Park.Hash(floor(Tile)); float2 J = abs(frac(Tile) - .5) * 1.55;
		float3 Stone = lerp(Park.Lin(float3(150, 116, 128)), Park.Lin(float3(172, 134, 134)), H.x) * (.86 + .28 * Close4.r);
		Stone = lerp(Stone * .55, Stone, Park.In(.05 - (.775 - max(J.x, J.y)), max(W, .03)) * 0 + smoothstep(.0, .09, .775 - max(J.x, J.y)) * saturate(1.5 - W * 5) + saturate(W * 5 - .5) * .9);
		float Kerb = Park.In(abs(A - 3.1) - .22, W);
		C = lerp(C, Stone, On); C = lerp(C, Park.Lin(float3(226, 178, 92)), Kerb * .9); R = lerp(R, .62, On); Lumpy *= 1 - On * .8;
		Park.Lamps(A - 3.9, Along, 4.2, W, T, Shine, C);
	}
}
// ---- Plazas. Each has one of five pictures, in dull paint so that people stand out on it, and a ring of lamps.
[branch] if (Round < 24)
{
	float2 H = Park.Hash(Mid * .0117 + 5); float Kind = floor(H.x * 5), A = atan2(To.y, To.x) + H.y * 6.28, On = Park.In(Round - 19.5, W) * Detail, Wr = W / max(Round, 1), Mark = 0;
	float3 One = Park.Lin(float3(196, 82, 92)), Two = Park.Lin(float3(206, 176, 140));                       // coral and cream
	if (H.y > .66) One = Park.Lin(float3(44, 128, 136)); else if (H.y > .33) One = Park.Lin(float3(112, 84, 176));
	if (Kind < 1) Mark = Park.In(abs(frac(Round / 7) - .5) * 7 - 1.75, W);                                   // a target
	else if (Kind < 2) Mark = Park.In((abs(frac(A / 6.2832 * 3 + Round / 15) - .5) - .25) * min(15, max(Round, 1) * 2.1), W);   // a lollipop
	else if (Kind < 3) { float2 P = frac(To / 7.8 + .25); Mark = abs(Park.In((.25 - abs(P.x - .5)) * 7.8, W) - Park.In((.25 - abs(P.y - .5)) * 7.8, W)); }  // a board for somebody big
	else if (Kind < 4) Mark = Park.In((abs(frac(A / 6.2832 * 8) - .5) - .25) * max(Round, .5) * .785, W);      // rays
	else { float P = 3.14159 / 5, B = abs(frac(A / (2 * P)) * 2 * P - P); float2 V = Round * float2(cos(B), sin(B)); Mark = Park.In(dot(V - float2(15, 0), float2(.5878, .8090)) * 1.0, W); }        // a star
	float3 Paint = lerp(Two, One, Mark) * (.80 + .30 * Close4.r) * (.86 + .28 * Broad.g);
	float Worn = smoothstep(.62, .72, Broad.b * .6 + Close4.g * .5); Paint = lerp(Paint, Park.Lin(float3(126, 104, 128)), Worn * .55);
	float2 J = abs(frac(To / 3.9) - .5) * 3.9; Paint *= lerp(.72, 1, saturate(smoothstep(0, .07, 1.95 - max(J.x, J.y)) + W * 6 - .3));
	C = lerp(C, Paint, On); C = lerp(C, Park.Lin(float3(226, 178, 92)), Park.In(abs(Round - 19.5) - .4, W)); R = lerp(R, .55, On); Lumpy *= 1 - On * .85;
	Park.Lamps(Round - 20.7, A * 20.7, 4.335, W, T, Shine, C);
}
// ---- The midway: dark and calm in the middle, because that's where everybody is, with a striped kerb and lamps on both sides.
{
	float Off = Piste.x, A = abs(Off), Show = saturate(Roads) * step(A, 40);
	// Which way it runs, from how the distance changes
	float DX = ddx(Off), DY = ddy(Off), Det = PxA.x * PxB.y - PxA.y * PxB.x; float2 G = abs(Det) > 1e-9 ? float2(DX * PxB.y - DY * PxB.x, DY * PxA.x - DX * PxA.y) / Det : float2(1, 0);
	float Along = abs(G.x) > abs(G.y) ? Q.y : Q.x, On = Park.In(A - 8.2, W) * Show;
	[branch] if (A < 16)
	{
		float Row = floor(Q.y / .9), Shift = frac(Row * .5); float2 Tile = float2(Q.x / 1.8 + Shift, Q.y / .9), H = Park.Hash(floor(Tile)); float2 J = (.5 - abs(frac(Tile) - .5)) * float2(1.8, .9);
		float3 Stone = lerp(Park.Lin(float3(74, 62, 104)), Park.Lin(float3(92, 76, 120)), H.x) * (.82 + .32 * Close4.r);
		Stone *= lerp(.62, 1, saturate(smoothstep(0, .08, min(J.x, J.y)) + W * 7 - .3));
		Stone += Park.Lin(float3(150, 130, 190)) * .5 * smoothstep(.80, .86, Fine.r) * saturate(1.3 - W * 12);   // it glitters
		float Dash = Park.In(A - .28, W) * Park.In(abs(frac(Along / 9) - .5) * 9 - 2.2, W); Stone = lerp(Stone, Park.Lin(float3(214, 180, 120)), Dash * .55);
		float Stripe = Park.In((abs(frac(Along / 2.4) - .5) - .25) * 2.4, W); float3 Kerb = lerp(Park.Lin(float3(226, 200, 160)), Park.Lin(float3(206, 58, 70)), Stripe) * (.85 + .3 * Close4.r);
		C = lerp(C, Stone, On); C = lerp(C, Kerb, Park.In(abs(A - 8.6) - .5, W) * Show); R = lerp(R, .5, On); Lumpy *= 1 - On * .7;
		C *= 1 - .4 * Show * smoothstep(1.2, 0, abs(A - 9.5)) * step(9.1, A);                                 // the kerb's own shade on the lawn
		Shine *= 1 - On;
		float3 More = 0; Park.Lamps(A - 9.7, Along, 3.6, W, T, More, C); Shine += More * Show;
	}
}
float2 Bend = (float2(Close4.g, Close4.b) - .5) * .5 * Lumpy * saturate(18 / max(Far, 1)) + (Fine.gb - .5) * .25 * Lumpy * saturate(8 / max(Far, 1));
Normal = normalize(N + float3(Bend, 0)); Rough = R; Glint = Shine * Lamps;
return saturate(C);
