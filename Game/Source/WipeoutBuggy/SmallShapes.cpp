// Plain shapes for the small surprises whose models aren't imported yet.
#include "SmallShapes.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInterface.h"
#include "UObject/SoftObjectPath.h"

void FSmallShapes::Setup(AActor* Owner)
{
	if (bMade || !Owner) return;
	bMade = true;
	// The same four files and the same paint as the maps' tricks, which are loaded with the level.
	static const TCHAR* Paths[(int32)ESmallShape::Num] = { TEXT("/Engine/BasicShapes/Cube.Cube"), TEXT("/Engine/BasicShapes/Cylinder.Cylinder"), TEXT("/Engine/BasicShapes/Cone.Cone"), TEXT("/Engine/BasicShapes/Sphere.Sphere") };
	UMaterialInterface* Paint = Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/M_Puff.M_Puff")).TryLoad());
	for (int32 i = 0; i < (int32)ESmallShape::Num; ++i)
	{
		UStaticMesh* Mesh = Cast<UStaticMesh>(FSoftObjectPath(Paths[i]).TryLoad());
		if (!Mesh) continue;
		// The paint goes on before the mesh registers, so its shaders are prepared with it.
		Pools[i].Mesh = FInstancePool::Make(Owner, Mesh, 5, true, true, 1, Paint);
	}
	// One round of Begin and End hides them.
	bAwake = true;
}

void FSmallShapes::Begin()
{
	if (!bMade) return;
	bAwake = true; bUsed = false;
	for (FInstancePool& P : Pools) P.Begin();
}

void FSmallShapes::End()
{
	if (!bMade) return;
	bool bDone = !bUsed;
	for (FInstancePool& P : Pools) { P.End(); bDone &= P.IsDormant(); }
	// Empty and hidden: from here on nobody has to look at them.
	if (bDone) bAwake = false;
}

void FSmallShapes::Put(ESmallShape Shape, const FVector& Middle, const FVector& Size, const FLinearColor& Color, const FQuat& Turn, float Glow)
{
	if (!bMade) return;
	bUsed = true;
	const float Look[5] = { Color.R, Color.G, Color.B, Glow, 1.f };
	Pools[(int32)Shape].Add(FTransform(Turn, Middle, Size / 100.), Look);
}
