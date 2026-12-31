#include "RaceLean.h"
#include "BuggyPawn.h"
#include "CarDeck.h"
#include "EngineUtils.h"
#include "FadingAir.h"
#include "KeptNumbers.h"
#include "MapTrick.h"
#include "RaceBelts.h"
#include "RaceData.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "RaceRival.h"
#include "RaceFeel.h"
#include "RaceTrack.h"
#include "TunePanel.h"

namespace RaceLeanFacts
{
	const FName Track("AbandonShip");

	ARaceDirector* DirectorOf(const UWorld* W)
	{
		const ARaceGameMode* M = W ? W->GetAuthGameMode<ARaceGameMode>() : nullptr;
		return M ? M->GetDirector() : nullptr;
	}
}

void URaceLeanStarter::OnWorldBeginPlay(UWorld& World)
{
	Super::OnWorldBeginPlay(World);
	for (TActorIterator<ARaceTrack> It(&World); It; ++It) if (It->TrackName == RaceLeanFacts::Track) { World.SpawnActor<ARaceLean>(); return; }
}

ARaceLean::ARaceLean() { PrimaryActorTick.bCanEverTick = true; }

ARaceLean* ARaceLean::Of(const UWorld* World)
{
	if (!World) return nullptr;
	TActorIterator<ARaceLean> It(World);
	return It ? *It : nullptr;
}

void ARaceLean::BeginPlay()
{
	Super::BeginPlay();
	if (TActorIterator<ACarDeck> It(GetWorld()); It) Deck = *It;
}

bool ARaceLean::IsHere(const UWorld* World)
{
	const ARaceDirector* R = RaceLeanFacts::DirectorOf(World);
	return R && R->GetTrack() && R->GetTrack()->TrackName == RaceLeanFacts::Track;
}

float ARaceLean::Num(FName Name)
{
	const float* Mine = Changed.Find(Name);
	return Mine ? *Mine : FRaceData::Get().Rule(Name);
}

/** The same for a name written in the code. The race's rules are numbers already, so only the name is kept, and a rule that is being tried counts at once. */
float ARaceLean::Num(const ANSICHAR* Name)
{
	static FKeptNumbers Once;
	const FKeptNumbers::FOne* One = Once.One(Name);
	return Num(One ? One->Name : FName(Name));
}

void ARaceLean::SetNum(FName Name, float To)
{
	// Back at the table's number means the table counts again, also after somebody edits it.
	if (FMath::IsNearlyEqual(FRaceData::Get().Rule(Name), To, 0.0001f)) Changed.Remove(Name); else Changed.Add(Name, To);
}

float ARaceLean::AngleAt(float Seconds)
{
	if (!bOn) return 0.f;
	// It rests on each side for a while, so you can get used to it before it goes back. The first swing starts level.
	const float Swing = FMath::Sin(2.f * PI * Seconds / FMath::Max(Num("ShipLeanEvery"), 2.f));
	return Num("ShipLean") * FMath::Clamp(Swing * 1.4f, -1.f, 1.f);
}

float ARaceLean::ShareAt(float Station)
{
	Station = FRaceFeel::Built(Station); // the table counts metres on the track as it was built
	const float From = Num("ShipLeanFrom"), To = Num("ShipLeanTo");
	return FMath::Clamp(FMath::Min(Station - From, To - Station) / 40.f, 0.f, 1.f);
}

void ARaceLean::AddTo(float Station, FMapForces& Out) const
{
	const float Mine = AngleAt(Clock) * ShareAt(Station);
	Out.Pull += FVector(0, -981. * FMath::Sin(FMath::DegreesToRadians(Mine)), 0);
	// On the road the tires hold against that, so the deck also takes a car along a little, as on the ship's own map.
	Out.Carry += FVector(0, -Mine / 6. * Num("ShipLeanSlides") * 100., 0);
}

void ARaceLean::Tick(float Dt)
{
	Super::Tick(Dt);
	const ARaceDirector* Race = RaceLeanFacts::DirectorOf(GetWorld());
	if (!Race) return;
	Dt = FMath::Min(Dt, .05f); // as the race itself
	Clock = Race->GetPhase() == ERacePhase::Count ? 0.f : Race->FromMoment() ? Race->GetClock() : Clock + Dt;
	const float Angle = AngleAt(Clock);
	if (ACarDeck* Parked = Deck.Get()) { Parked->Roll(*Race, Dt, Angle); Parked->DrawSpots(*Race); }
	// WB_RIVAL_PLACE says that rivals can lean, too. Without it nobody does, so the race stays fair.
#if defined(WB_RIVAL_PLACE)
	const ARaceBelts* Belts = ARaceBelts::Of(GetWorld());
	const bool bFading = AFadingAir::IsHere(GetWorld());
	for (const FRacer& X : Race->GetRacers())
	{
		FMapForces Place;
		AddTo(X.Spot.S, Place);
		if (Belts) Place.Carry += Belts->CarryOf(X.Id);
		if (bFading) Place.AirGravity = AFadingAir::ShareAt(X.Spot.S);
		if (X.Rival) X.Rival->SetPlace(Place); else if (X.Car) { X.Car->SetPlace(Place); FMapTrick::RaceLeans = Angle * ShareAt(X.Spot.S) * Num("ShipLeanPicture"); }
	}
#endif
}

void ARaceLean::EndPlay(const EEndPlayReason::Type Reason)
{
	FMapTrick::RaceLeans = 0.f;
	Super::EndPlay(Reason);
}

#if defined(WB_RIVAL_PLACE)
static FTunePageMaker RaceLeanPage(TEXT("Abandon Ship"), 38, [](FTunePage& P, UTunePanel& Panel)
{
	UTunePanel* Me = &Panel;
	const auto Line = [&P](const TCHAR* Text, const TCHAR* Unit, FName Name, double Step, double Least, double Most, int32 Digits)
	{
		P.Number(Text, Unit, FName(*(TEXT("Race") + Name.ToString())), Step, Least, Most, Digits, [Name] { return double(ARaceLean::Num(Name)); }, [Name](double V) { ARaceLean::SetNum(Name, float(V)); })
			.Starts(FRaceData::Get().Rule(Name)).EveryCar();
	};
	P.Switch(TEXT("The sinking ship leans"), "RaceShipLeans", [] { return ARaceLean::bOn; }, [](bool b) { ARaceLean::bOn = b; }).Starts(1).EveryCar();
	Line(TEXT("How far it leans"), TEXT("degrees"), "ShipLean", 1, 0, 20, 0);
	Line(TEXT("To one side, to the other and back in"), TEXT("s"), "ShipLeanEvery", 2, 4, 120, 0);
	Line(TEXT("How fast cars slide along"), TEXT("m/s"), "ShipLeanSlides", 0.1, 0, 5, 1);
	Line(TEXT("The picture leans along"), TEXT("times"), "ShipLeanPicture", 0.1, 0, 1.5, 1);
	Line(TEXT("Starts at"), TEXT("m"), "ShipLeanFrom", 10, 0, 2200, 0);
	Line(TEXT("Ends at"), TEXT("m"), "ShipLeanTo", 10, 0, 2200, 0);
	P.Action(TEXT("Race from just before the slide"), [Me] { if (ARaceDirector* R = RaceLeanFacts::DirectorOf(Me->World())) R->StartFrom(FRaceFeel::Station(1100.f)); });
}, [](UWorld* W) { return ARaceLean::IsHere(W); });
#endif
