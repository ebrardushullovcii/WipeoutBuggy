// The cruise ship's ground: planks, tiles and a rope net. Worked out from the place and the paint, so a road or a pool can move and the look follows.
// The same recipe as art/map-ship/source/deck_material.py.
// Pos: world, cm. N: vertex normal. Paint: painted colour in linear light. Kind: the paint's alpha, 0 rope net, 1/3 enamel, 2/3 planks, 1 tiles. PixelZ: distance, cm.
struct FDeck
{
	float Dice(float2 P) { float3 Q = frac(float3(P.xyx) * float3(.1031, .1030, .0973)); Q += dot(Q, Q.yzx + 33.33); return frac((Q.x + Q.y) * Q.z); }
	// A line this many metres from the middle of its cell, W to each side. S: metres a pixel covers, so that thin lines fade instead of flickering.
	float Line(float Dist, float W, float S) { S = max(S, .003); return saturate((W - Dist) / S + .5) * saturate(2 * W / S); }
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
float Grain = Noise.Sample(NoiseSampler, float2(M.x * .7, M.y * 9 + Tone * 40) / 8).r;
float Wide = 1 - smoothstep(60, 260, Far) * .55;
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
// Every plank lies a hair crooked, so the sun catches some of them, and the ropes are round.
float Close = saturate(25 / max(Far, 1));
Bent.y += (Tone - .5) * .07 * Close * IsPlank * Planks;
float2 Round = (frac(Across / 1.5 + .5) - .5) * 1.5 / max(Thick, .01) * Rope * .5 * Close * IsNet;
Bent.xy += float2(Round.x + Round.y, -(Round.x - Round.y)) * .70711;
Normal = normalize(Bent);
return lerp(lerp(lerp(Paint, Wood, IsPlank), Tile, IsTile), Net, IsNet);
