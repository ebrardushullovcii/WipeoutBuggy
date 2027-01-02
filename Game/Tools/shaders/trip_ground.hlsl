// The endless land of the Road Trip: every land has the ground of the map it comes from, and where two meet they mix in ragged patches.
// build_trip.py puts the maps' own recipes where the lines with "recipe" are, so a change to a map's ground reaches the trip too.
// Pos, Eye: world, cm. N: vertex normal. Dye: painted colour in linear light. Own: the paint's alpha, wet ground at a shore, or sand (1) and rock (0) in the desert.
// Piste: metres to the middle of the nearest piste or dirt road, 90 where there is none, and how far inside the corn a place is. Share: how much desert, moon. More: snow, deck. Air: metres inside a swimming pool, and how much airport.
// Belts: m/s. Detail: 0 leaves only the soft paint. Roads: 0 hides the dirt roads. PixelZ: distance, cm.
struct FTrip
{
	// How much of a pixel of W metres lies inside, X less than 0
	float In(float X, float W) { return saturate(.5 - X / W); }
	float Middle(float X, float Strip) { return abs(X - (floor(X / Strip) + .5) * Strip); }
	float4 At(Texture2D T, SamplerState S, float2 P, float F) { return T.Sample(S, P * F / 8); }
};
FTrip Trip;
float2 Q = Pos.xy * .01;
float Away = PixelZ * .01;
float2 Px2 = float2(length(float2(ddx(Q.x), ddy(Q.x))), length(float2(ddx(Q.y), ddy(Q.y))));
Px2 = max(Px2, .004);
float Px1 = max(Px2.x, Px2.y);
float4 Broad = Trip.At(Noise, NoiseSampler, Q, .11), Close4 = Trip.At(Noise, NoiseSampler, Q, 1.3);

// ---- Who has how much of this place. The border is ragged, like sand blown over rock.
float4 Has = float4(Share, More);
float Rest = saturate(1 - dot(Has, 1));
{
	float Rag = (Broad.r - .5) * .9 + (Close4.r - .5) * .5;
	// The strongest one always stays, so no spot is ever without a land, whichever two meet.
	float4 Pull = (Has + Rag * .7 * float4(1, -1, .55, -.35)) * step(.004, Has) - 9 * step(Has, .004);
	float Mine = Rest > .004 ? Rest + Rag * .15 : -9, Top = max(Mine, max(max(Pull.x, Pull.y), max(Pull.z, Pull.w)));
	Has = saturate(1 + (Pull - Top) * 6);
	float Left = saturate(1 + (Mine - Top) * 6), Sum = dot(Has, 1) + Left;
	Has /= Sum; Rest = Left / Sum;
}
// ---- Roads, 13 m wide with a crumbly edge. Two ruts where wheels ran, and a strip between them where they didn't.
float Off = abs(Piste.x), Crumbs = (Close4.r - .5) * 1.5 + (Broad.r - .5) * 1.6;
float OnRoad = (1 - smoothstep(-.5, .5 + Px1, Off - 6.3 + Crumbs)) * saturate(Roads) * step(Off, 20);
float Ruts = (1 - smoothstep(.3, .9 + Px1, abs(Off - 1.9 + (Broad.g - .5) * .5))) * OnRoad;
float Berm = (1 - smoothstep(.2, 2.2 + Px1, abs(Off - 7.1 + Crumbs))) * saturate(Roads) * step(Off, 20);
float Gravel = smoothstep(.56, .68, Trip.At(Noise, NoiseSampler, Q, 5.1).g) * OnRoad * saturate(1.5 - Px1 * 8);
float3 Color = 0, Tilted = 0, Shine = 0;
float Dull = 0;

// ---- Painted ground: beach, meadow, field and airport. The same two layers of noise as M_Painted.
[branch] if (Rest > .001)
{
	float3 Big = pow(abs(N), 4); Big /= dot(Big, 1);
	float3 P1 = Pos * (.72 / 800), P2 = P1 * 16;
	float3 A = Noise.Sample(NoiseSampler, P1.yz).rgb * Big.x + Noise.Sample(NoiseSampler, P1.xz).rgb * Big.y + Noise.Sample(NoiseSampler, P1.xy).rgb * Big.z;
	float3 B = Noise.Sample(NoiseSampler, P2.yz).rgb * Big.x + Noise.Sample(NoiseSampler, P2.xz).rgb * Big.y + Noise.Sample(NoiseSampler, P2.xy).rgb * Big.z;
	float2 Shade = lerp(float2(.55, .71), 1, saturate((float2(A.r, B.r) - .31) / .38));
	float3 C = Dye * (1 + (Broad.r - .5) * .22 * Detail);
	float2 Bend = (B.gb - .5) * .5 * saturate(1800 / PixelZ);
	float R = .64, Mottle = 1;

	// Rows of corn: brown furrows with a clean edge towards the lanes.
	float Corn = min(Piste.y, 24 - max(Trip.Middle(Q.x, 60), Trip.Middle(Q.y, 60))) + (Close4.r - .5) * 1.4;
	[branch] if (Corn > -1)
	{
		float On = Trip.In(-Corn, max(Px1, .25)) * Detail, Row = Q.y * 6.2832 / 1.25 + (Broad.r - .5) * 1.5, Fade = saturate(1.6 - Px1 * 3);
		float3 Soil = lerp(float3(.19, .075, .025), float3(.33, .14, .046), saturate(.5 + .5 * sin(Row) * Fade + (Close4.r - .5) * .5));
		C = lerp(C, Soil, On);
		Bend.y += cos(Row) * -.28 * Fade * On;
	}
	// The airport: belts that run, and runways with worn paint.
	[branch] if (Air.y > .4)
	{
		float On = smoothstep(.45, .55, Air.y) * Detail, Side = Trip.Middle(Q.y, 96), Way = Trip.Middle(Q.x, 288);
		bool bBack = fmod(abs(floor(Q.y / 96)), 2) > .5;
		float Run = (bBack ? Q.x : -Q.x) + T * Belts;                                 // the belt's own metres
		float OnWay = Trip.In(Way - 16.5, Px2.x) * On, OnBelt = Trip.In(Side - 9, Px2.y) * On;
		// Taxiways, where other lands have roads: lilac tar, a dashed line in the middle and two along each edge.
		[branch] if (Off < 11)
		{
			float W = max(Px1, .02), Lane = Trip.In(Off - 7.2, W) * On * saturate(Roads), Edge2 = smoothstep(9.4, 7, Off) * On * saturate(Roads);
			float3 Tar2 = lerp(float3(.088, .066, .112), float3(.27, .205, .29), saturate(A.r * .7 + B.r * .5 + (Broad.g - .5) * .8 - .1));
			// The dashes need metres along the road. It mostly runs along Y, and where it turns they only get longer.
			float Dash2 = Trip.In(abs(frac(Q.y / 11) - .5) * 11 - 2.6, W);
			float Lines2 = max(Trip.In(Off - .17, W) * Dash2, max(Trip.In(abs(Off - 6.3) - .15, W), Trip.In(abs(Off - 5.75) - .09, W) * Trip.In(abs(frac(Q.y / 9) - .5) * 9 - 3.6, W)));
			Tar2 = lerp(Tar2, float3(.85, .53, .12), Lines2 * (.75 + .25 * B.g));
			C = lerp(C, float3(.17, .10, .07), Edge2 * (1 - Lane) * .7);
			C = lerp(C, Tar2, Lane); R = lerp(R, .8, Lane); Mottle *= 1 - Lane * .7;
		}
		[branch] if (OnWay > 0)
		{
			float Worn = smoothstep(.36, .5, A.r * .6 + B.r * .4), Skid = smoothstep(.55, .75, Noise.Sample(NoiseSampler, float2(Q.x * .9, Q.y * .035) / 8).r) * Trip.In(abs(Way - 6) - 3.4, 2);
			float3 Tar = float3(.082, .088, .108) * (.8 + .4 * B.r) * (1 - .55 * Skid);
			float Dash = min(Trip.In(Way - .55, Px2.x), Trip.In(abs(frac(Q.y / 24) - .5) * 24 - 6.5, Px2.y)), Edge = Trip.In(abs(Way - 14.6) - .4, Px2.x);
			float Keys = min(Trip.In(abs(frac(Q.y / 192) - .5) * 192 - 7, Px2.y), min(Trip.In(abs(frac(Way / 2.6) - .5) * 2.6 - .75, Px2.x), Trip.In(abs(Way - 7.8) - 5.2, Px2.x)));
			Tar = lerp(Tar, float3(.86, .86, .82), max(max(Dash, Edge), Keys) * (.55 + .45 * Worn) * (1 - .6 * Skid));
			C = lerp(C, Tar, OnWay); R = lerp(R, .8, OnWay); Mottle *= 1 - OnWay;
		}
		[branch] if (OnBelt > 0)
		{
			float Wr = max(Px2.x + Px2.y, .01), Slat = abs(frac(Run / .6) - .5) * .6, Thin = saturate(1.5 - Wr * 5);
			float Arrow = frac((Run - Side * .9) / 7.5) * 7.5;
			float3 Rubber = float3(.030, .033, .043) * (1.15 - .3 * B.r);
			Rubber = lerp(Rubber, float3(.95, .56, .035), min(Trip.In(abs(Arrow - 3.75) - 1.1, Wr), Trip.In(Side - 5.6, Px2.y)) * .5);   // quieter than the map's, so warnings and surfers stand out on it
			Rubber *= 1 - .6 * Trip.In(Slat - .035, .03) * Thin;
			float Rail = Trip.In(7 - Side, Px2.y), Lip = Trip.In(abs(Side - 7.05) - .14, Px2.y) + Trip.In(abs(Side - 8.86) - .14, Px2.y);
			float Stripe = Trip.In(abs(frac((Q.x + Side) / 3) - .5) * 3 - .75, Px1);
			float3 Metal = lerp(float3(.46, .25, .05), float3(.06, .065, .08), Stripe);
			Metal = lerp(Metal, float3(.62, .66, .70), saturate(Lip));
			C = lerp(C, lerp(Rubber, Metal, Rail), OnBelt); R = lerp(R, lerp(.55, .34, Rail), OnBelt); Mottle *= 1 - OnBelt;
			Bend = lerp(Bend, 0, OnBelt * .8);
		}
	}
	// The road. The sea washes it away, and it ends where the airport or the corn begins.
	{
		float On = (1 - smoothstep(.25, .6, Own)) * (1 - smoothstep(.2, .5, Air.y)) * (1 - Trip.In(-Corn, 1));
		// Every land its own earth: red on the beach, brown between the fields, pale sand under the dam. Broad light and dark patches, like on the maps.
		float Pale = saturate((Air.x + 20) * .1), Patch = saturate(Broad.g * 1.9 - .45), Half = saturate(Pale * 2), Rest2 = saturate(Pale * 2 - 1);
		float3 Dark = lerp(lerp(float3(.38, .080, .016), float3(.085, .018, .011), Half), float3(.42, .215, .050), Rest2), Light = lerp(lerp(float3(.70, .285, .065), float3(.215, .055, .026), Half), float3(.86, .53, .165), Rest2);
		float3 Dirt = lerp(Dark, Light, saturate(Patch + (Close4.g - .5) * .5));
		Dirt = lerp(Dirt, Dark * .8, Ruts * .42);
		Dirt = lerp(Dirt, Light * 1.15, Gravel * .5);
		C = lerp(C, Dirt, OnRoad * On * .94);
		C = lerp(C, lerp(Dark, C * .6, .35), Berm * On * (1 - OnRoad) * .85);
		R = lerp(R, .86, OnRoad * On);
		Bend *= 1 + OnRoad * On;
	}
	C *= lerp(1, Shade.x * Shade.y, Mottle);
	float Damp = saturate(Own) * (1 - smoothstep(.4, .6, Air.y));
	C *= lerp(1, .55, Damp); R = lerp(R, .24, Damp * Damp);
	Color += C * Rest; Dull += R * Rest; Tilted += normalize(N + float3(Bend, 0)) * Rest;
}
[branch] if (Has.x > .001)
{
	float3 Paint = Dye, Look = 0, Normal = N; float Sandy = Own, Ripples = Detail * .3, Cracks = Detail * .5, Layers = Detail * .4; // calmer than the map it comes from: here a crowd of hundreds has to stand out
	//recipe desert_ground.hlsl
	// The stripes of blown sand stay, but as a hint: red and cream side by side hid the crowd.
	Look = lerp(Look, lerp(float3(.66, .15, .05), float3(.91, .52, .22), smoothstep(.3, .7, Sandy)), (1 - smoothstep(.05, .115, 1 - N.z)) * .3);
	// The road: packed orange earth with a yellow glow along its edges, and sand that blew across it.
	{
		float Glow = smoothstep(4, 6.4, Off + Crumbs * .6), Blown = smoothstep(.56, .70, Trip.At(Noise, NoiseSampler, float2(Q.x * .25 + Q.y * .1, Q.y), .55).r);
		float3 Earth = lerp(float3(.66, .24, .040), float3(.82, .40, .075), saturate(Close4.g * 1.5 - .25));
		Earth = lerp(Earth, float3(.55, .20, .045), Ruts * .4);
		Earth = lerp(Earth, float3(.93, .62, .17), Glow);
		Earth = lerp(Earth, float3(.93, .70, .40), max(Blown * .5, Gravel * .5));
		Look = lerp(Look, Earth, OnRoad * .9);
	}
	Color += Look * Has.x; Dull += .86 * Has.x; Tilted += Normal * Has.x;
}
[branch] if (Has.y > .001)
{
	float3 Warm = Dye * lerp(1, float3(1, .58, .22), (1 - smoothstep(6.5, 17, Off + (Broad.r - .5) * 9)) * .8 * saturate(Roads));   // burnt orange towards the road, like on the map
	float3 Paint = lerp(Warm, float3(.80, .70, .46) * (.9 + .2 * Broad.g), (1 - smoothstep(4.6, 5.6, Off)) * saturate(Roads)), Look = 0, Normal = N; float Holey = smoothstep(.95, .985, N.z) * smoothstep(7, 9, Off), Bump = .42, Sharp = Detail;
	const float2 Lines = float2(Roads > .5 ? Off : 1000, -999), Spots = float2(1000, -999), Ramp = 1e6;   // pale dust with two tracks, the map's own road
	const float4 EyeA = float4(1e6, 1e6, 1, 0), EyeB = EyeA, Grin = EyeA, ToothA = EyeA, ToothB = EyeA, ToothC = EyeA;
	//recipe moon_ground.hlsl
	Look *= 1 - Berm * (1 - OnRoad) * .3 * step(6.5, Off);
	Color += Look * Has.y; Dull += .62 * Has.y; Tilted += Normal * Has.y;
}
[branch] if (Has.z > .001)
{
	float3 Paint = Dye * float3(.70, .75, .88), Look = 0, Normal = N, Glint = 0; float2 Run = Q / 430 + .5 + (Broad.ra - .5) * .004, Turn = abs(frac(Run) - .5);
	// Blue, red, black and yellow runs. The line stops for a few metres where one becomes the other.
	float Hue = floor(frac(sin(dot(floor(Run), float2(12.9898, 78.233))) * 4375.85) * 4);
	float2 Slope = float2(Piste.x, 1 - Hue * 1000), Jumps = float2(9, -899);
	float Groomed = 1 - smoothstep(6.3, 7.3, abs(Piste.x)), Grooves = Detail, Drifts = Detail, Marks = Detail * step(max(Turn.x, Turn.y), .497), Sparkle = Detail, Blueness = 1;
	//recipe ski_ground.hlsl
	Color += Look * Has.z; Dull += .72 * Has.z; Tilted += Normal * Has.z; Shine += Glint * Has.z;
}
[branch] if (Has.w > .001)
{
	float3 Paint = Dye * lerp(float3(.52, .40, .27), float3(.80, .66, .50), Broad.g), Look = 0, Normal = N; float Rough = .6, Planks = Detail, Tiles = Detail, Ropes = 1, Slopes = Detail, Sharp = 0, Deep = 1, Kind = .667;
	const float4 Cake = float4(1e6, 1e6, 1, 0), Half = 1, Top = 0;
	// The red running track is the road here. A dark band runs along both edges, and the pools have tiles all round.
	float OnTrack = Trip.In(Off - 6.5, Px1) * Detail * saturate(Roads), Rim = Trip.In(abs(Off - 7.1) - .6, Px1) * Detail * saturate(Roads);
	Paint = lerp(Paint, float3(.56, .038, .024) * (.86 + .30 * Broad.g), OnTrack);
	Paint = lerp(Paint, float3(.060, .016, .018), Rim);
	if (max(OnTrack, Rim) > .5) Kind = .333;
	// Deck games, painted on the planks: a giant chess board, shuffleboard, a lifebuoy and a striped place to lie in the sun. One in most squares of 56 m.
	{
		float2 Cell = floor(Q / 56), Dice = frac(sin(float2(dot(Cell, float2(12.9898, 78.233)), dot(Cell, float2(39.346, 11.135)))) * 4375.85), Mid = (Cell + .5) * 56 + (Dice - .5) * 18, D = Q - Mid;
		float Pick = frac(Dice.x * 7.13 + Dice.y * 3.7) * 5, Worn = (.84 + .16 * Close4.g) * Detail * smoothstep(8, 9, Off);
		if (Dice.y > .5) D = float2(-D.y, D.x);
		float2 Far = abs(D); float W = Px1;
		[branch] if (Worn > 0 && max(Far.x, Far.y) < 20)
		{
			if (Pick < 1.2)
			{
				float2 S = abs(frac(D / 6) - .5) * 6 - 1.5; float A = Trip.In(S.x, W), B = Trip.In(S.y, W);
				float3 Board = lerp(float3(.88, .80, .62), float3(.025, .17, .22), A * B + (1 - A) * (1 - B));
				Paint = lerp(Paint, lerp(float3(.62, .06, .035), Board, Trip.In(max(Far.x, Far.y) - 12, W)), Trip.In(max(Far.x, Far.y) - 13, W) * Worn);
			}
			else if (Pick < 2.4)
			{
				float2 L = float2(abs(Far.x - 3.4), Far.y); float End = 15 - L.y, Tri = L.x - (End - 1.2) * .32;
				float Lines = max(Trip.In(1.35 - abs(L.x - 1.35) - 1.23, W) * Trip.In(1.2 - End, W), max(Trip.In(abs(Tri) - .12, W), Trip.In(abs(frac(End / 2.4) - .5) * 2.4 - .1, W) * Trip.In(Tri, W)) * Trip.In(End - 9, W) * Trip.In(1.2 - End, W));
				float3 Court = lerp(float3(.03, .25, .20), float3(.90, .86, .74), saturate(Lines));
				Paint = lerp(Paint, Court, Trip.In(L.x - 2.7, W) * Trip.In(L.y - 15, W) * Worn);
			}
			else if (Pick < 3.4)
			{
				float R1 = length(D), Seg = Trip.In((abs(frac(atan2(D.y, D.x) / 1.5708 + .5) - .5) - .16) * max(R1, 1) * 1.5708, W);
				float3 Buoy = lerp(float3(.90, .86, .76), float3(.70, .055, .03), Seg);
				Buoy = lerp(Buoy, float3(.02, .09, .24), max(Trip.In(R1 - 7, W), Trip.In(abs(R1 - 13.2) - .35, W)));
				Buoy = lerp(Buoy, float3(.92, .62, .12), Trip.In(abs(R1 - 4.6) - .5, W));
				Paint = lerp(Paint, Buoy, Trip.In(R1 - 13.5, W) * Worn);
			}
			else if (Pick < 4.2)
			{
				float Band = Trip.In(abs(frac(D.x / 4) - .5) * 4 - 1, W);
				float3 Rug = lerp(float3(.90, .86, .76), Dice.x > .5 ? float3(.02, .34, .42) : float3(.80, .24, .06), Band);
				Paint = lerp(Paint, Rug, Trip.In(Far.x - 14, W) * Trip.In(Far.y - 8, W) * Worn);
			}
		}
	}
	float Round = Trip.In(-Air.x - 6, Px1) * Detail, Basin = Trip.In(-Air.x, Px1) * Detail, Edge = Trip.In(abs(Air.x + .6) - .6, Px1) * Detail;
	Paint = lerp(Paint, float3(.80, .86, .84), Round);
	Paint = lerp(Paint, float3(.03, .42, .56), Basin);
	Paint = lerp(Paint, float3(.02, .16, .40), Edge);
	if (Round > .5) Kind = 1;
	//recipe deck_ground.hlsl
	Color += Look * Has.w; Dull += Rough * Has.w; Tilted += Normal * Has.w;
}
Normal = normalize(Tilted + float3(0, 0, .001));
Rough = Dull;
Glint = Shine;
return Color;
