// One material for all picture strips, wet and dry. The sheet holds no colors, only masks, so read it as linear (sRGB off).
//   T.r  light: 0 in the shade, 1 lit
//   T.g  0 the main color, 1 the bright color: foam, highlights, the hot middle of a flame
//   T.b  wet strips: how thick it is there. Dry strips: glow, light that is only added
//   T.a  shape
// From the instance: Main (color), Glow, Solid (0 to 1, fades it out). From the material instance: Shade, Bright, Clear.
//   Clear  0 for a solid look, up to 1 if thin parts should be see-through (wet strips)
//   Glow   0 for wet strips, above 0 adds T.b as light (dry strips)
// Blend mode AlphaComposite, unlit: xyz is Emissive Color (already times opacity), w is Opacity.
float Light = saturate(T.r * 1.15);
float3 Body = Main * lerp(Shade, 1, Light);
float3 Top = lerp(lerp(Main, Bright, 0.55) * 0.82, Bright, Light);
float Near = saturate((PixelZ - 250) / 350);   // fades out right in front of the camera, like M_Puff
float A = T.a * (1 - Clear * (1 - T.b)) * Solid * Near;
return float4(lerp(Body, Top, T.g) * A + Main * T.b * Glow * Solid * Near, A);
