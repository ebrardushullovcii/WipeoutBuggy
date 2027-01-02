#include "TideLife.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "TideBoard.h"
#include "TideLand.h"
#include "TideLooks.h"
#include "TunePanel.h"
#include "UObject/UObjectIterator.h"
using namespace TideGround;

namespace TideLifeLocal { const FVector2D Heart(740, 540); constexpr int32 Ways = 120; }
using namespace TideLifeLocal;

ATideLife::ATideLife()
{
	PrimaryActorTick.bCanEverTick = true;
	RootComponent = CreateDefaultSubobject<USceneComponent>("Root");
	RootComponent->SetMobility(EComponentMobility::Movable);
}

void ATideLife::Leave()
{
	for (UInstancedStaticMeshComponent* C : Kinds) if (C) C->DestroyComponent();
	for (auto* Some : { &Sky, &Coast }) { for (UInstancedStaticMeshComponent* C : *Some) if (C) C->DestroyComponent(); Some->Reset(); }
	Kinds.Reset(); Known.Reset(); All.Reset(); Lane.Reset();
}

UInstancedStaticMeshComponent* ATideLife::Kind(const FString& Path, int32 Floats)
{
	if (const int32* Is = Known.Find(Path)) return Kinds[*Is];
	UStaticMesh* Mesh = Cast<UStaticMesh>(FSoftObjectPath(FString::Printf(TEXT("/Game/Art/%s.%s"), *Path, *FPaths::GetCleanFilename(Path))).TryLoad());
	if (!Mesh) { UE_LOG(LogTemp, Warning, TEXT("Tide: no mesh %s"), *Path); return nullptr; }
	auto* C = NewObject<UInstancedStaticMeshComponent>(this);
	C->SetupAttachment(RootComponent); C->SetStaticMesh(Mesh); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCanEverAffectNavigation(false);
	C->bReceivesDecals = false; C->bAffectDistanceFieldLighting = false; C->NumCustomDataFloats = Floats; C->SetCastShadow(!Path.Contains(TEXT("Foam")));
	C->RegisterComponent();
	Known.Add(Path, Kinds.Add(C));
	return C;
}

/** Boats keep their distance: in every direction the first place from which the water stays free, and then no sharp corners. */
void ATideLife::Horizons(int32 Map, TFunctionRef<UStaticMesh*(const FString&)> Model)
{
	FRandomStream Dice(6400 + Map); const auto Any = [&Dice](float A, float B) { return Dice.FRandRange(A, B); };
	TMap<UStaticMesh*, TArray<FTransform>> Clouds, Lands;
	float Turn = Any(0.f, 360.f);
	for (const FFar& F : Theme(Map).Beyond)
	{
		const bool bStone = FString(F.Parts[0]).StartsWith(TEXT("Stone/"));
		for (int32 I = 0, Many = FMath::RoundToInt(F.Many * Horizon); I < Many; ++I)
		{
			// All around, each in a stretch of its own
			const float At = Turn + 360.f * (I + Any(-.3f, .3f)) / Many, Away = F.Away * Any(.85f, 1.25f) * 100.f, Big = Any(.75f, 1.3f);
			const FVector Here(FMath::Cos(FMath::DegreesToRadians(At)) * Away, FMath::Sin(FMath::DegreesToRadians(At)) * Away, ATideLand::Level + F.High * Big * 100.f);
			for (int32 K = 0, Lumps = bStone ? 4 : F.Parts.Num(); K < Lumps; ++K)
			{
				UStaticMesh* Mesh = Model(bStone ? FString::Printf(TEXT("Stone/%d"), Dice.RandHelper(StoneCuts)) : FString(F.Parts[K])); if (!Mesh) continue;
				const UStaticMesh* First = bStone ? Mesh : Model(F.Parts[0]); const FBox Box = (First ? First : Mesh)->GetBoundingBox();
				const float Share = bStone ? 1.f / (1.f + .55f * K) : 1.f, Size = F.Wide * 100.f * Big * Share / FMath::Max(float(FMath::Max(Box.GetSize().X, Box.GetSize().Y)), 1.f);
				const FRotator Way(0, bStone ? Any(0, 360) : F.High > 20.f ? At + 90.f + F.Yaw : At + F.Yaw, 0); const FVector Foot(Box.GetCenter().X, Box.GetCenter().Y, Box.Min.Z);
				const FVector Aside = K && bStone ? FRotator(0, Any(0, 360), 0).Vector() * F.Wide * 62.f * Big : FVector::ZeroVector;
				(F.High > 20.f ? Clouds : Lands).FindOrAdd(Mesh).Emplace(Way, Here + Aside - Way.RotateVector(Foot * Size) - FVector(0, 0, F.High > 20.f ? 0. : Box.GetSize().Z * Size * (bStone ? .38 : .06)), FVector(Size));
			}
		}
		Turn += 77.f;
	}
	for (const auto* Some : { &Clouds, &Lands }) for (const auto& Each : *Some)
	{
		auto* C = NewObject<UInstancedStaticMeshComponent>(this);
		C->SetupAttachment(RootComponent); C->SetStaticMesh(Each.Key); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->SetCanEverAffectNavigation(false); C->SetCastShadow(false);
		C->bReceivesDecals = false; C->bAffectDistanceFieldLighting = false; C->bAffectDynamicIndirectLighting = false; C->RegisterComponent(); C->AddInstances(Each.Value, false, true);
		(Some == &Clouds ? Sky : Coast).Add(C);
	}
}

void ATideLife::Settle(const ATideLand& Land, TFunctionRef<bool(FVector2D)> Room, TFunctionRef<UStaticMesh*(const FString&)> Model)
{
	Leave(); Horizons(Land.Which(), Model);
	const FTheme& L = Theme(Land.Which()); FRandomStream Dice(5200 + Land.Which());
	TArray<float> Near; Near.Init(0.f, Ways);
	for (int32 I = 0; I < Ways; ++I)
	{
		const FVector2D Way = FVector2D(1, 0).GetRotated(I * 360.f / Ways); float Far = 1150.f;
		// From the land outwards: the first stretch of open water that is wide enough for a boat and a little more
		for (float R = 300.f, Free = 0.f; R < 1150.f; R += 15.f) { Free = Room(Heart + Way * R) ? Free + 15.f : 0.f; if (Free >= 75.f) { Far = R - 30.f; break; } }
		Near[I] = Far;
	}
	// The widest place nearby counts, and that gets rounded.
	TArray<float> Wide = Near; for (int32 I = 0; I < Ways; ++I) for (int32 K = -2; K <= 2; ++K) Wide[I] = FMath::Max(Wide[I], Near[(I + K + Ways) % Ways]);
	Lane.Init(0.f, Ways); for (int32 I = 0; I < Ways; ++I) { float Sum = 0; for (int32 K = -2; K <= 2; ++K) Sum += Wide[(I + K + Ways) % Ways]; Lane[I] = Sum / 5.f; }

	const auto Add = [&](const FString& Path, FOne O, int32 Floats)
	{
		UInstancedStaticMeshComponent* C = Kind(Path, Floats); if (!C) return;
		O.Kind = Known[Path]; O.Index = C->AddInstance(FTransform(FQuat::Identity, FVector(0, 0, -1e5f), FVector(.001f)), true);
		if (Path.StartsWith(TEXT("Props/"))) C->SetCustomDataValue(O.Index, 2, 1.f);
		if (O.bBoat && O.High <= 0.f) if (UInstancedStaticMeshComponent* F = Kind(TEXT("Props/Fin_FoamTrailThin"), 4)) { O.Foam = F->AddInstance(FTransform(FQuat::Identity, FVector(0, 0, -1e5f), FVector(.001f)), true); F->SetCustomDataValue(O.Foam, 2, 1.f); }
		All.Add(O);
	};
	int32 Ship = 0;
	for (const FMover& M : L.Movers)
		for (int32 I = 0, Many = FMath::RoundToInt(M.Many * Boats); I < Many; ++I)
		{
			FOne O; O.bBoat = M.Reach.IsZero(); O.Middle = M.Middle; O.Reach = M.Reach; O.High = M.High; O.Speed = M.Speed * Dice.FRandRange(.85f, 1.15f); O.Size = M.Size; O.Turn = M.Turn; O.Bob = M.Bob; O.Luck = Dice.FRand() * 6.28f;
			O.At = O.bBoat ? 2.f * PI * (.618f * Ship++ + .04f) : 2.f * PI * I / Many + O.Luck;
			Add(M.Mesh, O, 4);
		}
	for (int32 F = 0; F < L.Flocks; ++F)
	{
		// Over the water, never over the board: seen from the camera they would cover surfers and building spots.
		const float Start = 2.f * PI * (F + Dice.FRand() * .6f) / L.Flocks, Speed = Dice.FRandRange(7.f, 10.f) * (F % 2 ? -1.f : 1.f), High = Dice.FRandRange(9.f, 15.f), Away = Dice.FRandRange(25.f, 70.f);
		for (int32 I = 0, Many = FMath::RoundToInt(5 * Gulls); I < Many; ++I)
		{
			// A loose wedge behind the first one
			FOne O; O.bGull = true; O.Away = Away + 24.f * ((I + 1) / 2) * (I % 2 ? 1.f : -1.f); O.High = High + Dice.FRandRange(-1.f, 1.f); O.Speed = Speed; O.Size = Dice.FRandRange(2.f, 2.5f); O.At = Start - .05f * ((I + 1) / 2) * FMath::Sign(Speed); O.Luck = Dice.FRand() * 6.28f;
			Add(TEXT("Birds/Gull_Fly"), O, 3);
		}
	}
	Move(0.f);
}

float ATideLife::Out(float Angle) const
{
	const float K = FMath::Fmod(FMath::Fmod(Angle, 2.f * PI) + 2.f * PI, 2.f * PI) / (2.f * PI) * Ways; const int32 I = int32(K) % Ways;
	return FMath::Lerp(Lane[I], Lane[(I + 1) % Ways], K - FMath::FloorToFloat(K));
}

FVector2D ATideLife::Lap(const FOne& O, float Angle) const
{
	const FVector2D Way(FMath::Cos(Angle), FMath::Sin(Angle));
	if (O.bGull) return Heart + Way * (Out(Angle) + O.Away + 30.f * FMath::Sin(Angle * 5.f));
	return O.bBoat ? Heart + Way * (Out(Angle) + 14.f * FMath::Sin(O.Luck * 5.f)) : O.Middle + Way * O.Reach;
}

void ATideLife::Move(float Dt)
{
	Clock += Dt;
	for (FOne& O : All)
	{
		if (!O.Speed) continue;
		// So many metres a second on any curve
		const FVector2D A = Lap(O, O.At), B = Lap(O, O.At + .01f); const float Metres = FMath::Max(float(FVector2D::Distance(A, B)) * ATideLand::Unit * .01f, .01f);
		O.At += O.Speed * Dt * .01f / Metres;
		const FVector2D P = Lap(O, O.At), N = Lap(O, O.At + .03f * FMath::Sign(O.Speed)), Q = Lap(O, O.At + .12f * FMath::Sign(O.Speed));
		const FVector2D Here = ATideLand::ToWorld(P), Ahead = ATideLand::ToWorld(N) - Here, Later = ATideLand::ToWorld(Q) - ATideLand::ToWorld(N);
		const float Yaw = FMath::RadiansToDegrees(FMath::Atan2(Ahead.Y, Ahead.X)), Bend = FMath::FindDeltaAngleDegrees(Yaw, float(FMath::RadiansToDegrees(FMath::Atan2(Later.Y, Later.X)))), T = float(Clock) + O.Luck;
		const bool bWater = O.bBoat && O.High <= 0.f;
		const float Z = ATideLand::Level + O.High * 100.f + O.Bob * 100.f * FMath::Sin(T * 1.1f);
		FRotator Lean(bWater ? 2.5f * FMath::Sin(T * 1.3f) : 0.f, Yaw, bWater ? 3.5f * FMath::Sin(T * .9f + 1.f) : O.High > 15.f ? FMath::Clamp(Bend * .8f, -32.f, 32.f) : 2.f * FMath::Sin(T * .8f));
		FQuat Turn = FQuat(Lean) * FQuat(FVector::UpVector, FMath::DegreesToRadians(O.Turn));
		Kinds[O.Kind]->UpdateInstanceTransform(O.Index, FTransform(Turn, FVector(Here, Z), FVector(O.Size)), true, false, true);
		// Gulls beat their wings for a while and then ride the wind.
		if (O.bGull) { const float Beat = FMath::SmoothStep(-.1f, .5f, FMath::Sin(T * .55f)); const float Data[3] = { float(FMath::Fmod(Clock * 6.5 + O.Luck * 3., 2. * PI)), Beat, O.Luck * 10.f }; Kinds[O.Kind]->SetCustomData(O.Index, MakeArrayView(Data, 3), false); }
		if (O.Foam >= 0) if (const int32* F = Known.Find(TEXT("Props/Fin_FoamTrailThin")))
		{
			const float Wide = float(Kinds[O.Kind]->GetStaticMesh()->GetBoundingBox().GetExtent().GetMin()) * O.Size * .01f; const FVector2D Dir = Ahead.GetSafeNormal();
			Kinds[*F]->UpdateInstanceTransform(O.Foam, FTransform(FRotator(0, Yaw, 0), FVector(Here - Dir * (Wide * 2.1f) * 100.f, ATideLand::Level + 6.f), FVector(Wide * .13f, Wide * .05f, .3f)), true, false, true);
		}
	}
}

void ATideLife::Tick(float Dt)
{
	Super::Tick(Dt);
	const FTideBoard* B = FTideBoard::Live;
	for (UInstancedStaticMeshComponent* C : Sky) if (C) C->SetRelativeRotation(FRotator(0, GetWorld()->GetTimeSeconds() * .12 * Pace, 0));
	if (All.IsEmpty() || (B && B->bPaused && !B->bSetup)) return;
	Move(FMath::Min(Dt, .1f) * Pace);
}

void ATideLife::Again()
{
	for (TObjectIterator<ATideLand> It; It; ++It) if (It->GetWorld() && It->GetWorld()->IsGameWorld() && It->Which() >= 0) It->Enliven();
}

static FTunePageMaker TideLifePage(TEXT("Tower Defense: life around the islands"), 75, [](FTunePage& P, UTunePanel&)
{
	P.Group = ETuneGroup::Rounds;
	P.Number(TEXT("Boats, planes and whatever else goes around an island"), TEXT("%"), "TideBoats", 50, 0, 300, 0, [] { return ATideLife::Boats * 100.; }, [](double V) { const float New = float(V * .01); if (New != ATideLife::Boats) { ATideLife::Boats = New; ATideLife::Again(); } }).Starts(100);
	P.Number(TEXT("Gulls along the shore"), TEXT("%"), "TideGulls", 20, 0, 300, 0, [] { return ATideLife::Gulls * 100.; }, [](double V) { const float New = float(V * .01); if (New != ATideLife::Gulls) { ATideLife::Gulls = New; ATideLife::Again(); } }).Starts(100);
	P.Number(TEXT("Clouds and far islands on the horizon"), TEXT("%"), "TideHorizon", 25, 0, 300, 0, [] { return ATideLife::Horizon * 100.; }, [](double V) { const float New = float(V * .01); if (New != ATideLife::Horizon) { ATideLife::Horizon = New; ATideLife::Again(); } }).Starts(100);
	P.Number(TEXT("How fast they all go"), TEXT("%"), "TideLifePace", 10, 0, 300, 0, [] { return ATideLife::Pace * 100.; }, [](double V) { ATideLife::Pace = float(V * .01); }).Starts(100);
});
