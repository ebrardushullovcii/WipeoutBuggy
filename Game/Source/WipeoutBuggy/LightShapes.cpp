#include "LightShapes.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "MeshDescription.h"
#include "StaticMeshAttributes.h"
#include "StaticMeshResources.h"
#include "UObject/Package.h"
#include "UObject/StrongObjectPtr.h"
#include "UObject/UObjectIterator.h"

namespace
{
	/** Corners on the round of a shape 100 cm across. Its normals are smooth, so only the outline shows how many there are. */
	struct FShape
	{
		TArray<FVector3f> At, Out;
		TArray<FIntVector> Faces;

		int32 Corner(const FVector3f& P, const FVector3f& N) { Out.Add(N); return At.Add(P); }
		/** Whichever way round the corners come, the face looks outwards. */
		void Face(int32 A, int32 B, int32 C)
		{
			const FVector3f Way = FVector3f::CrossProduct(At[C] - At[A], At[B] - At[A]);
			Faces.Add(FVector3f::DotProduct(Way, Out[A] + Out[B] + Out[C]) >= 0.f ? FIntVector(A, B, C) : FIntVector(A, C, B));
		}

		FMeshDescription Build() const
		{
			FMeshDescription Mesh;
			FStaticMeshAttributes Looks(Mesh);
			Looks.Register();
			const FPolygonGroupID Group = Mesh.CreatePolygonGroup();
			Looks.GetPolygonGroupMaterialSlotNames()[Group] = "Shape";
			TArray<FVertexInstanceID> Corners;
			for (int32 i = 0; i < At.Num(); ++i)
			{
				const FVertexID V = Mesh.CreateVertex();
				Looks.GetVertexPositions()[V] = At[i];
				const FVertexInstanceID C = Corners.Add_GetRef(Mesh.CreateVertexInstance(V));
				const FVector3f Side = FMath::Abs(Out[i].Z) > 0.99f ? FVector3f(1, 0, 0) : FVector3f(-Out[i].Y, Out[i].X, 0).GetSafeNormal();
				Looks.GetVertexInstanceNormals()[C] = Out[i];
				Looks.GetVertexInstanceTangents()[C] = Side;
				Looks.GetVertexInstanceBinormalSigns()[C] = 1.f;
				Looks.GetVertexInstanceColors()[C] = FVector4f(1, 1, 1, 1);
				Looks.GetVertexInstanceUVs().Set(C, 0, FVector2f(FMath::Atan2(Out[i].Y, Out[i].X) / UE_TWO_PI + 0.5f, 0.5f - At[i].Z / 100.f));
			}
			for (const FIntVector& F : Faces) Mesh.CreateTriangle(Group, { Corners[F.X], Corners[F.Y], Corners[F.Z] });
			return Mesh;
		}
	};

	/** 20 faces, and four times as many with every split. */
	FShape Ball(int32 Splits)
	{
		FShape S;
		const float G = 1.618034f;
		const auto Add = [&S](const FVector3f& P) { const FVector3f N = P.GetSafeNormal(); return S.Corner(N * 50.f, N); };
		for (const FVector3f& P : { FVector3f(-1, G, 0), FVector3f(1, G, 0), FVector3f(-1, -G, 0), FVector3f(1, -G, 0), FVector3f(0, -1, G), FVector3f(0, 1, G), FVector3f(0, -1, -G), FVector3f(0, 1, -G), FVector3f(G, 0, -1), FVector3f(G, 0, 1), FVector3f(-G, 0, -1), FVector3f(-G, 0, 1) }) Add(P);
		TArray<FIntVector> Faces = { { 0, 11, 5 }, { 0, 5, 1 }, { 0, 1, 7 }, { 0, 7, 10 }, { 0, 10, 11 }, { 1, 5, 9 }, { 5, 11, 4 }, { 11, 10, 2 }, { 10, 7, 6 }, { 7, 1, 8 }, { 3, 9, 4 }, { 3, 4, 2 }, { 3, 2, 6 }, { 3, 6, 8 }, { 3, 8, 9 }, { 4, 9, 5 }, { 2, 4, 11 }, { 6, 2, 10 }, { 8, 6, 7 }, { 9, 8, 1 } };
		for (int32 k = 0; k < Splits; ++k)
		{
			TMap<FIntPoint, int32> Middles;
			const auto Middle = [&](int32 A, int32 B)
			{
				const FIntPoint Key(FMath::Min(A, B), FMath::Max(A, B));
				if (const int32* Known = Middles.Find(Key)) return *Known;
				return Middles.Add(Key, Add(S.At[A] + S.At[B]));
			};
			TArray<FIntVector> Finer;
			for (const FIntVector& F : Faces)
			{
				const int32 A = Middle(F.X, F.Y), B = Middle(F.Y, F.Z), C = Middle(F.Z, F.X);
				Finer.Append({ { F.X, A, C }, { F.Y, B, A }, { F.Z, C, B }, { A, B, C } });
			}
			Faces = MoveTemp(Finer);
		}
		for (const FIntVector& F : Faces) S.Face(F.X, F.Y, F.Z);
		return S;
	}

	FShape Tube(int32 Sides)
	{
		FShape S;
		for (int32 i = 0; i < Sides; ++i)
		{
			const float A = UE_TWO_PI * i / Sides;
			const FVector3f N(FMath::Cos(A), FMath::Sin(A), 0);
			S.Corner(N * 50.f - FVector3f(0, 0, 50), N); S.Corner(N * 50.f + FVector3f(0, 0, 50), N);
		}
		for (int32 i = 0; i < Sides; ++i) { const int32 A = i * 2, B = (i + 1) % Sides * 2; S.Face(A, A + 1, B); S.Face(B, A + 1, B + 1); }
		for (const float Up : { -1.f, 1.f })
		{
			const int32 First = S.At.Num();
			for (int32 i = 0; i < Sides; ++i) { const FVector3f P = S.At[i * 2 + (Up > 0.f ? 1 : 0)]; S.Corner(P, FVector3f(0, 0, Up)); }
			for (int32 i = 2; i < Sides; ++i) S.Face(First, First + i - 1, First + i);
		}
		return S;
	}

	/** Far: from which share of the picture's height on the next one is enough. */
	UStaticMesh* Make(const TCHAR* Name, TConstArrayView<FShape> Shapes, TConstArrayView<float> Far)
	{
		UStaticMesh* Mesh = NewObject<UStaticMesh>(GetTransientPackage(), FName(Name), RF_Transient);
		Mesh->GetStaticMaterials().Add(FStaticMaterial(nullptr, "Shape", "Shape"));
		TArray<FMeshDescription> Levels;
		for (const FShape& S : Shapes) Levels.Add(S.Build());
		TArray<const FMeshDescription*> List;
		for (const FMeshDescription& L : Levels) List.Add(&L);
		UStaticMesh::FBuildMeshDescriptionsParams How;
		How.bFastBuild = true; How.bCommitMeshDescription = false; How.bMarkPackageDirty = false;
		if (!Mesh->BuildFromMeshDescriptions(List, How) || !Mesh->GetRenderData()) return nullptr;
		for (int32 i = 1; i < Shapes.Num(); ++i) Mesh->GetRenderData()->ScreenSize[i] = Far[i - 1];
		return Mesh;
	}

	struct FPair { FName Of; TStrongObjectPtr<UStaticMesh> Theirs, Ours; };

	TArray<FPair>& Pairs()
	{
		static TArray<FPair> All;
		if (All.IsEmpty())
		{
			const auto Add = [](const TCHAR* Of, UStaticMesh* Ours) { All.Add({ Of, TStrongObjectPtr<UStaticMesh>(), TStrongObjectPtr<UStaticMesh>(Ours) }); };
			// At these sizes the outline is never more than about a pixel and a half off.
			Add(TEXT("/Engine/BasicShapes/Sphere.Sphere"), Make(TEXT("LightBall"), { Ball(2), Ball(1), Ball(0) }, { 0.06f, 0.012f }));
			Add(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"), Make(TEXT("LightTube"), { Tube(20) }, {}));
		}
		return All;
	}
}

UStaticMesh* FLightShapes::For(UStaticMesh* Mesh)
{
	if (!Mesh || !bOn) return Mesh;
	const FName Path(*Mesh->GetPathName());
	for (FPair& P : Pairs())
		if (P.Of == Path && P.Ours) { P.Theirs.Reset(Mesh); return P.Ours.Get(); }
	return Mesh;
}

void FLightShapes::Set(bool bLight)
{
	if (bOn == bLight) return;
	bOn = bLight;
	for (TObjectIterator<UInstancedStaticMeshComponent> It; It; ++It)
	{
		if (!It->GetWorld() || !It->GetWorld()->IsGameWorld()) continue;
		for (const FPair& P : Pairs())
			if (P.Ours && P.Theirs && It->GetStaticMesh() == (bLight ? P.Theirs : P.Ours).Get()) { It->SetStaticMesh((bLight ? P.Ours : P.Theirs).Get()); break; }
	}
}
