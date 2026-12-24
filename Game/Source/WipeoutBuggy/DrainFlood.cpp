// The flood that pushes the cars, the finish line that floats away, and the F1 page for both. Never compiled in the game yet, see art/race-drain/README.md.
#include "DrainFlood.h"
#include "DrainRules.h"
#include "Engine/StaticMeshActor.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "RaceTrack.h"
#include "TunePanel.h"

double FDrainFlood::Strength = 100, FDrainFlood::ForTheLast = 30, FDrainFlood::Limit = 104, FDrainFlood::Lead = 70;
bool FDrainFlood::bFloats = true;
FCriticalSection FDrainFlood::Guard;
TMap<const AActor*, FDrainFlood::FCurrent> FDrainFlood::Currents;
TWeakObjectPtr<AStaticMeshActor> FDrainFlood::Arch;
FTransform FDrainFlood::Home;
double FDrainFlood::Moored = 0, FDrainFlood::At = 0, FDrainFlood::Shown = 0;
bool FDrainFlood::bLoose = false;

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

FVector FDrainFlood::Push(const AActor* Car, const FVector& Velocity)
{
	FScopeLock Lock(&Guard);
	const FCurrent* C = Currents.Find(Car);
	return C ? C->Way * (DrainRules::Push(C->Extra, (Velocity | C->Way) * 0.01, Limit / 3.6) * 100.0) : FVector::ZeroVector;
}

void FDrainFlood::LetGo() { bLoose = true; }
void FDrainFlood::PutBack() { bLoose = false; At = Moored; }
FString FDrainFlood::FlowText() { return FString::Printf(TEXT("+%.0f km/h here"), Shown * 3.6); }
FString FDrainFlood::FinishText() { return FString::Printf(TEXT("at %.0f m"), At); }

void FDrainFlood::Tick(UWorld* World, float Dt)
{
	ARaceDirector* Race = DrainShape::Race(World);
	if (!Race)
	{
		if (Arch.IsValid() || !Currents.IsEmpty()) { FScopeLock Lock(&Guard); Currents.Reset(); Arch = nullptr; }
		return;
	}
	const ARaceTrack& Track = *Race->GetTrack();
	const TArray<FRacer>& Racers = Race->GetRacers();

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
	}

	// ---- The finish line. It's the fourth thing in the drop collection, after the three loads
	if (!Track.Spans.IsValidIndex(3) || !Track.Spans[3]) return;
	AStaticMeshActor* Line = Track.Spans[3];
	if (Arch.Get() != Line)
	{
		Arch = Line;
		Home = Line->GetActorTransform();
		At = Moored = Track.Find(Home.GetLocation()).S;
		bLoose = false;
	}
	if (Race->GetClock() < 0.f || (!bFloats && !bLoose)) PutBack();
	const FRacer* Me = Race->GetPlayer();
	if (!Me) for (const FRacer& X : Racers) if (!Me || X.Spot.S > Me->Spot.S) Me = &X;
	if (!Me) return;
	if (bLoose || bFloats) At = DrainRules::Float(At, bLoose ? FMath::Max(Me->Spot.S, At - Lead + 5.0) : Me->Spot.S, Lead, Track.Length, Dt);
	if (At <= Moored) { Line->SetActorTransform(Home); return; }

	FVector Dir;
	FVector Where = Track.At(At, 0.f, -1, &Dir);
	double Up = 0;
	for (float B : Track.Bridges) Up = FMath::Max(Up, DrainRules::Hop(At, B));
	const double Clock = Race->GetClock();
	Where.Z += (Up + 0.15 * FMath::Sin(Clock * 1.7)) * 100.0;
	// It turns with the road from the way it was moored, and rocks a little.
	FVector First;
	Track.At(Moored, 0.f, -1, &First);
	const FQuat Turn = FQuat::FindBetweenNormals(First.GetSafeNormal2D(), Dir.GetSafeNormal2D());
	const FQuat Rock(Dir.GetSafeNormal2D(), FMath::DegreesToRadians(1.5 * FMath::Sin(Clock * 1.3)));
	Line->SetActorLocationAndRotation(Where, Rock * Turn * Home.GetRotation());
}

static FTunePageMaker DrainPage(TEXT("Down the Drain"), 39, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	const auto Line = [&P](const TCHAR* Name, const TCHAR* Unit, FName Key, double Step, double Least, double Most, double& Value)
	{
		const double Start = Value;
		double* V = &Value;
		P.Number(Name, Unit, Key, Step, Least, Most, 0, [V] { return *V; }, [V](double New) { *V = New; }).Starts(Start).EveryCar();
	};
	Line(TEXT("How hard the flood pushes"), TEXT("%"), "DrainPush", 10, 0, 200, FDrainFlood::Strength);
	Line(TEXT("Extra push for whoever is last"), TEXT("%"), "DrainLast", 10, 0, 150, FDrainFlood::ForTheLast);
	Line(TEXT("The flood stops pushing at"), TEXT("km/h"), "DrainLimit", 2, 60, 130, FDrainFlood::Limit);
	P.Switch(TEXT("The finish line floats away"), "DrainFloats", [] { return FDrainFlood::bFloats; }, [](bool b) { FDrainFlood::bFloats = b; });
	Line(TEXT("How far ahead of you it stays"), TEXT("m"), "DrainLead", 5, 20, 200, FDrainFlood::Lead);
	P.Action(TEXT("Let the finish go now"), [] { FDrainFlood::LetGo(); }, [] { return FDrainFlood::FinishText(); });
	P.Action(TEXT("Put the finish back where it was moored"), [] { FDrainFlood::PutBack(); });
	P.Action(TEXT("What the flood gives you here"), [] {}, [] { return FDrainFlood::FlowText(); });
	Panel.EveryFrame([Me](float) { if (UWorld* W = Me->World(); W && !W->IsPaused()) FDrainFlood::Tick(W, W->GetDeltaSeconds()); });
}, [](UWorld* W) { return DrainShape::Race(W) != nullptr; });
