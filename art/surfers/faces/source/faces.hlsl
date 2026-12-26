// Custom node "Faces" in M_Crowd. Output: float4 (rgb = colour, a = how much of this point is a new face, soft towards the cheeks).
// Inputs: Base (rgb of the crowd picture), UV (TexCoord 0), Faces (texture object, surfer-faces), Face (per surfer: 0 as always, 1 frozen, 2 screaming, 3 dizzy), Time (seconds)
float2 Dx = ddx(UV) * 4096, Dy = ddy(UV) * 4096;
if (Face < 0.5) return float4(Base, 0);
float2 P = UV * 4096, W, E; float Who, Row = floor(Face + 0.5) - 1;
if (P.x < 2048 && P.y < 2048) { Who = 0; W = (P - float2(528, 384)) / float2(480, 384); E = (P - float2(1024, 768)) / 512; }
else {
  float2 C = floor(P / float2(2048, 1024)); Who = C.x > 0.5 ? C.y + 1 : 5;
  if (C.x < 0.5 && C.y > 2.5) return float4(Base, 0);
  P -= C * float2(2048, 1024); W = (P - float2(352, 256)) / float2(320, 256); E = (P - 768) / 256;
}
float Big = Who < 0.5 ? 1.5 : 1;
if (W.x > 0 && W.x < 1 && W.y > 0 && W.y < 1) {
  float K = saturate(min(min(W.x, 1 - W.x) * 14, W.y * 14));
  float3 New = Texture2DSampleGrad(Faces, FacesSampler, (W + float2(Who, Row)) * float2(320, 256) / float2(2048, 1024), Dx / Big / float2(2048, 1024), Dy / Big / float2(2048, 1024)).rgb;
  float2 Q = W * 2 - 1; Q = Q * Q;
  return float4(lerp(Base, New, K), saturate(2 - 2 * dot(Q, Q)));
}
if (E.x > 0 && E.x < 1 && E.y > 0 && E.y < 1) {
  E = E - 0.5;
  // Dizzy eyes turn in eight steps a second, one turn in all. Turning smoothly, the game's smoothing over several frames blurs the swirl away.
  if (Row > 1.5) { float Turn = floor(Time * 8) * 0.7853982, S = sin(Turn), T = cos(Turn); E = float2(E.x * T - E.y * S, E.x * S + E.y * T); }
  E = clamp(E + 0.5, 0.03, 0.97); float N = Who + Row * 6;
  float2 At = float2(fmod(N, 16), 6 + floor(N / 16)) + E;
  return float4(Texture2DSampleGrad(Faces, FacesSampler, At * 128 / float2(2048, 1024), Dx * 0.5 / Big / float2(2048, 1024), Dy * 0.5 / Big / float2(2048, 1024)).rgb, 1);
}
return float4(Base, 0);
