// The cruise ship's ground: planks, tiles, a rope net and the wedding cake. Worked out from the place and the paint, so a road or a pool can move and the look follows.
// The same recipe as art/map-ship/source/deck_material.py, which leaves out the cake.
// Pos: world, cm. N: vertex normal. Paint: painted colour in linear light. Kind: the paint's alpha, 0 rope net, 1/3 enamel, 2/3 planks, 1 tiles. PixelZ: distance, cm.
// Slopes: how much darker and lighter the hills' sides are. Sharp: 1 draws the cake, 0 leaves the soft paint. All in metres, north up:
// Cake: its middle, half the size of its foot, and the height where it begins. Half, Top: of its three steps, from below. Half.w: the deck under it. Deep: the exponent that the paint has already been through.
struct FDeck
{
	float Dice(float2 P) { float3 Q = frac(float3(P.xyx) * float3(.1031, .1030, .0973)); Q += dot(Q, Q.yzx + 33.33); return frac((Q.x + Q.y) * Q.z); }
	// A line this many metres from the middle of its cell, W to each side. S: metres a pixel covers, so that thin lines fade instead of flickering.
	float Line(float Dist, float W, float S) { S = max(S, .003); return saturate((W - Dist) / S + .5) * saturate(2 * W / S); }
	float3 Lin(float3 C) { return pow(C / 255, 2.2); }
	// How much of a pixel of W metres lies inside, X less than 0
	float In(float X, float W) { return saturate(.5 - X / W); }
	// Metres to a square with round corners, less than 0 inside
	float Box(float2 P, float Half, float R) { float2 Q = abs(P) - Half + R; return length(max(Q, 0)) + min(max(Q.x, Q.y), 0) - R; }
};
FDeck D;
float3 M = Pos * .01; M.y = -M.y;                      // metres, north up, as in Blender
float Far = PixelZ * .01;
float2 Step = float2(length(float2(ddx(M.x), ddy(M.x))), length(float2(ddx(M.y), ddy(M.y))));
float3 Bent = N;

// ---- Planks along the ship, 55 cm wide and 8.4 m long, each a little lighter or darker
float Row = floor(M.y / .55), Along = (M.x + D.Dice(float2(Row, Row)) * 60) / 8.4, Nth = floor(Along);
float Tone = D.Dice(float2(Row + 17, Nth + 5));
float ToSide = (.5 - abs(frac(M.y / .55) - .5)) * .55, ToEnd = (.5 - abs(frac(Along) - .5)) * 8.4;
float Seam = max(D.Line(ToSide, .019, Step.y), D.Line(ToEnd, .016, Step.x));
// Both fade where a pixel gets as wide as a plank, or the planks clump together into blocks
float Grain = lerp(.5, Noise.Sample(NoiseSampler, float2(M.x * .7, M.y * 9 + Tone * 40) / 8).r, saturate(1.3 - Step.y * 4));
float Wide = saturate(1.25 - Step.y / .44);
float3 Wood = Paint * lerp(1, (1 + (Tone - .5) * .3 * Wide) * (.93 + Grain * .14), Planks) * (1 - Seam * .59 * saturate(Planks));

// ---- Tiles, 1.1 m, light and a little darker by turns
float2 Cell = floor(M.xy / 1.1), In = (.5 - abs(frac(M.xy / 1.1) - .5)) * 1.1;
float Joint = max(D.Line(In.x, .037, Step.x), D.Line(In.y, .037, Step.y));
float Check = lerp(abs(fmod(abs(Cell.x + Cell.y), 2)), .5, saturate(max(Step.x, Step.y) * 1.4));
float3 Tile = Paint * (1 - Check * .16 * Tiles) * (1 - Joint * .3 * saturate(Tiles));

// ---- The net: ropes crosswise, 1.5 m apart, over the deep blue below
float2 Across = float2(M.x + M.y, M.x - M.y) * .70711, Off = (.5 - abs(frac(Across / 1.5) - .5)) * 1.5;
float Thick = .09 * Ropes, Px = max(Step.x, Step.y);
float2 Rope = float2(D.Line(Off.x, Thick, Px), D.Line(Off.y, Thick, Px));
float Twist = .9 + .1 * sin((Rope.x > Rope.y ? Across.y : Across.x) * 42) * saturate(1 - Far / 30);
float3 Net = lerp(float3(0, .23, .40), Paint * Twist, max(Rope.x, Rope.y));

float IsNet = 1 - smoothstep(.10, .22, Kind), IsTile = smoothstep(.80, .90, Kind), IsPlank = smoothstep(.44, .56, Kind) * (1 - IsTile);
Rough = lerp(lerp(lerp(.5, .6, IsPlank), .28, IsTile), .75, IsNet);
float3 C = lerp(lerp(lerp(Paint, Wood, IsPlank), Tile, IsTile), Net, IsNet);

// ---- Hills: at high noon the sun hardly shades them, so the side away from it is painted darker and the other one lighter
float Side = clamp((N.y * .77 - N.x * .64) * 3.2, -1, 1), Hill = (IsPlank + (1 - IsPlank) * (1 - IsTile) * (1 - IsNet) * .4) * Slopes;
float Dark = saturate(-Side) + .35 * smoothstep(.12, .34, length(N.xy));
C *= max(1 + (saturate(Side) * float3(.16, .22, .26) - Dark * float3(.34, .43, .48)) * Hill, .1);

// ---- The wedding cake
float2 S = M.xy - Cake.xy;
float W = max(max(Step.x, Step.y), .004), Foot = max((Cake.w - M.z) * 3, D.Box(S, Cake.z, 8)), OnCake = D.In(Foot, W) * Sharp;
float Up = max(abs(ddx(M.z)) + abs(ddy(M.z)), .002), Crumbs = step(.62, Noise.Sample(NoiseSampler, M.xy * .31).r);      // out here, because both compare neighbouring pixels
[branch] if (OnCake > 0)
{
	float3 Icing = D.Lin(float3(255, 244, 224)), I = D.Lin(float3(238, 183, 101));
	float Turn = atan2(S.y, S.x) / 6.2831853, R = length(S);
	I *= 1 - .22 * saturate(1.4 - W * 6) * Crumbs;
	float Low = Half.w;
	for (int i = 0; i < 3; ++i)          // pink cream between two thin white lines, in the middle of every step's side
	{
		float Off = abs(M.z - (Low + Top[i]) * .5 - .1); Low = Top[i];
		I = lerp(lerp(I, Icing, D.In(Off - .88, Up)), D.Lin(float3(255, 127, 159)), D.In(Off - .72, Up));
	}
	const float Drops[3] = { 70, 42, 15 };
	for (int j = 0; j < 3; ++j)          // icing on every step, running down over its edge
	{
		float Edge = D.Box(S, Half[j], 4), A = Turn * Drops[j], Nth_ = floor(A), Pitch = 6.2831853 * R / Drops[j];
		float Long = .5 + 3 * pow(D.Dice(float2(Nth_ + 131, 31 * j + 9)), 1.5) * (j == 2 ? .6 : 1), Fat = Pitch * (.27 + .1 * D.Dice(float2(Nth_ + 203, 31 * j + 3)));
		float Drop = length(float2((frac(A) - .5) * Pitch, max(Edge - Long, 0))) - Fat, Rim = Edge - .55, T = saturate(.5 + (Drop - Rim) / 1.8);
		float E = max(lerp(Drop, Rim, T) - .9 * T * (1 - T), (M.z - Top[j] - .75) * 3), Here = step(Top[j] - 3.2, M.z);
		I *= 1 - .28 * saturate(1 - max(E, 0) / .35) * step(0, E) * step(M.z, Top[j] + .3) * Here;     // its shadow on the sponge
		float On = D.In(E, W) * Here;
		I = lerp(I, Icing, On) * (1 - .1 * saturate(1 + E / .35) * On);
	}
	float Piped = Foot + 1.25 + .32 * abs(sin(Turn * 471.24));                                              // a piped rim round the foot
	I = lerp(I * (1 - .25 * saturate(1 + Piped / .25) * step(Piped, 0)), D.Lin(float3(255, 250, 240)), D.In(-Piped, W));
	// Sprinkles, at most one in every 3 metres, where its middle lies on a level part of the icing
	float2 Q = floor(M.xy / 3), At = (Q + .3 + .4 * float2(D.Dice(Q + float2(411, 300)), D.Dice(Q + float2(477, 500)))) * 3, P = M.xy - At; At -= Cake.xy;
	float Level = max(step(D.Box(At, Half.z, 4), -.1), max(step(D.Box(At, Half.y, 4), -.1) * step(11.5, D.Box(At, Half.z, 4)), step(D.Box(At, Half.x, 4), -.1) * step(12, D.Box(At, Half.y, 4))));
	float2 Way; sincos(D.Dice(Q + float2(405, 250)) * 3.14159, Way.y, Way.x);
	P -= clamp(dot(P, Way), -.55, .55) * Way;
	const float3 Colours[5] = { float3(255, 90, 74), float3(15, 143, 159), float3(255, 197, 46), float3(63, 127, 208), float3(160, 111, 208) };
	float Keep = Level * step(D.Dice(Q + float2(490, 290)), .8) * saturate(.4 / W);
	I *= 1 - .12 * D.In(length(P - .07) - .24, W * 1.5) * Keep;
	I = lerp(I, D.Lin(Colours[min(int(D.Dice(Q + float2(800, 221)) * 5), 4)]), D.In(length(P) - .2, W) * Keep);
	C = lerp(C, pow(max(I, 0), Deep), OnCake); Rough = lerp(Rough, .5, OnCake); IsPlank *= 1 - OnCake;
}

// Every plank lies a hair crooked, so the sun catches some of them, and the ropes are round.
float Close = saturate(25 / max(Far, 1));
Bent.y += (Tone - .5) * .07 * Close * IsPlank * Planks;
float2 Round = (frac(Across / 1.5 + .5) - .5) * 1.5 / max(Thick, .01) * Rope * .5 * Close * IsNet;
Bent.xy += float2(Round.x + Round.y, -(Round.x - Round.y)) * .70711;
Normal = normalize(Bent);
return C;
