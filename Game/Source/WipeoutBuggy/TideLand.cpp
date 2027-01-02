// The islands of Tower Defense, built like the Coast: the same layered noise and colours for the ground, the same plants, rocks, props and sea.
#include "TideLand.h"
#include "TideShape.h"
#include "TideQuirks.h"
#include "TideLooks.h"
#include "TideStones.h"
#include "TideIslandShow.h"
#include "TideLife.h"
#include "Sea.h"
#include "Algo/BinarySearch.h"
#include "Async/ParallelFor.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/DirectionalLightComponent.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Components/SkyLightComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/DirectionalLight.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Hash/Blake3.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "MeshDescription.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "PhysicsEngine/BodySetup.h"
#include "PlainMesh.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "StaticMeshAttributes.h"
#include "StaticMeshResources.h"
#include "TimerManager.h"
#include "TunePanel.h"

namespace TideGround
{
	// The grid the ground is made of, in cm. It reaches far enough out for the shallows and the sandbanks.
	constexpr float West = -14500.f, East = 14500.f, South = -11000.f, North = 11000.f;
	/** Something from Content/Art. */
	static UObject* Asset(const FString& Name) { return FSoftObjectPath(FString::Printf(TEXT("/Game/Art/%s.%s"), *Name, *FPaths::GetCleanFilename(Name))).TryLoad(); }
	/** Close lines where people play, wider and wider ones out in the sea. */
	TArray<float> Lines(float Low, float From, float To, float Most)
	{
		constexpr float Fine = 37.f;
		TArray<float> Out, Before;
		for (float P = From - Fine, Step = Fine; P > Low; Step = FMath::Min(Step * 1.07f, 190.f), P -= Step) Before.Add(P);
		Before.Add(Low);
		for (int32 i = Before.Num() - 1; i >= 0; --i) Out.Add(Before[i]);
		for (float P = From; P < To; P += Fine) Out.Add(P);
		for (float P = Out.Last() + Fine, Step = Fine; P < Most; Step = FMath::Min(Step * 1.07f, 190.f), P += Step) Out.Add(P);
		Out.Add(Most);
		return Out;
	}
	const TArray<float> Cols = Lines(West, -9000.f, 9000.f, East), Rows = Lines(South, -6200.f, 6200.f, North);
	const int32 W = Cols.Num(), H = Rows.Num();
	/** Half the road, how deep it lies, how far the beach goes out from the board's shore, in metres. */
	constexpr float Half = 4.3f, Deep = .34f, Beach = 8.f, Water = ATideLand::Level * .01f;

	float Smooth(float A, float B, float X) { const float T = FMath::Clamp((X - A) / (B - A), 0.f, 1.f); return T * T * (3.f - 2.f * T); }
	/** The Coast's own noise, in metres. */
	float Noise(float X, float Y) { return .46f * FMath::Sin(.45f * X + .33f * Y) + .32f * FMath::Sin(.33f * X - .76f * Y) + .22f * FMath::Sin(.93f * X + .29f * Y); }
	struct FWaves
	{
		float X, Y, N, M, Q;
		explicit FWaves(FVector2D World, int32 Map)
		{
			// Every island has its own piece of the pattern.
			X = World.Y * .01f + 61.f * Map; Y = World.X * .01f - 37.f * Map;
			N = Noise(X, Y); M = Noise(X * .23f, Y * .23f); Q = Noise(X * 3.f, Y * 3.f);
		}
	};
	FLinearColor Hex(uint32 C) { return FLinearColor(FColor((C >> 16) & 255, (C >> 8) & 255, C & 255)); }
	FLinearColor Mix(const FLinearColor& A, const FLinearColor& B, float T) { return A + (B - A) * FMath::Clamp(T, 0.f, 1.f); }

	/** Small islands around the big one, as on the Coast: where on the board, how many metres across, how high above the water. */
	struct FBank { FVector2D At; float Radius, High; };
	const TArray<FBank>& Banks()
	{
		static const TArray<FBank> All = { { { -190, 120 }, 13, .5f }, { { -215, 830 }, 16, .4f }, { { 420, 1235 }, 15, .5f }, { { 1130, 1215 }, 11, 1.2f }, { { 620, -170 }, 13, 1.3f }, { { 1240, -150 }, 15, .5f }, { { 1690, 830 }, 14, 1.f } };
		return All;
	}
	/** Headlands behind the island, seen from the player: room for houses, where they hide nobody. */
	struct FCape { FVector2D At; float Radius; };
	TArray<FCape> Capes;
	TArray<FBank> Dry; // of the small islands, those that are out of everybody's way


	/** Heights, bridges and all. */
	Tide::Shape Form;
}
using namespace TideGround;

ATideLand::ATideLand()
{
	PrimaryActorTick.bCanEverTick = false;
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	RootComponent->SetMobility(EComponentMobility::Movable);
}

void ATideLand::EndPlay(const EEndPlayReason::Type Reason)
{
	Clear();
	if (Events) Events->Destroy();
	if (Life) Life->Destroy();
	Super::EndPlay(Reason);
}

void ATideLand::Clear()
{
	if (Ground) Ground->DestroyComponent();
	Ground = nullptr;
	for (UInstancedStaticMeshComponent* C : Things) if (C) C->DestroyComponent();
	for (const auto& S : Stones) if (S.Value) S.Value->DestroyComponent();
	Stones.Reset(); Cuts.Reset(); Soon.Reset(); Things.Reset(); Taken.Reset(); Waiting.Reset(); Soft.Reset(); Capes.Reset(); Dry.Reset(); Form = Tide::Shape(); Lows.Reset(); High.Reset(); Decks.Reset();
	if (Life) Life->Leave();
	if (Sea) Sea->Destroy();
	Sea = nullptr; Map = -1;
}

void ATideLand::Show(int32 Which)
{
	if (Which != Map || Which == Tide::Homemade) Rooms.Reset(); // a drawn island has new ground every time
	Clear();
	const double Start = FPlatformTime::Seconds();
	Map = FMath::Clamp(Which, 0, Tide::Places - 1);
	Dice.Initialize(8100 + Map);
	if (!Events) { FActorSpawnParameters How; How.Owner = this; Events = GetWorld()->SpawnActor<ATideIslandShow>(How); }
	Form.Lay(Map);
	Settle();
	Light();
	BuildGround();
	BuildBridges();
	BuildStage();
	Furnish();
	Grow();
	Finish();
	Fill();
	Enliven();
	for (const auto& R : TMap<FVector2D, float>(Rooms)) MakeRoom(R.Key, R.Value, true);
	UE_LOG(LogTemp, Display, TEXT("Tide: island %d stands after %.0f ms, %d plants and things of %d kinds"), Map, (FPlatformTime::Seconds() - Start) * 1000., Taken.Num(), Things.Num());
}

void ATideLand::Enliven()
{
	if (!Life) { FActorSpawnParameters How; How.Owner = this; Life = GetWorld()->SpawnActor<ATideLife>(How); }
	// A boat needs deep enough water, and nothing big in its way.
	if (Life) Life->Settle(*this, [this](FVector2D B) { const FVector2D P = ToWorld(B); if (FMath::Abs(P.X) > North - 300.f || FMath::Abs(P.Y) > East - 300.f) return true; return Tide::Inland(Map, { float(B.X), float(B.Y) }) < -150.f && Height(B) < Level - 70.f && Free(P, 4.5f); }, [this](const FString& Name) { return Model(Name); });
}

float ATideLand::Height(FVector2D Board) const
{
	if (High.IsEmpty()) return 0.f;
	if (const float Deck_ = Deck(Board); Deck_ > -1.e5f) return Deck_;
	const FVector2D P = ToWorld(Board);
	const int32 I = FMath::Clamp(int32(Algo::UpperBound(Cols, float(P.Y))) - 1, 0, W - 2), J = FMath::Clamp(int32(Algo::UpperBound(Rows, float(P.X))) - 1, 0, H - 2);
	const float X = FMath::Clamp((P.Y - Cols[I]) / (Cols[I + 1] - Cols[I]), 0.f, 1.f), Y = FMath::Clamp((P.X - Rows[J]) / (Rows[J + 1] - Rows[J]), 0.f, 1.f);
	return FMath::BiLerp(High[J * W + I], High[J * W + I + 1], High[(J + 1) * W + I], High[(J + 1) * W + I + 1], X, Y);
}

// ---------------------------------------------------------------- the ground

ATideLand::FSpot ATideLand::Look(FVector2D World) const
{
	FSpot S;
	const FVector2D B = ToBoard(World);
	const Tide::Point P{ float(B.X), float(B.Y) };
	const Tide::Island& Isle = Tide::Islands[Map];
	constexpr float M = Unit * .01f;
	S.In = Tide::Inland(Map, P) * M;
	for (size_t Which = 0; Which < Form.Roads.size(); ++Which)
	{
		const Tide::Trail& Road = Form.Roads[Which];
		for (size_t i = 1; i < Road.Nodes.size(); ++i)
		{
			const Tide::Point A = Road.Nodes[i - 1], D = Road.Nodes[i] - A, E = P - A;
			const float L = FMath::Max(D.X * D.X + D.Y * D.Y, .01f);
			const float T = FMath::Clamp((D.X * E.X + D.Y * E.Y) / L, 0.f, 1.f), Far = FMath::Sqrt(FMath::Square(E.X - D.X * T) + FMath::Square(E.Y - D.Y * T)) * M;
			if (Far >= S.Road) continue;
			S.Road = Far; S.Way = int32(Which);
			S.Along = (Road.Lengths[i - 1] + FMath::Sqrt(L) * T) * M;
			S.Side = (E.Y * D.X - E.X * D.Y) / FMath::Sqrt(L) * M;
		}
		// The tank stands on firm ground, also where the road ends close to the shore.
		S.In = FMath::Max(S.In, 13.f - Tide::Distance(P, Road.Nodes.back()) * M);
	}
	for (const FCape& K : Capes) S.In = FMath::Max(S.In, K.Radius - float(FVector2D::Distance(B, K.At)) * M);
	for (const Tide::Pool& W2 : Isle.Pools) S.Pool = FMath::Min(S.Pool, (Tide::Distance(P, W2.At) - W2.Radius) * M);
	// Nothing grows or lies in the water, nor on what an island's rule needs.
	S.Kept = S.Pool;
	if (const Tide::Custom& Rule = Tide::CustomOf(Map); Rule.What != Tide::Quirk::Floes) for (const Tide::Pool& W2 : Rule.Where) S.Kept = FMath::Min(S.Kept, (Tide::Distance(P, W2.At) - (Rule.What == Tide::Quirk::Cord ? Tide::SocketRoom * .6f : W2.Radius + 10)) * M);
	S.bOver = S.Road < 30.f && Form.BridgeAt(S.Way, S.Along);
	S.Lift = Lift(B, S);
	return S;
}

int32 ATideLand::GridAt(FVector2D World) const
{
	const int32 I = FMath::Clamp(int32(Algo::UpperBound(Cols, float(World.Y))) - 1, 0, W - 1), J = FMath::Clamp(int32(Algo::UpperBound(Rows, float(World.X))) - 1, 0, H - 1);
	return J * W + I;
}

bool ATideLand::Hilly() const { return Hills > 0.f && !Form.Pegs.empty(); }

float ATideLand::Lift(FVector2D Board, const FSpot& S) const
{
	if (!Hilly()) return 0.f;
	const FWaves V(ToWorld(Board), Map);
	// Around each peg the land is nearly level, and halfway to the next one it falls steeply: terraces.
	const FVector2D B = Board + FVector2D(14.f * V.N, 14.f * V.M);
	// A cliff all around, close to the edge of what can be built on, and the beach below it.
	float High_ = S.In > -6.f ? Form.Land({ float(B.X), float(B.Y) }) * Smooth(-4.2f, -.4f, S.In + .7f * V.N + .5f * V.M) : 0.f;
	// Water inside the island lies in a gorge.
	if (S.Pool < 4.f) High_ *= Smooth(-.4f, 2.6f, S.Pool + .5f * V.N);
	// Below a bridge the ground is what it would be without one.
	if (S.Road > Half + 5.f || S.bOver) return Hills * High_;
	return Hills * FMath::Lerp(Form.Way({ float(Board.X), float(Board.Y) }), High_, Smooth(Half + 1.2f, Half + 5.f, S.Road));
}

float ATideLand::Deck(FVector2D Board) const
{
	if (Decks.IsEmpty()) return -1.e6f;
	const FVector2D P = ToWorld(Board);
	const int32 I = FMath::Clamp(int32(Algo::UpperBound(Cols, float(P.Y))) - 1, 0, W - 2), J = FMath::Clamp(int32(Algo::UpperBound(Rows, float(P.X))) - 1, 0, H - 2);
	float Sum = 0.f; int32 All = 0;
	for (const int32 K : { J * W + I, J * W + I + 1, (J + 1) * W + I, (J + 1) * W + I + 1 }) if (Decks[K] > -1.e5f) { Sum += Decks[K]; ++All; }
	return All > 1 ? Sum / All : -1.e6f;
}

/** A block of one metre in one colour, for the wood of the bridges: the paint takes its colour from the corners. */
static UStaticMesh* Block(UObject* Owner_, uint32 Dye)
{
	FMeshDescription Mesh; FStaticMeshAttributes Looks(Mesh); Looks.Register(); Looks.GetVertexInstanceUVs().SetNumChannels(1);
	const FPolygonGroupID Group = Mesh.CreatePolygonGroup(); Looks.GetPolygonGroupMaterialSlotNames()[Group] = "Wood";
	const FVector4f Colour{ FLinearColor(Hex(Dye).ToFColor(false)) };
	for (int32 F = 0; F < 6; ++F)
	{
		FVector3f N(0), U(0); N[F / 2] = F % 2 ? 1.f : -1.f; U[(F / 2 + 1) % 3] = 1.f; const FVector3f V = FVector3f::CrossProduct(N, U);
		FVertexInstanceID C[4];
		for (int32 K = 0; K < 4; ++K)
		{
			const float A = K == 1 || K == 2 ? 50.f : -50.f, B = K > 1 ? 50.f : -50.f;
			const FVertexID P = Mesh.CreateVertex(); Looks.GetVertexPositions()[P] = N * 50.f + U * A + V * B;
			C[K] = Mesh.CreateVertexInstance(P);
			Looks.GetVertexInstanceNormals()[C[K]] = N; Looks.GetVertexInstanceTangents()[C[K]] = U; Looks.GetVertexInstanceBinormalSigns()[C[K]] = 1.f; Looks.GetVertexInstanceColors()[C[K]] = Colour;
			Looks.GetVertexInstanceUVs().Set(C[K], 0, FVector2f(A * .01f + .5f, B * .01f + .5f));
		}
		Mesh.CreateTriangle(Group, { C[0], C[2], C[1] }); Mesh.CreateTriangle(Group, { C[0], C[3], C[2] });
	}
	UStaticMesh* Made = NewObject<UStaticMesh>(Owner_, NAME_None, RF_Transient);
#if WITH_EDITORONLY_DATA
	Made->GetStaticMaterials().Add(FStaticMaterial(nullptr, "Wood", "Wood"));
#else
	Made->GetStaticMaterials().Add(FStaticMaterial(nullptr, "Wood"));
#endif
	UStaticMesh::FBuildMeshDescriptionsParams How; How.bFastBuild = true; How.bCommitMeshDescription = false; How.bMarkPackageDirty = false; How.bAllowCpuAccess = true; Made->bAllowCPUAccess = true;
	if (!Made->BuildFromMeshDescriptions({ &Mesh }, How) || !Made->GetRenderData()) return nullptr;
	if (!Made->GetBodySetup()) Made->CreateBodySetup();
	if (UBodySetup* Body = Made->GetBodySetup()) { Body->AggGeom.EmptyElements(); Body->AggGeom.BoxElems.Add(FKBoxElem(100.f)); Body->InvalidatePhysicsData(); Body->CreatePhysicsMeshes(); }
	for (FStaticMaterial& Worn : Made->GetStaticMaterials()) if (!Worn.UVChannelData.bInitialized) Worn.UVChannelData = FMeshUVChannelInfo(1.f);
	return Made;
}

/** Bridges: planks across the road, beams below, posts down to the ground and a rope along each side. */
void ATideLand::BuildBridges()
{
	if (!Hilly()) return;
	const float Cut = Deep + .3f * FMath::Min(Hills, 1.f);
	TArray<FTransform> Wood, Pale, Dark;
	const auto Beam = [](TArray<FTransform>& To, FVector A, FVector B, float Wide, float Thick)
	{
		const FVector D = B - A; const double L = D.Size(); if (L < 1.) return;
		To.Add(FTransform(FRotationMatrix::MakeFromXZ(D / L, FMath::Abs(D.Z / L) > .9 ? FVector::ForwardVector : FVector::UpVector).ToQuat(), (A + B) * .5, FVector(L, Wide, Thick) * .01));
	};
	for (int32 R = 0; R < int32(Form.Roads.size()); ++R)
	{
		const Tide::Trail& Road = Form.Roads[R]; const float Long = Road.Length * Tide::Shape::Metre;
		const auto At = [&](float M, float Off, float Up)
		{
			const Tide::Point P = Road.At(M / Tide::Shape::Metre), S = Road.Side(M / Tide::Shape::Metre);
			return FVector(ToWorld(FVector2D(P.X + S.X * Off / Tide::Shape::Metre, P.Y + S.Y * Off / Tide::Shape::Metre)), (Hills * Form.ClimbAt(R, M) - Cut + .05f + Up) * 100.f);
		};
		constexpr float Wide = Half + .55f;
		const auto Over = [&](float M) { return M >= 0.f && M <= Long && Form.BridgeAt(R, M); };
		FVector Was[2]; bool bWas = false; float Next = 0.f; int32 N = 0;
		for (float M = 0.f; M < Long; M += .5f)
		{
			// A little further than the gap, so that no light falls between bridge and land.
			if (!Over(M) && !Over(M - 1.6f) && !Over(M + 1.6f)) { bWas = false; Next = M; continue; }
			const float Skew = .07f * FMath::Sin(M * 7.3f), Lie = .012f * FMath::Sin(M * 12.9f);
			Beam(FMath::Frac(FMath::Sin(M * 91.7f) * 437.5f) < .4f ? Pale : Wood, At(M, -Wide + Skew, Lie - .05f), At(M, Wide + Skew, -Lie - .05f), 45.f, 10.f);
			if (M < Next) continue;
			Next = M + 4.f; ++N;
			for (int32 K = 0; K < 2; ++K)
			{
				const float Side = K ? 1.f : -1.f; const FVector Foot = At(M, Side * (Wide + .1f), 0.f), Rail = Foot + FVector(0, 0, 105.f);
				const float Floor = High[GridAt(FVector2D(Foot))];
				Beam(Dark, FVector(Foot.X, Foot.Y, FMath::Min(Floor, Foot.Z) - 60.f), Rail + FVector(0, 0, 22.f), 34.f, 34.f);
				if (bWas)
				{
					Beam(Dark, Was[K] - FVector(0, 0, 130.f), Rail - FVector(0, 0, 130.f), 26.f, 34.f); // the long beam under the planks
					const FVector Mid = (Was[K] + Rail) * .5 - FVector(0, 0, 22.f); // the rope hangs through
					Beam(Pale, Was[K], Mid, 9.f, 9.f); Beam(Pale, Mid, Rail, 9.f, 9.f);
					if (Foot.Z - Floor > 450.f) Beam(Dark, FVector(Was[K].X, Was[K].Y, FMath::Max(Floor, Foot.Z - 900.f)), Foot - FVector(0, 0, 40.f), 20.f, 20.f); // braces where it's high
				}
				Was[K] = Rail;
			}
			bWas = true;
			Beam(Dark, At(M, -Wide - .1f, -.35f), At(M, Wide + .1f, -.35f), 30.f, 30.f);
		}
	}
	const FPlanks& Kind = Theme(Map).Bridge;
	Blocks(Kind.Wood, Wood); Blocks(Kind.Pale, Pale); Blocks(Kind.Posts, Dark);
}

/** Painted boards, all of one colour. */
void ATideLand::Blocks(uint32 Dye, const TArray<FTransform>& Where)
{
	if (Where.IsEmpty()) return;
	UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this);
	C->SetupAttachment(RootComponent);
	C->SetStaticMesh(Block(this, Dye));
	C->SetMaterial(0, Cast<UMaterialInterface>(Asset(TEXT("Materials/MI_Salted_cedar"))));
	C->SetCollisionProfileName("BlockAll"); // cars drive over the planks
	C->SetCanEverAffectNavigation(false); C->SetGenerateOverlapEvents(false);
	C->RegisterComponent();
	C->AddInstances(Where, false, true);
	Things.Add(C);
}

/** A big stage that faces the player: boards, steps, a curtain in folds and a golden frame with lamps. */
void ATideLand::BuildStage()
{
	const FVector2D Where = Theme(Map).Stage; if (Where.IsZero()) return;
	const FVector Foot(ToWorld(Where), Height(Where) - 40.f);
	constexpr uint32 Gold = 0xf0b030, Red = 0xb01f34, Deep_ = 0x7c1230, Plank = 0xc88a4c, Pale = 0xe2b070, Lamp = 0xfff0b0;
	TMap<uint32, TArray<FTransform>> All;
	// Away from the player, to the right and up, in metres; then how big
	const auto Put_ = [&](uint32 Dye, float Back, float Right, float Up, float Depth, float Width, float Tall, float Lean = 0.f) { All.FindOrAdd(Dye).Add(FTransform(FRotator(0, 0, Lean), Foot + FVector(Back, Right, Up) * 100.f, FVector(Depth, Width, Tall))); };
	for (int32 I = 0; I < 14; ++I) Put_(I % 2 ? Plank : Pale, -5.5f + I * .9f, 0, 3.f, .86f, 27, .25f);
	for (int32 I = 0; I < 18; ++I) Put_(I % 2 ? Red : Deep_, -6.f, -12.75f + I * 1.5f, 1.4f, .3f + .12f * (I % 2), 1.5f, 3.f);
	Put_(Gold, -6.15f, 0, 3.05f, .4f, 27.4f, .5f);
	for (const float S : { -1.f, 1.f }) { Put_(Deep_, 0, S * 13.3f, 1.4f, 12.4f, .4f, 3.f); Put_(Gold, 6.f, S * 13.4f, 7.5f, 1.2f, 1.2f, 15); Put_(Gold, 6.f, S * 13.4f, 15.4f, 1.9f, 1.9f, 1.1f); }
	for (int32 I = 0; I < 4; ++I) Put_(I % 2 ? Plank : Pale, -8.6f + I * .75f, 0, .35f + I * .7f, .8f, 9, .7f);
	// The curtain hangs in folds, and its top swings from hook to hook.
	for (int32 I = 0; I < 26; ++I) Put_(I % 2 ? Red : Deep_, 6.5f + .25f * (I % 2), -12.5f + I, 8.4f, .5f, 1.05f, 11.4f);
	for (int32 I = 0; I < 12; ++I) Put_(Red, 5.8f, -11.9f + I * 2.17f, 13.2f - .7f * FMath::Abs(FMath::Sin(I * 1.57f)), .5f, 2.3f, 1.8f, I % 2 ? 14.f : -14.f);
	Put_(Gold, 6.f, 0, 14.6f, 1.f, 27, .9f);
	for (int32 I = 0; I < 13; ++I) { Put_(Lamp, 5.3f, -12.f + I * 2.f, 14.6f, .5f, .7f, .7f, 45.f); Put_(Lamp, -6.5f, -12.f + I * 2.f, 3.05f, .4f, .5f, .5f, 45.f); }
	for (const auto& Set : All) Blocks(Set.Key, Set.Value);
}

float ATideLand::Stand(FVector2D Board) const
{
	if (const double Jump = ATideIslandShow::Leap(*this, { float(Board.X), float(Board.Y) }); Jump != 0.) return Jump;
	if (const float Up = ATideIslandShow::Raised(*this, { float(Board.X), float(Board.Y) }); Up > -1.e5f) return Up;
	float Top = Height(Board);
	if (!Hilly()) return Top;
	// Surfers and the tank are always on the road, and that's smooth.
	for (const Tide::Trail& Road : Form.Roads) if (Road.From({ float(Board.X), float(Board.Y) }) < 50.f) return Top;
	for (int32 I = 0; I < 8; ++I) Top = FMath::Max(Top, Height(Board + FVector2D(24, 0).GetRotated(I * 45.f)));
	return Top;
}

float ATideLand::Slope(FVector2D World) const
{
	const auto At = [&](float X, float Y) { return Height(ToBoard(World + FVector2D(X, Y))); };
	return FMath::Sqrt(FMath::Square(At(90, 0) - At(-90, 0)) + FMath::Square(At(0, 90) - At(0, -90))) / 180.f;
}

float ATideLand::Rise(FVector2D World, const FSpot& S) const
{
	const float Cut = Deep + (Hilly() ? .3f * FMath::Min(Hills, 1.f) : 0.f); // between hills the road is cut into the ground
	const FWaves V(World, Map);
	// The shore winds in and out, but never inside the land the board knows.
	// Rocks in the open sea have next to no beach, and deep water in between.
	const bool bRocks = Tide::CustomOf(Map).What == Tide::Quirk::Rocks;
	const float Out = (bRocks ? .28f : 1.f) * (Beach + 1.9f * V.M + .5f * V.N + 1.6f * FMath::Sin(V.X * .105f + V.Y * .06f) + 1.2f * FMath::Cos(V.Y * .19f - V.X * .05f));
	const float D = S.In + Out; // metres from the water's edge
	const float Meadow = .10f * V.M + .035f * V.N + .5f * Smooth(1.5f, 5.f, S.In) * Smooth(11.f, 5.f, S.In) * Smooth(7.f, 11.f, S.Road) * (.5f + .5f * V.M);
	float Z;
	if (D > 0.f) Z = FMath::Lerp(Water + .02f + .05f * D + .02f * V.N, Meadow, Smooth(0.f, Out + 2.6f, D + .35f * V.N));
	else
	{
		// Shallows as wide as on the Coast, then it drops.
		const float Reef = 13.f + 5.f * FMath::Sin(V.X * .06f - V.Y * .045f) + 3.f * V.M;
		Z = Water - (bRocks ? .5f : .11f) * FMath::Min(-D, Reef) - 6.f * Smooth(Reef - 5.f, Reef + 20.f, -D) + .05f * V.N;
	}
	for (const FBank& K : Dry)
	{
		const float Away = FVector2D::Distance(World, ToWorld(K.At)) * .01f + 1.6f * V.M + .5f * V.N + 1.5f * FMath::Sin(V.X * .16f);
		const float Up = Away < K.Radius ? Water + K.High * Smooth(K.Radius, K.Radius * .35f, Away) : Water - .12f * FMath::Min(Away - K.Radius, 9.f) - 6.f * Smooth(6.f, 26.f, Away - K.Radius);
		Z = FMath::Max(Z, Up);
	}
	// Water nobody can build on: the sea comes up in it.
	if (S.Pool < 4.f) Z = FMath::Lerp(Water - 1.3f, Z, Hilly() ? Smooth(-1.1f, 1.1f, S.Pool + .25f * V.N) : Smooth(-2.2f, .9f, S.Pool + .3f * V.N));
	// Where a road leaves the land, it goes on over a bar of sand.
	if (S.Along > 16.f && !Hilly()) Z = FMath::Max(Z, -.16f - .24f * FMath::Max(S.Road - Half - 1.2f, 0.f) + .04f * V.N - 2.2f * Smooth(34.f, 16.f, S.Along) * Smooth(1.f, -3.f, S.In));
	// Turf bulges a little where the road was cut into it.
	Z += .13f * Smooth(Half + .5f, Half + 1.4f, S.Road) * Smooth(Half + 3.2f, Half + 1.4f, S.Road) * Smooth(-1.f, 2.f, S.In);
	// The road is pressed into the meadow, with a soft bank on both sides. Any steeper, and a real car that leaves the road takes off.
	const float Bed = FMath::Min(Z, FMath::Max(-Cut + .02f * V.N, Water - .3f));
	const float Bridge = FMath::Max(Smooth(16.f, 34.f, S.Along), Smooth(-3.f, 1.f, S.In));
	const float Way = S.bOver && Hilly() ? 0.f : Smooth(Half + (Hilly() ? 2.9f : 1.5f), Half - .2f, S.Road + .22f * V.N + .1f * V.Q);
	const float Top = FMath::Lerp(Z, FMath::Lerp(Bed, -Cut + .02f * V.N, Bridge), Way);
	// The floor of the sea ends somewhere. It sinks out of sight before that, or its edge would be a line in the water.
	const float Rim = FMath::Min(FMath::Min(World.Y - West, East - World.Y), FMath::Min(World.X - South, North - World.X)) * .01f;
	return (Top - 60.f * FMath::Square(Smooth(26.f, 0.f, Rim)) * Smooth(Water - 2.5f, Water - 5.f, Top) + S.Lift) * 100.f;
}

/** How much of a painted pattern is at a place, from 0 to 1. X is metres away from the player, Y to the right. */
static float Pattern(const FDrawn& D, FVector2D From)
{
	const FVector2D P = From.GetRotated(-D.Turn) * 2. / D.Wide; const float X = P.Y, Y = P.X, R = P.Size(); if (R > 1.45f) return 0.f;
	const float Soft_ = 1.1f / D.Wide, A = FMath::Atan2(X, Y); // half a metre, which is as sharp as the ground can be
	const auto In = [Soft_](float Far) { return Smooth(Soft_, -Soft_, Far); }; // inside where Far is below 0
	const auto Band = [&](float Where, float Half_) { return In(FMath::Abs(R - Where) - Half_); };
	const auto Spikes = [&](float Many, float Short, float Long) { const float T = FMath::Abs(FMath::Frac(A * Many / (2.f * PI) + .5f) - .5f) * 2.f; return In((R - FMath::Lerp(Long, Short, FMath::Pow(T, .6f))) * .6f); };
	switch (D.What)
	{
	case EDraw::Ring: return Band(.9f, .07f);
	case EDraw::Target: return FMath::Max3(Band(.92f, .06f), Band(.6f, .09f), In(R - .25f));
	case EDraw::Star: return Spikes(5, .4f, 1.f);
	case EDraw::Sun: return FMath::Max(In(R - .5f), Spikes(12, .5f, 1.f) * In(.58f - R));
	case EDraw::Compass: return FMath::Max3(Band(.82f, .035f), Spikes(4, .16f, 1.05f), .65f * Spikes(8, .2f, .7f));
	case EDraw::Spiral: { const float Arm = FMath::Abs(FMath::Frac(R * 3.2f - A / (2.f * PI)) - .5f) * 2.f; return R > 1.f ? 0.f : In((Arm - .5f) * .3f); }
	case EDraw::Checks: return FMath::Max(FMath::Abs(X), FMath::Abs(Y)) > 1.f ? 0.f : (FMath::FloorToInt((X + 1.f) * 4.f) + FMath::FloorToInt((Y + 1.f) * 4.f)) & 1;
	case EDraw::Stripes: return Smooth(1.4f, .9f, R) * In((FMath::Abs(FMath::Frac(X * D.Wide / 9.f) - .5f) - .25f) * 9.f / D.Wide);
	case EDraw::Waves: return Smooth(1.3f, .8f, R) * In((FMath::Abs(FMath::Frac(R * D.Wide / 5.f) - .5f) - .2f) * 5.f / D.Wide);
	case EDraw::Landing: return FMath::Max3(Band(.9f, .06f), In(FMath::Max(FMath::Abs(FMath::Abs(X) - .32f) - .09f, FMath::Abs(Y) - .5f)), In(FMath::Max(FMath::Abs(X) - .32f, FMath::Abs(Y) - .08f)));
	case EDraw::Heart: { const float U = FMath::Abs(X) * 1.15f, V = Y * 1.15f - .55f * FMath::Sqrt(U) + .1f; return In(FMath::Sqrt(U * U + V * V) - .82f); }
	case EDraw::Crown: { const float Teeth = .05f + .62f * FMath::Abs(FMath::Frac(X * 1.5f + .25f + .25f) - .5f) * 2.f; return In(FMath::Max3(FMath::Abs(X) - .95f, -.6f - Y, Y - Teeth)); }
	}
	return 0.f;
}

FLinearColor ATideLand::Paint(FVector2D World, const FSpot& S, float Up, float Steep) const
{
	// The Coast's own recipe, with heights counted from the water.
	const FTheme& L = Theme(Map);
	const FWaves V(World, Map);
	const float N = V.N, M = V.M, Q = V.Q, X = V.X, Y = V.Y, H0 = Up * .01f - Water - S.Lift;
	FLinearColor Grass = Mix(Hex(L.LawnA), Hex(L.LawnB), Smooth(-.62f, .8f, M + .31f * N + .12f * Q + .24f * FMath::Sin(.22f * Y + .08f * X)));
	Grass = Mix(Grass, Hex(L.Shade), L.Shady * Smooth(.1f, .95f, Noise(X * .38f + 78.f, Y * .34f)));
	const FLinearColor Mud = Mix(Hex(L.MudA), Hex(L.MudB), Smooth(-.6f, .6f, Q + N));
	FLinearColor Sand = Mix(Hex(L.SandA), Hex(L.SandB), Smooth(-.6f, .6f, M + .4f * N + .3f * Q));
	Sand = Mix(Sand, Mix(Hex(L.WetA), Hex(L.WetB), Smooth(-.5f, .5f, N + Q)), Smooth(.42f, .16f, H0 + .06f * N) * Smooth(-.9f, -.25f, H0));
	// Seagrass in dark patches, with bare lanes between them, so that the shallows have a floor one can see
	if (H0 < -.5f) Sand = Mix(Sand, Hex(L.Weed), .8f * Smooth(-.6f, -1.3f, H0) * Smooth(.12f, .5f, Noise(X * .31f + 11.f, Y * .36f) + .35f * N + .2f * Q));
	Sand = Mix(Sand, Hex(L.DeepC), Smooth(-1.5f, -6.f, H0));
	// Seen from 400 m, soft paint looks out of focus next to the towers. So every point gets a dab of its own, longer along the wind, like the tips of the grass.
	const auto Dab = [](float P, float R) { const float K = FMath::Sin(P * 127.1f + R * 311.7f) * 43758.547f; return K - FMath::FloorToFloat(K); };
	const float Grit = Dab(FMath::RoundToFloat(World.X / 37.f), FMath::RoundToFloat(World.Y / 37.f)) - .5f, Tuft = Dab(FMath::FloorToFloat((World.X + World.Y) / 90.f), FMath::FloorToFloat((World.X - World.Y) / 210.f)) - .5f;
	Grass = Grass * (1.f + .30f * Grit + .22f * Tuft);
	Sand = Sand * (1.f + .09f * Grit);
	Grass.A = L.LawnAlpha; Sand.A = L.SandAlpha;
	// Grass gives way to sand where the ground starts to fall.
	FLinearColor C = Mix(Grass, Sand, Smooth(1.1f, -.9f, S.In + 1.1f * M + .8f * N + .35f * Q));
	if (Hilly())
	{
		// Steep ground is bare rock in layers, dark in the cracks, with grass hanging over the edge.
		const float Layer = .5f + .5f * FMath::Sin((Up * .01f + .8f * N + .5f * M) * 1.35f);
		FLinearColor Rock = Mix(Hex(L.RockA), Hex(L.RockB), Layer * .75f + .25f * Smooth(-.6f, .6f, Q));
		Rock = Rock * (1.f + .1f * Grit); Rock.A = 1.f; // on a wall every point is a metre high, and more would look like combed hair
		// Small banks get no stones, so they stay meadow.
		float Bare = Smooth(.86f, 1.12f, Steep + .12f * N + .1f * Q) * Smooth(-11.f, -8.f, H0);
		if (Bare > 0.f && Walls > 0.f && L.Stone != EStone::Model)
		{
			const auto At = [&](double X_, double Y_) { return double(Height(ToBoard(World + FVector2D(X_, Y_)))); };
			const FVector2D Down = FVector2D(At(-120, 0) - At(120, 0), At(0, -120) - At(0, 120)).GetSafeNormal();
			Bare *= Smooth(290.f, 400.f, float(At(-Down.X * 320., -Down.Y * 320.) - At(Down.X * 320., Down.Y * 320.)));
		}
		C = Mix(C, Rock, Bare * (S.bOver ? 1.f : Smooth(Half + .2f, Half + 1.f, S.Road)));
	}
	// What somebody mowed, raked or painted into it
	if (Patterns > 0.f && S.In > -7.f) for (const FDrawn& D : L.Drawn) if (const float How = Pattern(D, (World - ToWorld(D.At)) * .01f); How > 0.f) { FLinearColor Dye = Hex(D.Dye) * (1.f + .22f * Grit + .14f * Tuft); Dye.A = C.A; C = Mix(C, Dye, FMath::Min(How * D.Strong * Patterns, 1.f)); }
	const float Close = S.bOver && Hilly() ? 1.e3f : S.Road;
	// The road: warm trail, darker tracks, a ragged earthy rim.
	FLinearColor Trail = Mix(Hex(L.TrailA), Hex(L.TrailB), Smooth(-1.5f, .5f, M + .46f * N));
	const float A = S.Along, T = S.Side;
	// Two tyre tracks that wander a little and fade in and out, and a paler crown between them. More of them look like planks from high up.
	const float Ruts = FMath::Abs(FMath::Abs(T + .45f * FMath::Sin(A * .21f) + .2f * FMath::Sin(A * .49f)) - 1.65f);
	Trail = Mix(Trail, Mud, .5f * Smooth(.75f, .2f, Ruts + .25f * Q) * Smooth(-1.3f, .2f, N + M + .3f * Q));
	Trail = Trail * (1.f + .16f * Grit);
	Trail.A = L.RoadAlpha;
	FLinearColor Rim = Mud; Rim.A = L.RoadAlpha;
	const float Edge = Close + .16f * N + .14f * Q + .16f * Grit, Dry_ = Smooth(.15f, .75f, H0);
	C = Mix(C, Rim, .85f * Dry_ * Smooth(Half + .8f, Half + .35f, Edge));
	C = Mix(C, Trail, Dry_ * Smooth(Half + .12f, Half - .28f, Edge) * FMath::Lerp(1.f, .72f, Smooth(-Water - .2f, .3f, H0)));
	if (S.Pool < 5.f) C = Mix(C, Sand, (Hilly() ? .7f : 1.f) * Smooth(Hilly() ? 1.3f : 2.4f, Hilly() ? .2f : .9f, S.Pool + .5f * N));
	const float Alpha = FMath::Clamp(C.A, 0.f, 1.f);
	// The big maps' ground keeps its colours as plain light, and the paint material makes them deeper once more. Without the same step the island looks pale next to them.
	FLinearColor Out(C.GetClamped().ToFColor(false));
	Out.A = Alpha;
	return Out;
}

void ATideLand::BuildGround()
{
	High.SetNumUninitialized(W * H);
	TArray<FSpot> Spots; Spots.SetNumUninitialized(W * H);
	const auto At = [](int32 I, int32 J) { return FVector2D(Rows[J], Cols[I]); };
	Decks.Init(-1.e6f, W * H);
	const float Cut = Deep + (Hilly() ? .3f * FMath::Min(Hills, 1.f) : 0.f);
	ParallelFor(H, [&](int32 J)
	{
		for (int32 I = 0; I < W; ++I)
		{
			FSpot& S = Spots[J * W + I]; S = Look(At(I, J)); High[J * W + I] = Rise(At(I, J), S);
			if (S.bOver && Hilly() && S.Road < Half + 1.f) Decks[J * W + I] = (Hills * Form.ClimbAt(S.Way, S.Along) - Cut + .05f) * 100.f;
		}
	});

	TArray<FVector3f> Up; TArray<FVector4f> Dye; Up.SetNumUninitialized(W * H); Dye.SetNumUninitialized(W * H);
	ParallelFor(H, [&](int32 J)
	{
		for (int32 I = 0; I < W; ++I)
		{
			const int32 A = FMath::Max(I - 1, 0), B = FMath::Min(I + 1, W - 1), C = FMath::Max(J - 1, 0), D = FMath::Min(J + 1, H - 1);
			const float North_ = (High[D * W + I] - High[C * W + I]) / (Rows[D] - Rows[C]), East_ = (High[J * W + B] - High[J * W + A]) / (Cols[B] - Cols[A]);
			Up[J * W + I] = FVector3f(-North_, -East_, 1.f).GetSafeNormal();
			Dye[J * W + I] = FVector4f(Paint(At(I, J), Spots[J * W + I], High[J * W + I], FMath::Sqrt(North_ * North_ + East_ * East_)));
		}
	});

	const TCHAR* Paved = Theme(Map).Road;
	FPlainMesh Mesh;
	Mesh.UvSets = 2; Mesh.bExactUvs = true; // half the bits are too few for metres along a road
	Mesh.Corners.SetNum(W * H);
	ParallelFor(H, [&](int32 J)
	{
		for (int32 I = 0; I < W; ++I)
		{
			const int32 K = J * W + I; const FVector2D P = At(I, J);
			FStaticMeshBuildVertex& C = Mesh.Corners[K];
			C.Position = FVector3f(P.X, P.Y, High[K]);
			C.TangentX = FVector3f(1, 0, 0); C.TangentZ = Up[K]; C.TangentY = FVector3f::CrossProduct(Up[K], C.TangentX).GetSafeNormal();
			C.Color = FLinearColor(Dye[K]).ToFColor(true);
			// The snow draws its piste from these: metres from its middle, with the edge at 6.85, and metres along. The second layer is for round jumps and lips, there are none.
			C.UVs[0] = FVector2f(FMath::Min(Spots[K].Road * 6.85f / Half, 400.f) * (Spots[K].Side < 0.f ? -1.f : 1.f), 1.f - FMath::Min(Spots[K].Along, 900.f)); C.UVs[1] = FVector2f(900.f, -899.f);
		}
	});
	Mesh.Triangles.SetNum(Paved ? 2 : 1);
	Mesh.Triangles[0].Reserve(W * H * 6);
	for (int32 J = 0; J + 1 < H; ++J)
		for (int32 I = 0; I + 1 < W; ++I)
		{
			const uint32 A = J * W + I, B = A + 1, C = A + W, D = C + 1;
			const auto On = [&](uint32 K) { return Spots[K].Road < Half + .25f && Spots[K].In > -3.f && !Spots[K].bOver; };
			TArray<uint32>& T = Mesh.Triangles[Paved && On(A) && On(B) && On(C) && On(D) ? 1 : 0];
			// Split along the flatter way, so banks and shores don't look like teeth.
			if (FMath::Abs(High[A] - High[D]) < FMath::Abs(High[B] - High[C])) T.Append({ A, B, D, A, D, C });
			else T.Append({ A, B, C, B, D, C });
		}

	UStaticMesh* Made = NewObject<UStaticMesh>(this, NAME_None, RF_Transient);
#if WITH_EDITORONLY_DATA
	Made->GetStaticMaterials().Add(FStaticMaterial(nullptr, "Ground", "Ground"));
	if (Paved) Made->GetStaticMaterials().Add(FStaticMaterial(nullptr, "Road", "Road"));
#else
	Made->GetStaticMaterials().Add(FStaticMaterial(nullptr, "Ground"));
	if (Paved) Made->GetStaticMaterials().Add(FStaticMaterial(nullptr, "Road"));
#endif
	Made->bAllowCPUAccess = true; // the ground is also what the sea feels and gulls sit on
	if (!FPlainMesh::Make(*Made, { &Mesh })) return;
	for (FStaticMaterial& Worn : Made->GetStaticMaterials()) if (!Worn.UVChannelData.bInitialized) Worn.UVChannelData = FMeshUVChannelInfo(1.f);
	if (UBodySetup* Body = Made->GetBodySetup())
	{
		Body->CollisionTraceFlag = CTF_UseComplexAsSimple;
#if WITH_EDITOR
		// Unreal names a ground without simple shapes the same as any other, and the editor's cache would hand every island the first one's hills. So its heights are its name.
		Body->InvalidatePhysicsData();
		Body->BodySetupGuid = FGuid::NewGuidFromHash(FBlake3::HashBuffer(High.GetData(), High.Num() * High.GetTypeSize()));
#endif
		Harden(Made);
	}

	Ground = NewObject<UStaticMeshComponent>(this);
	Ground->SetupAttachment(RootComponent);
	Ground->SetStaticMesh(Made);
	const auto Worn = [this](const TCHAR* Name)
	{
		// The paint's own mottling is made for a driver's eyes. From up here a finer and fainter one looks sharper.
		UMaterialInstanceDynamic* Paint = UMaterialInstanceDynamic::Create(Cast<UMaterialInterface>(Asset(Name)), this);
		if (Paint) { Paint->SetScalarParameterValue("Freq", 1.7f * Strokes); Paint->SetScalarParameterValue("Mottle", .6f); }
		return Paint;
	};
	Ground->SetMaterial(0, Worn(Theme(Map).Ground));
	if (Paved) Ground->SetMaterial(1, Worn(Paved));
	Ground->SetCollisionProfileName("BlockAll");
	Solid(*Ground);
	Ground->SetCanEverAffectNavigation(false);
	Ground->RegisterComponent();
}

// ---------------------------------------------------------------- what stands on it

void ATideLand::Harden(UStaticMesh* Made)
{
	UBodySetup* Body = Made ? Made->GetBodySetup() : nullptr; if (!Body) return;
	Soon.Add(Body);
	Body->CreatePhysicsMeshesAsync(FOnAsyncPhysicsCookFinished::CreateWeakLambda(this, [this, Body](bool)
	{
		TArray<TWeakObjectPtr<UStaticMeshComponent>> Wear;
		if (Soon.RemoveAndCopyValue(Body, Wear)) for (const auto& C : Wear) if (C.IsValid()) C->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
	}));
}

void ATideLand::Firm()
{
	UBodySetup* Body = Ground && Ground->GetStaticMesh() ? Ground->GetStaticMesh()->GetBodySetup() : nullptr;
	if (!Body || !Soon.Remove(Body)) return;
	Body->AbortPhysicsMeshAsyncCreation();
	Body->CreatePhysicsMeshes();
	Ground->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
}

void ATideLand::Solid(UStaticMeshComponent& C)
{
	if (auto* Wear = C.GetStaticMesh() ? Soon.Find(C.GetStaticMesh()->GetBodySetup()) : nullptr) { C.SetCollisionEnabled(ECollisionEnabled::NoCollision); Wear->Add(&C); }
}

UStaticMesh* ATideLand::Model(const FString& Name)
{
	const bool bFloe = Name.StartsWith(TEXT("Floe/")), bWall = Name.StartsWith(TEXT("Wall/")), bPlinth = Name.StartsWith(TEXT("Plinth/")), bGiant = Name.StartsWith(TEXT("Giant/"));
	if (!bGiant && !bFloe && !bWall && !bPlinth && !Name.StartsWith(TEXT("Stone/"))) return Cast<UStaticMesh>(Asset(Name));
	if (const TObjectPtr<UStaticMesh>* Is = Cuts.Find(Name)) return *Is;
	const auto Cut = [&](UStaticMesh* Made) { Harden(Made); return Cuts.Add(Name, Made); };
	if (bFloe) return Cut(CutStone(this, EStone::Floe, FCString::Atoi(*Name.RightChop(5)), 0x7fb8dc, 0xe2f2ff, 0xf6fbff));
	const FTheme& L = Theme(Map);
	if (bGiant) return Cut(CutStone(this, EStone::Giant, FCString::Atoi(*Name.RightChop(6)), 0, 0, 0));
	if (bPlinth) return Cut(CutStone(this, EStone::Plinth, FCString::Atoi(*Name.RightChop(7)), L.RockA, L.RockB, L.StoneTop));
	return Cut(CutStone(this, L.Stone, FCString::Atoi(*Name.RightChop(bWall ? 5 : 6)), L.RockA, L.RockB, L.StoneTop, bWall));
}

bool ATideLand::Free(FVector2D World, float Gap)
{
	for (const auto& T : Taken) if (FVector2D::DistSquared(T.Key, World) < FMath::Square((T.Value + Gap) * 100.f)) return false;
	return true;
}

void ATideLand::Put(const FString& Mesh, FVector2D World, float Yaw, float Size, float Sink, bool bLean, float Up)
{
	// -TideSizes lists everything bigger than the car on the land, for the islands' Stands.
	static const bool bSizes = FParse::Param(FCommandLine::Get(), TEXT("TideSizes"));
	if (const UStaticMesh* M = bSizes ? Model(Mesh) : nullptr)
	{
		const FBox Box = M->GetBoundingBox(); const FVector Is = Box.GetExtent() * Size / Unit;
		const FVector2D At = ToBoard(World + FVector2D(Box.GetCenter()).GetRotated(Yaw) * Size); const float In = Tide::Inland(Which(), { float(At.X), float(At.Y) });
		if (FMath::Max(Is.X, Is.Y) > 15. && Is.Z > 6. && In > -20.f) UE_LOG(LogTemp, Display, TEXT("Tide size: %d %s %.0f %.0f %.1f %.1f %.1f %.0f %.0f"), Which(), *Mesh, At.X, At.Y, Is.X, Is.Y, Is.Z * 2., Yaw, In);
	}
	const float Z = Up < MAX_flt ? Up : Height(ToBoard(World)) - Sink;
	FQuat Turn(FVector::UpVector, FMath::DegreesToRadians(Yaw));
	if (bLean)
	{
		const auto High_ = [&](float X, float Y) { return Height(ToBoard(World + FVector2D(X, Y))); };
		Turn = FQuat::FindBetweenNormals(FVector::UpVector, FVector(High_(-90, 0) - High_(90, 0), High_(0, -90) - High_(0, 90), 180.).GetSafeNormal()) * Turn;
	}
	Waiting.FindOrAdd(Mesh).Add(FTransform(Turn, FVector(World, Z), FVector(Size)));
	if (const int32 Tree = Mesh.Find(TEXT("Citrus_0")); Tree >= 0 && Theme(Map).bLemons)
	{
		const FString Fruit = FString::Printf(TEXT("Giant/%d"), 10 + FMath::Clamp(Mesh[Tree + 8] - TEXT('0'), 0, 2));
		if (Soft.Contains(Mesh)) Soft.Add(Fruit); // a tower that takes the tree's place takes them too
		Waiting.FindOrAdd(Fruit).Add(FTransform(Turn, FVector(World, Z), FVector(Size)));
	}
}

/** Looks for room behind the island for the houses, and leaves out the small islands that would lie in the way. */
void ATideLand::Settle()
{
	const float M = Unit * .01f;
	Capes.Reset(); Dry.Reset();
	const auto Ships = [&](FVector2D B, float Gap)
	{
		for (const Tide::Trail& R : Form.Roads)
		{
			const Tide::Point A = R.Nodes.front(), I = R.At(30.f), Way = (A - I) * (1.f / FMath::Max(Tide::Distance(A, I), .01f)), Ship = A + Way * 220.f;
			if (Tide::Distance({ float(B.X), float(B.Y) }, Ship) * M < Gap) return true;
		}
		return false;
	};
	const int32 Homes = Theme(Map).Homes.Num();
	for (int32 i = 0; i < Homes; ++i)
		for (float Off = 0.f; Off < 130.f; Off += 13.f)
		{
			// The first one stands in the west, the others follow with room for palms in between.
			const float X = 128.f + i * 1130.f / FMath::Max(Homes - 1, 1) + (i == 2 ? -170.f : 0.f) + Off; float Y = -60.f;
			while (Y < 700.f && Tide::Inland(Map, { X, Y }) < 0.f) Y += 6.f;
			const FVector2D B(X, Y - 26.f); const FSpot S = Look(ToWorld(B));
			if (Y > 420.f || S.Road < 12.5f || Ships(B, 27.f)) continue;
			bool bFree = true; for (const FCape& K : Capes) bFree &= FVector2D::Distance(K.At, B) * M > 15.f;
			if (!bFree) continue;
			Capes.Add({ B, 10.5f }); break;
		}
	for (const FBank& K : Banks())
	{
		if (Tide::Inland(Map, { float(K.At.X), float(K.At.Y) }) * M > -(K.Radius + 9.f) || Ships(K.At, K.Radius + 26.f)) continue;
		Dry.Add(K);
	}
}

/** The weather of the map the island borrows its look from. */
void ATideLand::Evening(float Late, bool bLast)
{
	Hour = FMath::Clamp(Late, 0.f, 1.f);
	Light(bLast);
}

void ATideLand::Light(bool bSky)
{
	FMood L = Theme(Map).Mood; UWorld* World = GetWorld();
	if (Hour > 0.f)
	{
		// Every island gets the same end of its day: two thirds of the way to gold, and then on to a violet dusk. The sun is low then, so flat ground gets most of its light from the sky.
		const FMood Gold{ 13.f, { 1, .6f, .3f }, 2.3f, { 1, .76f, .64f }, { .5f, .25f, .13f }, { 1, .55f, .26f }, { .72f, .48f, .55f }, { .14f, .19f, .5f }, .42f, .5f, .0036f, { .96f, .54f, .34f }, .25f, 8300, .06f, 1.08f, 0, 0 };
		const FMood Dusk{ 10.f, { 1, .44f, .28f }, 2.7f, { .72f, .5f, .95f }, { .3f, .14f, .25f }, { 1, .36f, .24f }, { .5f, .24f, .5f }, { .05f, .06f, .3f }, .4f, .5f, .0042f, { .75f, .32f, .42f }, .1f, 7300, .1f, 1.1f, 0, 0 };
		constexpr float Turns = .66f;
		const float Golden = FMath::Min(Hour / Turns, 1.f), Dark = FMath::Max((Hour - Turns) / (1.f - Turns), 0.f);
		float Part = 0.f;
		const auto Warm = [&Part](FLinearColor& A, const FLinearColor& B) { A = FMath::Lerp(A, B, Part); };
		const auto Move = [&Part](float& A, float B) { A = FMath::Lerp(A, B, Part); };
		const auto To = [&](const FMood& Mood, float How)
		{
			Part = How;
			Warm(L.SunColour, Mood.SunColour); Warm(L.SkyColour, Mood.SkyColour); Warm(L.Bounce, Mood.Bounce); Warm(L.Horizon, Mood.Horizon); Warm(L.Middle, Mood.Middle); Warm(L.Top, Mood.Top); Warm(L.HazeColour, Mood.HazeColour);
			Move(L.Sun, Mood.Sun); Move(L.Sky, Mood.Sky); Move(L.MiddleAt, Mood.MiddleAt); Move(L.Power, Mood.Power); Move(L.Haze, Mood.Haze); Move(L.Exposure, Mood.Exposure); Move(L.Warmth, Mood.Warmth); Move(L.Tint, Mood.Tint); Move(L.Saturation, Mood.Saturation);
		};
		To(Gold, Golden); if (Dark > 0.f) To(Dusk, Dark);
	}
	if (TActorIterator<ADirectionalLight> It(World); It)
	{
		if (!bKnown) { Sun = It->GetActorRotation(); bKnown = true; }
		It->SetActorRotation(FRotator(L.Pitch != 0.f ? L.Pitch : Sun.Pitch, Sun.Yaw + L.Yaw, 0));
		It->GetLightComponent()->SetIntensity(L.Sun); It->GetLightComponent()->SetLightColor(L.SunColour, true);
	}
	for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
		if (UStaticMeshComponent* C = It->GetStaticMeshComponent(); C->GetStaticMesh() && C->GetStaticMesh()->GetName().Contains(TEXT("SkySphere")))
			if (UMaterialInstanceDynamic* Now = Cast<UMaterialInstanceDynamic>(C->GetMaterial(0)) ? Cast<UMaterialInstanceDynamic>(C->GetMaterial(0)) : C->CreateDynamicMaterialInstance(0))
			{
				Now->SetVectorParameterValue("Horizon", L.Horizon); Now->SetVectorParameterValue("Middle", L.Middle); Now->SetVectorParameterValue("Top", L.Top);
				Now->SetScalarParameterValue("Power", L.Power); Now->SetScalarParameterValue("MiddleAt", L.MiddleAt);
			}
	if (TActorIterator<ASkyLight> It(World); It)
	{
		USkyLightComponent* C = It->GetLightComponent();
		C->SetIntensity(L.Sky); C->SetLightColor(L.SkyColour); C->SetLowerHemisphereColor(L.Bounce); if (bSky) C->RecaptureSky();
	}
	if (TActorIterator<AExponentialHeightFog> It(World); It)
	{
		// The camera sits 400 m away here, so the haze only starts behind the island.
		It->GetComponent()->SetFogDensity(L.Haze); It->GetComponent()->SetFogInscatteringColor(L.HazeColour); It->GetComponent()->SetStartDistance(42000.f);
	}
	if (TActorIterator<APostProcessVolume> It(World); It)
	{
		FPostProcessSettings& P = It->Settings;
		P.AutoExposureBias = L.Exposure; P.WhiteTemp = L.Warmth; P.WhiteTint = L.Tint; P.ColorSaturation = FVector4(1, 1, 1, L.Saturation);
		// The island's own colour, and what a sandstorm or a show does to it.
		Gained = Theme(Map).Gain; P.bOverride_ColorGain = true; P.ColorGain = FVector4(Gained.R * Tint.R, Gained.G * Tint.G, Gained.B * Tint.B, 1);
		// The evening also tints what the lights can't: bright places turn to gold, and the shade to violet.
		const double Late = FMath::Clamp(Hour / .66f, 0.f, 1.f), Dark = FMath::Max((Hour - .66f) / .34f, 0.f);
		P.bOverride_ColorGainHighlights = P.bOverride_ColorGainShadows = P.bOverride_ColorGainMidtones = true;
		P.ColorGainHighlights = FVector4(1 + .04 * Late, 1 - .03 * Late - .04 * Dark, 1 - .13 * Late - .02 * Dark, 1);
		P.ColorGainMidtones = FVector4(1 + .03 * Late, 1 - .02 * Late - .06 * Dark, 1 - .05 * Late + .08 * Dark, 1 - .08 * Dark);
		P.ColorGainShadows = FVector4(1, 1 - .08 * Late - .08 * Dark, 1 + .1 * Late + .14 * Dark, 1 + .1 * Late + .2 * Dark); // and never so dark that a tower loses its face
	}
}

float ATideLand::Begins(int32 Island) { return Theme(Island).Starts; }
float ATideLand::Ends(int32 Island) { return Theme(Island).Ends; }

void ATideLand::Tinge(FLinearColor By)
{
	Tint = By;
	if (TActorIterator<APostProcessVolume> It(GetWorld()); It) It->Settings.ColorGain = FVector4(Gained.R * By.R, Gained.G * By.G, Gained.B * By.B, 1);
}

/** Some houses were made where they stand on their own map. Those are moved to their place by their middle and their lowest point. */
void ATideLand::House(const FHome& Home, FVector2D P, float Yaw)
{
	FVector Off = FVector::ZeroVector; float Low = 0.f;
	if (const UStaticMesh* First = Model(Home.Parts[0])) { const FBox B = First->GetBoundingBox(); if (B.GetCenter().Size2D() > B.GetExtent().Size2D()) { Off = FVector(FVector2D(B.GetCenter()).GetRotated(Yaw) * Home.Size, 0); Low = B.Min.Z * Home.Size; } }
	for (const TCHAR* Part : Home.Parts) Put(Part, P - FVector2D(Off), Yaw, Home.Size, 0.f, false, Height(ToBoard(P)) - Home.Sink - Low);
}

/** The things people brought and what the sea left: they come first, plants go around them. */
void ATideLand::Furnish()
{
	const FTheme& L = Theme(Map);
	const auto Take = [this](FVector2D P, float R) { Taken.Emplace(P, R); };
	const auto Any = [this](float A, float B) { return Dice.FRandRange(A, B); };
	const auto Where = [&] { return FVector2D(Any(South + 1500, North - 1500), Any(West + 1500, East - 1500)); };
	for (const Tide::Trail& Road : Form.Roads)
	{
		// The surfers come off a landing ship, as on the Coast. Its bow lies on the beach where each road starts.
		const Tide::Point A = Road.Nodes.front(), B = Road.At(30.f); const FVector2D Bow = ToWorld({ A.X, A.Y }), In = (ToWorld({ B.X, B.Y }) - Bow).GetSafeNormal(), C = Bow - In * 2650.f;
		const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(In.Y, In.X)) + 90.f;
		if (L.Ship.IsEmpty()) for (const TCHAR* Part : { TEXT("Map/Reef_runner_landing_ship"), TEXT("Map/Reef_runner_sail_and_pennants") }) Put(Part, C, Yaw, 1.f, 0.f, false, Level);
		// An island's own ferry: Back is towards the land, and Sink is what lies under the water.
		for (const FPiece& Piece : L.Ship)
		{
			const UStaticMesh* First = Model(Piece.Parts[0]); if (!First) continue;
			const FVector Middle = First->GetBoundingBox().GetCenter() * Piece.Size; const FVector2D Off(FRotator(0, Yaw + Piece.Yaw, 0).RotateVector(FVector(Middle.X, Middle.Y, 0))), Right(-In.Y, In.X);
			for (const TCHAR* Part : Piece.Parts) Put(Part, C + In * Piece.Back * 100.f + Right * Piece.Right * 100.f - Off, Yaw + Piece.Yaw, Piece.Size, 0.f, false, Level - Piece.Sink);
		}
		Take(C, 23.f);
		// Small stones along both sides of the road
		for (float Along = 100.f; Along < Road.Length - 60.f; Along += Any(3.f, 9.f))
		{
			const float Side = Dice.FRand() < .5f ? -1.f : 1.f; const Tide::Point P = Road.At(Along), S = Road.Side(Along); const bool bMiddle = Dice.FRand() < .18f; const float Off = (bMiddle ? Any(-3.f, 3.f) : Any(36.f, 43.f)) * Side;
			const FVector2D Q = ToWorld({ P.X + S.X * Off, P.Y + S.Y * Off });
			if (bMiddle || Look(Q).Road > 4.1f) Put(FString::Printf(TEXT("Map/Shingle_0%d"), Dice.RandHelper(5)), Q, Any(0, 360), bMiddle ? Any(.3f, .6f) : Any(.5f, 1.3f), 2.f, true);
		}
		// Flags show where the road comes ashore, stakes stand on the outside of its bends.
		for (const float Side : { -1.f, 1.f })
		{
			const auto Beside = [&](float Along, float Off) { const Tide::Point P = Road.At(Along), S = Road.Side(Along); return ToWorld(FVector2D(P.X + S.X * Off * Side, P.Y + S.Y * Off * Side)); };
			for (int32 k = 0; k < 2; ++k)
			{
				const FVector2D P = Beside(18.f + 42.f * k, 52.f);
				Put(FString::Printf(TEXT("Map/Port_flag_%d"), 1 + (k * 2 + (Side > 0 ? 1 : 0)) % 4), P, 90.f, 1.7f, 15.f); Take(P, 1.4f);
			}
			for (float Along = 150.f; Along < Road.Length - 150.f; Along += 74.f)
			{
				const Tide::Point Was = Road.Side(Along - 30.f), Is = Road.Side(Along + 30.f);
				if (Was.X * Is.X + Was.Y * Is.Y > .93f || (Was.X * Is.Y - Was.Y * Is.X) * Side > 0.f) continue;
				const FVector2D P = Beside(Along, 47.f);
				if (Look(P).Road < 5.f || !Free(P, .6f)) continue;
				Put(L.Stakes, P, Any(0, 360), L.StakeSize); Take(P, .5f);
			}
		}
	}
	for (int32 i = 0; i < Capes.Num() && i < L.Homes.Num(); ++i)
	{
		const FHome& Home = L.Homes[i]; const FVector2D P = ToWorld(Capes[i].At);
		House(Home, P, Home.Yaw);
		Take(P, Home.Room);
		// One house by itself is no village: one or two others stand around it, where the cape has room.
		if (L.Hamlet.IsEmpty()) continue;
		for (int32 K = 0, Done = 0; K < 14 && Done < 2; ++K)
		{
			const FHome& More = L.Hamlet[(i * 2 + Done) % L.Hamlet.Num()];
			const FVector2D Q = P + FVector2D(Any(-1.f, 6.f), (K % 2 ? 1.f : -1.f) * (Home.Room * .8f + More.Room + Any(0, 3))) * 100.; const FSpot S = Look(Q);
			if (S.In < 1.2f || S.Road < 9.f || !Free(Q, More.Room * .6f) || (Hilly() && Slope(Q) > .35f)) continue;
			House(More, Q, More.Yaw + Any(-14, 14));
			Take(Q, More.Room); ++Done;
		}
	}

	Landmarks();
	// Every island has its own kind of rock.
	static const TArray<FKind> OwnRocks = { { TEXT("Stone/#"), StoneCuts, .6f, 3.4f, 25 } }, OwnStacks = { { TEXT("Stone/#"), StoneCuts, 3.f, 8.f, 0 } };
	const TArray<FKind>& Rocks = L.Stone == EStone::Model ? L.Rocks : OwnRocks; const TArray<FKind>& Stacks = L.Stone == EStone::Model ? L.Stacks : OwnStacks;
	// Each group of rocks has one big one.
	FVector2D P; FSpot S;
	for (int32 Try = 0, Groups = 0; Try < 5000 && Groups < 9; ++Try)
	{
		P = Where(); S = Look(P);
		if (S.In < -22.f || S.In > -7.f || S.Road < 9.f || S.Kept < 3.f || !Free(P, 9.f)) continue;
		++Groups; Take(P, 4.f);
		for (int32 k = 0; k < 5; ++k)
		{
			const FKind& R = Rocks[Dice.RandHelper(Rocks.Num())]; const float Size = k ? Any(R.Low, FMath::Lerp(R.Low, R.High, .4f)) : Any(FMath::Lerp(R.Low, R.High, .55f), R.High), A = Any(0, 360);
			Put(Name(R), P + (k ? FVector2D(1, 0).GetRotated(A) * Any(190, 420) : FVector2D::ZeroVector), Any(0, 360), Size, R.Sink * Size);
		}
	}
	// Cliffs and steep banks are built from pieces of wall that stand side by side and look downhill.
	const bool bWalls = Hilly() && Walls > 0.f && L.Stone != EStone::Model && L.Stone != EStone::Crystal;
	if (bWalls)
	{
		// Every steep place gets its turn, in no order one could see.
		TArray<FVector2D> Steeps; for (float X = South + 1500.f; X < North - 1500.f; X += 75.f) for (float Y = West + 1500.f; Y < East - 1500.f; Y += 75.f) if (const FVector2D Here(X, Y); Slope(Here) >= .9f) Steeps.Add(Here);
		for (int32 I = Steeps.Num() - 1; I > 0; --I) Steeps.Swap(I, Dice.RandHelper(I + 1));
		TArray<FVector4> Built; TArray<float> Turned;
		for (const FVector2D& Here : Steeps)
		{
			P = Here + FVector2D(Any(-30, 30), Any(-30, 30)); S = Look(P);
			if (S.In < -5.f || S.Road < 7.2f) continue;
			const float Steep = Slope(P);
			const auto At = [&](double X, double Y) { return double(Height(ToBoard(P + FVector2D(X, Y)))); };
			const FVector2D Down = FVector2D(At(-120, 0) - At(120, 0), At(0, -120) - At(0, 120)).GetSafeNormal(); if (Down.IsNearlyZero()) continue;
			// Small banks stay earth: a piece needs a wall behind it that is as high as itself.
			const double Tall = At(-Down.X * 320., -Down.Y * 320.) - At(Down.X * 320., Down.Y * 320.); if (Tall < 300.) continue;
			const float Size = Any(1.15f, FMath::Clamp(.7f + float(Tall) / 620.f, 1.2f, 2.1f)) * FMath::Lerp(1.f, L.Chunk, .5f) * Walls, Z = Height(ToBoard(P));
			bool bFree = true;
			for (const FVector4& Near : Built)
			{
				const FVector2D D = P - FVector2D(Near.X, Near.Y); if (D.SizeSquared() > 640000.) continue;
				const double Both = .5 * (Size + Near.W);
				if (FMath::Abs(D.X * -Down.Y + D.Y * Down.X) < 212. * Both && FMath::Abs(Z - Near.Z) < 112. * Both && FMath::Abs(D | Down) < 260. * Both) { bFree = false; break; }
			}
			if (!bFree) continue;
			Built.Emplace(P.X, P.Y, Z, Size); Turned.Add(FMath::RadiansToDegrees(FMath::Atan2(Down.Y, Down.X)) + Any(-7, 7));
		}
		// One or two alone are no cliff.
		for (int32 I = 0; I < Built.Num(); ++I)
		{
			const FVector4& One = Built[I]; int32 Near = -1;
			for (const FVector4& Other : Built) if (FVector::DistSquared(FVector(One), FVector(Other)) < FMath::Square(560. * One.W)) ++Near;
			if (Near > 2) Put(FString::Printf(TEXT("Wall/%d"), Dice.RandHelper(StoneCuts)), FVector2D(One.X, One.Y), Turned[I], float(One.W), (L.Stone == EStone::Column ? 8.f : 48.f) * float(One.W));
		}
		if (const UStaticMesh* One = Model(TEXT("Wall/0"))) UE_LOG(LogTemp, Display, TEXT("Tide: %d pieces of cliff, %d triangles each, %d from far away"), Built.Num(), One->GetNumTriangles(0), One->GetNumLODs() > 1 ? One->GetNumTriangles(1) : 0);
	}
	// Rocks break out of the cliffs and the steep banks between the terraces.
	if (Hilly())
		for (int32 Try = 0, Done = 0; Try < 60000 && Done < (bWalls ? 0 : 1000) * L.Rubble; ++Try)
		{
			P = Where(); S = Look(P);
			if (S.In < -5.f || S.Road < 7.f) continue;
			const float Steep = Slope(P); if (Steep < .8f) continue;
			const FKind& R = Rocks[Dice.RandHelper(Rocks.Num())]; const float Size = Any(.9f, FMath::Clamp(.7f + Steep * .9f, 1.4f, 3.6f)) * L.Chunk * R.High / 3.4f; // the higher the wall, the bigger the rocks
			++Done; Put(Name(R), P, Any(0, 360), Size, 55.f * Size * 3.4f / R.High);
		}
	Liven();
	// What people left on the beach, in the water and at the edge of the meadow. Tall things stay where they hide nothing.
	for (const FFind& F : L.Finds)
		for (int32 Try = 0, Done = 0, Many = FMath::RoundToInt(F.Many * Finds); Try < 7000 && Done < Many; ++Try)
		{
			P = Where(); S = Look(P); const float Z = Height(ToBoard(P));
			const bool bFits = F.Where == EWhere::Sand ? S.In > (Hilly() ? -8.5f : -6.f) && S.In < -1.8f && Z > Level + 30.f : F.Where == EWhere::Meadow ? S.In > 2.5f && Z > Level + 80.f : F.Where == EWhere::Water ? S.In > -30.f && S.In < -13.f && Z < Level - 45.f : S.In > -2.5f && S.In < 2.5f && Z > Level + 80.f;
			if (!bFits || (Hilly() && Slope(P) > .45f) || S.Road < 8.f + F.Room * .5f || S.Kept < 4.f || !Free(P, F.Room)) continue;
			const float Yaw = F.Turn + (F.bFace ? Any(-20, 20) : Any(0, 360));
			for (const TCHAR* Part : F.Parts) { const FString Thing = Name({ Part, 2, 1, 1, 0 }); if (F.Where == EWhere::Meadow) Soft.Add(Thing); Put(Thing, P, Yaw, F.Size, F.Sink, false, F.Where == EWhere::Water ? Level - 12.f : MAX_flt); }
			++Done; Take(P, F.Room);
		}
	// Shingles gather in drifts along the water, with a starfish here and there.
	for (int32 Try = 0, Done = 0; Try < 9000 && Done < 190 * Finds; ++Try)
	{
		P = Where();
		const float Z = Height(ToBoard(P)); const FWaves V(P, Map);
		if (Z < Level - 25.f || Z > Level + 85.f || V.M + .5f * V.N < -.1f) continue;
		S = Look(P); if (S.Road < 6.f) continue;
		++Done; Put(FString::Printf(TEXT("Map/Shingle_0%d"), Dice.RandHelper(5)), P, Any(0, 360), Any(.35f, 1.1f), 0.f, true);
		if (Done % 14 == 0) { const FVector2D Q = P + FVector2D(Any(-200, 200), Any(-200, 200)); Put(FString::Printf(TEXT("Map/Ochre_star_%d"), Dice.RandHelper(2)), Q, Any(0, 360), Any(1.f, 1.7f), 0.f, true); }
	}
	// Stacks out in the deep.
	for (const FVector2D B : { FVector2D(-330, -60), FVector2D(-420, 610), FVector2D(60, 1330), FVector2D(870, -260), FVector2D(1500, -210), FVector2D(1620, 1200), FVector2D(840, 1390) })
	{
		const FVector2D C = ToWorld(B); if (!Free(C, 12.f)) continue;
		for (int32 k = 0; k < 5; ++k)
		{
			const FKind& R = Stacks[Dice.RandHelper(Stacks.Num())]; const float Size = k ? Any(R.Low, FMath::Lerp(R.Low, R.High, .5f)) : Any(FMath::Lerp(R.Low, R.High, .6f), R.High);
			Put(Name(R), C + (k ? FVector2D(1, 0).GetRotated(k * 90.f + Any(-30, 30)) * Any(450, 800) : FVector2D::ZeroVector), Any(0, 360), Size, 0.f, false, Level - 180.f + (k ? 0.f : 120.f));
		}
	}
}

/** Goes through all open places, the widest first, and stands a small scene in each. */
void ATideLand::Liven()
{
	const FTheme& L = Theme(Map); if (L.Scenes.IsEmpty() || Scenes <= 0.f) return;
	struct FOpen { FVector2D At; float Wide; };
	TArray<FOpen> Open;
	// The patterns on the ground want to be seen.
	TArray<TPair<FVector2D, float>> Kept; for (const FDrawn& D : L.Drawn) Kept.Emplace(ToWorld(D.At), D.Wide < 40.f ? D.Wide * .42f : 0.f);
	if (Patterns > 0.f) Taken.Append(Kept);
	for (float X = 90.f; X < 1420.f; X += 13.f) for (float Y = 130.f; Y < 960.f; Y += 13.f)
	{
		const FVector2D P = ToWorld({ X, Y }); const FSpot S = Look(P);
		float Wide = FMath::Min3(S.Road - 6.2f, S.In - .5f, S.Pool - 2.5f); if (Wide < 1.5f) continue;
		// Special squares stay clear, and a scene needs level ground.
		for (const Tide::Square& Q : Tide::Islands[Map].Squares) Wide = FMath::Min(Wide, (Tide::Distance({ X, Y }, Q.At) - 42.f) * Unit * .01f);
		if (Wide < 1.5f || (Hilly() && Slope(P) > .22f)) continue;
		if (Hilly()) { const float Here = Height({ X, Y }); for (int32 K = 0; K < 8; ++K) for (const float Far : { 1.5f, 3.f, 4.5f, 6.f }) if (Far < Wide && FMath::Abs(Height({ X + FMath::Cos(K * .785f) * Far * 100.f / Unit, Y + FMath::Sin(K * .785f) * Far * 100.f / Unit }) - Here) > 75.f) Wide = Far - 1.f; }
		Open.Add({ P, Wide });
	}
	if (static const bool bSizes = FParse::Param(FCommandLine::Get(), TEXT("TideSizes")); bSizes)
	{
		TArray<FOpen> Top = Open; Top.Sort([](const FOpen& A, const FOpen& B) { return A.Wide > B.Wide; }); TArray<FOpen> Told;
		for (const FOpen& O : Top) { if (Told.Num() > 6) break; bool bNew = true; for (const FOpen& T : Told) bNew &= FVector2D::Distance(T.At, O.At) > 1200.; if (!bNew) continue; Told.Add(O); const FVector2D B = ToBoard(O.At); UE_LOG(LogTemp, Display, TEXT("Tide open: %d at %.0f %.0f, %.1f m"), Map, B.X, B.Y, O.Wide); }
	}
	TArray<int32> Used; Used.Init(0, L.Scenes.Num()); int32 Last = -1;
	for (int32 Done = 0; Done < 60; ++Done)
	{
		// How wide each place is now, with everything that stands already. A little luck keeps the scenes off a grid.
		int32 Best = -1; float Widest = 0.f;
		for (int32 I = 0; I < Open.Num(); ++I)
		{
			float& Wide = Open[I].Wide; if (Wide <= 1.5f) continue;
			for (const auto& T : Taken) Wide = FMath::Min(Wide, float(FVector2D::Distance(T.Key, Open[I].At)) * .01f - T.Value - .6f);
			const float Luck = FMath::Min(Wide, 8.f) * Dice.FRandRange(.8f, 1.f); if (Luck > Widest) { Widest = Luck; Best = I; }
		}
		if (Best < 0) break;
		const FOpen At = Open[Best]; Open[Best].Wide = 0.f;
		// The one that was used least of those that fit
		int32 Which_ = -1; float Least = 1e6f;
		for (int32 I = 0; I < L.Scenes.Num(); ++I) if (I != Last && L.Scenes[I].Room <= At.Wide && Used[I] < FMath::RoundToInt(L.Scenes[I].Most * Scenes)) if (const float Worth = Used[I] * 10.f - L.Scenes[I].Room + Dice.FRand() * 2.f; Worth < Least) { Least = Worth; Which_ = I; }
		if (Which_ < 0) continue;
		const FNook& Scene = L.Scenes[Which_]; ++Used[Which_]; Last = Which_;
		const float Turn = Dice.FRandRange(-16.f, 16.f), Mirror = Dice.FRand() < .5f ? -1.f : 1.f;
		for (const FPiece& K : Scene.Pieces)
		{
			const FVector2D P = At.At + FVector2D(K.Back, K.Right * Mirror).GetRotated(Turn) * 100.f;
			for (const TCHAR* Part : K.Parts) { const FString Thing(Part); Soft.Add(Thing); Put(Thing, P, K.Yaw * Mirror + Turn + Dice.FRandRange(-5.f, 5.f), K.Size, K.Sink * K.Size); }
		}
		// Open ground between two scenes is part of the picture too.
		Taken.Emplace(At.At, Scene.Room + .8f);
	}
}

/** What an island is known by, each at its own place, and fields in rows. */
void ATideLand::Landmarks()
{
	const FTheme& L = Theme(Map);
	// Many of these were made where they stand on their own map. Here the middle of the first part goes to the place, and its lowest point onto the ground.
	const auto Lay = [&](const TArray<const TCHAR*>& Parts, FVector2D P, float Yaw, float Size, float Z)
	{
		const UStaticMesh* First = Model(Parts[0]); if (!First) { UE_LOG(LogTemp, Warning, TEXT("Tide: no mesh %s"), Parts[0]); return; }
		const FBox B = First->GetBoundingBox(); const FVector2D Off = FVector2D(B.GetCenter()).GetRotated(Yaw) * Size;
		for (const TCHAR* Part : Parts) Put(Part, P - Off, Yaw, Size, 0.f, false, Z - B.Min.Z * Size);
	};
	for (const FMark& K : L.Marks)
	{
		const FVector2D P = ToWorld(K.At); if (K.On == EWhere::Water && Giants <= 0.f) continue;
		Lay(K.Parts, P, K.Yaw, K.Size * (K.On == EWhere::Water ? Giants : 1.f), (K.On == EWhere::Water ? Level : Height(K.At)) - K.Sink);
		Taken.Emplace(P, K.Room);
		if (K.On != EWhere::Water) for (const TCHAR* Part : K.Parts) Soft.Add(Part);
	}
	for (const FGate& G : L.Gates)
	{
		if (G.Road >= int32(Form.Roads.size())) continue;
		const Tide::Trail& Road = Form.Roads[G.Road]; const float A = Road.Length * G.Share;
		const Tide::Point P = Road.At(A), S = Road.Side(A); const FVector2D Side = ToWorld({ P.X + S.X, P.Y + S.Y }) - ToWorld({ P.X, P.Y });
		Lay(G.Parts, ToWorld({ P.X, P.Y }), FMath::RadiansToDegrees(FMath::Atan2(Side.Y, Side.X)) - 90.f + G.Turn, G.Size, Height({ P.X, P.Y }) - G.Sink);
	}
	for (const FPatch& F : L.Fields)
	{
		const FVector2D Long = FVector2D(1, 0).GetRotated(F.Turn), Wide = FVector2D(-Long.Y, Long.X);
		for (float A = -F.Half.X; A <= F.Half.X; A += F.Step) for (float B = -F.Half.Y; B <= F.Half.Y; B += F.Row)
		{
			const FVector2D Q = F.At + Long * A + Wide * B, P = ToWorld(Q); const FSpot S = Look(P);
			if (S.Road < 7.f || S.In < 1.f || S.Kept < 2.5f || !Free(P, .3f) || (Hilly() && Slope(P) > .5f)) continue;
			const FString Row = Name(F.What); Soft.Add(Row);
			Put(Row, P + FVector2D(Dice.FRandRange(-15, 15), Dice.FRandRange(-15, 15)), F.bFace ? Dice.FRandRange(-12, 12) : Dice.FRandRange(0, 360), Dice.FRandRange(F.What.Low, F.What.High), F.What.Sink, true);
		}
	}
}

FString ATideLand::Name(const FKind& Kind)
{
	const int32 K = Dice.RandHelper(Kind.Count);
	return FString(Kind.Name).Replace(TEXT("##"), *FString::Printf(TEXT("%02d"), K)).Replace(TEXT("#"), *FString::FromInt(K));
}

/** Dense along the rim, low in the meadow, nothing tall where it would hide the road or a tower. */
void ATideLand::Grow()
{
	const FTheme& L = Theme(Map);
	const auto Any = [this](float A, float B) { return Dice.FRandRange(A, B); };
	const auto Plant = [&](const TArray<FKind>& From, FVector2D P, bool bLean = false) { if (From.IsEmpty()) return; const FKind& K = From[Dice.RandHelper(From.Num())]; Put(Name(K), P, Any(0, 360), Any(K.Low, K.High), K.Sink, bLean); };
	const auto Where = [&] { return FVector2D(Any(South + 1200, North - 1200), Any(West + 1200, East - 1200)); };
	FVector2D P;
	// On a hill the tank stands high, and a palm below it would hide it.
	const auto Hides = [&](FVector2D Q) { if (Hilly()) for (const Tide::Trail& R : Form.Roads) if (FVector2D::Distance(Q, ToWorld({ R.Nodes.back().X, R.Nodes.back().Y })) < 2300.) return true; return false; };
	// Trees in groups on the sand and the rim. In the south they stand further out: the camera looks over them from there.
	for (int32 Try = 0, Groups = 0; Try < 9000 && Groups < FMath::RoundToInt(L.Groves * Plants); ++Try)
	{
		P = Where(); const FSpot S = Look(P); const FVector2D B = ToBoard(P); const float Z = Height(B);
		const bool bBank = S.In < -20.f && Z > Level + 35.f, bSouth = B.Y > 830., bBack = Hilly() && B.Y < 170.;
		if (!bBank && (S.In < -6.5f || S.In > (bSouth ? -4.f : bBack ? 9.f : 2.5f) || S.Road < 11.f || S.Kept < 6.f || Z < Level + 40.f)) continue;
		if (!Free(P, bBank ? 5.f : 7.f) || (Hilly() && Slope(P) > .6f) || Hides(P)) continue;
		++Groups; const int32 Many = 2 + Dice.RandHelper(3);
		for (int32 k = 0; k < Many; ++k)
		{
			const FVector2D Q = k ? P + FVector2D(1, 0).GetRotated(k * 360.f / Many + Any(-40, 40)) * Any(260, 480) : P; const FSpot T = Look(Q);
			if (T.Road < 9.f || (T.In > (bSouth ? -3.f : bBack ? 10.f : 3.5f)) || Height(ToBoard(Q)) < Level + 25.f || (Hilly() && Slope(Q) > .6f) || Hides(Q)) continue;
			Plant(L.Trees, Q); Taken.Emplace(Q, 1.6f);
			for (int32 j = 0; j < 4; ++j)
			{
				const FVector2D R = Q + FVector2D(1, 0).GetRotated(Any(0, 360)) * Any(130, 300);
				if (Look(R).Road < 6.8f || Height(ToBoard(R)) < Level + 30.f) continue;
				Plant(j % 2 ? L.Bushes : L.Dune, R);
			}
		}
		Taken.Emplace(P, 3.5f);
	}
	// Bushes and big leaves along the edge of the meadow
	for (int32 Try = 0, Done = 0; Try < 12000 && Done < 230 * Plants; ++Try)
	{
		P = Where(); const FSpot S = Look(P); const FWaves V(P, Map);
		if (S.In < -3.2f || S.In > 4.f || S.Road < 7.4f || S.Kept < 1.6f || Height(ToBoard(P)) < Level + 40.f || V.M + .6f * V.N < -.15f || !Free(P, .7f) || (Hilly() && Slope(P) > .8f)) continue;
		++Done; Plant(S.In < -1.2f ? L.Dune : L.Bushes, P); Taken.Emplace(P, .8f);
	}
	// Fine grass everywhere, thicker in patches, thin where the grass is short, and never on the road.
	for (int32 Try = 0, Done = 0; Try < 40000 && Done < L.Blades * Plants; ++Try)
	{
		P = Where(); const FSpot S = Look(P); const FWaves V(P, Map);
		if (S.In < -1.2f || S.Road < 6.3f || S.Kept < 1.4f || (Hilly() && Slope(P) > .6f)) continue;
		if (Dice.FRand() > Smooth(-.35f, .6f, Noise(V.X * .3f + 20.f, V.Y * .3f)) * .75f + .35f * Smooth(6.f, 1.f, S.In)) continue;
		++Done; Plant(L.Cover, P, true);
	}
	// Flowers in drifts of one colour
	for (int32 Try = 0, Drifts = 0; Try < 3000 && Drifts < L.Drifts * Plants && L.Flowers.Num(); ++Try)
	{
		P = Where(); const FSpot S = Look(P);
		if (S.In < 0.f || S.Road < 7.f || S.Kept < 2.5f || !Free(P, 5.f)) continue;
		++Drifts; Taken.Emplace(P, 2.f); const FKind& K = L.Flowers[Dice.RandHelper(L.Flowers.Num())]; const FString Same = Name(K);
		for (int32 k = 0; k < 11; ++k)
		{
			const FVector2D Q = P + FVector2D(Any(-230, 230), Any(-330, 330)); const FSpot T = Look(Q);
			if (T.In < -.5f || T.Road < 6.2f || T.Kept < 0 || (Hilly() && Slope(Q) > .6f)) continue;
			Put(Same, Q, Any(0, 360), Any(K.Low, K.High), K.Sink);
		}
	}
}

void ATideLand::Pose(UInstancedStaticMeshComponent& C, int32 Index, const FString& Name, bool bLast)
{
	static const TMap<FString, float> Rests = []
	{
		TMap<FString, float> All;
		for (const TCHAR* File : { TEXT("props.json"), TEXT("items.json"), TEXT("finale.json") })
		{
			FString Text; TSharedPtr<FJsonObject> Root; const TSharedPtr<FJsonObject>* Pieces = nullptr;
			if (!FFileHelper::LoadFileToString(Text, *(FPaths::ProjectContentDir() / TEXT("Data") / File)) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), Root) || !Root || !Root->TryGetObjectField(TEXT("pieces"), Pieces)) continue;
			for (const auto& P : (*Pieces)->Values)
			{
				const TSharedPtr<FJsonObject>& J = P.Value->AsObject(); const TArray<TSharedPtr<FJsonValue>>* Clip = nullptr;
				if (J->GetObjectField(TEXT("clips"))->TryGetArrayField(J->GetStringField(TEXT("first")), Clip) && Clip->Num()) All.Add(FPaths::GetExtension(J->GetStringField(TEXT("mesh"))), float((*Clip)[0]->AsNumber()));
			}
		}
		return All;
	}();
	const float Row = Rests.FindRef(Name);
	C.SetCustomDataValue(Index, 0, Row, false); C.SetCustomDataValue(Index, 1, Row, false); C.SetCustomDataValue(Index, 2, 1.f, bLast); // how solid it is
}

void ATideLand::Finish()
{
	for (auto& Kind : Waiting)
	{
		const FString Name = FPaths::GetCleanFilename(Kind.Key);
		UStaticMesh* Mesh = Model(Kind.Key);
		if (!Mesh) { UE_LOG(LogTemp, Warning, TEXT("Tide: no mesh %s"), *Kind.Key); continue; }
		const bool bFruit = Kind.Key.StartsWith(TEXT("Giant/1")) && Kind.Key.Len() > 7, bPlant = bFruit || Kind.Key.Contains(TEXT("Plants/")), bCover = Name.StartsWith(TEXT("Dune")) || Name.StartsWith(TEXT("Oats")) || Name.StartsWith(TEXT("Goldgrass")), bLow = bCover || Soft.Contains(Kind.Key) || Name.StartsWith(TEXT("Poppy")) || Name.StartsWith(TEXT("Marigold")) || Name.StartsWith(TEXT("Youngfir"));
		UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this, Mesh->GetNumLODs() > 1 && !Kind.Key.StartsWith(TEXT("Props/")) ? UHierarchicalInstancedStaticMeshComponent::StaticClass() : UInstancedStaticMeshComponent::StaticClass());
		if (bPlant) C->ShadowCacheInvalidationBehavior = EShadowCacheInvalidationBehavior::Rigid; // they sway, their shadows stay
		C->SetupAttachment(RootComponent);
		C->SetStaticMesh(Mesh);
		C->SetCollisionProfileName(bPlant ? "NoCollision" : "BlockAll");
		if (Kind.Key.StartsWith(TEXT("Stone/")) || Kind.Key.StartsWith(TEXT("Floe/")) || Kind.Key.StartsWith(TEXT("Wall/")) || Name.StartsWith(TEXT("Tuff")) || Name.StartsWith(TEXT("Shingle")) || Name.StartsWith(TEXT("Red_")) || Name.StartsWith(TEXT("Snow_heap")) || Name.StartsWith(TEXT("Rubber")) || Name.StartsWith(TEXT("Regatta")) || Name.StartsWith(TEXT("Drum_buoy")) || Name.StartsWith(TEXT("Fishing")) || Kind.Key.Contains(TEXT("Maps/"))) C->SetCollisionObjectType(ECC_WorldDynamic); // the sea would paint a white plate around every rock
		if (Name.StartsWith(TEXT("Corn_"))) C->SetForcedLodModel(1); // its last version is one yellow lump, which is what the camera above would see
		C->SetCanEverAffectNavigation(false);
		C->SetGenerateOverlapEvents(false);
		C->SetCastShadow(!bCover && !bFruit);
		if (!bFruit && (!bLow || bPlant)) Solid(*C);
		C->RegisterComponent();
		if (Kind.Key.StartsWith(TEXT("Props/"))) C->SetNumCustomDataFloats(4);
		C->AddInstances(Kind.Value, false, true);
		// The weapons' models bend on the graphics card and want to know which frame they show and that they aren't see-through.
		if (Kind.Key.StartsWith(TEXT("Props/"))) { for (int32 i = 0; i < Kind.Value.Num(); ++i) Pose(*C, i, Name, i == Kind.Value.Num() - 1); }
		Things.Add(C);
		if (bLow)
		{
			// Big things have to go sooner than a flower, and nobody drives into what may be gone.
			const float Wide = bPlant ? 0.f : FMath::Min(float(Mesh->GetBoundingBox().GetExtent().Size2D()) * .8f, 450.f);
			if (!bPlant) C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			for (int32 i = 0; i < Kind.Value.Num(); ++i) Lows.Add({ C, i, Kind.Value[i], Wide * float(Kind.Value[i].GetScale3D().X) });
		}
	}
	Waiting.Reset();
}

void ATideLand::MakeRoom(FVector2D Board, float Radius, bool bRoom, bool bStone)
{
	const FVector2D P = ToWorld(Board);
	if (bRoom) Rooms.Add(Board, Radius); else Rooms.Remove(Board);
	if (TObjectPtr<UStaticMeshComponent> Old; Stones.RemoveAndCopyValue(Board, Old) && Old) Old->DestroyComponent();
	if (bRoom && bStone && Hilly())
	{
		const float Top = Stand(Board); float Low = Top;
		for (int32 I = 0; I < 12; ++I) Low = FMath::Min(Low, Height(Board + FVector2D(36, 0).GetRotated(I * 30.f)));
		if (Top - Low > 70.f)
		{
			UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(this);
			C->SetupAttachment(RootComponent);
			// In the stone of this island: columns where its cliffs are columns, big stones everywhere else
			const EStone Kind = Theme(Map).Stone; const int32 Some = FMath::Abs(FMath::RoundToInt32(Board.X * 7 + Board.Y * 3)) % (PlinthCuts / 2);
			C->SetStaticMesh(Model(FString::Printf(TEXT("Plinth/%d"), Some * 2 + (Kind == EStone::Column || Kind == EStone::Crystal ? 1 : 0))));
			C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			C->SetRelativeTransform(FTransform(FQuat::Identity, FVector(P, Top), FVector(1.f, 1.f, FMath::Max(1.f, (Top - Low + 60.f) / 1380.f))));
			C->RegisterComponent();
			Stones.Add(Board, C);
		}
	}
	for (const FLow& L : Lows)
	{
		if (FVector2D::DistSquared(FVector2D(L.At.GetLocation()), P) > FMath::Square(Radius + L.Wide) || !L.In.IsValid()) continue;
		// What stood between two towers stays away as long as one of them is there.
		bool bHide = bRoom;
		for (const auto& R : Rooms) bHide |= FVector2D::DistSquared(FVector2D(L.At.GetLocation()), ToWorld(R.Key)) <= FMath::Square(R.Value + L.Wide);
		FTransform T = L.At; if (bHide) T.SetScale3D(FVector(.001f));
		L.In->UpdateInstanceTransform(L.Index, T, true, true, true);
	}
}

/** What the sea of this island is like. Works right away. */
void ATideLand::Wash()
{
	if (!Sea) return;
	const FTheme& Own = Theme(Map);
	Sea->Waves = Own.Waves * SeaWaves; Sea->Clear = Own.Clear * SeaClear; Sea->Refresh();
	if (auto* Wet = Cast<UMaterialInstanceDynamic>(Sea->Sheet->GetMaterial(0)))
	{
		FLinearColor Shine(1, 1, 9, 1); if (Wet->Parent) Wet->Parent->GetVectorParameterValue(FName("Look"), Shine);
		Shine.R *= Own.Glow * SeaGlow; Wet->SetVectorParameterValue("Look", Shine);
	}
}

/** The sea feels the ground once when it starts, so every island gets a new one. */
void ATideLand::Fill()
{
	UWorld* World = GetWorld();
	for (TActorIterator<ASea> It(World); It; ++It) It->Destroy();
	const FTransform At(FVector(0, 0, Level));
	Sea = World->SpawnActorDeferred<ASea>(ASea::StaticClass(), At);
	Sea->Sheet->SetStaticMesh(Cast<UStaticMesh>(FSoftObjectPath(TEXT("/Game/Art/Water/Sea.Sea")).TryLoad()));
	Sea->AreaMin = FVector(South, West, 0); Sea->AreaMax = FVector(North, East, 0);
	Sea->FinishSpawning(At); Wash();
	if (auto* Look_ = Cast<UMaterialParameterCollection>(FSoftObjectPath(TEXT("/Game/Art/Materials/MPC_Water.MPC_Water")).TryLoad()))
		if (UMaterialParameterCollectionInstance* Now = World->GetParameterCollectionInstance(Look_)) Now->SetScalarParameterValue("SeaLevel", Level);
}

/** Building takes about a second, so it waits until the slider rests. */
void ATideLand::Again()
{
	for (TObjectIterator<ATideLand> It; It; ++It)
	{
		ATideLand* L = *It; UWorld* World = L->GetWorld();
		if (!World || !World->IsGameWorld() || L->Map < 0) continue;
		World->GetTimerManager().SetTimer(L->Wait, FTimerDelegate::CreateWeakLambda(L, [L] { L->Show(L->Map); }), .4f, false);
	}
}

static FTunePageMaker TideLandPage(TEXT("Tower Defense: islands"), 74, [](FTunePage& P, UTunePanel&)
{
	P.Group = ETuneGroup::Modes;
	P.Number(TEXT("Plants on the island"), TEXT("%"), "TidePlants", 10, 0, 200, 0, [] { return ATideLand::Plants * 100.; }, [](double V) { const float New = float(V * .01); if (New != ATideLand::Plants) { ATideLand::Plants = New; ATideLand::Again(); } }).Starts(100);
	P.Number(TEXT("How high the hills are, on islands that have any"), TEXT("%"), "TideHills", 10, 0, 200, 0, [] { return ATideLand::Hills * 100.; }, [](double V) { const float New = float(V * .01); if (New != ATideLand::Hills) { ATideLand::Hills = New; ATideLand::Again(); } }).Starts(100);
	P.Number(TEXT("Things lying on the beach"), TEXT("%"), "TideFinds", 10, 0, 300, 0, [] { return ATideLand::Finds * 100.; }, [](double V) { const float New = float(V * .01); if (New != ATideLand::Finds) { ATideLand::Finds = New; ATideLand::Again(); } }).Starts(100);
	P.Number(TEXT("Small scenes on open lawns, until a tower is built there"), TEXT("%"), "TideScenes", 25, 0, 200, 0, [] { return ATideLand::Scenes * 100.; }, [](double V) { const float New = float(V * .01); if (New != ATideLand::Scenes) { ATideLand::Scenes = New; ATideLand::Again(); } }).Starts(100);
	P.Number(TEXT("How strong the big patterns on the ground are"), TEXT("%"), "TidePatterns", 10, 0, 140, 0, [] { return ATideLand::Patterns * 100.; }, [](double V) { const float New = float(V * .01); if (New != ATideLand::Patterns) { ATideLand::Patterns = New; ATideLand::Again(); } }).Starts(100);
	P.Number(TEXT("How big the giant things in the water next to an island are (0 takes them away)"), TEXT("%"), "TideGiants", 10, 0, 200, 0, [] { return ATideLand::Giants * 100.; }, [](double V) { const float New = float(V * .01); if (New != ATideLand::Giants) { ATideLand::Giants = New; ATideLand::Again(); } }).Starts(100);
	P.Number(TEXT("How big the pieces are that cliffs are built of (0 takes them away)"), TEXT("%"), "TideWalls", 10, 0, 200, 0, [] { return ATideLand::Walls * 100.; }, [](double V) { const float New = float(V * .01); if (New != ATideLand::Walls) { ATideLand::Walls = New; ATideLand::Again(); } }).Starts(100);
	P.Number(TEXT("How high the waves around the island are"), TEXT("%"), "TideSeaWaves", 10, 0, 400, 0, [] { return ATideLand::SeaWaves * 100.; }, [](double V) { ATideLand::SeaWaves = float(V * .01); for (TObjectIterator<ATideLand> It; It; ++It) It->Wash(); }).Starts(100);
	P.Number(TEXT("How clear the sea is"), TEXT("%"), "TideSeaClear", 10, 0, 400, 0, [] { return ATideLand::SeaClear * 100.; }, [](double V) { ATideLand::SeaClear = float(V * .01); for (TObjectIterator<ATideLand> It; It; ++It) It->Wash(); }).Starts(100);
	P.Number(TEXT("How brightly the sea shines"), TEXT("%"), "TideSeaGlow", 10, 0, 400, 0, [] { return ATideLand::SeaGlow * 100.; }, [](double V) { ATideLand::SeaGlow = float(V * .01); for (TObjectIterator<ATideLand> It; It; ++It) It->Wash(); }).Starts(100);
	P.Number(TEXT("How fine the brush strokes on the ground are"), TEXT("%"), "TideStrokes", 10, 40, 300, 0, [] { return ATideLand::Strokes * 100.; }, [](double V) { const float New = float(V * .01); if (New != ATideLand::Strokes) { ATideLand::Strokes = New; ATideLand::Again(); } }).Starts(100);
});
