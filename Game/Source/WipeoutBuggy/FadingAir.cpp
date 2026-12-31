#include "FadingAir.h"
#include "BuggyPawn.h"
#include "EngineUtils.h"
#include "RaceBelts.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "RaceLean.h"
#include "RaceRival.h"
#include "RaceFeel.h"
#include "RaceTrack.h"
#include "TunePanel.h"

namespace
{
	ARaceDirector* FadingRace(const UWorld* W)
	{
		const ARaceGameMode* M = W ? W->GetAuthGameMode<ARaceGameMode>() : nullptr;
		return M ? M->GetDirector() : nullptr;
	}
}

void UFadingAirStarter::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	for (TActorIterator<ARaceTrack> It(&World); It; ++It) if (It->TrackName == "BlackRun") { World.SpawnActor<AFadingAir>(); return; }
}

AFadingAir::AFadingAir() { PrimaryActorTick.bCanEverTick = true; }

bool AFadingAir::IsHere(const UWorld* World)
{
	const ARaceDirector* R = FadingRace(World);
	return R && R->GetTrack() && R->GetTrack()->TrackName == "BlackRun";
}

float AFadingAir::Num(FName Name)
{
	const float* Mine = Changed.Find(Name);
	return Mine ? *Mine : FRaceData::Get().Rule(Name);
}

void AFadingAir::SetNum(FName Name, float To)
{
	// Back at the table's number means the table counts again, also after somebody edits it.
	if (FMath::IsNearlyEqual(FRaceData::Get().Rule(Name), To, 0.0001f)) Changed.Remove(Name); else Changed.Add(Name, To);
}

float AFadingAir::ShareAt(float Station)
{
	Station = FRaceFeel::Built(Station); // the table counts metres on the track as it was built
	const float From = Num("FadeFrom"), To = Num("FadeTo");
	if (!bOn || To <= 0.f) return 1.f;
	return FMath::Lerp(1.f, Num("FadeShare"), FMath::Clamp((Station - From) / FMath::Max(To - From, 1.f), 0.f, 1.f));
}

void AFadingAir::Tick(float Dt)
{
	Super::Tick(Dt);
	// WB_RIVAL_PLACE comes with art/race-black-run/game/fading-gravity.patch. Without it nobody gets lighter, so the race stays fair.
#if defined(WB_RIVAL_PLACE)
	const ARaceDirector* Race = FadingRace(GetWorld());
	if (Race)
	{
		const ARaceBelts* Belts = ARaceBelts::Of(GetWorld());
		const ARaceLean* Lean = ARaceLean::Of(GetWorld());
		for (const FRacer& X : Race->GetRacers())
		{
			FMapForces Place;
			if (Lean) Lean->AddTo(X.Spot.S, Place);
			if (Belts) Place.Carry += Belts->CarryOf(X.Id);
			Place.AirGravity = ShareAt(X.Spot.S);
			if (X.Rival) X.Rival->SetPlace(Place); else if (X.Car) X.Car->SetPlace(Place);
		}
	}
#endif
}

#if defined(WB_RIVAL_PLACE)
static FTunePageMaker FadingPage(TEXT("Black Run"), 38, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	const auto Line = [&P](const TCHAR* Text, const TCHAR* Unit, FName Name, double Step, double Least, double Most, int32 Digits)
	{
		P.Number(Text, Unit, FName(*(TEXT("BlackRun") + Name.ToString())), Step, Least, Most, Digits, [Name] { return double(AFadingAir::Num(Name)); }, [Name](double V) { AFadingAir::SetNum(Name, float(V)); })
			.Starts(FRaceData::Get().Rule(Name)).EveryCar();
	};
	P.Switch(TEXT("Gravity fades on the climb"), "BlackRunFade", [] { return AFadingAir::bOn; }, [](bool b) { AFadingAir::bOn = b; }).Starts(1).EveryCar();
	Line(TEXT("Gravity left at the top"), TEXT("times"), "FadeShare", 0.05, 0.2, 1, 2);
	Line(TEXT("Starts to fade at"), TEXT("m"), "FadeFrom", 10, 1000, 2150, 0);
	Line(TEXT("Down to the lowest at"), TEXT("m"), "FadeTo", 10, 1000, 2150, 0);
	P.Action(TEXT("Race from just before the climb"), [Me] { if (ARaceDirector* R = FadingRace(Me->World())) R->StartFrom(FRaceFeel::Station(1500.f)); });
}, [](UWorld* W) { return AFadingAir::IsHere(W); });
#endif
