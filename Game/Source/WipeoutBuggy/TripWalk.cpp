#include "TripWalk.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "GameModes.h"
#include "InputCoreTypes.h"
#include "InputKeyEventArgs.h"
#include "LootField.h"
#include "MenuScreens.h"
#include "MenuTest.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripGround.h"
#include "TripTabs.h"
#include "TripTrims.h"
#include "UnrealClient.h"

/** The part in front of the trip and the one after it. The way between them belongs to FTripWalk. */
void AMenuTest::FillTrip()
{
	const auto Go = [this](FName Id) { return TFunction<void()>([this, Id] { Point(Id); Press(EKeys::Enter); }); };
	const auto Title = [this] { return Menu->Current() == EMenu::Title; };
	if (FTripWalk::Leg == 2)
	{
		Failed = FTripWalk::Failed;
		Stops = { { TEXT("title_again"), 2.f, [] {}, Title } };
		return;
	}
	FTripWalk::Leg = 1;
	Stops = {
		{ TEXT("title"), 2.f, [] {}, [this, Title] { return Title() && Menu->Spots.MiddleOf("RoadTrip").X > 0; } },
		// Each sign drops its own postcard in at the right.
		{ TEXT("title_races"), 2.f, [this] { Point("Races"); }, [this, Title] { return Title() && Menu->On("Races"); } },
		{ TEXT("title_defense"), 2.f, [this] { Point("TowerDefense"); }, [this, Title] { return Title() && Menu->On("TowerDefense"); } },
		{ TEXT("title_survival"), 2.f, [this] { Point("RoadTrip"); }, [this, Title] { return Title() && Menu->On("RoadTrip"); } },
		// The level changes in the middle of this one, so nobody gets to ask. Whoever does is still in the menu.
		{ TEXT("no_trip"), 120.f, Go("RoadTrip"), [] { return false; } } };
}

TSharedPtr<FTripWalk> FTripWalk::Begin(ARoadTrip& Trip)
{
	const TCHAR* Line = FCommandLine::Get();
	FString Name;
	if (!FParse::Value(Line, TEXT("MenuTest="), Name) || Name != TEXT("trip")) return {};
	auto Walk = MakeShared<FTripWalk>();
	FTripWalk* W = &Walk.Get();
	ARoadTrip* T = &Trip;
	Leg = 1;
	FParse::Value(Line, TEXT("MenuTag="), W->Tag);
	FString Video, Encoder, Lands;
	if (FParse::Value(Line, TEXT("MenuVideo="), Video) && FParse::Value(Line, TEXT("FFmpeg="), Encoder)) W->Tape.Start(Video, Encoder);
	float Stay = 6.f;
	FParse::Value(Line, TEXT("TripStay="), Stay);
	const auto Key = [W, T](const FKey& K) { return TFunction<void()>([W, T, K] { W->Press(*T, K); }); };
	const auto Driving = [T] { return !T->Pages.IsOpen() && !T->GetWorld()->IsPaused() && !T->IsOver(); };
	const auto OnLand = [T] { const FVector P = T->Car()->GetActorLocation(); return P.Z > T->FloorAt(FVector2f(P.X, P.Y)) - 60.; };
	const auto Cards = [T] { return T->Loot()->IsPicking(); };
	const auto Garage = [T] { return T->Pages.IsOpen(); };
	W->Stops = {
		{ TEXT("garage"), 1.f, [] {}, Garage },
		{ TEXT("off"), 1.f, Key(EKeys::SpaceBar), Driving },
		{ TEXT("first_people"), 7.f, [] {}, [Driving, OnLand] { return Driving() && OnLand(); } },
		{ TEXT("cards_come"), 40.f, [W] { W->bHold = true; }, Cards, true, false },
		{ TEXT("cards"), 1.2f, [] {}, Cards }, // they have to fly in first
		// The cards take no key in their first moment. After that the test takes whatever comes.
		{ TEXT("card_taken"), 6.f, [W, Key] { Key(EKeys::Right)(); W->bHold = false; }, [T, Cards] { return !Cards() && T->Rank > 1; }, true } };
	// Every page of the garage in turn, and back to the first one.
	for (int32 i = 1; i <= FTripPages::Count; ++i) W->Stops.Insert({ FString::Printf(TEXT("garage_%d"), i), .8f, Key(EKeys::E), Garage }, i);
	FString Apart;
	if (FParse::Param(Line, TEXT("TripStuff")) && FParse::Value(Line, TEXT("ProfileDir="), Apart)) // never with somebody's own save
	{
		// The garage with the things for the car, each on the real car behind the page, and then a drive with one of each kind.
		FTripBook::Get().OpenAll();
		TripTabs::bAll = true; // a new book would only have Route and Car
		TArray<FStop> Look;
		static const FName Things[] = { "TopCob", "AirGull", "TowShark", "TowDucklings" };
		for (const FName Called : Things)
		{
			const TripTrims::FTrim* Thing = TripTrims::Find(Called);
			if (!Thing) { ++Failed; continue; }
			int32 Before = 0;
			for (const TripTrims::FTrim& Other : TripTrims::All()) { if (Other.Name == Called) break; Before += Other.Kind == Thing->Kind; }
			Look.Add({ TEXT("stuff_") + Called.ToString(), 1.6f, [T, Before, Kind = int32(Thing->Kind)]
				{
					if (T->Pages.Page != FTripPages::Trims) T->Pages.Open(*T, FTripPages::Trims);
					T->Pages.Filter = Kind;
					T->Pages.Selected = Before;
				}, [T] { return T->Pages.IsOpen() && T->Pages.bModel; } });
		}
		Look.Add({ TEXT("stuff_on"), .2f, [T]
			{
				for (const FName Called : { Things[0], Things[1], Things[3] }) if (const TripTrims::FTrim* Thing = TripTrims::Find(Called)) TripTrims::Try[int32(Thing->Kind)] = Called;
				T->Pages.Open(*T);
			}, Garage, false, false });
		W->Stops.Insert(Look, 1);
	}
	FParse::Value(Line, TEXT("TripLands="), Lands);
	float Fight = 10.f; FParse::Value(Line, TEXT("TripFight="), Fight);
	TArray<FString> Picked;
	Lands.ParseIntoArray(Picked, TEXT("+"));
	const auto Zones = FEndlessLand::ReadZones(false);
	for (int32 i = 0; i < Zones.Num(); ++i)
	{
		if (Picked.Num() && !Picked.Contains(FString::FromInt(i))) continue;
		const FString Land = Zones[i].DisplayName.Replace(TEXT(" "), TEXT("-")).ToLower();
		W->Stops.Add({ Land, FMath::Max(Stay * .4f, 1.f), [T, i] { T->Visit(i); }, [T, i, OnLand] { return T->ZoneIndex == i && OnLand(); } });
		W->Stops.Add({ Land + TEXT("_on"), Stay * .6f, [] {}, OnLand });
	}
	W->Stops.Append({
		// The sixth minute at once: a few hundred people and a car full of weapons, first on the beach and then around a boss.
		{ TEXT("fight_starts"), 1.f, [T]
			{
				T->Visit(0);
				T->News.ExactSeconds = FMath::Max(T->News.ExactSeconds, 330.);
				for (const TCHAR* Weapon : { TEXT("SquirtGun"), TEXT("BeachBall"), TEXT("CoconutMortar"), TEXT("SharkPack"), TEXT("LightningLink"), TEXT("SeagullSwarm") }) T->Arms()->Load.Give(Weapon, 5);
				T->Arms()->Refresh();
			}, [T] { return T->Arms()->Load.Weapons.Num() >= 6; }, false, false },
		{ TEXT("fight"), Fight, [] {}, [T] { return T->Crowd()->Alive() > 100; } },
		{ TEXT("pause"), .4f, Key(EKeys::Escape), [T] { return T->bPauseTrip; } },
		{ TEXT("on_again"), .4f, Key(EKeys::Enter), Driving, false, false },
		{ TEXT("boss_comes"), 2.f, [T] { T->SkipToBoss(); }, [T] { return T->BossId != 0; } },
		{ TEXT("boss"), FMath::Max(6.f, Fight * .5f), [] {}, [T] { return T->BossId != 0 && T->Crowd()->Find(T->BossId); } },
		{ TEXT("over"), 2.f, [T] { T->bEndlessHealth = false; T->HurtCar(1e7f); }, [T] { return T->IsOver(); } },
		{ TEXT("home"), 1.f, [W, T] { Leg = 2; W->bLast = true; W->Press(*T, EKeys::Escape); }, [T] { return T->bStopping; }, false, false } });
	return Walk;
}

void FTripWalk::Press(ARoadTrip& Trip, const FKey& Key)
{
	APlayerController* PC = Trip.GetWorld()->GetFirstPlayerController();
	for (const EInputEvent E : { IE_Pressed, IE_Released }) PC->InputKey(FInputKeyEventArgs::CreateSimulated(Key, E, E == IE_Pressed ? 1.f : 0.f));
}

void FTripWalk::Steer(ARoadTrip& Trip)
{
	ABuggyPawn& Car = *Trip.Car();
	const float T = Trip.News.RoundSeconds;
	Car.bAutoDrive = true;
	Car.AutoInput = FBuggyInput();
	Car.AutoInput.Throttle = 1.f;
	Car.AutoInput.Steer = FMath::Clamp(FMath::UnwindDegrees(20.f * FMath::Sin(T * .4f) - float(Car.GetActorRotation().Yaw)) * .02f, -.6f, .6f);
	Car.AutoInput.bBoost = FMath::Fmod(T, 6.f) < 2.f;
	Car.LatchAutoInput();
}

void FTripWalk::Step(ARoadTrip& Trip, float Dt)
{
	if (Tape.IsOn()) Tape.Frame(Trip.GetWorld());
	if (bLast && At >= Stops.Num() - 1) return;
	if (!Trip.IsOver() && !Trip.Pages.IsOpen()) Steer(Trip);
	// It wants to see every place, so the car holds until the test wrecks it.
	if (!Trip.IsOver() && Stops.IsValidIndex(At) && Stops[At].Name != TEXT("over")) Trip.HealCar(Trip.CarMax());
	if (Trip.Loot()->IsPicking() && !bHold) { if ((Thinking += Dt) > .3f) { Thinking = 0.f; Press(Trip, EKeys::Enter); } }
	else Thinking = 0.f;
	Age += Dt;
	if (At >= 0)
	{
		const FStop& S = Stops[At];
		if (!bShot)
		{
			const bool bGood = !S.Check || S.Check();
			if (Age < S.Seconds && !(S.bUntil && bGood)) return;
			// Cards that just opened are in front of what this stop wants to show.
			if (Trip.Loot()->IsPicking() && !bHold && Age < S.Seconds + 10.f) return;
			// A page's pictures come in the background, which takes a while on a slow computer.
			if (Trip.Pages.IsOpen() && IsAsyncLoading() && Age < S.Seconds + 60.f) return;
			Failed += !bGood;
#if !NO_LOGGING
			const FVector P = Trip.Car()->GetActorLocation();
			UE_LOG(LogTemp, Display, TEXT("MENU: trip %-20s %s   land %d, %.0f s, level %d, %d here, %.0f km/h, %.1f m above the ground"), *S.Name, bGood ? TEXT("ok") : TEXT("FAILED"), Trip.ZoneIndex, Trip.News.RoundSeconds,
				Trip.Rank, Trip.Crowd()->Alive(), Trip.Car()->GetState().Velocity.Size() * .036, (P.Z - Trip.FloorAt(FVector2f(P.X, P.Y))) * .01);
#endif
			if (S.bShot && FApp::CanEverRender()) FScreenshotRequest::RequestScreenshot(FPaths::ProjectSavedDir() / FString::Printf(TEXT("MenuTests/%s_%02d_%s.png"), *Tag, At + 3, *S.Name), true, false);
			bShot = true;
			return; // the picture is taken at the end of this frame
		}
	}
	if (++At >= Stops.Num()) return;
	bShot = false;
	Age = 0.f;
	if (At == Stops.Num() - 1) Tape.Stop();
	Stops[At].Do();
}
