// Rocks, wood, enamel and soil: the painted colour, mottled by one noise picture. Looks at the picture once per size instead of once per axis.
// Which of the three axes it looks along is drawn by lot, more often the ones the surface faces. The picture's smoothing blends that into the same soft change.
float3 W = pow(abs(N), 4); W /= dot(W, 1);
float Lot = frac(52.9829189 * frac(dot(Parameters.SvPosition.xy + 5.588238 * (View.StateFrameIndexMod8), float2(.06711056, .00583715))));
float3 P = Pos * (Freq / 800);
float2 At = Lot < W.x ? P.yz : Lot < W.x + W.y ? P.xz : P.xy;
// How fast the picture passes comes from the whole position, so neighbours that drew different axes don't fool it.
float3 Dx = DDX(P), Dy = DDY(P);
float2 Ax = Lot < W.x ? Dx.yz : Lot < W.x + W.y ? Dx.xz : Dx.xy, Ay = Lot < W.x ? Dy.yz : Lot < W.x + W.y ? Dy.xz : Dy.xy;
float3 A = Noise.SampleGrad(NoiseSampler, At, Ax, Ay).rgb, B = .5;
// The fine noise is smaller than a pixel from about 50 m on. There it only is its own average.
float Fine = saturate((6000 - Depth) / 2000);
BRANCH if (Fine > 0) B = lerp(.5, Noise.SampleGrad(NoiseSampler, At * 16, Ax * 16, Ay * 16).rgb, Fine);
float2 Ramp = saturate((float2(A.r, B.r) - .31) / .38);
float3 Col = Dye * lerp(1, lerp(.55, 1, Ramp.x) * lerp(.71, 1, Ramp.y), Mottle);
Tilt = normalize(N + float3(B.gb - .5, 0) * Bump * saturate(1800 / Depth));
// Whatever stands in the sea is dark and shiny up to where the waves reach.
float Wet = saturate((WetHeight + A.r * WetHeight - High) / 45) * saturate(WetHeight);
Shine = lerp(Rough, .22, Wet);
return Col * lerp(1, .42, Wet);
