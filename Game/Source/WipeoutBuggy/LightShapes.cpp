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
		// Flat faces cut the round off. A bit bigger, the outline is as much outside as inside.
		for (FVector3f& P : S.At) P *= 1.f + 0.1f / FMath::Pow(4.f, float(Splits));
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

	/** A tornado in one piece: narrow at the ground and wide at the top, with three ridges winding up around it. Its foot is at 0, it's 100 high, and 100 across means a radius of 50. */
	FShape Twister(int32 Sides, int32 Rings)
	{
		constexpr int32 Roof = 2;
		FShape S;
		const auto Middle = [](float H) { return FVector3f(FMath::Cos(4.f * H), FMath::Sin(4.f * H), 0) * 14.f * H; };
		for (int32 k = 0; k <= Rings + Roof; ++k)
			for (int32 i = 0; i < Sides; ++i)
			{
				const float H = FMath::Min(float(k) / Rings, 1.f), Up = UE_HALF_PI * FMath::Max(k - Rings, 0) / (Roof + 1), A = UE_TWO_PI * i / Sides;
				const float R = 50.f * (0.46f + 0.5f * H + 0.75f * H * H) * (0.94f + 0.12f * FMath::Cos(3.f * A + 16.f * H)) * FMath::Cos(Up);
				const FVector3f Way(FMath::Cos(A), FMath::Sin(A), 0);
				S.Corner(Middle(H) + Way * R + FVector3f(0, 0, 100.f * H + 14.f * FMath::Sin(Up)), (Way + FVector3f(0, 0, FMath::Sin(Up))).GetSafeNormal());
			}
		const int32 Low = S.Corner(FVector3f::ZeroVector, FVector3f(0, 0, -1)), High = S.Corner(Middle(1.f) + FVector3f(0, 0, 114), FVector3f(0, 0, 1)), Last = (Rings + Roof) * Sides;
		for (int32 i = 0; i < Sides; ++i)
		{
			const int32 Next = (i + 1) % Sides;
			for (int32 k = 0; k < Rings + Roof; ++k) { const int32 A = k * Sides; S.Face(A + i, A + Next, A + Sides + i); S.Face(A + Next, A + Sides + Next, A + Sides + i); }
			S.Face(Low, Next, i); S.Face(High, Last + i, Last + Next);
		}
		// Smooth normals that follow the ridges
		TArray<FVector3f> Sum; Sum.SetNumZeroed(S.At.Num());
		for (const FIntVector& F : S.Faces)
		{
			FVector3f N = FVector3f::CrossProduct(S.At[F.Y] - S.At[F.X], S.At[F.Z] - S.At[F.X]);
			if (FVector3f::DotProduct(N, S.Out[F.X] + S.Out[F.Y] + S.Out[F.Z]) < 0.f) N = -N;
			Sum[F.X] += N; Sum[F.Y] += N; Sum[F.Z] += N;
		}
		for (int32 i = 0; i < Sum.Num(); ++i) S.Out[i] = Sum[i].GetSafeNormal();
		return S;
	}

	/** Far: from which share of the picture's height on the next one is enough. */
	UStaticMesh* Make(const TCHAR* Name, TConstArrayView<FShape> Shapes, TConstArrayView<float> Far)
	{
		UStaticMesh* Mesh = NewObject<UStaticMesh>(GetTransientPackage(), FName(Name), RF_Transient);
#if WITH_EDITORONLY_DATA
		Mesh->GetStaticMaterials().Add(FStaticMaterial(nullptr, "Shape", "Shape"));
#else
		Mesh->GetStaticMaterials().Add(FStaticMaterial(nullptr, "Shape"));
#endif
		TArray<FMeshDescription> Levels;
		for (const FShape& S : Shapes) Levels.Add(S.Build());
		TArray<const FMeshDescription*> List;
		for (const FMeshDescription& L : Levels) List.Add(&L);
		UStaticMesh::FBuildMeshDescriptionsParams How;
		How.bFastBuild = true; How.bCommitMeshDescription = false; How.bMarkPackageDirty = false;
		if (!Mesh->BuildFromMeshDescriptions(List, How) || !Mesh->GetRenderData()) return nullptr;
		// A finished game doesn't measure a mesh that is made while playing, and the engine complains about that in the first picture (UVChannelData.bInitialized, an ensure with a crash report).
		// These shapes wear no pictures, so there is nothing to measure: say so.
		for (FStaticMaterial& Worn : Mesh->GetStaticMaterials()) if (!Worn.UVChannelData.bInitialized) Worn.UVChannelData = FMeshUVChannelInfo(1.f);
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
			// The card picks the level for every ball by itself, also in one group (r.InstancedStaticMeshes.GpuLod is on, see ComputeLODForMeshes),
			// but every level is a draw order of its own. So there are two: one that's still round when a tornado's ball fills half the picture, and one for sparks.
			Add(TEXT("/Engine/BasicShapes/Sphere.Sphere"), Make(TEXT("LightBall"), { Ball(2), Ball(0) }, { 0.06f }));
			Add(TEXT("/Engine/BasicShapes/Cylinder.Cylinder"), Make(TEXT("LightTube"), { Tube(20) }, {}));
		}
		return All;
	}
}

UStaticMesh* FLightShapes::Twister()
{
	static TStrongObjectPtr<UStaticMesh> Mesh(Make(TEXT("LightTwister"), { ::Twister(27, 18), ::Twister(15, 10) }, { 0.25f }));
	return Mesh.Get();
}

UStaticMesh* FLightShapes::Band()
{
	// Flat at height 0 and facing up, every corner gets the middle of the picture (see Build). So M_Disc, which paints a disc, paints it evenly.
	static TStrongObjectPtr<UStaticMesh> Mesh;
	if (!Mesh)
	{
		FShape S;
		for (const FVector2f& P : { FVector2f(-50, -50), FVector2f(50, -50), FVector2f(50, 50), FVector2f(-50, 50) }) S.Corner(FVector3f(P.X, P.Y, 0), FVector3f(0, 0, 1));
		S.Face(0, 1, 2); S.Face(0, 2, 3);
		Mesh.Reset(Make(TEXT("GroundBand"), { S }, {}));
		if (!Mesh) Mesh.Reset(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Plane.Plane"))); // the harness makes no meshes
	}
	return Mesh.Get();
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
