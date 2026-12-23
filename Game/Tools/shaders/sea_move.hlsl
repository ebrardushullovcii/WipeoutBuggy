float2 P = Pos.xy * .01;
float4 F = Sea.Floor(Floor, FloorSampler, Box, P);
float Away = length(Pos.xy - Eye.xy) * .01;
float H = Sea.Swell(P, T).x * Tall * Sea.Calm(F) * (1 - smoothstep(90, 280, Away));
float N = sin(P.x * .071 + 1.3) * .16 + sin(P.y * .093) * .16;
float Ph = Sea.Beach(F, T, N);
// The crest lifts quickly at its front and falls away slowly behind.
H += Sea.Near(F) * .085 * lerp(1, Tall, .6) * (smoothstep(0, .10, Ph) * smoothstep(.62, .10, Ph) * 1.6 - .42);
float2 R = (P - Wake.xy) * Wake.z;
if (all(R > .02) && all(R < .98)) H += clamp(Ripples.SampleLevel(RipplesSampler, R, 0).x, -.25 * saturate(-F.x), .3); // never pushes the shallows dry
return float3(0, 0, (H - Sea.Hollow(Hole, P)) * 100 * Open);
