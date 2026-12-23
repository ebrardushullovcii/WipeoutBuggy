// Uv: metres across and down. Part: 0 to 1 across and down. Everything speeds up as it falls, like real water.
float Down = sqrt(max(Uv.y, 0) + .35);
float Y = Down * 1.55 - T * 1.75;
float4 A = Waves.Sample(WavesSampler, float2(Uv.x / 3.6 + .13 * Back, Y * .23));
float4 B = Waves.Sample(WavesSampler, float2(Uv.x / 1.7 + .5, Y * .31 + .4));
float4 C = Waves.Sample(WavesSampler, float2(Uv.x / 6.5, Y * .11 + .2 * Back));
float Streak = A.z * .55 + B.z * .40 + C.y * .35;
float Lip = smoothstep(.10, 0, Part.y), Foot = smoothstep(.62, 1, Part.y);
float White = smoothstep(.42, .86, Streak + Foot * .55 + Lip * .22 - Back * .22);
float3 Color = lerp(float3(.015, .22, .50), float3(.10, .60, .84), saturate(Streak * 1.15));
Color = lerp(Color, float3(.86, .97, 1), White);
float Side = min(Part.x, 1 - Part.x) * Width;
Mask = lerp(saturate(.15 + Streak * .9 + Foot * .5 + Lip) , 1, Back) * smoothstep(0, .55 + .9 * C.x, Side + B.x * .5 - .22);
Mask = Mask - .33 * (1 - Back);
Normal = normalize(float3((A.x - .5) * 1.5 + (B.x - .5) * 1.1, (A.y - .5) * .35, 1));
Rough = lerp(.12, .55, White);
Glow = Color * (.10 + .10 * White);
return Color;
