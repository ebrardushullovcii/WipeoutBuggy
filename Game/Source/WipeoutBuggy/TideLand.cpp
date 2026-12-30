// The islands of Tower Defense, built like the Coast: the same layered noise and colours for the ground, the same plants, rocks, props and sea.
#include "TideLand.h"
#include "TideIslands.h"
#include "Sea.h"
#include "Algo/BinarySearch.h"
#include "Async/ParallelFor.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "MeshDescription.h"
#include "PhysicsEngine/BodySetup.h"
#include "StaticMeshAttributes.h"
#include "StaticMeshResources.h"

namespace TideGround
{
	// The grid the ground is made of, in cm. It reaches far enough out for the shallows and the sandbanks.
	constexpr float West = -14500.f, East = 14500.f, South = -11000.f, North = 11000.f;
	/** Close lines where people play, wider and wider ones out in the sea. */
	TArray<float> Lines(float Low, float From, float To, float Most)
	{
		constexpr float Fine = 42.f;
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
	const TArray<FCape>& Capes()
	{
		static const TArray<FCape> All = { { { 130, 95 }, 10.f }, { { 480, 92 }, 11.f }, { { 610, 88 }, 11.f }, { { 1130, 96 }, 10.f } };
		return All;
	}
	std::vector<Tide::Trail> Roads;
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
	Super::EndPlay(Reason);
}

void ATideLand::Clear()
{
	if (Ground) Ground->DestroyComponent();
	Ground = nullptr;
	for (UInstancedStaticMeshComponent* C : Things) if (C) C->DestroyComponent();
	Things.Reset(); Taken.Reset(); Waiting.Reset(); Lows.Reset(); High.Reset();
	if (Sea) Sea->Destroy();
	Sea = nullptr; Map = -1;
}

void ATideLand::Show(int32 Which)
{
	Clear();
	const double Start = FPlatformTime::Seconds();
	Map = FMath::Clamp(Which, 0, Tide::Maps - 1);
	Dice.Initialize(8100 + Map);
	Roads.clear();
	for (int32 i = 0; i < int32(Tide::Islands[Map].Roads.size()); ++i) { Roads.emplace_back(); Roads.back().Layout(Map, i); }
	BuildGround();
	Furnish();
	Grow();
	Finish();
	Fill();
	UE_LOG(LogTemp, Display, TEXT("Tide: island %d stands after %.0f ms, %d plants and things of %d kinds"), Map, (FPlatformTime::Seconds() - Start) * 1000., Taken.Num(), Things.Num());
}

float ATideLand::Height(FVector2D Board) const
{
	if (High.IsEmpty()) return 0.f;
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
	for (const Tide::Trail& Road : Roads)
	{
		for (size_t i = 1; i < Road.Nodes.size(); ++i)
		{
			const Tide::Point A = Road.Nodes[i - 1], D = Road.Nodes[i] - A, E = P - A;
			const float L = FMath::Max(D.X * D.X + D.Y * D.Y, .01f);
			const float T = FMath::Clamp((D.X * E.X + D.Y * E.Y) / L, 0.f, 1.f), Far = FMath::Sqrt(FMath::Square(E.X - D.X * T) + FMath::Square(E.Y - D.Y * T)) * M;
			if (Far >= S.Road) continue;
			S.Road = Far;
			S.Along = (Road.Lengths[i - 1] + FMath::Sqrt(L) * T) * M;
			S.Side = (E.Y * D.X - E.X * D.Y) / FMath::Sqrt(L) * M;
		}
		// The tank stands on firm ground, also where the road ends close to the shore.
		S.In = FMath::Max(S.In, 13.f - Tide::Distance(P, Road.Nodes.back()) * M);
	}
	for (const FCape& K : Capes()) S.In = FMath::Max(S.In, K.Radius - float(FVector2D::Distance(B, K.At)) * M);
	for (const Tide::Pool& W2 : Isle.Pools) S.Pool = FMath::Min(S.Pool, (Tide::Distance(P, W2.At) - W2.Radius) * M);
	return S;
}

float ATideLand::Rise(FVector2D World, const FSpot& S) const
{
	const FWaves V(World, Map);
	// The shore winds in and out, but never inside the land the board knows.
	const float Out = Beach + 1.9f * V.M + .5f * V.N + 1.6f * FMath::Sin(V.X * .105f + V.Y * .06f) + 1.2f * FMath::Cos(V.Y * .19f - V.X * .05f);
	const float D = S.In + Out; // metres from the water's edge
	const float Meadow = .10f * V.M + .035f * V.N + .5f * Smooth(1.5f, 5.f, S.In) * Smooth(11.f, 5.f, S.In) * Smooth(7.f, 11.f, S.Road) * (.5f + .5f * V.M);
	float Z;
	if (D > 0.f) Z = FMath::Lerp(Water + .02f + .05f * D + .02f * V.N, Meadow, Smooth(0.f, Out + 2.6f, D + .35f * V.N));
	else
	{
		// Shallows as wide as on the Coast, then it drops.
		const float Reef = 13.f + 5.f * FMath::Sin(V.X * .06f - V.Y * .045f) + 3.f * V.M;
		Z = Water - .11f * FMath::Min(-D, Reef) - 6.f * Smooth(Reef - 5.f, Reef + 20.f, -D) + .05f * V.N;
	}
	for (const FBank& K : Banks())
	{
		const float Away = FVector2D::Distance(World, ToWorld(K.At)) * .01f + 1.6f * V.M + .5f * V.N + 1.5f * FMath::Sin(V.X * .16f);
		const float Up = Away < K.Radius ? Water + K.High * Smooth(K.Radius, K.Radius * .35f, Away) : Water - .12f * FMath::Min(Away - K.Radius, 9.f) - 6.f * Smooth(6.f, 26.f, Away - K.Radius);
		Z = FMath::Max(Z, Up);
	}
	// Water nobody can build on: the sea comes up in it.
	if (S.Pool < 4.f) Z = FMath::Lerp(Water - 1.1f, Z, Smooth(-2.2f, .9f, S.Pool + .3f * V.N));
	// Turf bulges a little where the road was cut into it.
	Z += .13f * Smooth(Half + .5f, Half + 1.4f, S.Road) * Smooth(Half + 3.2f, Half + 1.4f, S.Road) * Smooth(-1.f, 2.f, S.In);
	// The road is pressed into the meadow, with a soft bank on both sides.
	const float Bed = FMath::Min(Z, FMath::Max(-Deep + .02f * V.N, Water - .3f));
	const bool bBridge = S.Along > 16.f;
	const float Way = Smooth(Half + 1.5f, Half - .2f, S.Road + .22f * V.N + .1f * V.Q);
	return FMath::Lerp(Z, bBridge ? -Deep + .02f * V.N : Bed, Way) * 100.f;
}

FLinearColor ATideLand::Paint(FVector2D World, const FSpot& S, float Up, float Steep) const
{
	// The Coast's own recipe, with heights counted from the water.
	const FWaves V(World, Map);
	const float N = V.N, M = V.M, Q = V.Q, X = V.X, Y = V.Y, H0 = Up * .01f - Water;
	FLinearColor Grass = Mix(Hex(0x53a938), Hex(0xc5dc44), Smooth(-.62f, .8f, M + .31f * N + .12f * Q + .24f * FMath::Sin(.22f * Y + .08f * X)));
	Grass = Mix(Grass, Hex(0x23855a), .4f * Smooth(.1f, .95f, Noise(X * .38f + 78.f, Y * .34f)));
	const FLinearColor Mud = Mix(Hex(0x75412f), Hex(0xbf7941), Smooth(-.6f, .6f, Q + N));
	FLinearColor Sand = Mix(Hex(0xf1ddae), Hex(0xfbecc6), Smooth(-.6f, .6f, M + .4f * N + .3f * Q));
	Sand = Mix(Sand, Mix(Hex(0xd8c39a), Hex(0xe2cfa8), Smooth(-.5f, .5f, N + Q)), Smooth(.42f, .16f, H0 + .06f * N) * Smooth(-.9f, -.25f, H0));
	Sand = Mix(Sand, Hex(0xc9c3a0), Smooth(-1.5f, -6.f, H0));
	// Grass gives way to sand where the ground starts to fall.
	FLinearColor C = Mix(Grass, Sand, Smooth(1.1f, -.9f, S.In + 1.1f * M + .8f * N + .35f * Q));
	// The road: warm trail, two darker tracks, a ragged earthy rim.
	FLinearColor Trail = Mix(Hex(0xde8a47), Hex(0xffca79), Smooth(-.8f, .68f, M + .46f * N));
	const float A = S.Along, T = S.Side;
	// Two pairs of tracks that wander a little, and a paler crown between them
	for (const float Lane : { -1.f, 1.f })
	{
		const float Ruts = FMath::Abs(FMath::Abs(T - Lane * 1.75f + .3f * FMath::Sin(A * .21f + Lane) + .16f * FMath::Sin(A * .49f)) - .95f);
		Trail = Mix(Trail, Mud, .42f * Smooth(.5f, .08f, Ruts) * Smooth(-1.1f, .2f, N + M + .3f * Q + .3f * Lane));
	}
	const float Edge = S.Road + .3f * N + .16f * Q + .2f * M, Dry = Smooth(.15f, .75f, H0);
	C = Mix(C, Mud, .72f * Dry * Smooth(Half + 1.35f, Half + .1f, Edge));
	C = Mix(C, Trail, Dry * Smooth(Half + .45f, Half - .55f, Edge) * FMath::Lerp(1.f, .72f, Smooth(-Water - .2f, .3f, H0)));
	if (S.Pool < 5.f) C = Mix(C, Sand, Smooth(2.4f, .9f, S.Pool + .5f * N));
	// The big maps' ground keeps its colours as plain light, and the paint material makes them deeper once more. Without the same step the island looks pale next to them.
	return FLinearColor(C.GetClamped().ToFColor(false));
}

void ATideLand::BuildGround()
{
	High.SetNumUninitialized(W * H);
	TArray<FSpot> Spots; Spots.SetNumUninitialized(W * H);
	const auto At = [](int32 I, int32 J) { return FVector2D(Rows[J], Cols[I]); };
	ParallelFor(H, [&](int32 J) { for (int32 I = 0; I < W; ++I) { FSpot& S = Spots[J * W + I]; S = Look(At(I, J)); High[J * W + I] = Rise(At(I, J), S); } });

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

	FMeshDescription Mesh;
	FStaticMeshAttributes Looks(Mesh);
	Looks.Register();
	const FPolygonGroupID Group = Mesh.CreatePolygonGroup();
	Looks.GetPolygonGroupMaterialSlotNames()[Group] = "Ground";
	Mesh.ReserveNewVertices(W * H); Mesh.ReserveNewVertexInstances(W * H); Mesh.ReserveNewTriangles(W * H * 2); Mesh.ReserveNewEdges(W * H * 3);
	auto Places = Looks.GetVertexPositions(); auto Normals = Looks.GetVertexInstanceNormals(); auto Tangents = Looks.GetVertexInstanceTangents();
	auto Signs = Looks.GetVertexInstanceBinormalSigns(); auto Colours = Looks.GetVertexInstanceColors(); auto Uvs = Looks.GetVertexInstanceUVs();
	TArray<FVertexInstanceID> Corners; Corners.Reserve(W * H);
	for (int32 J = 0; J < H; ++J)
		for (int32 I = 0; I < W; ++I)
		{
			const int32 K = J * W + I; const FVector2D P = At(I, J);
			const FVertexID V = Mesh.CreateVertex();
			Places[V] = FVector3f(P.X, P.Y, High[K]);
			const FVertexInstanceID C = Corners.Add_GetRef(Mesh.CreateVertexInstance(V));
			Normals[C] = Up[K]; Tangents[C] = FVector3f(1, 0, 0); Signs[C] = 1.f; Colours[C] = Dye[K]; Uvs.Set(C, 0, FVector2f(P.Y * .01f, P.X * .01f));
		}
	for (int32 J = 0; J + 1 < H; ++J)
		for (int32 I = 0; I + 1 < W; ++I)
		{
			const int32 A = J * W + I, B = A + 1, C = A + W, D = C + 1;
			// Split along the flatter way, so banks and shores don't look like teeth.
			if (FMath::Abs(High[A] - High[D]) < FMath::Abs(High[B] - High[C])) { Mesh.CreateTriangle(Group, { Corners[A], Corners[B], Corners[D] }); Mesh.CreateTriangle(Group, { Corners[A], Corners[D], Corners[C] }); }
			else { Mesh.CreateTriangle(Group, { Corners[A], Corners[B], Corners[C] }); Mesh.CreateTriangle(Group, { Corners[B], Corners[D], Corners[C] }); }
		}

	UStaticMesh* Made = NewObject<UStaticMesh>(this, NAME_None, RF_Transient);
#if WITH_EDITORONLY_DATA
	Made->GetStaticMaterials().Add(FStaticMaterial(nullptr, "Ground", "Ground"));
#else
	Made->GetStaticMaterials().Add(FStaticMaterial(nullptr, "Ground"));
#endif
	Made->bAllowCPUAccess = true; // the ground is also what the sea feels and gulls sit on
	UStaticMesh::FBuildMeshDescriptionsParams How;
	How.bFastBuild = true; How.bCommitMeshDescription = false; How.bMarkPackageDirty = false; How.bAllowCpuAccess = true;
	if (!Made->BuildFromMeshDescriptions({ &Mesh }, How) || !Made->GetRenderData()) return;
	for (FStaticMaterial& Worn : Made->GetStaticMaterials()) if (!Worn.UVChannelData.bInitialized) Worn.UVChannelData = FMeshUVChannelInfo(1.f);
	if (UBodySetup* Body = Made->GetBodySetup()) { Body->CollisionTraceFlag = CTF_UseComplexAsSimple; Body->CreatePhysicsMeshes(); }

	Ground = NewObject<UStaticMeshComponent>(this);
	Ground->SetupAttachment(RootComponent);
	Ground->SetStaticMesh(Made);
	Ground->SetMaterial(0, Cast<UMaterialInterface>(FSoftObjectPath(TEXT("/Game/Art/Materials/MI_Ground_Grass.MI_Ground_Grass")).TryLoad()));
	Ground->SetCollisionProfileName("BlockAll");
	Ground->SetCanEverAffectNavigation(false);
	Ground->RegisterComponent();
}

// ---------------------------------------------------------------- what stands on it

bool ATideLand::Free(FVector2D World, float Gap)
{
	for (const auto& T : Taken) if (FVector2D::DistSquared(T.Key, World) < FMath::Square((T.Value + Gap) * 100.f)) return false;
	return true;
}

void ATideLand::Put(const FString& Mesh, FVector2D World, float Yaw, float Size, float Sink, bool bLean, float Up)
{
	const float Z = Up < MAX_flt ? Up : Height(ToBoard(World)) - Sink;
	FQuat Turn(FVector::UpVector, FMath::DegreesToRadians(Yaw));
	if (bLean)
	{
		const auto High_ = [&](float X, float Y) { return Height(ToBoard(World + FVector2D(X, Y))); };
		Turn = FQuat::FindBetweenNormals(FVector::UpVector, FVector(High_(-90, 0) - High_(90, 0), High_(0, -90) - High_(0, 90), 180.).GetSafeNormal()) * Turn;
	}
	Waiting.FindOrAdd(Mesh).Add(FTransform(Turn, FVector(World, Z), FVector(Size)));
}

/** The things people brought and what the sea left: they come first, plants go around them. */
void ATideLand::Furnish()
{
	const auto Take = [this](FVector2D P, float R) { Taken.Emplace(P, R); };
	const auto Any = [this](float A, float B) { return Dice.FRandRange(A, B); };
	// Flags and stakes show where the road comes ashore.
	for (const Tide::Trail& Road : Roads)
		for (const float Side : { -1.f, 1.f })
		{
			const auto Beside = [&](float Along, float Off) { const Tide::Point A = Road.At(Along), S = Road.Side(Along); return ToWorld(FVector2D(A.X + S.X * Off * Side, A.Y + S.Y * Off * Side)); };
			for (int32 k = 0; k < 2; ++k)
			{
				const FVector2D P = Beside(18.f + 42.f * k, 52.f);
				Put(FString::Printf(TEXT("Map/Port_flag_%d"), 1 + (k * 2 + (Side > 0 ? 1 : 0)) % 4), P, 90.f, 1.7f, 15.f); Take(P, 1.4f);
			}
			// Stakes along the bends, as on the Coast's road
			for (float A = 150.f; A < Road.Length - 150.f; A += 74.f)
			{
				const Tide::Point Was = Road.Side(A - 30.f), Is = Road.Side(A + 30.f);
				if (Was.X * Is.X + Was.Y * Is.Y > .93f || (Was.X * Is.Y - Was.Y * Is.X) * Side > 0.f) continue;
				const FVector2D P = Beside(A, 47.f);
				if (Look(P).Road < 5.f || !Free(P, .6f)) continue;
				Put(TEXT("Map/Course_stake"), P, Any(0, 360), 1.9f); Take(P, .5f);
			}
		}

	// Beach huts, a lighthouse and a wind pump on the headlands. The origin of a hut is its roof.
	const auto House = [&](const TCHAR* Name, FVector2D B, float Yaw, float Size, float Sink, float Room) { const FVector2D P = ToWorld(B); Put(FString(TEXT("Map/")) + Name, P, Yaw, Size, Sink); Take(P, Room); };
	House(TEXT("Town_house_0"), { 487, 88 }, 0.f, .8f, -770.f * .8f + 12.f, 7.f);
	House(TEXT("Town_house_1"), { 603, 84 }, 0.f, .8f, -770.f * .8f + 12.f, 7.f);
	House(TEXT("Sunbreak_Light"), { 128, 98 }, 0.f, .62f, 10.f, 4.5f);
	House(TEXT("Wind_pump"), { 1133, 92 }, 20.f, .8f, 10.f, 4.f);

	// The surfers come off a landing ship, as on the Coast. Its bow lies on the beach where each road starts.
	for (const Tide::Trail& Road : Roads)
	{
		const Tide::Point A = Road.Nodes.front(), B = Road.At(30.f); const FVector2D Bow = ToWorld({ A.X, A.Y }), In = (ToWorld({ B.X, B.Y }) - Bow).GetSafeNormal(), C = Bow - In * 2650.f;
		const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(In.Y, In.X)) + 90.f;
		for (const TCHAR* Part : { TEXT("Map/Reef_runner_landing_ship"), TEXT("Map/Reef_runner_sail_and_pennants") }) Put(Part, C, Yaw, 1.f, 0.f, false, Level);
		Take(C, 23.f);
		// Small stones along both sides of the road
		for (float Along = 100.f; Along < Road.Length - 60.f; Along += Any(4.f, 16.f))
		{
			const float Side = Dice.FRand() < .5f ? -1.f : 1.f; const Tide::Point P = Road.At(Along), S = Road.Side(Along); const float Off = Any(38.f, 45.f) * Side;
			const FVector2D Q = ToWorld({ P.X + S.X * Off, P.Y + S.Y * Off });
			if (Look(Q).Road > 4.4f) Put(FString::Printf(TEXT("Map/Shingle_0%d"), Dice.RandHelper(5)), Q, Any(0, 360), Any(.35f, .95f), 2.f, true);
		}
	}

	// Rocks in the shallows and at the edge of the meadow, each group with one big one.
	const auto Pick = [&](float Low, float Most, FVector2D& P, FSpot& S)
	{
		P = FVector2D(Any(South + 1500, North - 1500), Any(West + 1500, East - 1500)); S = Look(P);
		return S.In > Low && S.In < Most && S.Road > 9.f && S.Pool > 3.f;
	};
	FVector2D P; FSpot S; int32 Groups = 0;
	for (int32 Try = 0; Try < 4000 && Groups < 9; ++Try)
	{
		if (!Pick(-22.f, -7.f, P, S) || !Free(P, 14.f)) continue;
		++Groups; Take(P, 4.f);
		for (int32 k = 0; k < 5; ++k)
		{
			const float Size = k == 0 ? Any(2.1f, 3.4f) : Any(.6f, 1.7f), A = Any(0, 360);
			Put(FString::Printf(TEXT("Map/Tuff_0%d"), Dice.RandHelper(8)), P + (k ? FVector2D(1, 0).GetRotated(A) * Any(190, 420) : FVector2D::ZeroVector), Any(0, 360), Size, 25.f * Size);
		}
	}
	// Shingles gather in drifts along the water, with a starfish here and there.
	for (int32 Try = 0, Done = 0; Try < 9000 && Done < 190 * Finds; ++Try)
	{
		P = FVector2D(Any(South + 1500, North - 1500), Any(West + 1500, East - 1500));
		const float Z = Height(ToBoard(P)); const FWaves V(P, Map);
		if (Z < Level - 25.f || Z > Level + 85.f || V.M + .5f * V.N < -.1f) continue;
		S = Look(P); if (S.Road < 6.f) continue;
		++Done; Put(FString::Printf(TEXT("Map/Shingle_0%d"), Dice.RandHelper(5)), P, Any(0, 360), Any(.35f, 1.1f), 0.f, true);
		if (Done % 14 == 0) { const FVector2D Q = P + FVector2D(Any(-200, 200), Any(-200, 200)); Put(FString::Printf(TEXT("Map/Ochre_star_%d"), Dice.RandHelper(2)), Q, Any(0, 360), Any(1.f, 1.7f), 0.f, true); }
	}
	// Parasols stand in little groups on the dry sand.
	for (int32 Try = 0, Done = 0; Try < 6000 && Done < FMath::RoundToInt(9 * Finds); ++Try)
	{
		if (!Pick(-5.5f, -2.2f, P, S) || Height(ToBoard(P)) < Level + 45.f || !Free(P, 9.f)) continue;
		++Done; Take(P, 3.f);
		for (int32 k = 0; k < 1 + Dice.RandHelper(3); ++k)
		{
			const FVector2D Q = k ? P + FVector2D(1, 0).GetRotated(Any(0, 360)) * Any(560, 720) : P; const FSpot Near = Look(Q);
			if (Near.In > .5f || Height(ToBoard(Q)) < Level + 35.f || (k && !Free(Q, -1.f))) continue;
			Put(FString::Printf(TEXT("Map/Parasol_%d"), 1 + Dice.RandHelper(2)), Q, Any(0, 360), Any(1.45f, 1.7f)); if (k) Take(Q, 2.8f);
		}
	}
	// Stacks out in the deep, with a green top.
	for (const FVector2D B : { FVector2D(-330, -60), FVector2D(-420, 470), FVector2D(60, 1330), FVector2D(870, -260), FVector2D(1500, -210), FVector2D(1620, 1200), FVector2D(840, 1390) })
	{
		const FVector2D C = ToWorld(B);
		for (int32 k = 0; k < 5; ++k)
		{
			const float Size = k ? Any(3.f, 5.5f) : Any(6.f, 8.f);
			Put(FString::Printf(TEXT("Map/Tuff_0%d"), Dice.RandHelper(8)), C + (k ? FVector2D(1, 0).GetRotated(k * 90.f + Any(-30, 30)) * Any(450, 800) : FVector2D::ZeroVector), Any(0, 360), Size, 0.f, false, Level - 180.f + (k ? 0.f : 120.f));
		}
	}
}

/** Dense along the rim, low in the meadow, nothing tall where it would hide the road or a tower. */
void ATideLand::Grow()
{
	const auto Any = [this](float A, float B) { return Dice.FRandRange(A, B); };
	const auto Plant = [this](const TCHAR* Kind, int32 Kinds) { return FString::Printf(TEXT("Plants/%s_%02d_LOD0"), Kind, Dice.RandHelper(Kinds)); };
	const auto Where = [&] { return FVector2D(Any(South + 1200, North - 1200), Any(West + 1200, East - 1200)); };
	FVector2D P;
	// Palms in groups of three or four on the sand and the rim. In the south they stand further out: the camera looks over them from there.
	for (int32 Try = 0, Groups = 0; Try < 9000 && Groups < FMath::RoundToInt(20 * Plants); ++Try)
	{
		P = Where(); const FSpot S = Look(P); const FVector2D B = ToBoard(P); const float Z = Height(B);
		const bool bBank = S.In < -20.f && Z > Level + 35.f, bSouth = B.Y > 830.;
		if (!bBank && (S.In < -6.5f || S.In > (bSouth ? -4.f : 2.5f) || S.Road < 11.f || S.Pool < 6.f || Z < Level + 40.f)) continue;
		if (!Free(P, bBank ? 5.f : 7.f)) continue;
		++Groups; const int32 Many = 2 + Dice.RandHelper(3);
		for (int32 k = 0; k < Many; ++k)
		{
			const FVector2D Q = k ? P + FVector2D(1, 0).GetRotated(k * 360.f / Many + Any(-40, 40)) * Any(260, 480) : P; const FSpot T = Look(Q);
			if (T.Road < 9.f || (T.In > (bSouth ? -3.f : 3.5f)) || Height(ToBoard(Q)) < Level + 25.f) continue;
			Put(Plant(TEXT("Palm"), 5), Q, Any(0, 360), Any(.85f, 1.2f), 12.f); Taken.Emplace(Q, 1.6f);
			for (int32 j = 0; j < 4; ++j)
			{
				const FVector2D R = Q + FVector2D(1, 0).GetRotated(Any(0, 360)) * Any(130, 300);
				if (Look(R).Road < 6.8f || Height(ToBoard(R)) < Level + 30.f) continue;
				Put(j % 2 ? Plant(TEXT("Heliconia"), 6) : Plant(TEXT("Agave"), 6), R, Any(0, 360), Any(1.1f, 1.8f), 10.f);
			}
		}
		Taken.Emplace(P, 3.5f);
	}
	// Bushes and big leaves along the edge of the meadow
	for (int32 Try = 0, Done = 0; Try < 12000 && Done < 230 * Plants; ++Try)
	{
		P = Where(); const FSpot S = Look(P); const FWaves V(P, Map);
		if (S.In < -3.2f || S.In > 4.f || S.Road < 7.4f || S.Pool < 1.6f || V.M + .6f * V.N < -.15f || !Free(P, .7f)) continue;
		++Done; const int32 K = Dice.RandHelper(10);
		Put(S.In < -1.2f ? Plant(TEXT("Agave"), 6) : K < 5 ? Plant(TEXT("Myrtle"), 4) : Plant(TEXT("Heliconia"), 6), P, Any(0, 360), Any(1.f, 1.9f), 12.f); Taken.Emplace(P, .8f);
	}
	// Fine grass everywhere, thicker in patches, thin where the grass is short, and never on the road.
	for (int32 Try = 0, Done = 0; Try < 16000 && Done < 950 * Plants; ++Try)
	{
		P = Where(); const FSpot S = Look(P); const FWaves V(P, Map);
		if (S.In < -1.2f || S.Road < 6.3f || S.Pool < 1.4f) continue;
		const float Thick = Smooth(-.35f, .6f, Noise(V.X * .3f + 20.f, V.Y * .3f)) * .75f + .35f * Smooth(6.f, 1.f, S.In);
		if (Dice.FRand() > Thick) continue;
		++Done; const bool bOats = S.In < 3.f && Dice.FRand() < .5f;
		Put(bOats ? Plant(TEXT("Oats"), 4) : Plant(TEXT("Dune"), 14), P, Any(0, 360), Any(1.f, 1.6f), 6.f, true);
	}
	// Flowers in drifts of one colour
	for (int32 Try = 0, Drifts = 0; Try < 3000 && Drifts < 26 * Plants; ++Try)
	{
		P = Where(); const FSpot S = Look(P);
		if (S.In < 0.f || S.Road < 7.f || S.Pool < 2.5f || !Free(P, 5.f)) continue;
		++Drifts; Taken.Emplace(P, 2.f); const int32 Colour = Dice.RandHelper(7);
		for (int32 k = 0; k < 11; ++k)
		{
			const FVector2D Q = P + FVector2D(Any(-230, 230), Any(-330, 330)); const FSpot T = Look(Q);
			if (T.In < -.5f || T.Road < 6.2f) continue;
			Put(FString::Printf(TEXT("Plants/Poppy_%02d_LOD0"), Colour), Q, Any(0, 360), Any(1.f, 1.7f), 6.f);
		}
	}
}

void ATideLand::Finish()
{
	for (auto& Kind : Waiting)
	{
		const FString Name = FPaths::GetCleanFilename(Kind.Key);
		UStaticMesh* Mesh = Cast<UStaticMesh>(FSoftObjectPath(FString::Printf(TEXT("/Game/Art/%s.%s"), *Kind.Key, *Name)).TryLoad());
		if (!Mesh) { UE_LOG(LogTemp, Warning, TEXT("Tide: no mesh %s"), *Kind.Key); continue; }
		const bool bPlant = Kind.Key.StartsWith(TEXT("Plants/")), bCover = Name.StartsWith(TEXT("Dune")) || Name.StartsWith(TEXT("Oats")), bLow = bCover || Name.StartsWith(TEXT("Poppy"));
		UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(this, Mesh->GetNumLODs() > 1 ? UHierarchicalInstancedStaticMeshComponent::StaticClass() : UInstancedStaticMeshComponent::StaticClass());
		if (bPlant) C->ShadowCacheInvalidationBehavior = EShadowCacheInvalidationBehavior::Rigid; // they sway, their shadows stay
		C->SetupAttachment(RootComponent);
		C->SetStaticMesh(Mesh);
		C->SetCollisionProfileName(bPlant ? "NoCollision" : "BlockAll");
		if (Name.StartsWith(TEXT("Tuff")) || Name.StartsWith(TEXT("Shingle"))) C->SetCollisionObjectType(ECC_WorldDynamic); // the sea would paint a white plate around every rock
		C->SetCanEverAffectNavigation(false);
		C->SetGenerateOverlapEvents(false);
		C->SetCastShadow(!bCover);
		C->RegisterComponent();
		C->AddInstances(Kind.Value, false, true);
		Things.Add(C);
		if (bLow) for (int32 i = 0; i < Kind.Value.Num(); ++i) Lows.Add({ C, i, Kind.Value[i] });
	}
	Waiting.Reset();
}

void ATideLand::MakeRoom(FVector2D Board, float Radius, bool bRoom)
{
	const FVector2D P = ToWorld(Board);
	for (const FLow& L : Lows)
	{
		if (FVector2D::DistSquared(FVector2D(L.At.GetLocation()), P) > FMath::Square(Radius) || !L.In.IsValid()) continue;
		FTransform T = L.At; if (bRoom) T.SetScale3D(FVector(.001f));
		L.In->UpdateInstanceTransform(L.Index, T, true, true, true);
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
	Sea->FinishSpawning(At);
	if (auto* Look_ = Cast<UMaterialParameterCollection>(FSoftObjectPath(TEXT("/Game/Art/Materials/MPC_Water.MPC_Water")).TryLoad()))
		if (UMaterialParameterCollectionInstance* Now = World->GetParameterCollectionInstance(Look_)) Now->SetScalarParameterValue("SeaLevel", Level);
}
