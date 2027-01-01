// The flood that pushes the cars, how it looks, the finish line that floats away, the toys that circle in the drain, and the F1 page for all of them. See art/race-drain/README.md.
#include "DrainFlood.h"
#include "DrainRules.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "Misc/DelayedAutoRegister.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "RaceFeel.h"
#include "RaceTrack.h"
#include "TunePanel.h"
#include "UObject/UObjectGlobals.h"

double FDrainFlood::Strength = 100, FDrainFlood::ForTheLast = 30, FDrainFlood::Limit = 104, FDrainFlood::Lead = 70;
bool FDrainFlood::bFloats = true;
FCriticalSection FDrainFlood::Guard;
TMap<const AActor*, FDrainFlood::FCurrent> FDrainFlood::Currents;
double FDrainFlood::PushLimit = 104;
TWeakObjectPtr<AStaticMeshActor> FDrainFlood::Arch;
FTransform FDrainFlood::Home;
double FDrainFlood::Moored = 0, FDrainFlood::At = 0, FDrainFlood::Shown = 0;
bool FDrainFlood::bLoose = false;
double FDrainFlood::Speed = 100, FDrainFlood::Whites = 100, FDrainFlood::Ripple = 100, FDrainFlood::Spin = 100, FDrainFlood::Turned = 0;
bool FDrainFlood::bSpray = true;
TArray<FDrainFlood::FToy> FDrainFlood::Toys;

namespace DrainShape
{
	/** The race, if this level is this one. */
	ARaceDirector* Race(const UWorld* W)
	{
		const ARaceGameMode* M = W ? W->GetAuthGameMode<ARaceGameMode>() : nullptr;
		ARaceDirector* R = M ? M->GetDirector() : nullptr;
		return R && R->GetTrack() && R->GetTrack()->TrackName == FName("DownTheDrain") ? R : nullptr;
	}
}

void FDrainFlood::SetLimit(double To)
{
	Limit = To;
	FScopeLock Lock(&Guard);
	PushLimit = To;
}

FVector FDrainFlood::Push(const AActor* Car, const FVector& Velocity)
{
	FScopeLock Lock(&Guard);
	const FCurrent* C = Currents.Find(Car);
	return C ? C->Way * (DrainRules::Push(C->Extra, (Velocity | C->Way) * 0.01, PushLimit / 3.6) * 100.0) : FVector::ZeroVector;
}

bool FDrainFlood::Wets(const AActor* Car)
{
	if (!bSpray) return false;
	FScopeLock Lock(&Guard);
	return Currents.Contains(Car);
}

/** The menu's numbers for the water. Every sheet of it reads them from one place, MPC_Flood, made by Tools/flood_water.py. */
void FDrainFlood::LookAt(UWorld* World)
{
	static TWeakObjectPtr<UMaterialParameterCollection> Look;
	static TWeakObjectPtr<UWorld> Asked;
	static double Was[3];
	static TWeakObjectPtr<UWorld> Tried;
	// Once per level. Without its files this would go to the disk in every picture.
	if (!Look.IsValid() && Tried != World)
	{
		Tried = World;
		const bool bLong = FRaceFeel::Road.IsValid() && FRaceFeel::Road->BuiltLength > 0.f;
		const TCHAR* LongPath = TEXT("/Game/Art/Race/Materials/DownTheDrainLong/MPC_Flood.MPC_Flood");
		const TCHAR* ShortPath = TEXT("/Game/Art/Race/Materials/DownTheDrain/MPC_Flood.MPC_Flood");
		Look = Cast<UMaterialParameterCollection>(FSoftObjectPath(bLong ? LongPath : ShortPath).TryLoad());
		if (!Look.IsValid() && !bLong) Look = Cast<UMaterialParameterCollection>(FSoftObjectPath(LongPath).TryLoad());
	}
	if (!Look.IsValid() || (Asked == World && Was[0] == Speed && Was[1] == Whites && Was[2] == Ripple)) return;
	Asked = World;
	Was[0] = Speed; Was[1] = Whites; Was[2] = Ripple;
	if (UMaterialParameterCollectionInstance* Now = World->GetParameterCollectionInstance(Look.Get()))
	{
		const FCollectionScalarParameter* Usual = Look->GetScalarParameterByName("Speed");
		Now->SetScalarParameterValue("Speed", float((Usual ? Usual->DefaultValue : 13.f) * Speed / 100.0));
		Now->SetScalarParameterValue("Whites", float(Whites / 100.0));
		Now->SetScalarParameterValue("Ripple", float(Ripple / 100.0));
	}
}

namespace DrainShape
{
	/** DRAIN in art/race-drain/source/route.py, or where Tools/stretch_race.py moved it. */
	FVector DrainOf(const ARaceTrack& Track) { const FVector* Moved = Track.Moved.Find("Drain"); return Moved ? FVector(FVector2D(*Moved), 0.) : FVector(80255.0, -24997.0, 0.0); }
	constexpr int32 Steps = 96;
	/** Where the finish line is in Track.Spans: right after the loads that fall, one for each bridge. The toys come after it. */
	int32 FinishOf(const ARaceTrack& Track) { return Track.Bridges.Num(); }
}

/**
 * Looks up the funnel's height and slope under every toy, all the way round: 192 rays for each of them.
 * The level's loading does this at its end, where nobody waits for a picture. It used to happen in the race's first picture.
 * The ground gives the same heights there as in any picture after it. MoveToys still asks, so a level that got here another way has them too.
 */
void FDrainFlood::MeasureToys(const ARaceTrack& Track, const TCHAR* When)
{
	using namespace DrainShape;
	const FVector Drain = DrainOf(Track);
	const int32 First = FinishOf(Track) + 1, Count = FMath::Max(Track.Spans.Num() - First, 0);
	if (Toys.Num() != Count || (Count && Toys[0].Actor.Get() != Track.Spans[First]))
	{
		const double Began = FPlatformTime::Seconds();
		Toys.Reset();
		Turned = 0;
		for (int32 i = 0; i < Count; ++i)
		{
			FToy& T = Toys.AddDefaulted_GetRef();
			T.Actor = Track.Spans[First + i];
			if (!T.Actor.IsValid()) continue;
			T.Actor->GetStaticMeshComponent()->SetCastShadow(false); // a shadow that moves costs the most
			T.Home = T.Actor->GetActorTransform();
			const FVector Off = T.Home.GetLocation() - Drain;
			T.Radius = Off.Size2D();
			T.Angle = FMath::Atan2(Off.Y, Off.X);
			// The funnel is a slanted one, so every place on the way round has its own height and slope.
			for (int32 k = 0; k < Steps; ++k)
			{
				const double A = T.Angle - UE_DOUBLE_TWO_PI * k / Steps;
				float Z[2] = { float(T.Home.GetLocation().Z), float(T.Home.GetLocation().Z) };
				for (int32 j = 0; j < 2; ++j)
				{
					const FVector P = Drain + FVector(FMath::Cos(A), FMath::Sin(A), 0) * (T.Radius + (j ? 300.0 : -300.0));
					FHitResult Hit;
					if (Track.GetWorld()->LineTraceSingleByObjectType(Hit, P + FVector(0, 0, 4200), P, FCollisionObjectQueryParams(ECC_WorldStatic))) Z[j] = Hit.ImpactPoint.Z;
				}
				T.High.Add((Z[0] + Z[1]) * 0.5f);
				T.Slope.Add(FMath::Atan2(Z[1] - Z[0], 600.f));
			}
		}
		if (Count) UE_LOG(LogTemp, Display, TEXT("DrainFlood: measured the funnel under %d toys with %d rays in %.1f ms, %s"), Count, Count * Steps * 2, (FPlatformTime::Seconds() - Began) * 1000.0, When);
	}
}

/** Everything in the drop collection after the finish line circles in the funnel. */
void FDrainFlood::MoveToys(const ARaceTrack& Track, const TArray<FRacer>& Racers, float Dt)
{
	using namespace DrainShape;
	const FVector Drain = DrainOf(Track);
	MeasureToys(Track, TEXT("in a picture"));
	Turned = FMath::Fmod(Turned + Dt * 0.24 * Spin / 100.0, UE_DOUBLE_TWO_PI * 6);
	// They circle at the very end of the road. Until a car is within 800 m nobody can see them move, so they rest and then go on from where they would be.
	bool bSeen = Racers.IsEmpty();
	for (const FRacer& X : Racers) bSeen |= FVector::DistSquared2D(X.Pos, Drain) < FMath::Square(80000.);
	if (!bSeen) return;
	const double Clock = Track.GetWorld()->GetTimeSeconds();
	for (int32 i = 0; i < Toys.Num(); ++i)
	{
		const FToy& T = Toys[i];
		if (!T.Actor.IsValid() || T.High.Num() != Steps) continue;
		// The ones further in go round faster, like the water.
		const double By = FMath::Fmod(Turned * (T.Radius > 3600 ? 1.0 : T.Radius > 3000 ? 7.0 / 6.0 : 1.5), UE_DOUBLE_TWO_PI), At_ = By / UE_DOUBLE_TWO_PI * Steps;
		const int32 A = int32(At_) % Steps, B = (A + 1) % Steps;
		const float K = float(At_ - FMath::FloorToDouble(At_));
		const double Angle = T.Angle - By;
		const FVector Out(FMath::Cos(Angle), FMath::Sin(Angle), 0);
		FVector P = Drain + Out * T.Radius;
		P.Z = T.Home.GetLocation().Z + FMath::Lerp(T.High[A], T.High[B], K) - T.High[0] + 12.0 * FMath::Sin(Clock * 1.9 + i * 2.0);
		const FQuat Round(FVector::UpVector, -By), Lean(FVector(-Out.Y, Out.X, 0), -(FMath::Lerp(T.Slope[A], T.Slope[B], K) - T.Slope[0]) + FMath::DegreesToRadians(4.0 * FMath::Sin(Clock * 1.3 + i)));
		T.Actor->SetActorLocationAndRotation(P, Lean * Round * T.Home.GetRotation());
	}
}

void FDrainFlood::LetGo() { bLoose = true; }
void FDrainFlood::PutBack() { bLoose = false; At = Moored; }
FString FDrainFlood::FlowText() { return FString::Printf(TEXT("+%.0f km/h here"), Shown * 3.6); }
FString FDrainFlood::FinishText() { return FString::Printf(TEXT("at %.0f m"), At); }

void FDrainFlood::Clear()
{
	FScopeLock Lock(&Guard);
	Currents.Reset();
	Arch = nullptr;
	Toys.Reset();
	Turned = Moored = At = Shown = 0.;
	bLoose = false;
}

void FDrainFlood::Tick(const ARaceDirector& Race, float Dt)
{
	const ARaceTrack& Track = *Race.GetTrack();
	const TArray<FRacer>& Racers = Race.GetRacers();
	LookAt(Race.GetWorld());
	MoveToys(Track, Racers, Dt);

	// ---- The water runs from the landing of the first jump to the lip of the third
	if (Track.Lips.Num() > 2)
	{
		const float Begin = Track.Lips[0] + Track.Gaps[0], End = Track.Lips[2];
		TMap<const AActor*, FCurrent> Next;
		Shown = 0;
		for (const FRacer& X : Racers)
		{
			if (X.Fall > 0.f || X.Down > 0.f || X.Spot.Cut >= 0 || FMath::Abs(X.Spot.U) > 26.f) continue; // the first shortcut runs above the water
			const double Flow = DrainRules::Flow(X.Spot.S, Track.BendAt(X.Spot.S), Begin, End) * Strength / 100.0 * DrainRules::Share(X.Place, Racers.Num(), ForTheLast / 100.0);
			if (Flow > 0.05) Next.Add(X.Actor(), { X.Spot.Dir, (float)Flow });
			if (X.bPlayer) Shown = Flow;
		}
		FScopeLock Lock(&Guard);
		Currents = MoveTemp(Next);
		PushLimit = Limit;
	}

	// ---- The finish line. In the drop collection it comes after the loads. The longer track can have more than three of those
	const int32 Finish = DrainShape::FinishOf(Track);
	if (!Track.Spans.IsValidIndex(Finish) || !Track.Spans[Finish]) return;
	AStaticMeshActor* Line = Track.Spans[Finish];
	if (Arch.Get() != Line)
	{
		Arch = Line;
		Line->GetStaticMeshComponent()->SetCastShadow(false);
		Home = Line->GetActorTransform();
		At = Moored = Track.Find(Home.GetLocation()).S;
		bLoose = false;
	}
	if (Race.GetClock() < 0.f || (!bFloats && !bLoose)) PutBack();
	const FRacer* Me = Race.GetPlayer();
	if (!Me) for (const FRacer& X : Racers) if (!Me || X.Spot.S > Me->Spot.S) Me = &X;
	if (!Me) return;
	if (bLoose || bFloats) At = DrainRules::Float(At, bLoose ? FMath::Max(Me->Spot.S, At - Lead + 5.0) : Me->Spot.S, Lead, Track.Length, Dt);
	if (At <= Moored) { Line->SetActorTransform(Home); return; }

	FVector Dir;
	FVector Where = Track.At(At, 0.f, -1, &Dir);
	double Up = 0;
	for (float B : Track.Bridges) Up = FMath::Max(Up, DrainRules::Hop(At, B));
	const double Clock = Race.GetClock();
	Where.Z += (Up + 0.15 * FMath::Sin(Clock * 1.7)) * 100.0;
	// It turns with the road from the way it was moored, and rocks a little.
	FVector First;
	Track.At(Moored, 0.f, -1, &First);
	const FQuat Turn = FQuat::FindBetweenNormals(First.GetSafeNormal2D(), Dir.GetSafeNormal2D());
	const FQuat Rock(Dir.GetSafeNormal2D(), FMath::DegreesToRadians(1.5 * FMath::Sin(Clock * 1.3)));
	Line->SetActorLocationAndRotation(Where, Rock * Turn * Home.GetRotation());
}

static FTunePageMaker DrainPage(TEXT("Down the Drain"), 39, [](FTunePage& P, UTunePanel&)
{
	const auto Line = [&P](const TCHAR* Name, const TCHAR* Unit, FName Key, double Step, double Least, double Most, double& Value)
	{
		const double Start = Value;
		double* V = &Value;
		P.Number(Name, Unit, Key, Step, Least, Most, 0, [V] { return *V; }, [V](double New) { *V = New; }).Starts(Start).EveryCar();
	};
	Line(TEXT("How hard the flood pushes"), TEXT("%"), "DrainPush", 10, 0, 200, FDrainFlood::Strength);
	Line(TEXT("Extra push for whoever is last"), TEXT("%"), "DrainLast", 10, 0, 150, FDrainFlood::ForTheLast);
	P.Number(TEXT("The flood stops pushing at"), TEXT("km/h"), "DrainLimit", 2, 60, 130, 0, [] { return FDrainFlood::Limit; }, [](double New) { FDrainFlood::SetLimit(New); }).Starts(FDrainFlood::Limit).EveryCar();
	P.Switch(TEXT("The finish line floats away"), "DrainFloats", [] { return FDrainFlood::bFloats; }, [](bool b) { FDrainFlood::bFloats = b; });
	Line(TEXT("How far ahead of you it stays"), TEXT("m"), "DrainLead", 5, 20, 200, FDrainFlood::Lead);
	P.Action(TEXT("Let the finish go now"), [] { FDrainFlood::LetGo(); }, [] { return FDrainFlood::FinishText(); });
	P.Action(TEXT("Put the finish back where it was moored"), [] { FDrainFlood::PutBack(); });
	Line(TEXT("How fast the water runs"), TEXT("%"), "DrainWaterSpeed", 10, 0, 300, FDrainFlood::Speed);
	Line(TEXT("How white it is"), TEXT("%"), "DrainWaterFoam", 10, 0, 200, FDrainFlood::Whites);
	Line(TEXT("How rough it is"), TEXT("%"), "DrainWaterWaves", 10, 0, 300, FDrainFlood::Ripple);
	Line(TEXT("How fast the drain turns its toys"), TEXT("%"), "DrainToys", 10, 0, 400, FDrainFlood::Spin);
	P.Switch(TEXT("Wheels throw up water on the flood"), "DrainSpray", [] { return FDrainFlood::bSpray; }, [](bool b) { FDrainFlood::bSpray = b; });
	P.Action(TEXT("What the flood gives you here"), [] {}, [] { return FDrainFlood::FlowText(); });
}, [](UWorld* W) { return DrainShape::Race(W) != nullptr; });

namespace DrainShape
{
	// When the level is open and its race stands, before the first picture.
	static FDelayedAutoRegisterHelper AtLoading(EDelayedRegisterRunPhase::ObjectSystemReady, []
	{
		FCoreUObjectDelegates::PostLoadMapWithWorld.AddLambda([](UWorld* World) { if (const ARaceDirector* R = Race(World)) FDrainFlood::MeasureToys(*R->GetTrack(), TEXT("at the end of loading")); });
	});
}
