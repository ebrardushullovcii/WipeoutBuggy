// The ski valley's snow: drifts in deep snow, ridges on groomed pistes, their coloured edges, rings on the jumps, a little sparkle.
// The same recipe as material() in art/map-ski/look/ground.py.
// Pos, Eye: world, cm. N: vertex normal. Paint: painted colour in linear light. Groomed: the paint's alpha, 1 on a piste. PixelZ: distance, cm.
// Piste: metres left or right of the nearest piste, and metres along it plus 1000 for every piste before it.
// Jumps: how far from the middle of the nearest round jump, 1 at its foot, and metres uphill from a lip, 900 elsewhere.
struct FSnow
{
	float3 Lin(float3 C) { return pow(C / 255, 2.2); }
	// The shared noise has 8 cells per tile. P: in cells.
	float4 At(Texture2D T, SamplerState S, float2 P) { return T.Sample(S, P / 8); }
	// 1 within W of A, soft at the edge.
	float Near(float X, float A, float W, float Soft) { return 1 - smoothstep(W, W + Soft, abs(X - A)); }
};
FSnow D;
float3 M = Pos * .01; M.y = -M.y;                      // metres, north up, as in Blender
float Far = PixelZ * .01;
float U = Piste.x, Along = 1 - Piste.y, Ring = Jumps.x, Lip = 1 - Jumps.y;       // the export turns the second one over
float Mid = D.At(Noise, NoiseSampler, M.xy * .5).r;
float4 FineN = D.At(Noise, NoiseSampler, M.xy * 8), StrokeN = D.At(Noise, NoiseSampler, float2(M.x * .5 + M.y * .28, M.y * .09 - M.x * .05));
float Stroke = StrokeN.r;

// ---- Deep snow has long drifts along the wind, a piste has ridges along the way down. The ridges fade out before they can flicker.
float Deep = (1 - smoothstep(.3, .8, Groomed)) * Drifts, Flat = smoothstep(.75, .95, Groomed);
float Fade = Flat * (1 - smoothstep(14, 48, Far)) * Grooves, Groove = sin(U * 14);
// Blue sky on top of blue paint gets too much, so the paint gives some back.
Paint = lerp(dot(Paint, float3(.3, .59, .11)), Paint, .78 * Blueness);
float3 C = Paint * (.965 + Stroke * .07);
C = lerp(C, D.Lin(float3(183, 205, 238)), smoothstep(.52, .72, Stroke) * saturate(Deep) * .3);
C *= 1 - .05 * (.5 * Flat - Groove * .5 * Fade);

// Which way the ridges lie: how the distance to the piste's middle changes over the ground. A metre per metre, except on the few
// triangles where another piste becomes the nearest one. Those would show thin lines, so nothing is painted there. The same for the lips.
float2 Px = ddx(M.xy), Py = ddy(M.xy);
float Det = Px.x * Py.y - Px.y * Py.x;
Det = abs(Det) > 1e-9 ? 1 / Det : 0;
float2 Across = float2(ddx(U) * Py.y - ddy(U) * Px.y, ddy(U) * Px.x - ddx(U) * Py.x) * Det;
float2 Uphill = float2(ddx(Lip) * Py.y - ddy(Lip) * Px.y, ddy(Lip) * Px.x - ddx(Lip) * Py.x) * Det;
float OnePiste = 1 - smoothstep(1.5, 2, length(Across)), OneLip = 1 - smoothstep(2, 3, length(Uphill));

// ---- The piste's edges in its colour, a little wider far away so they stay visible.
float Wide = .22 + min(Far, 260) * .0016, Which = floor(Along * .001 + .0005);
float3 Own = Which < .5 ? float3(47, 134, 234) : Which < 1.5 ? float3(232, 50, 60) : Which < 2.5 ? float3(43, 48, 64) : float3(242, 176, 31);
C = lerp(C, D.Lin(Own), D.Near(abs(U), 6.85, Wide, .06 + Far * .002) * smoothstep(.32, .4, Mid) * .85 * OnePiste * Marks);

// ---- Rings on round jumps, a line on every lip and bars before it.
float3 Orange = D.Lin(float3(255, 122, 38)), Blue = D.Lin(float3(77, 155, 232));
float Soft = .008 + Far * .0002;
C = lerp(C, Orange, max(D.Near(Ring, .80, .045, Soft), D.Near(Ring, .34, .03, Soft)) * Marks);
C = lerp(C, Blue, D.Near(Ring, .57, .012, Soft) * .8 * Marks);
C = lerp(C, Orange, D.Near(Lip, 1.2, .9, .1) * OneLip * Marks);
C = lerp(C, Blue, smoothstep(.55, .6, smoothstep(.1, .3, sin(Lip * 1.05)) * (1 - smoothstep(14, 15, abs(Lip - 2)))) * smoothstep(2.4, 2.6, Lip) * .75 * OneLip * Marks);

// ---- Small tilts instead of real bumps.
float Close = saturate(18 / max(Far, 1));
float2 Tilt = (FineN.gb - .5) * .16 * Close, S = (StrokeN.gb - .5) * Deep * .55 * (1 - smoothstep(60, 220, Far));
Tilt += float2(.5 * S.x - .05 * S.y, .28 * S.x + .09 * S.y);
Tilt -= Across / max(length(Across), .2) * cos(U * 14) * .24 * Fade * OnePiste;
Normal = normalize(N + float3(Tilt.x, -Tilt.y, 0));

// ---- Crystals that light up as you pass.
float Bright = D.At(Noise, NoiseSampler, M.xy * 21).r * D.At(Noise, NoiseSampler, M.xy * 17 + Eye.xy * .004 + Eye.z * .003).r;
Glint = float3(1, .95, .86) * smoothstep(.40, .46, Bright) * (1 - smoothstep(9, 34, Far)) * Sparkle * .55;
return saturate(C);
