// The flood in Down the Drain: opaque water that runs along its sheet, with foam as lace and as solid white.
// The same recipe as look/preview.py in art/race-drain.
// Uv: metres to the right, and one minus metres downstream. Cover: how white it is here, 0 to 1, and one minus how fast it drifts to the side, m/s.
// Paint: painted colour in linear light. Speed: m/s. Whites, Ripple: how much foam and how deep the small waves are, 1 is as made.
struct FFlood
{
	// One layer of small waves. Size: metres per tile. It moves by whole tiles in the end, so the numbers stay small however long a race takes.
	float4 At(Texture2D W, SamplerState S, float2 P, float2 Way, float2 Size, float2 From, float T) { return W.Sample(S, P / Size + From - frac(T * Way / Size)); }
};
FFlood D;
float2 P = float2(Uv.x, 1 - Uv.y), Way = float2(1 - Cover.y, Speed);
float Away = PixelZ * .01, Foam = saturate(Cover.x * Whites);
float4 A = D.At(Waves, WavesSampler, P, Way, float2(8, 32), 0, T), B = D.At(Waves, WavesSampler, P, Way * 1.25, float2(4, 16), float2(.5, .4), T);
float4 C = D.At(Waves, WavesSampler, P, Way * .8, float2(16, 64), float2(.3, .1), T), L = D.At(Waves, WavesSampler, P, Way * 1.1, float2(4, 8), float2(.2, .7), T);
float Streak = A.z * .5 + B.z * .35 + C.z * .4, Lace = L.z * .55 + Streak * .75;
float White = smoothstep(.62, .92, Foam * .95 + Lace * .62 * saturate(.4 + Whites * .6));
float2 Slope = (A.xy - .5) * .55 + (B.xy - .5) * .5 + (L.xy - .5) * .35;
Slope *= Ripple * lerp(1, .25, saturate(Away / 220)) * (1 - .55 * White);
Normal = normalize(float3(-Slope, 1));
float3 Color = lerp(Paint * (Streak * .75 + .62), Bright, White);
Glow = Color * .06;
Rough = lerp(lerp(.12, .3, saturate(Away / 300)), .6, White);
return Color;
