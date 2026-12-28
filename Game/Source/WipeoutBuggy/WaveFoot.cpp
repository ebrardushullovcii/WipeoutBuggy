// The water at the foot of the Tsunami's waves, made in code. See WaveFoot.h.
#include "WaveFoot.h"
#include "InstancePool.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "MeshDescription.h"
#include "StaticMeshAttributes.h"
#include "StaticMeshResources.h"
#include "UObject/Package.h"
#include "UObject/StrongObjectPtr.h"
#include "ViewCull.h"

namespace WaveFootShape
{
	/**
	 * A cut through the water, from under the wave's surface over its foot and down. Out is measured from the wave's middle line and Up from its foot, in units.
	 * The old skirt runs from 1.05 (at most 1.19) at the foot to 1.35 (at most 1.53), 1.1 below it, so this has to stay outside of that.
	 * V is the row of the wave's picture: 0 is its dark foot, 0.8 the bright water under the lip, with a white streak about every 0.11.
	 */
	struct FCut { float Out, Up, V; };
	constexpr FCut Cuts[] = {
		{ 0.80f, -0.08f, 0.10f }, { 1.17f, 0.03f, 0.17f }, { 1.30f, 0.035f, 0.22f }, { 1.42f, -0.04f, 0.28f }, { 1.52f, -0.18f, 0.36f },
		{ 1.62f, -0.42f, 0.46f }, { 1.74f, -0.80f, 0.57f }, { 1.88f, -1.30f, 0.68f }, { 2.05f, -1.90f, 0.78f } };
	constexpr int32 NumCuts = UE_ARRAY_COUNT(Cuts);
	/** Round lobes along one piece, and how far they stand out at the foot and, on top of that, one unit below it. There's a valley at both ends of a piece, where neighbours meet. */
	constexpr int32 Lobes = 3;
	constexpr float LobeOut = 0.05f, LobeMore = 0.10f;
	/** A piece gets this much longer per unit downwards. Neighbours lean with the ground, and where it dips their lower edges would gape. */
	constexpr float Spreads = 0.25f;
	/** Half as long as one straight piece, the ring's radius, and half of what one of its ten pieces covers, in cm and radians. */
	constexpr float HalfLong = 1000.f, Ring = 3000.f, HalfArc = 0.318f;

	float DownOf(int32 Cut) { return FMath::Clamp(-Cuts[Cut].Up, 0.f, 1.f); }
	/** How far out the water is at this height, T of the way along the piece. */
	float OutOf(int32 Cut, float T)
	{
		return (Cuts[Cut].Out + (Cut ? (LobeOut + LobeMore * DownOf(Cut)) * 0.5f * (1.f - FMath::Cos(UE_TWO_PI * Lobes * T)) : 0.f)) * FWaveFoot::Unit;
	}

	/** Corners in rows and columns, with faces between them. */
	struct FSheet
	{
		TArray<FVector3f> At, Out;
		TArray<FVector2f> UV;
		TArray<FIntVector> Faces;

		/** Point gives the place of a corner, and roughly which way is outside. */
		void Add(int32 Columns, int32 Rows, TFunctionRef<void(int32 Column, int32 Row, FVector3f& Place, FVector3f& Outside, FVector2f& Paint)> Point)
		{
			const int32 First = At.Num();
			for (int32 c = 0; c < Columns; ++c) for (int32 r = 0; r < Rows; ++r)
			{
				FVector3f Place = FVector3f::ZeroVector, Outside = FVector3f::ZeroVector;
				FVector2f Paint = FVector2f::ZeroVector;
				Point(c, r, Place, Outside, Paint);
				At.Add(Place); Out.Add(Outside); UV.Add(Paint);
			}
			for (int32 c = 0; c + 1 < Columns; ++c) for (int32 r = 0; r + 1 < Rows; ++r)
			{
				const int32 A = First + c * Rows + r, B = A + 1, C = A + Rows, D = C + 1;
				Face(A, B, C); Face(C, B, D);
			}
		}

		/** Whichever way round the corners come, the face looks outside. */
		void Face(int32 A, int32 B, int32 C)
		{
			const FVector3f Way = FVector3f::CrossProduct(At[C] - At[A], At[B] - At[A]);
			if (Way.SizeSquared() < 1.e-3f) return; // the tip of a ball
			Faces.Add(FVector3f::DotProduct(Way, Out[A] + Out[B] + Out[C]) >= 0.f ? FIntVector(A, B, C) : FIntVector(A, C, B));
		}

		UStaticMesh* Build(const TCHAR* Name)
		{
			// Smooth normals that follow the lobes
			TArray<FVector3f> Sum;
			Sum.SetNumZeroed(At.Num());
			for (const FIntVector& F : Faces)
			{
				const FVector3f N = FVector3f::CrossProduct(At[F.Z] - At[F.X], At[F.Y] - At[F.X]);
				Sum[F.X] += N; Sum[F.Y] += N; Sum[F.Z] += N;
			}
			FMeshDescription Mesh;
			FStaticMeshAttributes Looks(Mesh);
			Looks.Register();
			const FPolygonGroupID Group = Mesh.CreatePolygonGroup();
			Looks.GetPolygonGroupMaterialSlotNames()[Group] = "Water";
			TArray<FVertexInstanceID> Corners;
			for (int32 i = 0; i < At.Num(); ++i)
			{
				const FVertexID V = Mesh.CreateVertex();
				Looks.GetVertexPositions()[V] = At[i];
				const FVertexInstanceID C = Corners.Add_GetRef(Mesh.CreateVertexInstance(V));
				const FVector3f N = (Sum[i].SizeSquared() > 1.e-3f ? Sum[i] : Out[i]).GetSafeNormal();
				Looks.GetVertexInstanceNormals()[C] = N;
				Looks.GetVertexInstanceTangents()[C] = FMath::Abs(N.Z) > 0.99f ? FVector3f(1, 0, 0) : FVector3f(-N.Y, N.X, 0).GetSafeNormal();
				Looks.GetVertexInstanceBinormalSigns()[C] = 1.f;
				Looks.GetVertexInstanceColors()[C] = FVector4f(1, 1, 1, 1);
				Looks.GetVertexInstanceUVs().Set(C, 0, UV[i]);
			}
			for (const FIntVector& F : Faces) Mesh.CreateTriangle(Group, { Corners[F.X], Corners[F.Y], Corners[F.Z] });

			UStaticMesh* Made = NewObject<UStaticMesh>(GetTransientPackage(), FName(Name), RF_Transient);
#if WITH_EDITORONLY_DATA
			Made->GetStaticMaterials().Add(FStaticMaterial(nullptr, "Water", "Water"));
#else
			Made->GetStaticMaterials().Add(FStaticMaterial(nullptr, "Water"));
#endif
			UStaticMesh::FBuildMeshDescriptionsParams How;
			How.bFastBuild = true; How.bCommitMeshDescription = false; How.bMarkPackageDirty = false;
			if (!Made->BuildFromMeshDescriptions({ &Mesh }, How) || !Made->GetRenderData()) return nullptr;
			// A finished game doesn't measure a mesh that is made while playing, and the engine complains about that in the first picture (UVChannelData.bInitialized).
			// The picture repeats every 10 metres, as on the wave.
			for (FStaticMaterial& Worn : Made->GetStaticMaterials()) if (!Worn.UVChannelData.bInitialized) Worn.UVChannelData = FMeshUVChannelInfo(1000.f);
			return Made;
		}
	};

	/** The picture's rows count from the top in Unreal. */
	FVector2f PaintOf(float Along, int32 Cut) { return FVector2f(Along / 1000.f, 1.f - Cuts[Cut].V); }

	/** Both sides of a straight piece along X. The wave rolls towards -Y. */
	UStaticMesh* Straight()
	{
		constexpr int32 Columns = Lobes * 6 + 1;
		FSheet S;
		for (const float Side : { -1.f, 1.f })
			S.Add(Columns, NumCuts, [Side](int32 c, int32 r, FVector3f& Place, FVector3f& Outside, FVector2f& Paint)
			{
				const float T = float(c) / (Columns - 1), X = (2.f * T - 1.f) * HalfLong * (1.f + Spreads * DownOf(r));
				Place = FVector3f(X, Side * OutOf(r, T), Cuts[r].Up * FWaveFoot::Unit);
				Outside = FVector3f(0, Side, 0.5f);
				Paint = PaintOf(X, r);
			});
		return S.Build(TEXT("WaveFootStraight"));
	}

	/** The same for a tenth of the ring around the car. The middle of the ring is at Y = Ring. */
	UStaticMesh* Bent()
	{
		constexpr int32 Columns = Lobes * 6 + 1;
		FSheet S;
		for (const float Side : { -1.f, 1.f })
			S.Add(Columns, NumCuts, [Side](int32 c, int32 r, FVector3f& Place, FVector3f& Outside, FVector2f& Paint)
			{
				const float T = float(c) / (Columns - 1), Angle = (2.f * T - 1.f) * HalfArc * (1.f + Spreads * DownOf(r)), Far = Ring - Side * OutOf(r, T);
				const FVector3f Way(FMath::Sin(Angle), -FMath::Cos(Angle), 0);
				Place = Way * Far + FVector3f(0, Ring, Cuts[r].Up * FWaveFoot::Unit);
				Outside = Way * -Side + FVector3f(0, 0, 0.5f);
				Paint = PaintOf(Angle * Ring, r);
			});
		return S.Build(TEXT("WaveFootBent"));
	}

	/** Around one end of the wave, from its front to its back: half an ellipse. It starts farther inside than the others, because the wave's own end is open at its tip. Way is 1 for the end at +X and -1 for the other. */
	UStaticMesh* End(float Way, const TCHAR* Name)
	{
		constexpr int32 Columns = Lobes * 6 + 1;
		constexpr float Foot = FWaveFoot::FootOut * FWaveFoot::Unit, EndLong = FWaveFoot::EndLong;
		FSheet S;
		S.Add(Columns, NumCuts, [Way](int32 c, int32 r, FVector3f& Place, FVector3f& Outside, FVector2f& Paint)
		{
			const float T = float(c) / (Columns - 1), Angle = UE_PI * T, Sin = FMath::Sin(Angle), Cos = FMath::Cos(Angle);
			const FVector2f Line(EndLong * Sin, -Foot * Cos), Normal = FVector2f(Sin / EndLong, -Cos / Foot).GetSafeNormal();
			const FVector2f P = Line + Normal * (r ? OutOf(r, T) - Foot : -0.5f * FWaveFoot::Unit);
			Place = FVector3f(Way * P.X, P.Y, Cuts[r].Up * FWaveFoot::Unit);
			Outside = FVector3f(Way * Normal.X, Normal.Y, 0.5f);
			Paint = PaintOf(Way * T * 2000.f, r);
		});
		return S.Build(Name);
	}

	/** Three balls in a row. */
	UStaticMesh* Roll()
	{
		struct FBall { float X, Big; };
		FSheet S;
		for (const FBall& B : { FBall{ -30.f, 0.80f }, FBall{ 2.f, 1.f }, FBall{ 33.f, 0.74f } })
			S.Add(7, 4, [&B](int32 c, int32 r, FVector3f& Place, FVector3f& Outside, FVector2f& Paint)
			{
				const float A = UE_TWO_PI * (c % 6) / 6.f, Up = UE_PI * r / 3.f, Radius = FWaveFoot::Thick * 0.5f * B.Big;
				Outside = FVector3f(FMath::Cos(Up), FMath::Sin(Up) * FMath::Cos(A), FMath::Sin(Up) * FMath::Sin(A));
				Place = FVector3f(B.X, 0, 0) + Outside * Radius;
				Paint = FVector2f(0.5f, 0.5f);
			});
		return S.Build(TEXT("WaveFootRoll"));
	}

	/** The closed wave around the car, a piece of it. The same cut as the wave's own model: up its back, which is a gentle swell here because the driver looks at it, over the lip that curls outwards, and down its face to the foot, with a skirt on both sides that stays under the ground. */
	UStaticMesh* RingPiece()
	{
		// Out is away from the car, both in heights of the wave. V as above.
		static constexpr FCut Profile[] = {
			{ -1.75f, -1.30f, 0.02f }, { -1.35f, 0.f, 0.10f }, { -0.95f, 0.14f, 0.20f }, { -0.55f, 0.42f, 0.34f }, { -0.24f, 0.74f, 0.47f }, { 0.04f, 0.95f, 0.60f }, { 0.26f, 1.02f, 0.70f }, { 0.48f, 0.97f, 0.82f },
			{ 0.64f, 0.83f, 0.92f }, { 0.69f, 0.66f, 0.95f }, { 0.44f, 0.70f, 0.84f }, { 0.24f, 0.50f, 0.65f }, { 0.23f, 0.28f, 0.44f }, { 0.40f, 0.12f, 0.30f }, { 1.05f, 0.f, 0.12f }, { 1.90f, -1.30f, 0.02f } };
		constexpr int32 Rows = UE_ARRAY_COUNT(Profile), Columns = 6;
		// The wave is flatter than wide: a height of 100 goes with this much width, on a ring of RingWide.
		constexpr float High = 100.f, Wide = 78.f, Half = UE_PI / FWaveFoot::RingParts;
		// One swell for each piece, and all of them the same height where they meet.
		const auto Tall = [](float T) { return 1.f + 0.09f * FMath::Cos(UE_TWO_PI * T) + 0.05f * FMath::Cos(2.f * UE_TWO_PI * T); };
		const auto On = [&](float T, float Out, float Up)
		{
			const float Angle = (2.f * T - 1.f) * Half * 1.02f, Far = FWaveFoot::RingWide + Out * Wide;
			return FVector3f(FMath::Sin(Angle) * Far, FWaveFoot::RingWide - FMath::Cos(Angle) * Far, Up * High * (Up > 0.f ? Tall(T) : 1.f));
		};
		FSheet S;
		S.Add(Columns, Rows, [&](int32 c, int32 r, FVector3f& Place, FVector3f& Outside, FVector2f& Paint)
		{
			const float T = float(c) / (Columns - 1);
			const FCut& Now = Profile[r]; const FCut& Last = Profile[FMath::Max(r - 1, 0)]; const FCut& Next = Profile[FMath::Min(r + 1, Rows - 1)];
			Place = On(T, Now.Out, Now.Up);
			// To the left of the way along the cut
			const FVector2f Off(-(Next.Up - Last.Up), Next.Out - Last.Out);
			Outside = FVector3f(0, -Off.X, Off.Y);
			Paint = FVector2f(T * 0.5f, 1.f - Now.V);
		});
		// Rolls of foam on the lip, on the crest and along the foot. The top rows of the picture are white.
		struct FFoam { float Out, Up, Thick; };
		constexpr int32 Along = 9, Around = 6;
		for (const FFoam& F : { FFoam{ 0.62f, 0.78f, 0.17f }, FFoam{ 0.12f, 1.00f, 0.10f }, FFoam{ 1.05f, 0.05f, 0.13f }, FFoam{ -1.30f, 0.03f, 0.10f } })
			S.Add(Along, Around, [&](int32 c, int32 r, FVector3f& Place, FVector3f& Outside, FVector2f& Paint)
			{
				const float T = float(c) / (Along - 1), A = UE_TWO_PI * (r % (Around - 1)) / (Around - 1), Fat = F.Thick * (1.f + 0.38f * FMath::Cos(4.f * UE_TWO_PI * T + F.Out * 9.f));
				Place = On(T, F.Out + FMath::Cos(A) * Fat, F.Up + FMath::Sin(A) * Fat);
				Outside = FVector3f(0, -FMath::Cos(A), FMath::Sin(A));
				Paint = FVector2f(T * 0.5f, 0.025f);
			});
		return S.Build(TEXT("WaveRing"));
	}

	UInstancedStaticMeshComponent* Pool(AActor* Owner, UStaticMesh* Shape, UTexture* Picture, bool bPrevTransforms, int32 Many)
	{
		// The towers' water is solid and bends with nothing, so it's cheaper than what the wave itself wears, and as bright.
		UMaterialInterface* Water = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/Art/Materials/M_AtlasWater.M_AtlasWater"));
		if (!Water) return nullptr;
		UMaterialInstanceDynamic* Look = UMaterialInstanceDynamic::Create(Water, Owner);
		if (Picture) Look->SetTextureParameterValue(TEXT("Base"), Picture);
		UInstancedStaticMeshComponent* Made = FInstancePool::Make(Owner, Shape, 0, false, bPrevTransforms, Many, Look);
		if (Made && FViewCull::bHideEmptyPools) Made->SetVisibility(false); // the pool shows it as soon as there's something in it
		return Made;
	}
}

/** The wave's own picture. Flo has a material of her own on the ring's piece, so look for the water by its name. */
static UTexture* WaterPicture(const UStaticMesh& Wave)
{
	UTexture* Picture = nullptr;
	for (const FStaticMaterial& Worn : Wave.GetStaticMaterials())
		if (const UMaterialInterface* Paint = Worn.MaterialInterface; Paint && Paint->GetName().Contains(TEXT("Water")) && Paint->GetTextureParameterValue(FMaterialParameterInfo("Base"), Picture) && Picture) return Picture;
	return nullptr;
}

UInstancedStaticMeshComponent* FWaveFoot::MakeRing(AActor* Owner)
{
	const UStaticMesh* Wave = Owner ? LoadObject<UStaticMesh>(nullptr, TEXT("/Game/Art/Props/FloWave.FloWave")) : nullptr;
	UTexture* Picture = Wave ? WaterPicture(*Wave) : nullptr;
	if (!Picture) return nullptr;
	static TStrongObjectPtr<UStaticMesh> Mesh(WaveFootShape::RingPiece());
	return Mesh ? WaveFootShape::Pool(Owner, Mesh.Get(), Picture, true, RingParts * 3) : nullptr;
}

UInstancedStaticMeshComponent* FWaveFoot::Make(AActor* Owner, FName Piece, const UStaticMesh* Wave, bool bPrevTransforms)
{
	using namespace WaveFootShape;
	UStaticMesh* Shape = nullptr;
	if (!Owner || !Wave) return nullptr;
	if (Piece == "BigWave") { static TStrongObjectPtr<UStaticMesh> Mesh(Straight()); Shape = Mesh.Get(); }
	else if (Piece == "BigWaveEnd_L") { static TStrongObjectPtr<UStaticMesh> Mesh(End(1.f, TEXT("WaveFootEndL"))); Shape = Mesh.Get(); }
	else if (Piece == "BigWaveEnd_R") { static TStrongObjectPtr<UStaticMesh> Mesh(End(-1.f, TEXT("WaveFootEndR"))); Shape = Mesh.Get(); }
	else if (Piece == "FloWave") { static TStrongObjectPtr<UStaticMesh> Mesh(Bent()); Shape = Mesh.Get(); }
	if (!Shape) return nullptr;
	UTexture* Picture = WaterPicture(*Wave);
	if (!Picture) { UE_LOG(LogTemp, Warning, TEXT("WaveFoot: %s has no water picture, so its foot stays as it was"), *Piece.ToString()); return nullptr; }
	return Pool(Owner, Shape, Picture, bPrevTransforms, 20);
}

UInstancedStaticMeshComponent* FWaveFoot::MakeRoll(AActor* Owner)
{
	static TStrongObjectPtr<UStaticMesh> Mesh(WaveFootShape::Roll());
	return Owner && Mesh ? WaveFootShape::Pool(Owner, Mesh.Get(), nullptr, false, 64) : nullptr;
}

float FWaveFoot::OutAt(float Down)
{
	using namespace WaveFootShape;
	// From where the water is highest, outwards
	for (int32 i = 3; i < NumCuts; ++i)
		if (-Cuts[i].Up >= Down) return FMath::Lerp(Cuts[i - 1].Out, Cuts[i].Out, FMath::Clamp((Down + Cuts[i - 1].Up) / (Cuts[i - 1].Up - Cuts[i].Up), 0.f, 1.f));
	return Cuts[NumCuts - 1].Out;
}

float FWaveFoot::Deepest() { return -WaveFootShape::Cuts[WaveFootShape::NumCuts - 1].Up; }
