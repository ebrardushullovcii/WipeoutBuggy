// The city of the Road Trip, late in the afternoon: streets every 96 m both ways with pavements, zebra crossings and speed bumps, and between them paved squares, lawns and car parks.
// EndlessLandNew.cpp has the same numbers for the height of the ground. Everything is drawn from the place alone, so it is sharp from any distance.
// Pos, Eye: world, cm. N: vertex normal. Dye: painted lawn in linear light. Own: what the block is, 0 paved, .5 a lawn, 1 a car park. Piste.y: metres inside a speed bump, below 0 outside. PixelZ: distance, cm. T: seconds.
// Detail: 0 leaves only the soft paint. Roads: 0 hides the streets' lines. Lamps: how bright the cat's eyes in the middle of the streets are.
struct FCity
{
	float2 Hash(float2 P) { float3 Q = frac(float3(P.xyx) * float3(.1031, .1030, .0973)); Q += dot(Q, Q.yzx + 33.33); return frac((Q.xx + Q.yz) * Q.zy); }
	float3 Lin(float3 C) { return pow(C / 255, 2.2); }
	// How much of a pixel of W metres lies inside, X less than 0
	float In(float X, float W) { return saturate(.5 - X / W); }
	// Slabs of this size with a joint. Out: a number of each slab
	float Slabs(float2 P, float2 Size, float Joint, float W, out float2 H) { float2 C = P / Size; H = Hash(floor(C)); float2 J = (.5 - abs(frac(C) - .5)) * Size; return saturate(smoothstep(0, Joint, min(J.x, J.y)) + W * 6 - .3); }
};
FCity City;
float2 Q = Pos.xy * .01;
float2 PxA = float2(ddx(Q.x), ddy(Q.x)), PxB = float2(ddx(Q.y), ddy(Q.y));
float W = max(max(length(PxA), length(PxB)), .004), Far = PixelZ * .01;
float4 Broad = Noise.Sample(NoiseSampler, Q * .11 / 8), Close4 = Noise.Sample(NoiseSampler, Q * 1.3 / 8), Fine = Noise.Sample(NoiseSampler, Q * 6.1 / 8);
float3 Shine = 0; float R = .8, Lumpy = .5;
const float B = 96;
float2 Block = floor(Q / B), In2 = Q - (Block + .5) * B, Edge2 = B * .5 - abs(In2);                           // metres to the middle of the street on each side
float Edge = min(Edge2.x, Edge2.y), Other = max(Edge2.x, Edge2.y); bool AlongY = Edge2.x < Edge2.y;
float2 H = City.Hash(Block + 7.3), S; float Along = AlongY ? Q.y : Q.x, Across = AlongY ? Q.x : Q.y;
float3 C;

// ---- The block. A paved one has one of four pictures, in warm stone so that people stand out on it.
float Ring = length(In2), Box = max(abs(In2.x), abs(In2.y));
if (Own < .25)
{
	float3 One = City.Lin(float3(206, 158, 124)), Two = City.Lin(float3(226, 190, 150)); if (H.y > .66) { One = City.Lin(float3(190, 128, 112)); Two = City.Lin(float3(222, 176, 146)); } else if (H.y > .33) { One = City.Lin(float3(150, 150, 158)); Two = City.Lin(float3(206, 186, 164)); }
	float Mark = 0, K = H.x * 4;
	if (K < 1) Mark = City.In((abs(frac(Ring / 9) - .5) - .25) * 9, W);                                     // rings
	else if (K < 2) { float2 P = frac(In2 / 12); Mark = abs(City.In((.25 - abs(P.x - .5)) * 12, W) - City.In((.25 - abs(P.y - .5)) * 12, W)); }   // a board
	else if (K < 3) Mark = City.In((abs(frac((In2.x + In2.y) / 12) - .5) - .25) * 8.5, W);                   // stripes
	else Mark = City.In(abs(frac(Box / 7) - .5) * 7 - 1.2, W);                                             // one box in the other
	float J = City.Slabs(Q, 1.5, .07, W, S);
	C = lerp(Two, One, Mark) * (.88 + .2 * S.x) * (.84 + .3 * Close4.r) * (.86 + .26 * Broad.g) * lerp(.66, 1, J); R = .62; Lumpy = .25;
	C = lerp(C, City.Lin(float3(128, 96, 92)), smoothstep(.64, .74, Broad.b * .6 + Close4.g * .5) * .35);   // where somebody always stands
}
else if (Own < .75)
{
	// A lawn with a low stone edge and two paths that cross in the middle
	float Mown = smoothstep(-.04, .04, sin((In2.x + In2.y) * 6.2832 / 9));
	C = Dye * lerp(.86, 1.12, lerp(.5, Mown, Detail)) * (.78 + .44 * Broad.r) * (.8 + .4 * Fine.g); R = .85; Lumpy = 1;
	float2 P = Q / .9, F = City.Hash(floor(P)); float2 D = (frac(P) - .5) * .9 - (F - .5) * .5; float Flower = step(frac(F.x * 7.1 + F.y * 3.7), .05) * saturate(1.3 - W * 9) * Detail;
	C = lerp(C, F.y > .5 ? float3(.95, .80, .25) : float3(.95, .90, .85), Flower * City.In(length(D) - .09, W));
	float Path = min(min(abs(In2.x), abs(In2.y)) - 2.6, abs(Ring - 15) - 1.8), On = City.In(Path, W), J = City.Slabs(Q, .8, .08, W, S);
	float3 Stone = City.Lin(float3(222, 190, 150)) * (.82 + .3 * S.x) * (.84 + .3 * Close4.r) * lerp(.66, 1, J);
	C = lerp(C, Stone, On); C = lerp(C, City.Lin(float3(170, 120, 96)), City.In(abs(Path) - .16, W) * .8); R = lerp(R, .65, On); Lumpy *= 1 - .8 * On;
}
else
{
	// A car park. Every bay is a bit too narrow.
	C = City.Lin(float3(92, 92, 108)) * (.80 + .36 * Close4.r) * (.84 + .3 * Broad.g); R = .74; Lumpy = .4;
	float2 P = In2; float Row = abs(frac(P.y / 17 + .5) - .5) * 17, Line = City.In(abs(frac(P.x / 3.4) - .5) * 3.4 - .09, W) * City.In(abs(Row - 5.9) - 2.6, W) * step(Box, 33);
	Line = max(Line, City.In(abs(Row - 8.5) - .09, W) * step(Box, 33));
	C = lerp(C, City.Lin(float3(238, 226, 200)), Line * (.55 + .35 * Close4.g));
	C *= 1 - .45 * smoothstep(.60, .72, Close4.b * .6 + Broad.a * .5);                                        // and every car leaks
}
C = lerp(Dye * .8, C, Detail);

// ---- The pavement with its kerb, and the street between two of them.
[branch] if (Edge < 13.5)
{
	float J = City.Slabs(Q, float2(1.2, 1.2), .07, W, S);
	float3 Walk = City.Lin(float3(214, 196, 178)) * (.86 + .22 * S.y) * (.86 + .26 * Close4.r) * lerp(.68, 1, J);
	float Gum = City.In(length((frac(Q / .7) - .5) * .7 - (City.Hash(floor(Q / .7)) - .5) * .4) - .045, W) * step(City.Hash(floor(Q / .7) + 3).x, .22) * saturate(1 - W * 14); Walk = lerp(Walk, City.Lin(float3(226, 130, 150)), Gum);
	C = lerp(C, Walk, City.In(Edge - 12.5, W)); R = lerp(R, .66, City.In(Edge - 12.5, W)); Lumpy = lerp(Lumpy, .25, City.In(Edge - 12.5, W));
	float Kerb = City.In(abs(Edge - 8.3) - .3, W) * step(8.3, Other); C = lerp(C, City.Lin(float3(244, 214, 168)) * (.85 + .3 * Close4.r), Kerb);
	float On = City.In(Edge - 8, W);
	// Old asphalt with younger patches in it
	float2 P = Q / float2(7, 5), F = City.Hash(floor(P)); float2 Pj = (.5 - abs(frac(P) - .5)) * float2(7, 5) - (1 + F.yx * 1.2); float Patch = City.In(-min(Pj.x, Pj.y), W) * step(F.x, .16);
	float3 Tar = City.Lin(float3(84, 86, 104)) * (.78 + .36 * Close4.r) * (.84 + .32 * Broad.r) * (.90 + .2 * Fine.r); Tar = lerp(Tar, City.Lin(float3(60, 62, 80)) * (.9 + .2 * Fine.r), Patch);
	Tar *= 1 - .16 * City.In(abs(abs(Edge - 4.2) - 1.0) - .32, .5);                                           // where all the wheels stood
	float3 White = City.Lin(float3(244, 232, 208)), Gold = City.Lin(float3(255, 188, 62)); float Worn = .55 + .4 * saturate(Close4.g * 2 - .3), Paint = 0, Yellow = 0, Show = saturate(Roads);
	if (Other > 8)
	{
		// From the crossing outwards: the zebra, the line to wait at, then dashes
		Paint = City.In(abs(Other - 11.2) - 1.7, W) * City.In((abs(frac(Edge / 1.5) - .5) - .25) * 1.5, W) * step(Edge, 7.6);
		Paint = max(Paint, City.In(abs(Other - 14.2) - .28, W) * step(Edge, 7.8) * step(frac(Across / B + .5) > .5 ? 1 : -1, (frac(Along / B + .5) > .5 ? 1 : -1) * (AlongY ? 1 : -1)));
		float Dash = City.In(abs(Edge) - .16, W) * City.In(abs(frac(Along / 6) - .5) * 6 - 1.5, W) * step(16, Other); Yellow = Dash;
		Paint = max(Paint, City.In(abs(Edge - 7.5) - .08, W) * step(16, Other));
		if (Piste.y > 0) { Yellow = City.In((abs(frac((Edge + Along) / 2.6) - .5) - .25) * 1.84, W); Paint = 0; Tar *= .7; Worn = .9; }
		float Eye = length(float2(Edge, (frac(Along / 6) - .5) * 6 - 3)); Shine += float3(1, .72, .3) * On * step(16, Other) * step(Piste.y, 0) * (City.In(Eye - .13, W) * min(1, .2 / max(W, .01)) * 3 + .06 * exp(-Eye * Eye * 2)) * (.7 + .3 * sin(T * 2 - Along * .2));
	}
	else
	{
		// The box in the middle that nobody keeps free
		float2 D = frac(float2(Q.x + Q.y, Q.x - Q.y) / 3.2); Yellow = max(City.In(abs(D.x - .5) * 2.26 - .09, W), City.In(abs(D.y - .5) * 2.26 - .09, W)); Yellow = max(Yellow, City.In(abs(Other - 7.4) - .12, W)) * step(Other, 7.5);
	}
	Tar = lerp(Tar, White, Paint * Worn * Show); Tar = lerp(Tar, Gold, Yellow * Worn * Show);
	float2 M = float2(Edge - 4.2, (frac(Along / 31 + H.x) - .5) * 31); float Lid = length(M); if (Other > 20 && Piste.y < 0) { Tar = lerp(Tar, City.Lin(float3(70, 74, 92)) * (.8 + .5 * City.In((abs(frac(M.x / .3) - .5) - .25) * .3, W)), City.In(Lid - .55, W)); Tar *= 1 - .5 * City.In(abs(Lid - .6) - .06, W); }
	C = lerp(C, Tar, On); R = lerp(R, .58, On); Lumpy = lerp(Lumpy, .45, On);
	C *= 1 - .35 * smoothstep(.9, 0, 8 - Edge) * step(Edge, 8);                                             // the kerb's own shade
}
float2 Bend = (float2(Close4.g, Close4.b) - .5) * .5 * Lumpy * saturate(18 / max(Far, 1)) + (Fine.gb - .5) * .3 * Lumpy * saturate(8 / max(Far, 1));
Normal = normalize(N + float3(Bend, 0)); Rough = R; Glint = Shine * Lamps;
return saturate(C);
