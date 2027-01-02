float2 P = Pos.xy * .01;
float4 F = Sea.Floor(Floor, FloorSampler, Box, P);
F = lerp(float4(-.5, 3, Stream.xy), F, Open);
float Away = PixelZ * .01;
float Flow = length(F.zw);

// Depth from the pre-baked Floor map (metres -> cm straight down), with no SceneDepth read.
float Thick = max(-F.x, 0) * 100;

// ---- Small waves, carried by the current. Two copies fade in and out so the pull never shows a jump.
float2 Drift = F.zw + float2(.10, .06);
float A0 = frac(T * .34), A1 = frac(T * .34 + .5), Mix01 = abs(A0 * 2 - 1);
float2 D0 = Drift * (A0 - .5) / .34, D1 = Drift * (A1 - .5) / .34 + .37;
float4 S0 = Waves.Sample(WavesSampler, (P - D0) / 4.6), S1 = Waves.Sample(WavesSampler, (P - D1) / 4.6);
float4 Body = lerp(S0, S1, Mix01);
float4 Big = Waves.Sample(WavesSampler, P / 23 + float2(T * .012, -T * .009));
float4 Fine = Waves.Sample(WavesSampler, P.yx / 1.45 + float2(-T * .09, T * .07));
float Calm = Sea.Calm(F);
float3 Swell = Sea.Swell(P, T);
float2 Slope = (Body.xy - .5) * (.30 + .30 * saturate(Flow)) + (Big.xy - .5) * .30 * (.4 + .6 * Calm) + (Fine.xy - .5) * .16 * saturate(1.2 - Away / 45);
Slope *= lerp(1, .45, saturate(Away / 260));
Slope += Swell.yz * Tall * Calm * (1 - smoothstep(120, 420, Away)) * Open;

// ---- Foam: how much there is here, 0 to 1. The bubble web turns that into lace first and solid white later.
float Low = Big.z * .6 + Waves.Sample(WavesSampler, P / 41 + .3).z * .7;
float Edge = saturate(1 - Thick / (7 + 9 * Low + 2.5 * sin(T * 1.1 + P.x * .4 + P.y * .3)));
float Rim = 1;
[branch] if (Soft > 0 && Thick < 150 * Soft)
{
	Rim = smoothstep(.25, 1, Thick / (Soft * (3 + 58 * saturate(Body.z * .55 + Fine.z * .45) * (.35 + Low))));
	Edge = max(Edge, saturate(1 - Thick / (Soft * (45 + 75 * Low))) * .72);
}
float Foam = Edge * .95;

float N = sin(P.x * .071 + 1.3) * .16 + sin(P.y * .093) * .16;
float Ph = Sea.Beach(F, T, N), Near = Sea.Near(F) * Open;
float Crest = smoothstep(0, .035, Ph) * pow(saturate(1 - Ph / .46), 1.5);
Foam = max(Foam, Crest * Near * smoothstep(-1.5, 1, F.y) * (.52 + .5 * smoothstep(.25, .7, Low)));

// Current: streaks where it runs fast, and lace along its banks
Foam = max(Foam, saturate(Flow * .19) * smoothstep(.50, .86, Low + Body.x * .25));
Foam = max(Foam, saturate(Flow) * saturate(1 - F.y / 1.6) * .5);
// Around rocks, posts and piers, where the shore map knows them
Foam = max(Foam, saturate(1 - abs(F.y) / .9) * .45 * Open);
// Where rock or a hull stands straight in deep water it churns more, so nothing seems to float
float Collar = 3.2 + 2.6 * Low + .9 * sin(T * .9 + P.x * .21 + P.y * .17);
Foam = max(Foam, smoothstep(.3, 1.2, -F.x) * saturate(1.25 - F.y / Collar) * .95 * Open);
// White horses on the taller swell out at sea
float Top = Swell.x * Tall;
Foam = max(Foam, smoothstep(.14, .30, Top) * Calm * smoothstep(.55, .9, Low) * .5 * Open);

// Where the whirl of the Plughole dips under the lake
Foam = max(Foam, smoothstep(6, 0, abs(length(P - Hole.xy) - Hole.z * 2.6)) * (.35 + .5 * Low) * step(.1, Hole.z));

float2 R = (P - Wake.xy) * Wake.z;
float2 Frame = smoothstep(.0, .06, R) * smoothstep(1, .94, R);
float4 Rip = Ripples.SampleLevel(RipplesSampler, saturate(R), 0) * (Frame.x * Frame.y * Open);
Slope += clamp(Rip.zw, -.9, .9);
Foam = max(Foam, saturate(Rip.y));

float Web = lerp(S0.z, S1.z, Mix01) * .62 + Fine.z * .38;
Web = lerp(Web, .42, saturate(Away / 150 - .35));
float White = saturate((Foam * 1.45 + Web * .95 - 1.02) * 3.6) * saturate(Foam * 9) * Rim;
// Under the bubbles the water is milky
float Milk = saturate(Foam * 1.1) * Rim;

float3 Up = normalize(float3(-Slope, 1));
Normal = normalize(lerp(Up, float3(-Slope * .35, 1), White));

// ---- Depth-dependent water color from FloorMap (analytical Beer-Lambert scattering, no SingleLayerWater / SceneColor / SceneDepth copy)
float Far = smoothstep(55, 170, F.y) * Open;
float Deep = saturate(max(Thick / 420, Far));
float3 In = lerp(float3(.00002, .00150, .00150), float3(.00001, .00062, .00215), Deep) * Look.x;
float3 Out = lerp(float3(.0062, .00060, .00055), float3(.0095, .0021, .0006), Deep) * Look.y;
float More = 1 + 7 * Far;
In *= 1 + 1.3 * saturate(Flow);
Scatter = In * More * Murk + float3(.0022, .0030, .0031) * Milk;
Absorb = Out * More * Murk;
float3 Extinct = max(Absorb + Scatter, 1e-5);
float Path = Thick / max(ToEye.z, .25);
float3 Trans = exp(-Extinct * Path);
float3 TransDown = exp(-Extinct * Thick);

// ---- Webs of light on the shallow sand
float CausticFade = saturate(Thick / 14) * exp(-Thick / 260) * saturate(1.3 - Away / 70);
Behind = 1;
[branch] if (CausticFade > 0.005)
{
	float2 Ground = P + (Pos.xy - Eye.xy) * .01 * (Thick / max(Eye.z - Pos.z, 1));
	float Light = min(Waves.Sample(WavesSampler, Ground / 5.3 + float2(T * .021, T * .017)).w, Waves.Sample(WavesSampler, Ground / 4.1 + float2(-T * .019, T * .023) + .4).w);
	Behind = 1 + (Light * 2.3 - .16) * CausticFade;
}

// Match UE SingleLayerWaterShading.ush: bed attenuates both down and up (Trans * TransDown),
// and isotropic in-scatter (1/4pi) maps to DefaultLit Lambert (NoL/pi) with ~0.35 scale.
float3 Bed = float3(.52, .45, .31);
float BehindScale = lerp(1, Behind, saturate(Path * .02));
float3 WaterCol = Bed * BehindScale * Trans * TransDown + (Scatter / Extinct) * (1 - Trans) * .35;
float3 BaseCol = lerp(WaterCol, float3(.90, .965, 1.0), White * .96);

// ---- Glints: a road of sparks towards the sun
float3 Bounce = reflect(-ToEye, Up);
float Road = pow(saturate(dot(normalize(Bounce * float3(1, 1, .75)), Sun)), 7);
float Spark = 0;
[branch] if (Road * (1 - White) * Look.z > 0.002)
{
	Spark = smoothstep(.80, .97, Waves.Sample(WavesSampler, P / 2.3 + float2(T * .11, -T * .05)).x * .55 + Waves.Sample(WavesSampler, P / 1.9 - float2(T * .08, T * .10)).y * .62);
}
float3 Sky = lerp(float3(.20, .47, .92), float3(.03, .18, .66), sqrt(saturate(Bounce.z)));
float Rimlight = pow(1 - saturate(dot(ToEye, Up)), 5);
Glow = Sun1 * (Spark * Road * (1 - White) * Look.z) + Sky * (Rimlight * .34 * (1 - .75 * saturate(Flow)) * (1 - White) * Look.w) + White * .10;

Rough = lerp(.10 + .10 * saturate(Away / 200), .75, White);
Cover = 0;
return BaseCol;
