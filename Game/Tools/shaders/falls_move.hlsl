float Y = sqrt(max(Uv.y, 0) + .35) * 1.55 - T * 1.75;
float H = Waves.SampleLevel(WavesSampler, float2(Uv.x / 6.5, Y * .11 + .2 * Back), 0).z + .5 * Waves.SampleLevel(WavesSampler, float2(Uv.x / 3.6, Y * .23), 0).x;
return Face * ((H - .5) * 42 * saturate(Uv.y * .5));
