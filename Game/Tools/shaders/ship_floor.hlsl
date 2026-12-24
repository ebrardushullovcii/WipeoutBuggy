// Road and floor of Abandon Ship: one clear colour for the road, its kerbs, and quiet planks or tiles beside it.
// Every piece of both runs this with the same coordinates. So nothing shows when a far piece is thinned out and the floor underneath comes through.
// ship_floor.py puts the numbers of Tools/races/AbandonShip.json in front: ToRoom, RoadOf, FloorOf, LookOf, Kicks, CutAt, CutLong and the colours.
// Pos: world, cm. Way: metres to the right of the road's middle, and along it. Edge: metres outside the kerb, less than 0 on the road. Pattern: how strong planks and tiles are.
struct FFloor
{
	float Dice(float2 P) { float3 Q = frac(float3(P.xyx) * float3(.1031, .1030, .0973)); Q += dot(Q, Q.yzx + 33.33); return frac((Q.x + Q.y) * Q.z); }
	// How much of a pixel that covers W metres lies inside, X less than 0
	float In(float X, float W) { return saturate(.5 - X / W); }
	// A line H metres to each side of the edge of its cell, Off metres away. Thin ones fade instead of flickering.
	float Line(float Off, float H, float W) { return saturate((H - Off) / W + .5) * saturate(2 * H / W); }
	// Blocks of 2.6 m by turns, and an even mix where they get too small to see
	float Block(float A, float W) { return lerp(saturate((abs(frac(A / 5.2) - .5) - .25) * 5.2 / W + .5), .5, saturate(W / 2.6 - .5)); }
};
FFloor D;
float2 M = Pos.xy * .01; M.y = -M.y;                   // metres, north up, as in Blender
float U = abs(Way.x), A = 1 - Way.y, F = Edge.x;       // the export turns the second one over
float WU = max(fwidth(Way.x), .003), WA = max(fwidth(Way.y), .003), WF = max(fwidth(Edge.x), .003);
float2 WM = max(float2(length(float2(ddx(M.x), ddy(M.x))), length(float2(ddx(M.y), ddy(M.y)))), .003);
int R = 0; float Sill = 99;
[unroll] for (int i = 0; i < 8; ++i) { R += A > ToRoom[i]; Sill = min(Sill, abs(A - ToRoom[i])); }
float4 Look = LookOf[R];                               // width of a plank, size of a tile, roughness, 1 inside the ship

// ---- The floor: planks along the ship, or tiles
float3 Beside = FloorOf[R];
if (Look.x > 0)
{
	float Row = floor(M.y / Look.x), Along = (M.x + D.Dice(float2(Row, Row)) * 60) / 7, Tone = D.Dice(float2(Row + 17, floor(Along) + 5)) - .5;
	float Seam = max(D.Line((.5 - abs(frac(M.y / Look.x) - .5)) * Look.x, .02, WM.y), D.Line((.5 - abs(frac(Along) - .5)) * 7, .02, WM.x));
	Beside *= 1 + (Tone * .13 * saturate(1.5 - WM.y / Look.x) - Seam * .2) * Pattern;
}
else if (Look.y > 0)
{
	float2 Off = (.5 - abs(frac(M / Look.y) - .5)) * Look.y;
	Beside *= 1 + max(D.Line(Off.x, .035, WM.x), D.Line(Off.y, .035, WM.y)) * .16 * Pattern;
}

// ---- The road, with a faint seam every 8 m so you feel how fast you are
float3 C = RoadOf[R] * (1 - .1 * Pattern * D.Line((.5 - abs(frac(A / 8) - .5)) * 8, .05, WA));
float Inside = Look.w;
C = lerp(C, White, D.In(-1.28 - F, WF));
C = lerp(C, lerp(White, Inside > .5 ? Kerb : KerbAshore, D.Block(A, WA)), D.In(-.9 - F, WF));
C = lerp(C, Inside > .5 ? Rim : White, D.In(.1 - F, WF));
C = lerp(C, Beside, D.In(.36 - F, WF));
Rough = lerp(.82, Look.z, D.In(.36 - F, WF));

// ---- A brass strip from room to room
C = lerp(C, Brass, D.Line(Sill, .22, WA) * Inside);

// ---- The shortcuts: teal, with white and golden blocks along both sides. They open where the road's kerb would be
if (R < 5)
{
	[unroll] for (int k = 0; k < 2; ++k)
	{
		float2 To = M - CutAt[k].xy; float L = dot(To, CutAt[k].zw), V = abs(To.x * CutAt[k].w - To.y * CutAt[k].z), Short = min(L, CutLong[k] - L);
		float Wide = 12 - 4 * smoothstep(20, 56, Short), Out = V - Wide, WV = max(WM.x, WM.y), On = D.In(Out, WV) * D.In(-Short, WV) * D.In(-2.2 - F, WF);
		float3 T = CutColour * (1 - .1 * Pattern * D.Line((.5 - abs(frac(L / 8) - .5)) * 8, .05, WV));
		T = lerp(T, lerp(White, Gold, D.Block(L, WV)), D.In(-1.1 - Out, WV) * D.In(.4 - F, WF));
		C = lerp(C, T, On); Rough = lerp(Rough, .7, On);
	}
}
// ---- The wooden kicks before a jump
[unroll] for (int j = 0; j < 4; ++j)
{
	float Left = Kicks[j] - A, On = D.In(-Left - .3, WA) * D.In(Left - 20, WA) * D.In(U - 15, WU);
	float3 T = Wood * (1 - Pattern * .25 * D.Line((.5 - abs(frac(Left / .667) - .5)) * .667, .03, WA));
	C = lerp(C, lerp(T, Rim, D.In(13.5 - U, WU)), On);
}
return C;
