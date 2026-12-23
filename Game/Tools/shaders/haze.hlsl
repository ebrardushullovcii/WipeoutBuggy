// Hot air: rises in two layers that slide past each other, and pushes whatever is behind it sideways. Thin at the ground and gone at the top.
float Up = saturate((Pos.z - Floor) / max(High, 1));
float Band = smoothstep(0, 0.06, Up) * (1 - smoothstep(0.3, 1, Up));
// The lids of the shell don't count. And from close by there's nothing to see, so driving in doesn't show an edge.
float Side = 1 - smoothstep(0.2, 0.5, abs(Normal.z));
float Near = saturate((PixelZ - 700) / 2200);
float Along = dot(Pos.xy, float2(-Normal.y, Normal.x));
float A = sin(Pos.z * 0.045 - T * 5.1 + sin(Along * 0.011 + T * 0.7) * 1.9);
float B = sin(Pos.z * 0.021 - T * 3.3 + Along * 0.017);
// Far away the same shimmer covers less of the screen.
float Size = 0.0035 * saturate(4000 / max(PixelZ, 1));
return float2(A * 0.65 + B * 0.35, B * 0.3) * Size * Band * Side * Near * Strength;
