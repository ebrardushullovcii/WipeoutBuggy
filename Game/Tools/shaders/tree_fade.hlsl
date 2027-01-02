// Soft sightline dissolve for trees, big plants and flags between camera and car, plus near-lens safety fade.
// Wired through ShadowReplace in the material so shadows stay completely solid and calm.
// Inputs:
//   Pos      (float3): TruncateLWC(WorldPosition, excluding shader offsets so wind sway stays calm)
//   Eye      (float4): MPC_TreeFade.Eye  (xyz = camera world pos in cm)
//   Car      (float4): MPC_TreeFade.Car  (xyz = car center world pos in cm, w = front margin before car in cm)
//   Fade     (float4): MPC_TreeFade.Fade (x = strength 0..1, y = corridor radius in cm, z = near start cm, w = near width cm)
//   PixDepth (float) : PixelDepth in cm
if (PixDepth > 4500.0) return 1.0;

float Strength = saturate(Fade.x);
if (Strength <= 0.001) return 1.0;

// 1. Near-lens safety dissolve: short taper going all the way to 0 (gone) so trunks/leaves near the glass never linger as a dot grid.
float NearAlpha = Fade.w > 1.0 ? smoothstep(0.0, 1.0, saturate((PixDepth - Fade.z) / Fade.w)) : 1.0;
float NearVis = lerp(1.0, NearAlpha, saturate(Strength * 2.0));

// 2. Soft capsule/cone corridor from Eye to just in front of Car. Nothing beside or behind the car fades.
float SightVis = 1.0;
if (Fade.y > 1.0)
{
	float3 AB = Car.xyz - Eye.xyz;
	float Len = length(AB);
	if (Len > 120.0)
	{
		float3 Dir = AB / Len;
		float3 AP = Pos - Eye.xyz;
		float Along = dot(AP, Dir);
		float EndAt = max(Len - max(Car.w, 60.0), 120.0);
		if (Along > -50.0 && Along < EndAt)
		{
			// Slightly narrower near the lens so trees at the sides of the screen stay solid.
			float T = saturate(Along / max(EndAt, 1.0));
			float ROut = Fade.y * lerp(0.75, 1.0, T);
			float RIn = ROut * 0.48;
			float3 Perp = AP - Dir * max(Along, 0.0);
			float Dist = length(Perp);
			float Radial = smoothstep(RIn, ROut, Dist);
			// Smoothly stop fading before reaching the car so trees beside or behind it stay solid.
			float BackFeather = min(140.0, EndAt * 0.35);
			float NearCar = smoothstep(EndAt - BackFeather, EndAt, Along);
			SightVis = lerp(1.0 - Strength, 1.0, max(Radial, NearCar));
		}
	}
}

float Vis = min(NearVis, SightVis);
if (Vis >= 0.999) return 1.0;
if (Vis <= 0.001) return 0.0;

// Static 4x4 ordered Bayer halftone: fine, calm without TAA (iPhone FXAA & 120 fps in-between pictures), zero popping.
uint2 Px = uint2(Parameters.SvPosition.xy) & 3u;
uint Xor = Px.x ^ Px.y;
uint B = ((Xor & 1u) << 3u) | ((Px.y & 1u) << 2u) | (Xor & 2u) | ((Px.y & 2u) >> 1u);
float Cut = (float(B) + 0.5) * (1.0 / 16.0);
return Vis > Cut ? 1.0 : 0.0;
