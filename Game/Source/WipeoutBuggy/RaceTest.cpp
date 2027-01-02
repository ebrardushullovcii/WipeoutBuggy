#include "RaceTest.h"
#include "SoundFile.h"
#include "Audio.h"
#include "BuggyPawn.h"
#include "BuggyTuning.h"
#include "CarModels.h"
#include "Camera/PlayerCameraManager.h"
#include "Containers/Ticker.h"
#include "Dom/JsonObject.h"
#include "EngineSound.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/App.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "MenuScreens.h"
#include "Profile.h"
#include "RaceController.h"
#include "RaceDirector.h"
#include "RaceGameMode.h"
#include "InputKeyEventArgs.h"
#include "RaceSettings.h"
#include "RaceSound.h"
#include "RaceTrack.h"
#include "RoundController.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "UnrealClient.h"

namespace
{
	TSharedPtr<FJsonValue> N(double V) { return MakeShared<FJsonValueNumber>(FMath::RoundToDouble(V * 100) / 100); }
}

ARaceTest::ARaceTest()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostUpdateWork;
}

void ARaceTest::Prepare(ARaceDirector& InRace, int32 Races)
{
	Race = &InRace;
	Wanted = FMath::Max(Races, 1);
	Who = TEXT("average");
	const TCHAR* Line = FCommandLine::Get();
	FParse::Value(Line, TEXT("RacePlayer="), Who);
	if (FParse::Param(Line, TEXT("RaceOldLandings")))
	{
		FBuggySim::CalmLanding = 0.f;
		ABuggyPawn::bUprightWaits = false;
		FBuggyLanding::BigAirMetres = 0.f;
	}
	FParse::Value(Line, TEXT("RaceSeed="), InRace.Seed);
	FParse::Value(Line, TEXT("RaceTag="), Tag);
	FParse::Value(Line, TEXT("RaceVideo="), Video);
	FParse::Value(Line, TEXT("FFmpeg="), FFmpeg);
	// -RaceCar=0.79 races with a weaker car, like a new one without upgrades.
	float Car = 1.f;
	if (FParse::Value(Line, TEXT("RaceCar="), Car))
	{
		UBuggyTuning* Tune = GetMutableDefault<UBuggyTuning>();
		for (float* V : { &Tune->TopSpeed, &Tune->BoostTopSpeed, &Tune->EngineAccel, &Tune->BoostAccel, &Tune->DriftHoldSpeed }) *V *= Car;
	}
	// -RaceGarage=Buggy:new races with that car as it stands in the garage, brand new or full, with its own grip, steering and health.
	// -RaceGarage=Buggy:1400 is the same car with 1,400 garage points spent on it, always on the cheapest upgrade.
	if (FString Text; FParse::Value(Line, TEXT("RaceGarage="), Text)) { FString Name, Stage; if (!Text.Split(TEXT(":"), &Name, &Stage)) Name = Text; InRace.TestCar = *Name; InRace.TestStage = Stage == TEXT("full") ? 2 : 0; if (Stage.IsNumeric()) InRace.TestPoints = FCString::Atoi(*Stage); }
	if (FString DriverText; FParse::Value(Line, TEXT("RaceDriver="), DriverText)) InRace.TestDriver = *DriverText;
	FParse::Value(Line, TEXT("RaceRivals="), ARaceDirector::RivalCount);
	ARaceDirector::bBrakes = !FParse::Param(Line, TEXT("RaceNoBrakes"));
	// -RaceFullBoost never lets the player's boost run out. -RaceStand=40-60 makes the player stand still from second 40 to 60.
	bFullBoost = FParse::Param(Line, TEXT("RaceFullBoost"));
	FParse::Value(Line, TEXT("RaceFillAt="), FillAt);
	FString Text;
	if (FParse::Value(Line, TEXT("RaceFilmAt="), Text)) { FString A, B; if (Text.Split(TEXT("-"), &A, &B)) { PlaceFrom = FCString::Atof(*A); PlaceTo = FCString::Atof(*B); } }
	if (FParse::Value(Line, TEXT("RaceStand="), Text)) { FString A, B; if (Text.Split(TEXT("-"), &A, &B)) { StandFrom = FCString::Atof(*A); StandTo = FCString::Atof(*B); } }
	// How a race goes on after a mistake: -RaceCrashAt=0.75 wrecks the player's car after that share of the way, -RaceStandAt=0.5:25 stops it there for 25 seconds.
	FParse::Value(Line, TEXT("RaceCrashAt="), CrashAt);
	if (FParse::Value(Line, TEXT("RaceStandAt="), Text)) { FString A, B; if (Text.Split(TEXT(":"), &A, &B)) { StandAt = FCString::Atof(*A); StandFor = FCString::Atof(*B); } }
	bNoBoost = FParse::Param(Line, TEXT("RaceNoBoost"));
	if (FParse::Value(Line, TEXT("RaceViews="), Text))
	{
		TArray<FString> Parts; Text.ParseIntoArray(Parts, TEXT("+"));
		for (const FString& P : Parts) { FString A, B; if (P.Split(TEXT(":"), &A, &B)) Views.Add(FVector2f(FCString::Atof(*A), FCString::Atof(*B))); }
	}
	if (FParse::Value(Line, TEXT("RaceBehind="), Text)) { FString A, B; if (Text.Split(TEXT("-"), &A, &B)) { BehindFrom = FCString::Atof(*A); BehindTo = FCString::Atof(*B); } }
	if (FParse::Value(Line, TEXT("RaceFilm="), Text)) { FString A, B; if (Text.Split(TEXT("-"), &A, &B)) { FilmFrom = FCString::Atof(*A); FilmTo = FCString::Atof(*B); } }
	if (FParse::Value(Line, TEXT("RaceShots="), Text)) { TArray<FString> Parts; Text.ParseIntoArray(Parts, TEXT("+")); for (const FString& P : Parts) Shots.Add(FCString::Atof(*P)); }

	if (FParse::Value(Line, TEXT("RaceShotsAt="), Text)) { TArray<FString> Parts; Text.ParseIntoArray(Parts, TEXT("+")); for (const FString& P : Parts) ShotsAt.Add(FCString::Atof(*P)); }

	FRaceRivalRow Bot;
	float Human = 1.f;
	Bot.Pace = 1.f; Bot.Fight = 0.35f; Bot.Brave = 0.45f; Bot.Slips = 1.4f; Bot.ItemWait = 1.6f; Bot.Tricks = 0.45f;
	if (Who == TEXT("careful")) { Bot.Fight = 0.1f; Bot.Brave = 0.1f; Bot.Slips = 2.4f; Bot.Tricks = 0.1f; Bot.ItemWait = 3.f; Human = 1.5f; }
	if (Who == TEXT("good")) { Bot.Fight = 0.55f; Bot.Brave = 0.95f; Bot.Slips = 0.4f; Bot.Tricks = 0.95f; Bot.ItemWait = 0.7f; Human = 0.5f; }
	if (Who == TEXT("steady")) { Bot.Fight = 0.f; Bot.Brave = 0.f; Bot.Slips = 0.f; Bot.Tricks = 0.f; Human = 1.f; } // just drives, for testing the road
	FParse::Value(Line, TEXT("RaceRams="), Bot.Fight); // how often the robot rams others, 0 to 1
	if (Who == TEXT("none")) InRace.BenchPlayer();
	else InRace.SetBot(&Bot, Human);
	Started = FPlatformTime::Seconds();
}

void ARaceTest::Film()
{
	if (!Tape.IsOn()) Tape.Start(Video, FFmpeg);
	Tape.Frame(GetWorld());
	const int32 Rate = FMath::RoundToInt(1.0 / FApp::GetFixedDeltaTime());
	if (const FRacer* Me = Race->GetPlayer()) Me->Car->GetSound()->Render(Sound, 48000 / Rate, 48000);
	const float T = float(Frames++) / Rate;
	if (Frames % 3 == 1 && Race->GetSound())
	{
		TArray<URaceSound::FTone> Tones;
		Race->GetSound()->Tones(Tones);
		for (const URaceSound::FTone& X : Tones) Cues += FString::Printf(TEXT("%.3f,loop,%s,%.3f,%.3f,%.2f\n"), T, *X.File, X.Volume, X.Pitch, X.Pan);
	}
	if (!USoundBoard::Heard) USoundBoard::Heard = [this, Rate](const FString& File, const FVector* At, float Volume, float Pitch)
	{
		float Pan = 0.f;
		const APlayerCameraManager* Cam = UGameplayStatics::GetPlayerCameraManager(this, 0);
		if (At && Cam)
		{
			const FVector To = *At - Cam->GetCameraLocation();
			const float Far = To.Size() * 0.01f;
			if (Far > 120.f) return;
			Volume *= FMath::Pow(10.f, -FMath::Max(Far - 15.f, 0.f) / 105.f * 60.f / 20.f);
			Pan = To.GetSafeNormal() | FRotationMatrix(Cam->GetCameraRotation()).GetUnitAxis(EAxis::Y);
		}
		Cues += FString::Printf(TEXT("%.3f,once,%s,%.3f,%.3f,%.2f\n"), float(Frames) / Rate, *File, Volume, Pitch, Pan);
	};
}

void ARaceTest::EndPlay(const EEndPlayReason::Type Reason)
{
	Tape.Stop();
	USoundBoard::Heard = nullptr;
	Super::EndPlay(Reason);
}

void ARaceTest::Note()
{
	const TArray<FRacer>& All = Race->GetRacers();
	const TArray<int32> Order = Race->GetOrder();
	if (Order[0] != LastLeader) { if (LastLeader >= 0) ++LeadChanges; LastLeader = Order[0]; }
	if (const FRacer* Me = Race->GetPlayer())
	{
		Places.Add(N(Me->Place));
		const bool bNear = All.ContainsByPredicate([&](const FRacer& X) { return X.Id != Me->Id && FMath::Abs(X.Spot.S - Me->Spot.S) < 30.f; });
		NearAll += 1.f;
		Near += bNear ? 1.f : 0.f;
	}
	Spread.Add(N(All[Order[0]].Spot.S - All[Order.Last()].Spot.S));
}

void ARaceTest::NoteSpeeds(float Dt)
{
	const FRacer* Me = Race->GetPlayer();
	const float T = Race->GetClock();
	if (!Me || Me->bFinished || T < 5.f) { Usual = Me ? float(Me->Vel | Me->Spot.Dir) * 0.01f : 0.f; return; }
	const float Mine = float(Me->Vel | Me->Spot.Dir) * 0.01f;
	// Somebody who has just crashed is no measure for the others.
	if (Me->Fall > 0.f || Me->Down > 0.f || Me->State().bSpinning || Mine < Usual * 0.55f) return;
	Usual += (Mine - Usual) * Dt / 5.f;
	const bool bClean = Race->GetHunt().GetPace() > Race->GetHunt().GetNormal() * 0.99f;
	for (const FRacer& X : Race->GetRacers())
	{
		if (X.bPlayer || X.bFinished || X.Fall > 0.f || X.Down > 0.f || X.State().GroundedWheels < 3 || Usual < 3.f || T < 12.f) continue;
		const float Speed = float(X.Vel | X.Spot.Dir) * 0.01f, Gap = X.Spot.S - Me->Spot.S;
		if (X.HitAge > 2.f && Gap > 10.f) AheadOf.Add(Speed / Usual);
		if (X.HitAge > 2.f && Gap < -40.f) BehindOf.Add(Speed / Usual);
		if (bClean && X.HitAge > 2.f && Gap > 10.f) AheadClean.Add(Speed / Usual);
		if (bClean && X.HitAge > 2.f && Gap < -10.f && X.InLine == 0) ChaserClean.Add(Speed / Usual);
	}
}

void ARaceTest::NextView()
{
	if (Queue.IsEmpty() || --QueueWait > 0) return;
	// Four pictures for each view: the change, two for the edges to settle, and the one that is kept.
	const auto Set = [](const FVector2f& V) { FDriveCamera::bHoldBehind = V.X < 0.f; if (V.X > 0.f) { FDriveCamera::TestFar = V.X / UBuggyTuning::Plain().CamDistance; FDriveCamera::TestHigh = V.Y / UBuggyTuning::Plain().CamHeight; } };
	if (QueueWait == 0)
	{
		FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("RaceTests/shots") / Queue[0].Key + TEXT(".png")), true, false);
		QueueWait = -1;
		return;
	}
	Queue.RemoveAt(0);
	if (Queue.Num()) { Set(Queue[0].Value); QueueWait = 4; } else { FDriveCamera::bHoldBehind = false; FDriveCamera::TestFar = FDriveCamera::TestHigh = 1.f; }
}

void ARaceTest::Picture(const FString& Name)
{
	if (Views.Num())
	{
		const bool bStarts = Queue.IsEmpty();
		if (bStarts) { Queue.Add({ FString(), FVector2f::ZeroVector }); QueueWait = 0; }
		for (const FVector2f& V : Views) Queue.Add({ FString::Printf(TEXT("%s_%s_%.1f"), *Tag, *Name, V.X), V });
		Queue.Add({ Tag + TEXT("_") + Name + TEXT("_behind"), FVector2f(-1.f, 0.f) });
		return;
	}
	FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("RaceTests/shots") / Tag + TEXT("_") + Name + TEXT(".png")), true, false);
}

void ARaceTest::Tick(float Dt)
{
	Super::Tick(Dt);
	if (!Race || Race->GetRacers().IsEmpty()) return;
	// What the car weighs and how hard it is to turn, to compare the harness with Unreal.
	if (const FRacer* Me = Race->GetPlayer(); Me && Me->Car && !bWeighed && Race->GetPhase() == ERacePhase::Race)
	{
		bWeighed = true;
		if (const UPrimitiveComponent* Hull = Cast<UPrimitiveComponent>(Me->Car->GetRootComponent()))
		{
			const FVector Turn = Hull->GetInertiaTensor() * 0.0001, Mid = Hull->GetComponentTransform().InverseTransformPosition(Hull->GetCenterOfMass());
			UE_LOG(LogTemp, Display, TEXT("RaceTest: %s weighs %.0f kg, its middle is at %.1f, %.1f, %.1f cm, and turning it takes %.0f, %.0f, %.0f kg m2"), *Me->Car->Model().Name.ToString(), Hull->GetMass(), Mid.X, Mid.Y, Mid.Z, Turn.X, Turn.Y, Turn.Z);
		}
	}
	if (float From = 0.f; !bPlaced && FParse::Value(FCommandLine::Get(), TEXT("RaceFrom="), From)) { bPlaced = true; Race->StartFrom(From); return; }
	const float T = Race->GetClock();
	if (bFullBoost) if (const FRacer* Me = Race->GetPlayer()) Me->Car->AddBoost(1.f);
	if (Views.IsEmpty()) FDriveCamera::bHoldBehind = T > BehindFrom && T < BehindTo;
	NextView();
	if (bNoBoost) if (const FRacer* Me = Race->GetPlayer()) Me->Car->AddBoost(-1.f);
	if (const FRacer* Me = Race->GetPlayer(); Me && Race->GetPhase() == ERacePhase::Race)
	{
		const float Done = Me->Spot.S / FMath::Max(Race->GetTrack()->Length, 1.f);
		if (StandAt >= 0.f && Done >= StandAt) { StandFrom = T; StandTo = T + StandFor; StandAt = -1.f; }
		// Not in the air: a fall there would cost far more than a crash on the road.
		if (CrashAt >= 0.f && Done >= CrashAt && Me->Down <= 0.f && Me->Fall <= 0.f && Me->State().GroundedWheels >= 3) { Race->WipeOutPlayer(); CrashAt = -1.f; }
	}
	Race->bBotStands = T > StandFrom && T < StandTo;
	if (Shots.Num() && T >= Shots[0])
	{
		Picture(FString::Printf(TEXT("%05.1f"), Shots[0]));
		Shots.RemoveAt(0);
	}
	else if (const FRacer* Me = Race->GetPlayer(); Me && ShotsAt.Num())
	{
		const ARaceTrack& Road = *Race->GetTrack();
		for (int32 i = 0; i < Road.Bridges.Num(); ++i)
		{
			const float Ahead = Road.Bridges[i] - Me->Spot.S;
			if (!Race->BridgeUp(i) && !SeenFall.Contains(i)) { SeenFall.Add(i); if (Ahead > 5.f && Ahead < 70.f) FallShot = T + 0.45f; } // it creaks first
		}
		const int32 k = Me->Fall > 0.f ? INDEX_NONE : ShotsAt.IndexOfByPredicate([Me](float S) { return Me->Spot.S >= S && Me->Spot.S < S + 12.f; });
		if (FallShot >= 0.f && T >= FallShot) { Picture(FString::Printf(TEXT("falling_%.0f"), Me->Spot.S)); FallShot = -1.f; }
		else if (k != INDEX_NONE) { Picture(FString::Printf(TEXT("at_%04.0f"), ShotsAt[k])); ShotsAt.RemoveAt(k); }
	}
	// Every flight: where it began, how long, and where across the road it ended. Shows which crests throw people off.
	if (Race->GetPhase() == ERacePhase::Race) for (const FRacer& X : Race->GetRacers())
	{
		TArray<float>& Split = Splits.FindOrAdd(X.Id);
		while (Split.Num() <= X.Spot.S / 100.f && !X.bFinished) Split.Add(T);
		FFlight& F = Flights.FindOrAdd(X.Id);
		const bool bAir = X.State().GroundedWheels == 0 && X.Fall <= 0.f && X.Down <= 0.f && !X.bFinished;
		if (bAir && F.Air <= 0.f) { F.S = X.Spot.S; F.U = X.Spot.U; F.Speed = X.Vel.Size2D() * 0.01f; F.bHit = X.HitAge < 1.5f; }
		if (bAir) { F.Air += Dt; continue; }
		if (F.Air > 0.35f) Air += FString::Printf(TEXT("%s,%.0f,%.2f,%.1f,%.1f,%.1f,%.1f,%d,%d\n"), *X.Row.Title, F.S, F.Air, F.Speed, F.U, X.Spot.U, X.Spot.Half, X.Fall > 0.f ? 1 : 0, F.bHit ? 1 : 0);
		F.Air = 0.f;
	}
	if (Race->GetPhase() == ERacePhase::Race) NoteSpeeds(Dt);
	if (Sight.Look(*Race, Dt)) Picture(FString::Printf(TEXT("hidden_%d_%05.1f"), Report.Num() + 1, T));
	// Two cars stuck inside each other drag each other along. A rival is 3 m long and 1.6 m wide, so cars that only touch don't count. One that rides on the other's roof does, and the height tells the two apart.
	if (Race->GetPhase() == ERacePhase::Race) if (const FRacer* Player = Race->GetPlayer()) for (const FRacer& X : Race->GetRacers())
	{
		if (X.bPlayer) continue;
		FVector2f& Held = Inside.FindOrAdd(X.Id, FVector2f::ZeroVector);
		const FVector Off = X.Actor()->GetActorTransform().InverseTransformPositionNoScale(Player->Pos);
		const bool bIn = !X.bFinished && !Player->bFinished && X.Fall <= 0.f && Player->Fall <= 0.f && X.Ghost <= 0.f && FMath::Abs(Off.X) < 230.f && FMath::Abs(Off.Y) < 110.f && FMath::Abs(Off.Z) < 90.f;
		if (!bIn && Held.X > 1.f) UE_LOG(LogTemp, Display, TEXT("RaceTest: %.1f s inside %s, until %.0f m, the player's car %.0f cm higher on average"), Held.X, *X.Row.Title, Player->Spot.S, Held.Y / Held.X);
		Held = bIn ? Held + FVector2f(Dt, float(Off.Z) * Dt) : FVector2f::ZeroVector;
	}
	const bool bDone = Race->GetPhase() == ERacePhase::Done;
	const FRacer* You = Race->GetPlayer();
	if (You && FillAt >= 0.f && Race->GetPhase() == ERacePhase::Race && You->Spot.S >= FillAt) { You->Car->AddBoost(1.f); FillAt = -1.f; Race->bBotBoosts = true; }
	else if (Race->bBotBoosts && You && You->State().Boost < 0.02f) Race->bBotBoosts = false;
	if (PlaceTo > PlaceFrom && You && !Video.IsEmpty())
	{
		const bool bThere = Race->GetPhase() == ERacePhase::Race && You->Spot.S >= PlaceFrom && You->Spot.S <= PlaceTo;
		if (bThere) { Film(); FilmPlaces += FString::Printf(TEXT("%.3f,%.2f,%.1f,%d,%d\n"), T, You->Spot.S, You->Vel.Size2D() * 0.036f, You->State().bBoosting ? 1 : 0, You->State().GroundedWheels); }
		else if (Tape.IsOn() && !bFilmed)
		{
			bFilmed = true;
			Tape.Stop();
			FFileHelper::SaveStringToFile(TEXT("second,metre,kmh,boost,wheels\n") + FilmPlaces, *(FPaths::ChangeExtension(Video, TEXT("")) + TEXT(".places.csv")));
			UE_LOG(LogTemp, Display, TEXT("RaceTest: filmed %.0f to %.0f m"), PlaceFrom, PlaceTo);
			FPlatformMisc::RequestExit(false);
			return;
		}
	}
	else if (!Video.IsEmpty() && T >= FilmFrom && T <= FilmTo) Film();
	if (Race->GetPhase() == ERacePhase::Race && T >= NextNote) { NextNote += 5.f; Note(); }
	// The finish music and the driver's reaction keep playing over the results.
	const float Results = FSoundFile::IsCapturing() ? 10.f : Video.IsEmpty() ? 0.1f : 4.5f;
	if (!bDone || Race->GetDoneAge() < Results) return;

	TSharedRef<FJsonObject> R = MakeShared<FJsonObject>();
	TArray<TSharedPtr<FJsonValue>> Lines;
	const TArray<int32> Order = Race->GetOrder();
	for (int32 i = 0; i < Order.Num(); ++i)
	{
		const FRacer& X = Race->GetRacers()[Order[i]];
		TSharedRef<FJsonObject> O = MakeShared<FJsonObject>();
		O->SetStringField(TEXT("name"), X.Row.Title);
		O->SetNumberField(TEXT("place"), i + 1);
		O->SetField(TEXT("time"), N(X.bFinished ? X.Time : 0));
		O->SetField(TEXT("reached"), N(X.Spot.S));
		O->SetNumberField(TEXT("overtakes"), X.Overtakes); O->SetNumberField(TEXT("falls"), X.Falls); O->SetNumberField(TEXT("stuck"), X.StuckCount);
		O->SetNumberField(TEXT("wipeouts"), X.Wipeouts); O->SetNumberField(TEXT("hits"), X.Hits); O->SetNumberField(TEXT("taken"), X.HitsTaken); O->SetNumberField(TEXT("cuts"), X.Cuts); O->SetNumberField(TEXT("rammed"), X.Rammed);
		TArray<TSharedPtr<FJsonValue>> Tr;
		for (const FString& S : X.Troubles) Tr.Add(MakeShared<FJsonValueString>(S));
		O->SetArrayField(TEXT("troubles"), Tr);
		TArray<TSharedPtr<FJsonValue>> Sp;
		for (float V : Splits.FindOrAdd(X.Id)) Sp.Add(N(V));
		O->SetArrayField(TEXT("splits"), Sp);
		Lines.Add(MakeShared<FJsonValueObject>(O));
	}
	R->SetArrayField(TEXT("racers"), Lines);
	R->SetNumberField(TEXT("player_place"), Race->GetPlayer() ? Race->GetPlayer()->Place : 0);
	R->SetNumberField(TEXT("score"), Race->GetScore());
	R->SetNumberField(TEXT("garage"), Race->GetGaragePoints());
	R->SetNumberField(TEXT("lead_changes"), LeadChanges);
	R->SetField(TEXT("company"), N(NearAll > 0.f ? Near / NearAll : 0.f));
	R->SetArrayField(TEXT("places"), Places);
	R->SetArrayField(TEXT("spread"), Spread);
	const auto Speeds = [&R](const TCHAR* Name, TArray<float>& Of)
	{
		Of.Sort();
		double Sum = 0.0; for (float V : Of) Sum += V;
		R->SetField(Name, N(Of.Num() ? Sum / Of.Num() : 0.0)); // on average, and the fastest twentieth
		R->SetField(*(FString(Name) + TEXT("_most")), N(Of.Num() ? Of[Of.Num() * 19 / 20] : 0.0));
		Of.Reset();
	};
	Speeds(TEXT("speed_ahead"), AheadOf); Speeds(TEXT("speed_behind"), BehindOf);
	Speeds(TEXT("clean_ahead"), AheadClean); Speeds(TEXT("clean_chaser"), ChaserClean);
	R->SetField(TEXT("usual"), N(Usual));
	const FRaceHunt& Hunt = Race->GetHunt();
	TSharedRef<FJsonObject> Attacks = MakeShared<FJsonObject>(), Hits = MakeShared<FJsonObject>();
	for (int32 i = 1; i < 6; ++i) { Attacks->SetNumberField(FRaceHunt::NameOf((EHuntMove)i), Hunt.Begun[i]); Hits->SetNumberField(FRaceHunt::NameOf((EHuntMove)i), Hunt.Landed[i]); }
	R->SetObjectField(TEXT("attacks"), Attacks); R->SetObjectField(TEXT("attack_hits"), Hits);
	R->SetNumberField(TEXT("taken_out"), Hunt.TookOut);
	Report.Add(MakeShared<FJsonValueObject>(R));
	Sight.Tell(Report.Num());
	Places.Reset(); Spread.Reset(); NextNote = 0.f; Near = NearAll = 0.f; Splits.Reset(); Inside.Reset(); Flights.Reset(); LastLeader = -1; LeadChanges = 0;

	const FString Dir = FPaths::ProjectSavedDir() / TEXT("RaceTests");
	TSharedRef<FJsonObject> Root = MakeShared<FJsonObject>();
	Root->SetStringField(TEXT("player"), Who);
	Root->SetArrayField(TEXT("races"), Report);
	Root->SetField(TEXT("seconds"), N(FPlatformTime::Seconds() - Started));
	FString Json;
	FJsonSerializer::Serialize(Root, TJsonWriterFactory<>::Create(&Json));
	FFileHelper::SaveStringToFile(Json, *(Dir / Tag + TEXT(".json")));
	FFileHelper::SaveStringToFile(TEXT("who,from,air,speed,u0,u1,half,fell,hit\n") + Air, *(Dir / Tag + TEXT("_air.csv")));
	UE_LOG(LogTemp, Display, TEXT("RaceTest: race %d of %d done"), Report.Num(), Wanted);
	if (Report.Num() < Wanted) { Race->Restart(); return; }
	if (Sound.Num())
	{
		TArray<int16> Pcm;
		for (float S : Sound) Pcm.Add((int16)(FMath::Clamp(S, -1.f, 1.f) * 32000));
		TArray<uint8> Wav;
		SerializeWaveFile(Wav, (const uint8*)Pcm.GetData(), Pcm.Num() * 2, 1, 48000);
		FFileHelper::SaveArrayToFile(Wav, *FPaths::ChangeExtension(Video, TEXT("wav")));
		FFileHelper::SaveStringToFile(TEXT("time,kind,file,volume,pitch,pan\n") + Cues, *FPaths::ChangeExtension(Video, TEXT("csv")));
	}
	SetActorTickEnabled(false);
	if (!FParse::Param(FCommandLine::Get(), TEXT("RaceTrip"))) FPlatformMisc::RequestExit(false);
}

void ARaceTest::Look(UWorld* World)
{
	struct FStep { float Wait; const TCHAR* Name; TFunction<void(ARaceController&, ARaceDirector&)> Do; };
	const TSharedRef<TArray<FStep>> Steps = MakeShared<TArray<FStep>>(TArray<FStep>{
		{ 1.5f, TEXT("flight1"), [](ARaceController&, ARaceDirector&) {} },
		{ 1.5f, TEXT("flight2"), [](ARaceController&, ARaceDirector&) {} },
		{ 6.f, nullptr, [](ARaceController& C, ARaceDirector&) { C.Stop(true); } },
		{ 1.f, TEXT("pause"), [](ARaceController&, ARaceDirector&) {} },
		{ .5f, nullptr, [](ARaceController& C, ARaceDirector&) { FRaceSettings::OpenNow(&C); } },
		{ 1.f, TEXT("settings1"), [](ARaceController& C, ARaceDirector&) { C.InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::E, IE_Pressed, 1.f)); } },
		{ 1.f, TEXT("settings2"), [](ARaceController& C, ARaceDirector&) { C.InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::E, IE_Pressed, 1.f)); } },
		{ 1.f, TEXT("settings3"), [](ARaceController& C, ARaceDirector&) { C.InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Escape, IE_Pressed, 1.f)); } },
		{ 1.f, TEXT("pause_again"), [](ARaceController& C, ARaceDirector&) { C.InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Escape, IE_Pressed, 1.f)); } },
		{ 1.f, TEXT("three_two_one"), [](ARaceController&, ARaceDirector&) {} },
		{ 3.f, nullptr, [](ARaceController& C, ARaceDirector& R) { UE_LOG(LogTemp, Display, TEXT("RaceLook: %s"), C.IsStopped() || C.IsPaused() ? TEXT("WRONG still paused") : TEXT("ok    goes on after the pause")); R.StartFrom(R.GetTrack()->Length - 32.f); } },
		{ 5.5f, TEXT("winner1"), [](ARaceController&, ARaceDirector& R) { UE_LOG(LogTemp, Display, TEXT("RaceLook: %s"), R.GetPhase() == ERacePhase::Done ? TEXT("ok    over the line") : TEXT("WRONG not finished")); } },
		{ 4.f, TEXT("winner2"), [](ARaceController& C, ARaceDirector&) { C.Again(); } },
		{ 2.f, TEXT("again"), [](ARaceController&, ARaceDirector&) {} } });
	// Optional second view of each screen after switching to the controller, in the same race.
	if (FParse::Param(FCommandLine::Get(), TEXT("RaceLookBoth")))
	{
		for (int32 I = Steps->Num()-1; I >= 0; --I)
		{
			FStep& S = (*Steps)[I];
			if (!S.Name) continue;
			const FStep Pad{ .7f, S.Name, S.Do };
			S.Do = [](ARaceController& C, ARaceDirector&)
			{
				for (const EInputEvent E : { IE_Pressed, IE_Released })
					C.InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::Gamepad_RightThumbstick, E, E == IE_Pressed ? 1.f : 0.f));
			};
			Steps->Insert(Pad, I+1);
		}
	}
	const TSharedRef<int32> At = MakeShared<int32>(0);
	const TSharedRef<double> Next = MakeShared<double>(FPlatformTime::Seconds() + (*Steps)[0].Wait + 1.0);
	// In real seconds, because half of it happens while the race stands still.
	FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Steps, At, Next, W = TWeakObjectPtr<UWorld>(World)](float)
	{
		if (FPlatformTime::Seconds() < *Next) return true;
		ARaceController* C = W.IsValid() ? Cast<ARaceController>(W->GetFirstPlayerController()) : nullptr;
		if (!C || !C->GetRace() || *At >= Steps->Num()) { UE_LOG(LogTemp, Display, TEXT("RaceLook: finished after %d of %d steps"), *At, Steps->Num()); FPlatformMisc::RequestExit(false); return false; }
		const FStep& S = (*Steps)[*At];
		// The picture first, what comes next a moment later.
		const bool bBoth = FParse::Param(FCommandLine::Get(), TEXT("RaceLookBoth"));
		if (bBoth && S.Name && *At+1 < Steps->Num() && (*Steps)[*At+1].Name == S.Name)
			for (const EInputEvent E : { IE_Pressed, IE_Released })
				C->InputKey(FInputKeyEventArgs::CreateSimulated(EKeys::LeftControl, E, E == IE_Pressed ? 1.f : 0.f));
		const bool bSecond = bBoth && *At > 0 && (*Steps)[*At-1].Name == S.Name;
		if (S.Name) { FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("RaceTests/shots/menu_") + S.Name + (bSecond ? TEXT("_pad.png") : TEXT(".png"))), true, false); UE_LOG(LogTemp, Display, TEXT("RaceLook: %s"), S.Name); }
		FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([Steps, I = *At, W](float) { if (ARaceController* Now = W.IsValid() ? Cast<ARaceController>(W->GetFirstPlayerController()) : nullptr; Now && Now->GetRace()) (*Steps)[I].Do(*Now, *Now->GetRace()); return false; }), .35f);
		++*At;
		*Next = FPlatformTime::Seconds() + .35 + (Steps->IsValidIndex(*At) ? (*Steps)[*At].Wait : 1.f);
		return true;
	}));
}

void ARaceTest::Trip(UWorld* Coast)
{
	static bool bRunning = false;
	if (bRunning) return; // the way back leads through here as well
	bRunning = true;
	// Outside of any level, because it goes through three of them.
	struct FTrip { int32 Step = 0, Before = 0; float Wait = 6.f, Raced = 0.f; };
	const TSharedRef<FTrip> T = MakeShared<FTrip>();
	FName To = "Redwater"; // or -RaceTripTo=Dam
	FParse::Value(FCommandLine::Get(), TEXT("RaceTripTo="), To);
	// -RaceTripLeave=25: out of the race so many seconds after its level opened, in the middle of it, and back to the maps. The game closes after that as well.
	float LeaveAt = 0.f;
	FParse::Value(FCommandLine::Get(), TEXT("RaceTripLeave="), LeaveAt);
	// -RaceTripRound=60: a round of so many seconds first, and the race comes right after it. To see what a round leaves behind.
	float RoundFirst = 0.f;
	if (FParse::Value(FCommandLine::Get(), TEXT("RaceTripRound="), RoundFirst)) T->Step = 10;
	const auto Check = [](const TCHAR* What, bool bOk) { UE_LOG(LogTemp, Display, TEXT("RaceTrip: %s %s"), bOk ? TEXT("ok   ") : TEXT("WRONG"), What); };
	const auto Picture = [](const TCHAR* Name) { FScreenshotRequest::RequestScreenshot(FPaths::ConvertRelativePathToFull(FPaths::ProjectSavedDir() / TEXT("RaceTests/shots/trip_") + Name + TEXT(".png")), true, false); };
	FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda([T, To, LeaveAt, RoundFirst, Check, Picture, Game = TWeakObjectPtr<UGameInstance>(Coast->GetGameInstance())](float Dt)
	{
		UWorld* W = Game.IsValid() ? Game->GetWorld() : nullptr;
		if (!W || (T->Wait -= FMath::Min(Dt, 0.1f)) > 0.f) return true;
		UProfile& Me = *Game->GetSubsystem<UProfile>();
		const ARaceGameMode* Mode = W->GetAuthGameMode<ARaceGameMode>();
		ARaceDirector* Director = Mode ? Mode->GetDirector() : nullptr;
		switch (T->Step)
		{
		case 10:
			if (const ARoundController* C = Cast<ARoundController>(W->GetFirstPlayerController()); C && C->Menu()) C->Menu()->StartRound();
			T->Step = 0; T->Wait = RoundFirst;
			break;
		case 0:
			Me.WinMap("Coast", "Medium");
			if (To == "Dam") { Me.Unlock("Map", "Redwater"); Me.WinMap("Redwater", "Medium"); }
			Check(TEXT("the next map is still locked"), !Me.Owns("Map", To));
			Check(TEXT("the race to it is open"), Me.IsRaceOpen(To));
			if (To == "Redwater") Check(TEXT("the one to the dam is not"), !Me.IsRaceOpen("Dam"));
			Check(TEXT("the menus know the race"), FMenuHooks::Races(To));
			T->Before = Me.Points();
			// The way a player goes: the card, then the car.
			if (const ARoundController* C = Cast<ARoundController>(W->GetFirstPlayerController()); C && C->Menu())
			{
				SMenuScreens& Menu = *C->Menu();
				Menu.Open(EMenu::Map);
				Menu.PickRace(SMenuScreens::RaceTo(To));
				Check(TEXT("the card leads to the car"), Menu.Current() == EMenu::Ride && !Menu.Racing.IsNone());
				Menu.Next();
			}
			T->Step = 1; T->Wait = 8.f;
			break;
		case 1:
			if (!Director) { Check(TEXT("the race level opened"), false); T->Step = 9; break; }
			Check(TEXT("the race level opened, with eight racers"), Director->GetRacers().Num() == ARaceDirector::RivalCount + 1);
			Check(TEXT("no round is running here"), Cast<ARoundController>(W->GetFirstPlayerController()) == nullptr);
			Check(TEXT("in the car from the menu"), Director->GetPlayer() && Director->GetPlayer()->Car->Model().Name == Me.Loadout().Car);
			Picture(TEXT("race"));
			T->Step = 2; T->Wait = 1.f;
			break;
		case 2:
			if (LeaveAt > 0.f && Director && Director->GetPhase() != ERacePhase::Done && (T->Raced += .5f) >= LeaveAt)
			{
				UE_LOG(LogTemp, Display, TEXT("RaceTrip: leaving in the middle of the race, %.0f s after its level opened"), T->Raced);
				Picture(TEXT("middle"));
				T->Step = 3; T->Wait = 1.f;
				break;
			}
			if (!Director || Director->GetPhase() != ERacePhase::Done || Director->GetDoneAge() < 3.f) { T->Wait = 0.5f; break; }
			{
				const bool bWon = Director->GetPlayer()->Place == 1;
				UE_LOG(LogTemp, Display, TEXT("RaceTrip: place %d, %d points before, %d for the race, %d now"), Director->GetPlayer()->Place, T->Before, Director->GetGaragePoints(), Me.Points());
				Check(TEXT("the points on the sign are the points in the garage"), Me.Points() - T->Before == Director->GetGaragePoints());
				Check(TEXT("winning opens the next map, losing doesn't"), Me.Owns("Map", To) == bWon);
				Picture(TEXT("result"));
			}
			T->Step = 3; T->Wait = 2.f;
			break;
		case 3:
			if (ARaceController* C = Cast<ARaceController>(W->GetFirstPlayerController())) C->Leave();
			T->Step = 4; T->Wait = 8.f;
			break;
		case 4:
			Check(TEXT("back on the coast, with its menus"), !Director && Cast<ARoundController>(W->GetFirstPlayerController()));
			if (const ARoundController* C = Cast<ARoundController>(W->GetFirstPlayerController()); C && C->Menu())
			{
				Check(TEXT("the race's card is up"), C->Menu()->Current() == EMenu::Map && C->Menu()->ShownRace == SMenuScreens::RaceTo(To));
				Check(TEXT("and it can be raced again"), Me.CanRace(To));
			}
			Picture(TEXT("back"));
			T->Step = 9; T->Wait = 2.f;
			break;
		default:
			UE_LOG(LogTemp, Display, TEXT("RaceTrip: finished"));
			FPlatformMisc::RequestExit(false);
			return false;
		}
		return true;
	}));
}
