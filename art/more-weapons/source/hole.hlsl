// The hole of the black hole drain, seen through ground that is never cut. The same sums as pull() and seen() in hole.py, which hole_check.py compares with a real hole.
// Not tried in Unreal yet.
//
// Per open drain two vectors in a Material Parameter Collection, written by the game every frame:
//   HoleN = xyz: middle of the opening in the world, w: its radius. A radius of 0 means no drain
//   UpN   = xyz: the drain's up direction, length 1
// Middle = Drain's place * (0, 0, Z of Drain_Mouth), radius = X of Drain_Mouth * the drain's size.

// ---- 1. Vertex. Goes last into World Position Offset, after the bones. P is the moved vertex, Eye the camera, both in world space.
// Returns what to add. Which (through a Vertex Interpolator): x = 1 where the vertex was pulled, y = x * number of the hole.
float4 Hole[4] = { Hole0, Hole1, Hole2, Hole3 }; float3 Up[4] = { Up0, Up1, Up2, Up3 };
Which = 0;
for (int i = 0; i < 4; i++)
{
	float3 q = P - Hole[i].xyz; float down = dot(q, Up[i]), eye = dot(Eye - Hole[i].xyz, Up[i]);
	if (Hole[i].w <= 0 || down >= 0 || eye <= 1 || length(q - down * Up[i]) > Hole[i].w * 1.03) continue;
	Which = float2(1, i);
	return (Eye - P) * (1 - (0.02 * down - eye) / (down - eye));	// 1 m below the opening is drawn 2 cm below it, on the same line of sight
}
return 0;

// ---- 2. Pixel. Multiply the opacity mask with this. P is the world position with the offsets, Which comes from above.
float4 Hole[4] = { Hole0, Hole1, Hole2, Hole3 }; float3 Up[4] = { Up0, Up1, Up2, Up3 };
if (Which.x < 0.001) return 1;
int i = clamp(round(Which.y / Which.x), 0, 3);
float3 q = P - Hole[i].xyz; float down = dot(q, Up[i]);
return down < 0 && length(q - down * Up[i]) > Hole[i].w ? 0 : 1;	// beside the opening the ground hides it
