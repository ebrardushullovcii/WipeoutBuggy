#include "TripFilm.h"
#include "TripSecondHalf.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/OverlapResult.h"
#include "Engine/World.h"
#include "FxField.h"
#include "GameSettings.h"
#include "HAL/PlatformMisc.h"
#include "InputCoreTypes.h"
#include "Kismet/GameplayStatics.h"
#include "LootField.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "RenderTimer.h"
#include "RoadTrip.h"
#include "SignKit.h"
#include "UnrealClient.h"
#include "TripGround.h"
#include "TripScenery.h"
#include "TripSettings.h"
#include "TripTips.h"
#include "WeaponClear.h"

TSharedPtr<FTripFilm> FTripFilm::Begin(ARoadTrip& Trip)
{
	const TCHAR* Line = FCommandLine::Get();
	FString Path, Encoder, Only;
	auto Film = MakeShared<FTripFilm>();
	if (FParse::Value(Line, TEXT("TripWhole="), Film->Folder))
	{
		FParse::Value(Line, TEXT("WholeEvery="), Film->Every);
		Film->bHeals = FParse::Param(Line, TEXT("WholeHeals"));
		FTripTips::bOn = false;
		return Film;
	}
	if (FParse::Value(Line, TEXT("TripPlaces="), Film->Folder))
	{
		Film->Sight = 0;
		FParse::Value(Line, TEXT("PlacesOf="), Film->PlacesOf);
		Film->bPostcards = FParse::Param(Line, TEXT("Postcards"));
		FParse::Value(Line, TEXT("Spots="), Film->Spots);
		FParse::Value(Line, TEXT("Try="), Film->TryOut, false);
		if ((Film->bSightShots = FParse::Param(Line, TEXT("Sights")))) Film->Spots = 8;
		FParse::Value(Line, TEXT("SightFrom="), Film->SightFrom); FParse::Value(Line, TEXT("SightBack="), Film->SightBack);
		if (FParse::Param(Line, TEXT("LandShots"))) Film->bLandShots = Film->bPostcards = true;
		FTripTips::bOn = false;
		return Film;
	}
	if (FParse::Value(Line, TEXT("TripArms="), Film->Folder))
	{
		FParse::Value(Line, TEXT("ArmsOf="), Film->PlacesOf);
		FParse::Value(Line, TEXT("ArmsAt="), Film->ArmsAt);
		Film->bArms = true;
		Film->Act = 0;
		FTripTips::bOn = false;
		TripSettings::ShowEvery = 0.f;
		TripSettings::BossPeriod = 1e6f;
		TripSettings::XpRate = 0.f;
		return Film;
	}
	if (FParse::Value(Line, TEXT("TripShows="), Film->Folder))
	{
		Film->Act = 0;
		FParse::Value(Line, TEXT("ShowsOf="), Film->PlacesOf);
		Film->bLate = FParse::Param(Line, TEXT("ShowsLate"));
		Film->bStill = FParse::Param(Line, TEXT("ShowsStill"));
		Film->bSecond = FParse::Param(Line, TEXT("ShowsSecond"));
		Film->bBosses = Film->bSecond || FParse::Param(Line, TEXT("ShowsBosses"));
		FTripTips::bOn = false;
		TripSettings::ShowEvery = 0.f;
		TripSettings::BossPeriod = 1e6f;
		return Film;
	}
	if (!FParse::Value(Line, TEXT("TripFilm="), Path)) return {};
	FTripFilm* Me = &Film.Get();
	ARoadTrip* T = &Trip;
	Me->File = Path;
	FParse::Value(Line, TEXT("FFmpeg="), Encoder);
	Me->Tape.Start(Path, Encoder);
	Sign::FilmTime = 0.;
	FTripTips::bOn = false;
	int32 FightLand = 6;
	FParse::Value(Line, TEXT("FilmLand="), FightLand);

	const auto Clean = [T] { for (const TCHAR* Old : { TEXT("SquirtGun"), TEXT("BeachBall"), TEXT("PersonalWave") }) T->Arms()->Load.Give(Old, 0); };
	const auto Has = [T](std::initializer_list<const TCHAR*> Weapons, int32 Level)
	{
		for (const TCHAR* Weapon : Weapons) T->Arms()->Load.Give(Weapon, Level > 5 ? FLoadout::MostWeaponLevel(Weapon) + 1 : Level);
		T->Arms()->Refresh();
	};
	const auto Is = [T](float Seconds, int32 Level) { T->News.ExactSeconds = Seconds; T->News.RoundSeconds = Seconds; T->Rank = Level; T->Xp = 0; };
	/** Nobody waits for a boss or a level that belongs to another scene. */
	const auto NoBoss = [T](int32 Beaten) { T->BossCount = Beaten; };

	Me->Scenes = {
		{ TEXT("beach"), 0, 2.4f, 10.f, [] {}, [T, Me, Told = false](float S) mutable { if (S > 4.6f && !Told) { Told = true; T->GiveLevel(); Me->bWantsCards = true; } } },
		{ TEXT("moon"), 1, 8.6f, 5.f, [=] { T->Visit(1); Is(95.f, 5); Has({ TEXT("BeachBall"), TEXT("LightningLink") }, 2); } },
		{ TEXT("canyon"), 2, 8.f, 5.f, [=] { NoBoss(1); T->Visit(2); Is(205.f, 9); Has({ TEXT("LightningLink"), TEXT("SharkPack") }, 4); } },
		{ TEXT("snow"), 7, 9.f, 5.f, [=] { NoBoss(1); T->Visit(7); Is(310.f, 13); Has({ TEXT("LightningLink"), TEXT("SharkPack"), TEXT("CoconutMortar") }, 5); } },
		{ TEXT("fight"), FightLand, 12.f, 20.f, [=]
			{
				NoBoss(2); T->Visit(FightLand); Is(455.f, 20); Clean();
				for (const TCHAR* Effect : { TEXT("MoreAtOnce"), TEXT("BiggerArea"), TEXT("FasterFiring") }) T->Arms()->Load.Give(Effect, 3);
				Has({ TEXT("SharkPack"), TEXT("TornadoDrift") }, 6);
				Has({ TEXT("LightningLink"), TEXT("CoconutMortar"), TEXT("SeagullSwarm"), TEXT("FireTrail") }, 5);
				FLoadout::MergeWait = 1000.f; // not before the film shows it
			}, [T, Me, Told = false](float S) mutable { if (S > 4.f && !Told) { Told = true; FLoadout::MergeWait = 0.f; T->GiveLevel(); Me->bWantsCards = true; } } },
		{ TEXT("boss"), 0, 11.f, 28.f, [=]
			{
				// The last of six, in minute 20. When he's down, the finish follows by itself.
				NoBoss(TripSettings::BossGoal - 1); T->Visit(0);
				Is(TripSettings::GoalSeconds - 11.6f, 30);
				TripSettings::BossTough = .004f; TripSettings::BossLasts = 6.f;
				// Fewer people, so that the car keeps its pace and he stays in front of it.
				TripSettings::Density = .2f; TripSettings::BossAhead = 18.f; TripSettings::Danger = TripSettings::Contact = .5f;
				// What a car has by then: four merged weapons, and the effects for them.
				T->Arms()->Load.Clear();
				Has({ TEXT("Sharknado"), TEXT("StormGrid"), TEXT("MeteorShower"), TEXT("CrabBombers"), TEXT("RubberDuckArmy"), TEXT("LaserHeadlights") }, 5);
				for (const TCHAR* Effect : { TEXT("MoreAtOnce"), TEXT("BiggerArea"), TEXT("FasterFiring"), TEXT("Bounce"), TEXT("CriticalHits"), TEXT("AirTime") }) T->Arms()->Load.Give(Effect, 5);
				T->Arms()->Refresh();
			} } };
	if (FParse::Value(Line, TEXT("FilmOnly="), Only))
	{
		TArray<FString> Picked;
		Only.ParseIntoArray(Picked, TEXT("+"));
		// The others still happen, so that the car has what it had by then. They only take no time.
		for (int32 i = 0; i < Me->Scenes.Num(); ++i) if (!Picked.Contains(FString::FromInt(i + 1))) { Me->Scenes[i].Warm = .1f; Me->Scenes[i].Seconds = 0.f; }
	}
	return Film;
}

void FTripFilm::Next(ARoadTrip& Trip)
{
	if (At >= 0)
		UE_LOG(LogTemp, Display, TEXT("FILM: %-8s %.1f s, %d here, %d rammed or shot, level %d, lowest health %.0f%%, backed out %d times, %.1f s of drifting, %.1f s of boost, longest jump %.1f s"), *Scenes[At].Name, Age, Trip.Crowd()->Alive(), Trip.News.Kills, Trip.Rank,
			Lowest * 100.f, Driver.Backed, Driver.Slid, Boosted, Air);
	if (bFilms) Cuts += FString::Printf(TEXT("%s,%.4f,%.3f\n"), *Scenes[At].Name, Began, FApp::GetCurrentTime() - Began);
	++At;
	Age = AtEnd = Air = Boosted = 0.f; Lowest = 1.f; bFilms = bWantsCards = false;
	Driver = FTripDriver();
	Driver.DriftEvery = 5.f;
	if (Scenes.IsValidIndex(At)) { Scenes[At].Start(); Driver.Home = Scenes[At].Land; return; }
	bDone = true;
	Tape.Stop();
	FFileHelper::SaveStringToFile(Cuts, *(File + TEXT(".cuts.csv")));
	UE_LOG(LogTemp, Display, TEXT("FILM: done, %d pictures in %s"), Drawn, *File);
	FPlatformMisc::RequestExit(false);
}

/** Looks at them, moves to the best one and takes it, like a player who knows what they want. */
void FTripFilm::Cards(ARoadTrip& Trip, float Dt)
{
	const int32 Count = Trip.Upgrades().Cards(Trip).Num();
	if (!Count) { Trip.Choose(0); return; } // a merge
	if (!bFilms) { Trip.Choose(0); return; }
	Thinking += Dt;
	// Everybody can read the first one and the merge. The others are only there to be seen.
	const bool bLong = At == 0 || Trip.Upgrades().About() == ETripPick::Merge;
	if (Thinking > (bLong ? .9f : .6f) && !Moved && Count > 1 && Trip.Upgrades().About() != ETripPick::Merge) { Moved = 1; Trip.Press(EKeys::Right); }
	if (Thinking > (bLong ? 1.7f : 1.f)) { Trip.Press(EKeys::Enter); Thinking = 0.f; Moved = 0; }
}

void FTripFilm::Step(ARoadTrip& Trip, float Dt)
{
	if (bDone) return;
	if (!Folder.IsEmpty()) { if (bStill) Still(Trip, Dt); else if (bArms) Arms(Trip, Dt); else if (bLate) LateFight(Trip, Dt); else if (Act >= 0) Acts(Trip, Dt); else if (Sight >= 0) Places(Trip); else Whole(Trip, Dt); return; }
	// The film runs on in slow motion and behind the cards, so it has a clock of its own.
	const float Real = FApp::GetDeltaTime();
	Sign::FilmTime = Clock += Real;
	if (At < 0) Next(Trip);
	if (bDone) return;
	const FScene& Now = Scenes[At];
	const bool bSoon = Age > Now.Warm - .6f && Now.Seconds > 0.f;
	if (UGameViewportClient* View = Trip.GetWorld()->GetGameViewport()) View->bDisableWorldRendering = !bFilms && !bSoon;
	if (bFilms) { Tape.Frame(Trip.GetWorld()); ++Drawn; }
	Age += Real;
	if (Trip.bAtFinish) AtEnd += Real;
	if (!bFilms && Age >= Now.Warm)
	{
		if (Now.Seconds <= 0.f) { Next(Trip); return; }
		bFilms = true; Age = 0.f;
		if (Now.Name != TEXT("boss")) Trip.Car()->AddBoost(1.f);
		Began = FApp::GetCurrentTime();
	}
	else if (bFilms && (Age >= Now.Seconds || AtEnd > 5.f)) { Next(Trip); return; }
	// The film shows every hit, but the drive has to reach the end.
	Lowest = FMath::Min(Lowest, Trip.CarHealth() / FMath::Max(Trip.CarMax(), 1.f));
	if (!bFilms) Trip.HealCar(Trip.CarMax());
	else if (const float Lacks = Trip.CarMax() * .22f - Trip.CarHealth(); Lacks > 0.f) Trip.HealCar(Lacks);
	if (Trip.bAtFinish || Trip.IsOver()) return;
	if (bFilms && Now.During) Now.During(Age);
	const FBuggyState& Car = Trip.Car()->GetState();
	if (bFilms) { Air = FMath::Max(Air, Car.AirTime); Boosted += Car.bBoosting ? Real : 0.f; }
#if !NO_LOGGING
	if (bFilms && int32(Age) != int32(Age - Real))
	{
		const FSurfer* Boss = Trip.Crowd()->Find(Trip.BossId);
		const FVector To = Boss ? Boss->Pos - Trip.Car()->GetActorLocation() : FVector::ZeroVector;
		UE_LOG(LogTemp, Display, TEXT("FILM: %2.0f s, %.0f km/h, land %d, health %.0f, %d here, %s"), Age, Car.Velocity.Size() * .036, Trip.ZoneIndex, Trip.CarHealth() / FMath::Max(Trip.CarMax(), 1.f) * 100.f, Trip.Crowd()->Alive(),
			Trip.Loot()->IsPicking() ? TEXT("cards") : Boss ? *FString::Printf(TEXT("the boss has %.0f of %.0f, %.0f m away, %.0f degrees beside the bonnet"), Boss->Health, Boss->MaxHealth, To.Size2D() * .01, FMath::UnwindDegrees(To.Rotation().Yaw - Trip.Car()->GetActorRotation().Yaw)) : TEXT(""));
	}
#endif
	if (Trip.Loot()->IsPicking()) { bWantsCards = false; Cards(Trip, Real); return; }
	Thinking = 0.f; Moved = 0;
	if (!bWantsCards) Trip.Xp = FMath::Min(Trip.Xp, Trip.Need() * 7 / 10);
	Driver.Drive(Trip, Dt);
}

void FTripFilm::AlongRoads(ARoadTrip& Trip)
{
	// Spots of each land after the other, along its roads where it has any. Main maps have the same with -MapShots.
	const auto& Zones = Trip.Land->AllZones();
	while (Zones.IsValidIndex(Sight / Spots) && !PlacesOf.IsEmpty() && !(TEXT("+") + PlacesOf + TEXT("+")).Contains(TEXT("+") + Zones[Sight / Spots].Name.ToString() + TEXT("+"))) Sight += Spots;
	const int32 Zone = Sight / Spots, Spot = Sight % Spots;
	if (!Zones.IsValidIndex(Zone)) { if (!bDone) FPlatformMisc::RequestExit(false); bDone = true; return; }
	if (Warmed == 0)
	{
		if (Spot == 0) Trip.Visit(Zone);
		const FEndlessLand& Land = *Trip.Land;
		// The first spot is the start. The others lie around it, each about 300 m from the last.
		FVector2D P(Land.Start().GetLocation());
		float Yaw = float(Land.Start().Rotator().Yaw);
		for (int32 Try = 0; Spot > 0 && Try < 40; ++Try)
		{
			P = FVector2D(Land.Start().GetLocation()) + FVector2D(30000. * FMath::Sqrt(double(Spot)) + Try * 2500., 0.).GetRotated(Spot * 137.5 + Try * 11.);
			if (Land.MixAt(P).Main != Zone || Land.MixAt(P).ShareOf(Zone) < .9f) continue;
			Yaw = Spot * 75.f;
			if (!FEndlessLand::HasRoad(Land.AllZones()[Zone]) || Land.ToRoad(P, 0., Yaw)) break;
		}
		FString Name = FString::FromInt(Spot);
		if (bSightShots)
		{
			// The land's big sights one after the other, each from the way that leads to it.
			const FLandScenery& Scene = Trip.Ground->Scenery();
			TArray<int32> Own;
			for (int32 i = 0; i < Scene.Models().Num(); ++i) if (Scene.Models()[i].Zone == Zone && Scene.Models()[i].Kind == FLandModel::EKind::Sight) Own.Add(i);
			if (!Own.IsValidIndex(Spot)) { Sight = (Zone + 1) * Spots; return; }
			Name = Scene.Models()[Own[Spot]].Name.ToString();
			for (int32 R = 1; R <= 24; ++R) for (int32 Y = -R; Y <= R; ++Y) for (int32 X = -R; X <= R; ++X)
			{
				FLandThing One;
				if (FMath::Max(FMath::Abs(X), FMath::Abs(Y)) != R || !Scene.Sight({ X, Y }, One) || One.Model != Own[Spot]) continue;
				const FVector2D Out = FVector2D(0., 1.).GetRotated(One.Yaw + SightFrom) * (Scene.YardOf(Scene.Models()[One.Model]) + 3200. + SightBack * 100.);
				P = FVector2D(One.At) + Out;
				Yaw = float(FMath::RadiansToDegrees(FMath::Atan2(-Out.Y, -Out.X)));
				R = 99; Y = X = 99;
			}
		}
		ShotName = Name;
		const FVector Where(P.X, P.Y, Trip.Land->Height(P) + 120.f);
		Trip.Ground->PrepareLanding(Where);
		Trip.Car()->PlaceAt(Where, FRotator(0., Yaw, 0.).Vector());
	}
	// Each console command of -Try=A|B gets a picture of its own, one on top of the other, to find out what makes a colour what it is.
	TArray<FString> Tries;
	TryOut.ParseIntoArray(Tries, TEXT("|"));
	// Nothing is drawn until all the land is there, and then it gets a few pictures to settle in.
	if (Warmed != 12 || Trip.Ground->IsWhole()) ++Warmed;
	if (UGameViewportClient* View = Trip.GetWorld()->GetGameViewport()) View->bDisableWorldRendering = Warmed < 13;
	const int32 Since = Warmed - 24, One = Since / 8;
	if (Since >= 0 && Since % 8 == 0) FScreenshotRequest::RequestScreenshot(Folder / (FString::Printf(TEXT("%s-%s"), *Zones[Zone].Name.ToString(), *ShotName) + (One ? FString::Printf(TEXT("-%d.png"), One) : FString(TEXT(".png")))), false, false);
	if (Since >= 0 && Since % 8 == 2 && Tries.IsValidIndex(One) && GEngine) GEngine->Exec(Trip.GetWorld(), *Tries[One]);
	if (Since > 1 + 8 * Tries.Num()) { Warmed = 0; ++Sight; }
}

void FTripFilm::Places(ARoadTrip& Trip)
{
	Trip.HealCar(Trip.CarMax());
	if (Trip.Loot()->IsPicking()) { Trip.Choose(0); return; }
	if (bLandShots) { AlongRoads(Trip); return; }
	const auto All = Trip.Ground->Scenery().Places(); // a copy: going to another land makes new ones
	// The land comes in and the picture settles over several frames.
	if (Warmed == 0)
	{
		TArray<FString> Asked;
		PlacesOf.ParseIntoArray(Asked, TEXT("+"));
		for (; All.IsValidIndex(Sight); ++Sight)
		{
			if (!PlacesOf.IsEmpty() && !Asked.Contains(Trip.Land->AllZones()[All[Sight].Zone].Name.ToString()) && !Asked.Contains(All[Sight].Name.ToString())) continue;
			if (Trip.VisitPlace(Sight)) break;
			UE_LOG(LogTemp, Display, TEXT("PLACES: no %s near"), *All[Sight].Name.ToString());
		}
		if (!All.IsValidIndex(Sight)) { bDone = true; FPlatformMisc::RequestExit(false); return; }
	}
	if (++Warmed == 14) FScreenshotRequest::RequestScreenshot(Folder / FString::Printf(TEXT("%02d-%s.png"), Sight, *All[Sight].Name.ToString()), !bPostcards, false);
	if (Warmed > 16) { Warmed = 0; ++Sight; }
}

void FTripFilm::Still(ARoadTrip& Trip, float Dt)
{
	Trip.HealCar(Trip.CarMax());
	if (Trip.Loot()->IsPicking()) { Trip.Choose(0); return; }
	UGameViewportClient* View = Trip.GetWorld()->GetGameViewport();
	if (ActShots == 0)
	{
		ActShots = 1;
		Trip.Visit(5);
		for (const TCHAR* Weapon : { TEXT("SquirtGun"), TEXT("LightningLink"), TEXT("SharkPack"), TEXT("CoconutMortar"), TEXT("SeagullSwarm"), TEXT("FireTrail") }) Trip.Arms()->Load.Give(Weapon, 3);
		Trip.Arms()->Refresh();
		Trip.News.ExactSeconds = Trip.News.RoundSeconds = 750.f;
		Trip.Rank = 25; Trip.BossCount = 4;
	}
	ActTime += Dt;
	constexpr float Stop = 30.f;
	if (ActTime < Stop) { Driver.Drive(Trip, Dt); if (View) View->bDisableWorldRendering = true; return; }
	// From here on nothing moves. Every picture gets its own frames to settle in.
	if (View) View->bDisableWorldRendering = false;
	UGameplayStatics::SetGlobalTimeDilation(&Trip, .0001f);
	static const TCHAR* const Names[] = { TEXT("1-as-it-is"), TEXT("2-no-flash"), TEXT("3-no-ice"), TEXT("4-neither"), TEXT("5-no-smoothing"), TEXT("6-no-haze"), TEXT("7-light-of-the-coast") };
	constexpr int32 Settle = 24;
	if (Act >= int32(UE_ARRAY_COUNT(Names))) { if (!bDone) FPlatformMisc::RequestExit(false); bDone = true; return; }
	if (++Warmed == 1)
	{
		const auto Is = [this](std::initializer_list<int32> Of) { for (const int32 i : Of) if (i == Act + 1) return true; return false; };
		FGameSettings::Live.bCalm = Is({ 2, 4 });
		FClearFight::Ice.Mine = Is({ 3, 4 }) ? 0.f : -1.f;
		FClearFight::Cold.Mine = Is({ 3, 4 }) ? 0.f : -1.f;
		TripSettings::bOwnLight = !Is({ 7 });
		if (GEngine) for (const FString& Say : { FString::Printf(TEXT("r.AntiAliasingMethod %d"), Is({ 5 }) ? 0 : 4), FString::Printf(TEXT("ShowFlag.Fog %d"), Is({ 6 }) ? 0 : 2) }) GEngine->Exec(Trip.GetWorld(), *Say);
	}
	if (Warmed == Settle) FScreenshotRequest::RequestScreenshot(Folder / FString(Names[Act]) + TEXT(".png"), false, false);
	if (Warmed > Settle + 2) { Warmed = 0; ++Act; }
}

/**
 * One weapon after another in the full crowd of minute 13 (or -ArmsAt=Minute), with its last trick and a few pictures in a row, because most of them only make sense in motion.
 * -TripArms=Folder -ArmsOf=BusLine+CraterMice. A weapon that wants something from the driver gets it. A plus one of the usual weapons makes company: BusLine&SharkPack.
 */
void FTripFilm::Arms(ARoadTrip& Trip, float Dt)
{
	Trip.HealCar(Trip.CarMax());
	if (Trip.Loot()->IsPicking()) { Trip.Choose(0); return; }
	TArray<FString> Asked, Now;
	PlacesOf.ParseIntoArray(Asked, TEXT("+"));
	if (!Asked.IsValidIndex(Act)) { if (!bDone) FPlatformMisc::RequestExit(false); bDone = true; return; }
	Asked[Act].ParseIntoArray(Now, TEXT("&"));
	FLoadout& Load = Trip.Arms()->Load;
	if (ActShots == 0)
	{
		ActShots = 1; ActTime = 0.f;
		if (Act == 0) { Trip.News.ExactSeconds = Trip.News.RoundSeconds = ArmsAt * 60.f; Trip.Rank = 34; }
		Load.Clear(); Load.Merged.Reset();
		for (const FString& W : Now) Load.Give(FName(*W), FLoadout::MostWeaponLevel(FName(*W)) + 1);
		Trip.Arms()->Refresh();
		for (const FString& W : Now) Trip.Arms()->Welcome(FName(*W));
	}
	const float Was = ActTime;
	ActTime += Dt;
	Driver.Drive(Trip, Dt);
	bool bSoon = false;
	const float Begins = Act ? 7.f : 14.f; // the first one waits until the crowd is there
	for (int32 i = 0; i < 6; ++i)
	{
		const float Snap = Begins + i * 0.5f;
		bSoon |= ActTime > Snap - .2f && ActTime < Snap + .1f;
		if (Was < Snap && ActTime >= Snap) FScreenshotRequest::RequestScreenshot(Folder / FString::Printf(TEXT("%s-%d.png"), *Now[0], i + 1), true, false);
	}
	if (UGameViewportClient* View = Trip.GetWorld()->GetGameViewport()) View->bDisableWorldRendering = !bSoon;
	if (ActTime > Begins + 3.f) { ActShots = 0; ++Act; }
}

void FTripFilm::LateFight(ARoadTrip& Trip, float Dt)
{
	Trip.HealCar(Trip.CarMax());
	if (Trip.Loot()->IsPicking()) { Trip.Choose(0); return; }
	if (ActShots == 0)
	{
		ActShots = 1;
		for (const TCHAR* Weapon : { TEXT("SquirtGun"), TEXT("LightningLink"), TEXT("SharkPack"), TEXT("CoconutMortar"), TEXT("SeagullSwarm"), TEXT("FireTrail") }) Trip.Arms()->Load.Give(Weapon, 5);
		Trip.Arms()->Refresh();
		Trip.News.ExactSeconds = Trip.News.RoundSeconds = 780.f;
		Trip.Rank = 34; Trip.BossCount = 4;
	}
	const float Was = ActTime;
	ActTime += Dt;
	Driver.Drive(Trip, Dt);
	bool bSoon = false;
	const auto Due = [&](float Seconds) { bSoon |= ActTime > Seconds - .6f && ActTime < Seconds + .15f; return Was < Seconds && ActTime >= Seconds; };
	const auto Shoot = [&](const TCHAR* What) { FScreenshotRequest::RequestScreenshot(Folder / FString(What) + TEXT(".png"), true, false); };
	const float Calm = ActShots == 2 ? 0.f : 6.f;
	for (int32 i = 0; i < 3; ++i)
	{
		static const TCHAR* const AsIs[] = { TEXT("1-calm"), TEXT("2-calm"), TEXT("3-calm") };
		static const TCHAR* const Before[] = { TEXT("1-before"), TEXT("2-before"), TEXT("3-before") };
		if (Due(18.f + i * 5.f)) Shoot(AsIs[i]);
		if (Due(18.1f + i * 5.f)) ActShots = 2;
		if (Due(19.1f + i * 5.f)) Shoot(Before[i]);
		if (Due(19.3f + i * 5.f)) ActShots = 1;
	}
	TripSettings::CalmNear = Calm;
	if (Due(34.f)) { Trip.Meta.Special.Charge = 1.f; Trip.Meta.Special.Press(Trip, Trip.Meta); }
	if (Due(34.5f)) Shoot(TEXT("4-special-1"));
	if (Due(35.5f)) Shoot(TEXT("4-special-2"));
	if (ActTime > 37.f) { if (!bDone) FPlatformMisc::RequestExit(false); bDone = true; }
	if (UGameViewportClient* View = Trip.GetWorld()->GetGameViewport()) View->bDisableWorldRendering = !bSoon;
}

/** Ten seconds of every land until the crowd is there, then its events one after another with the driver going on, and the gates at the end. */
void FTripFilm::Acts(ARoadTrip& Trip, float Dt)
{
	Trip.HealCar(Trip.CarMax());
	if (Trip.Loot()->IsPicking()) { Trip.Choose(0); return; }
	const auto& Lands = Trip.Land->AllZones();
	while (Lands.IsValidIndex(Act) && !PlacesOf.IsEmpty() && !PlacesOf.Contains(Lands[Act].Name.ToString())) ++Act;
	if (!Lands.IsValidIndex(Act)) { if (!bDone) FPlatformMisc::RequestExit(false); bDone = true; return; }
	TArray<const FTripShow*> Own;
	for (const FTripShow& S : Trip.Shows.All()) if (S.Land == Lands[Act].Name) Own.Add(&S);
	const auto Shoot = [&](const FString& What) { FScreenshotRequest::RequestScreenshot(Folder / FString::Printf(TEXT("%d-%s-%s.png"), Act, *Lands[Act].Name.ToString(), *What), true, false); };
	if (ActShots == 0) { int32 Left = 0, Gold = 0; NextShot = 3.f; Trip.LeaveLand(Left, Gold); Trip.Visit(Act); ActTime = 0.f; ActShots = 1; Driver = FTripDriver(); return; }
	const float Was = ActTime;
	ActTime += Dt;
	Driver.Drive(Trip, Dt);
	bool bSoon = false;
	const auto Due = [&](float Seconds) { bSoon |= ActTime > Seconds - .6f && ActTime < Seconds + .15f; return Was < Seconds && ActTime >= Seconds; };
	if (bBosses)
	{
		// He comes, does what only he does, and that's it.
		FTripFoes& Foes = Trip.Enemies();
		const double Watch = Trip.Crowd()->Clock();
		if (Due(1.5f)) for (FTripBossInfo& B : Foes.Bosses) if (B.Land == Lands[Act].Name)
		{
			if (B.Acts.Num() && B.Acts[0].Num()) { const FName First = B.Acts[0][0]; B.Acts = { { First } }; }
			Trip.CallBoss(B.Name);
			break;
		}
		if (bSecond)
		{
			// Straight to what changes at half health.
			if (Due(3.f)) FTripSecondHalf::TriggerNow(Trip);
			for (const float Look : { 3.8f, 5.5f, 7.5f, 10.f, 13.f, 17.f }) if (Due(Look)) Shoot(FString::Printf(TEXT("g-second-%d"), FMath::RoundToInt(Look)));
			if (UGameViewportClient* View = Trip.GetWorld()->GetGameViewport()) View->bDisableWorldRendering = !bSoon;
			if (ActTime > 18.f) { ++Act; ActShots = 0; }
			return;
		}
		for (const float Look : { 3.2f, 4.2f, 6.f }) if (Due(Look)) Shoot(FString::Printf(TEXT("e-boss-%d"), FMath::RoundToInt(Look)));
		for (const FTripDanger& D : Foes.Dangers) if (D.Born > SeenDanger && !D.By.IsNone())
		{
			// Halfway, just before it lands, and right after.
			const float Share = D.Share(Watch);
			bSoon |= Share > .2f;
			if (Share > .55f && ActShots % 3 == 1) { ++ActShots; Shoot(FString::Printf(TEXT("f-move-%d"), ActShots)); }
			if (Share > .96f && ActShots % 3 == 2) { ++ActShots; Shoot(FString::Printf(TEXT("f-move-%d"), ActShots)); SeenDanger = Watch; NextShot = ActTime + .35f; }
		}
		if (ActShots % 3 == 0) { bSoon = true; if (ActTime > NextShot) { ++ActShots; Shoot(FString::Printf(TEXT("f-move-%d"), ActShots)); } }
		if (UGameViewportClient* View = Trip.GetWorld()->GetGameViewport()) View->bDisableWorldRendering = !bSoon;
		if (ActShots >= 7 || ActTime > 60.f) { ++Act; ActShots = 0; }
		return;
	}
	if (Due(1.f)) Shoot(TEXT("a-start"));
	if (Due(9.f)) Shoot(TEXT("b-crowd"));
	for (int32 i = 0; i < Own.Num(); ++i)
	{
		// While the ground warns, as it gets close, and right after.
		const float Begin = 10.f + i * 13.f, Meets = Own[i]->Kind == FTripShow::EKind::Roll || Own[i]->Kind == FTripShow::EKind::Solid ? Own[i]->Long * .42f / Own[i]->Speed : 0.f;
		if (Due(Begin)) Trip.Shows.Begin(Trip, Own[i]->Name);
		if (Due(Begin + Own[i]->Warning * .8f)) Shoot(FString::Printf(TEXT("c%d-%s-1"), i, *Own[i]->Name.ToString()));
		if (Meets > 0.f) continue;
		if (Due(Begin + Own[i]->Warning + FMath::Max(Meets - 2.2f, .25f))) Shoot(FString::Printf(TEXT("c%d-%s-2"), i, *Own[i]->Name.ToString()));
		if (Due(Begin + Own[i]->Warning + FMath::Max(Meets - .9f, .6f))) Shoot(FString::Printf(TEXT("c%d-%s-3"), i, *Own[i]->Name.ToString()));
	}
	const float Gates = 10.f + Own.Num() * 13.f;
	if (Due(Gates)) Trip.Exits.Open(Trip, (Act + 1) % Lands.Num(), (Act + 4) % Lands.Num(), TEXT("SHARK RIDER"), TEXT("LORD THERMIDOR"));
	// What rolls toward the car is best seen from the front.
	if (const FVector2f Front = Trip.Shows.Front(); !Front.IsZero())
	{
		const FVector To = Trip.Car()->GetActorTransform().InverseTransformVectorNoScale(FVector(Front.X, Front.Y, 0.) - Trip.Car()->GetActorLocation());
		const double Metres = FVector2D(To).Size() * .01;
		if (Metres > 18.)
		{
			Trip.Car()->AutoInput = FBuggyInput();
			Trip.Car()->AutoInput.Throttle = Metres > 60. ? .7f : .2f;
			Trip.Car()->AutoInput.Steer = FMath::Clamp(float(FMath::Atan2(To.Y, To.X)) * 2.f, -1.f, 1.f);
			Trip.Car()->LatchAutoInput();
		}
		if (Metres < 60. && ShotAt != Act * 100 + int32(ActTime + 3.f) / 13) { ShotAt = Act * 100 + int32(ActTime + 3.f) / 13; NextShot = ActTime + .7f; }
	}
	for (int32 i = 1; i < 4; ++i) if (NextShot > 3.1f && Due(NextShot + (i - 1) * .8f)) Shoot(FString::Printf(TEXT("c-front-%d"), i) + Trip.Shows.Last.ToString());
	if (ActTime > Gates)
	{
		// Straight at the left one, which the camera shows with the other beside it.
		const FVector To = Trip.Car()->GetActorTransform().InverseTransformVectorNoScale(Trip.Exits.Where(0) - Trip.Car()->GetActorLocation());
		Trip.Car()->AutoInput = FBuggyInput();
		Trip.Car()->AutoInput.Throttle = 1.f;
		Trip.Car()->AutoInput.Steer = FMath::Clamp(float(FMath::Atan2(To.Y, To.X)) * 2.f, -1.f, 1.f);
		Trip.Car()->LatchAutoInput();
	}
	if (Due(Gates + 1.6f)) Shoot(TEXT("d-gates-1"));
	if (Due(Gates + 3.2f)) Shoot(TEXT("d-gates-2"));
	if (Due(Gates + 5.f)) Shoot(TEXT("d-gates-3"));
	if (ActTime > Gates + 5.5f) { ++Act; ActShots = 0; }
	if (UGameViewportClient* View = Trip.GetWorld()->GetGameViewport()) View->bDisableWorldRendering = !bSoon;
}

void FTripFilm::Gates(ARoadTrip& Trip)
{
	const float Real = FApp::GetDeltaTime(), Now = Trip.News.ExactSeconds;
	const bool bBetween = Trip.Journey.IsBetween();
	double Near = 1e9;
	if (Trip.Journey.IsOpen()) for (int32 i = 0; i < 2; ++i) Near = FMath::Min(Near, FVector::Dist2D(Trip.Exits.Where(i), Trip.Car()->GetActorLocation()) * .01);
	const auto Ask = [&](int32 To, const TCHAR* What) { GateStep = To; Extra = What; };
	if (bBetween) { SinceGate = 0.f; if (GateStep < 3 && Trip.Journey.Age() > .8f) Ask(3, TEXT("-between")); }
	else if (GateStep == 0 && Near < 60.) Ask(1, TEXT("-gate-1"));
	else if (GateStep == 1 && Near < 24.) Ask(2, TEXT("-gate-2"));
	else if (GateStep >= 3)
	{
		SinceGate += Real;
		if (GateStep == 3) Ask(4, TEXT("-arrived-1"));
		else if (GateStep == 4 && SinceGate > 1.5f) Ask(5, TEXT("-arrived-2"));
		else if (GateStep == 5 && SinceGate > 4.f) GateStep = 0;
	}
	else if (!Trip.Journey.IsOpen()) GateStep = 0;
	// Is the camera where nobody should look from?
	if (bBetween || Now < NextLook) return;
	NextLook = Now + .15f;
	FVector Eye = FVector::ZeroVector;
	FRotator Aim;
	if (const APlayerController* PC = Trip.GetWorld()->GetFirstPlayerController()) PC->GetPlayerViewPoint(Eye, Aim);
	const double Over = Eye.Z - Trip.FloorAt(FVector2f(Eye.X, Eye.Y));
	const bool bSolid = Trip.GetWorld()->OverlapBlockingTestByChannel(Eye, FQuat::Identity, ECC_Camera, FCollisionShape::MakeSphere(15.f));
	if (Over > 15. && !bSolid) return;
#if !NO_LOGGING
	FString In;
	if (TArray<FOverlapResult> Hits; bSolid && Trip.GetWorld()->OverlapMultiByChannel(Hits, Eye, FQuat::Identity, ECC_Camera, FCollisionShape::MakeSphere(15.f)))
		for (const FOverlapResult& Hit : Hits)
		{
			const auto* Mesh = Cast<UStaticMeshComponent>(Hit.GetComponent());
			In += TEXT(" ") + (Mesh ? GetNameSafe(Mesh->GetStaticMesh()) : GetNameSafe(Hit.GetComponent()));
		}
	UE_LOG(LogTemp, Display, TEXT("WHOLE: %.1f s, land %d, the camera is %.0f cm over the ground%s%s"), Now, Trip.ZoneIndex, Over, bSolid ? TEXT(" and inside") : TEXT(""), *In);
#endif
	if (Extra.IsEmpty()) Extra = bSolid ? TEXT("-inside") : TEXT("-ground");
	NextLook = Now + 8.f;
}

void FTripFilm::Whole(ARoadTrip& Trip, float Dt)
{
	// What the game itself costs, without waiting for the graphics card. Frames in which a picture is made don't count.
	const double Took = FPlatformTime::ToMilliseconds(GGameThreadTime);
	const float Trips = Trip.News.ExactSeconds;
	const bool bOver = Trip.bAtFinish || Trip.IsOver(), bCards = Trip.Loot()->IsPicking();
	if (!Warmed && Frames++ && !bCards) { Cost += Took; if (Took > Slowest) { Slowest = Took; Worst = Trip.Crowd()->Alive(); } }
	if (bOver) Late += FApp::GetDeltaTime();
	const FSurfer* Boss = Trip.Crowd()->Find(Trip.BossId);
	// Two pictures of every boss: when he has arrived, and in the middle of it.
	if (Trip.BossId != BossSeen) { BossSeen = Trip.BossId; if (Boss) NextShot = Trips + 1.5f; }
	// Up to five times a trip: six pictures in three seconds when he comes between the camera and the car.
	if (Boss && !bOver && !bCards && Row <= 0 && Rows < 5 && Trips > NextRow)
	{
		FVector Eye = FVector::ZeroVector;
		FRotator Aim = FRotator::ZeroRotator;
		if (const APlayerController* PC = Trip.GetWorld()->GetFirstPlayerController()) PC->GetPlayerViewPoint(Eye, Aim);
		const FVector To = Trip.Car()->GetActorLocation() - Eye, Him = Boss->Pos - Eye;
		const double Along = (Him | To) / FMath::Max(To.SizeSquared(), 1.), Beside = FVector2D(Him - To * Along).Size();
		if (Along > .05 && Along < .85 && Beside < 350.) { Row = 6; ++Rows; NextRow = Trips + 25.f; NextShot = Trips; }
	}
	if (!bOver && !bCards) Gates(Trip);
	if (!Boss) BandShots = 0;
	if (!bOver && !bCards && Extra.IsEmpty() && !Warmed)
	{
		if (Boss && BandShots < 3 && Trips > NextBand && Trip.Fx()->ShowsBands()) { ++BandShots; NextBand = Trips + 4.f; Extra = TEXT("-bands"); }
	}
	const bool bDue = bOver ? Late > 2.5f && !AtEnd : (Trips >= NextShot || !Extra.IsEmpty()) && !bCards;
	// The picture is put together from several frames, so a few are drawn before it counts.
	constexpr int32 Settle = 10;
	if (bDue && !Warmed) Warmed = 1;
	if (UGameViewportClient* View = Trip.GetWorld()->GetGameViewport()) View->bDisableWorldRendering = !Warmed;
	if (Warmed && ++Warmed == Settle)
	{
		const FString Name = FString::Printf(TEXT("%06.1f%s%s%s.png"), Trips, *Extra, Row > 0 ? TEXT("-near") : TEXT(""), bOver ? TEXT("-end") : Boss ? TEXT("-boss") : TEXT(""));
		FScreenshotRequest::RequestScreenshot(Folder / Name, true, false);
		UE_LOG(LogTemp, Display, TEXT("WHOLE: picture %s, land %d, %d here"), *Name, Trip.ZoneIndex, Trip.Crowd()->Alive());
		if (bOver) AtEnd = 1.f;
		const bool bAsked = !Extra.IsEmpty() && Trips < NextShot;
		Extra.Empty();
		if (bAsked) {}
		else if (Row > 0 && --Row > 0) NextShot = Trips + .5f;
		else NextShot = Boss && NextShot + Every > Trips + 5.f && FMath::Fmod(NextShot, 1.f) != .25f ? FMath::FloorToFloat(Trips) + 5.25f : Trips + Every;
	}
	else if (Warmed > Settle + 2) Warmed = Row > 0 ? 1 : 0;
	// A boss belongs in the picture.
	const double Gap = Boss ? FVector::Dist2D(Boss->Pos, Trip.Car()->GetActorLocation()) * .01 : 0.;
	if (Gap > 130. && BossGap <= 130.) UE_LOG(LogTemp, Display, TEXT("WHOLE: %.1f s, the boss is %.0f m away, before it was %.0f"), Trips, Gap, BossGap);
	BossGap = Gap;
	if (Trips >= NextLine || (bOver && AtEnd > 0.f && !Warmed))
	{
		NextLine += 10.f;
		UE_LOG(LogTemp, Display, TEXT("WHOLE: %s %5.0f s, land %d, level %d, health %.0f%%, helped %d times, %d here, %d beaten, a frame costs %.1f ms, the slowest %.0f ms with %d here%s"), bOver ? Trip.bAtFinish ? TEXT("FINISHED") : TEXT("BROKEN") : TEXT(""), Trips, Trip.ZoneIndex, Trip.Rank,
			Trip.CarHealth() / FMath::Max(Trip.CarMax(), 1.f) * 100.f, Healed, Trip.Crowd()->Alive(), Trip.News.Kills, Cost / FMath::Max(Frames, 1), Slowest, Worst, Boss ? *FString::Printf(TEXT(", %s has %.0f of %.0f"), *Boss->Info->Name.ToString(), Boss->Health, Boss->MaxHealth) : TEXT(""));
		Frames = 0; Cost = Slowest = 0.;
	}
	if (bOver) { if (AtEnd > 0.f && !Warmed) { bDone = true; FPlatformMisc::RequestExit(false); } return; }
	if (bHeals && Trip.CarHealth() < Trip.CarMax() * .25f) { Trip.HealCar(Trip.CarMax() * .5f); ++Healed; }
	if (bCards)
	{
		if ((Thinking += FApp::GetDeltaTime()) < .5f) return;
		Thinking = 0.f;
		if (Trip.Upgrades().Cards(Trip).Num()) Trip.Press(EKeys::Enter); else Trip.Choose(0);
		return;
	}
	Thinking = 0.f;
	Driver.DriftEvery = 5.f;
	Driver.Drive(Trip, Dt);
	if (!Trip.Journey.IsOpen() || Trip.Journey.OpenFor < 1.f) return;
	// Through the nearer gate.
	const FVector Mine = Trip.Car()->GetActorLocation();
	const int32 Side = FVector::Dist2D(Trip.Exits.Where(0), Mine) < FVector::Dist2D(Trip.Exits.Where(1), Mine) ? 0 : 1;
	const FVector To = Trip.Car()->GetActorTransform().InverseTransformVectorNoScale(Trip.Exits.Where(Side) - Mine);
	Trip.Car()->AutoInput = FBuggyInput();
	Trip.Car()->AutoInput.Throttle = 1.f;
	Trip.Car()->AutoInput.Steer = FMath::Clamp(float(FMath::Atan2(To.Y, To.X)) * 2.f, -1.f, 1.f);
	Trip.Car()->LatchAutoInput();
}
