#include "PlainMesh.h"
#include "Engine/StaticMesh.h"
#include "HAL/IConsoleManager.h"
#include "PhysicsEngine/BodySetup.h"
#include "RenderUtils.h"

namespace
{
	void Fill(const FPlainMesh& From, FStaticMeshLODResources& Lod)
	{
		TArray<uint32> All;
		for (const TArray<uint32>& T : From.Triangles) All.Append(T);
		Lod.IndexBuffer.TrySetAllowCPUAccess(true);
		Lod.VertexBuffers.StaticMeshVertexBuffer.SetUseFullPrecisionUVs(From.bExactUvs);
		Lod.VertexBuffers.PositionVertexBuffer.Init(From.Corners);
		FStaticMeshVertexBufferFlags Flags;
		Flags.bNeedsCPUAccess = true;
		Flags.bUseBackwardsCompatibleF16TruncUVs = false;
		Lod.VertexBuffers.StaticMeshVertexBuffer.Init(From.Corners, From.UvSets, Flags);
		if (From.bColours) Lod.VertexBuffers.ColorVertexBuffer.Init(From.Corners);
		else Lod.VertexBuffers.ColorVertexBuffer.InitFromSingleColor(FColor::White, From.Corners.Num());
		Lod.bHasColorVertexData = true;

		EIndexBufferStride::Type Size = EIndexBufferStride::Force16Bit;
		uint32 First = 0;
		for (int32 i = 0; i < From.Triangles.Num(); ++i)
		{
			const TArray<uint32>& T = From.Triangles[i];
			if (T.IsEmpty()) continue;
			FStaticMeshSection& Part = Lod.Sections.AddDefaulted_GetRef();
			Part.FirstIndex = First; Part.NumTriangles = T.Num() / 3;
			First += T.Num();
			Part.MinVertexIndex = FMath::Min(T); Part.MaxVertexIndex = FMath::Max(T);
			Part.MaterialIndex = i; Part.bEnableCollision = true; Part.bCastShadow = true;
			if (Part.MaxVertexIndex > MAX_uint16) Size = EIndexBufferStride::Force32Bit;
		}
		Lod.IndexBuffer.SetIndices(All, Size);
		// Two corners at the same place are two corners here as well, so the shadows can use the same list.
		static const auto* DepthOnly = IConsoleManager::Get().FindTConsoleVariableDataInt(TEXT("r.SupportDepthOnlyIndexBuffers"));
		if (!DepthOnly || DepthOnly->GetValueOnAnyThread())
		{
			Lod.bHasDepthOnlyIndices = true;
			Lod.DepthOnlyIndexBuffer.SetIndices(All, Size);
			Lod.DepthOnlyNumTriangles = All.Num() / 3;
		}
	}
}

bool FPlainMesh::Make(UStaticMesh& Made, TConstArrayView<const FPlainMesh*> Levels)
{
	if (Levels.IsEmpty()) return false;
	for (const FPlainMesh* L : Levels) if (L->Corners.IsEmpty() || !L->Triangles.ContainsByPredicate([](const TArray<uint32>& T) { return !T.IsEmpty(); })) return false;
	Made.NeverStream = true;
#if WITH_EDITOR
	Made.bDoFastBuild = true;
#endif
	Made.SetRenderData(MakeUnique<FStaticMeshRenderData>());
	FStaticMeshRenderData& Render = *Made.GetRenderData();
	Render.AllocateLODResources(Levels.Num());
	for (int32 i = 0; i < Levels.Num(); ++i)
	{
		Fill(*Levels[i], Render.LODResources[i]);
		Render.ScreenSize[i].Default = FMath::Pow(.75f, i);
	}
#if WITH_EDITOR
	const bool bRays = Made.bSupportRayTracing;
#else
	const bool bRays = Made.bSupportRayTracing && IsRayTracingAllowed();
#endif
	if (bRays) Render.InitializeRayTracingRepresentationFromRenderingLODs();
	Made.InitResources();

	const TArray<FStaticMeshBuildVertex>& Corners = Levels[0]->Corners;
	FBox3f Box(ForceInit);
	for (const FStaticMeshBuildVertex& C : Corners) Box += C.Position;
	const FVector3f Middle = Box.GetCenter();
	float Far = 0.f;
	for (const FStaticMeshBuildVertex& C : Corners) Far = FMath::Max(Far, FVector3f::DistSquared(C.Position, Middle));
	Render.Bounds = FBoxSphereBounds(FVector(Middle), FVector(Box.GetExtent()), FMath::Sqrt(Far));
	Made.CalculateExtendedBounds();
	Made.CreateBodySetup();
	Made.GetBodySetup()->InvalidatePhysicsData();
#if WITH_EDITOR
	for (int32 L = 0; L < Levels.Num(); ++L)
		for (int32 i = 0; i < Render.LODResources[L].Sections.Num(); ++i) Made.GetSectionInfoMap().Set(L, i, FMeshSectionInfo(Render.LODResources[L].Sections[i].MaterialIndex));
#endif
	return true;
}
