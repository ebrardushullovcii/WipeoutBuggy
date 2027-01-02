#include "TripTest.h"
#include "RoadTrip.h"
#include "BuggyPawn.h"
#include "Dom/JsonObject.h"
#include "DynamicRHI.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformMisc.h"
#include "Kismet/GameplayStatics.h"
#include "LootField.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "RenderTimer.h"
#include "SafeFile.h"
#include "PaceTest.h"
#include "TripGround.h"

TSharedPtr<FTripTest> FTripTest::Begin(ARoadTrip& Trip)
{
	const TCHAR* Line = FCommandLine::Get();
	float Duration = 0.f;
	if (!FParse::Value(Line, TEXT("TripTest="), Duration) || Duration <= 0.f) return {};
	auto Trial = MakeShared<FTripTest>();
	Trial->Seconds = Duration;
	FParse::Value(Line, TEXT("TripCrowd="), Trial->Crowd);
	Trial->Crowd = FMath::Clamp(Trial->Crowd, 0, 1000);
	// The weapons of a late trip, and a boss for the second half.
	FParse::Value(Line, TEXT("TripLevels="), Trial->Levels);
	Trial->bBoss = FParse::Param(Line, TEXT("TripBoss"));
	FParse::Value(Line, TEXT("PacePictures="), Trial->Pace);
	if (Trial->Pace > 0) FPaceTest::Hide(Trip.GetWorld(), true);
	Trial->LastAt = Trip.Car()->GetActorLocation();
	Trip.Car()->bAutoDrive = true;
	FString Video, Encoder;
	if (FParse::Value(Line, TEXT("TripVideo="), Video))
	{
		FParse::Value(Line, TEXT("FFmpeg="), Encoder);
		Trial->Tape.Start(Video, Encoder);
	}
	return Trial;
}

void FTripTest::Drive(ARoadTrip& Trip)
{
	if (bDone) return;
	ABuggyPawn& Car = *Trip.Car();
	const float T = Trip.News.RoundSeconds;
	const double Now = FPlatformTime::Seconds();
	const int32 Built = Trip.Ground->Built();
	if (Levels > 1 && Trip.Rank < Levels && !Trip.Loot()->IsPicking()) Trip.GiveLevel();
	if (Trip.Rank >= Levels && Last > 0.) Ready += FMath::Min(float(Now - Last), .1f);
	if (bBoss && !bSent && T > Seconds * .55f) { bSent = true; if (!Trip.BossId) Trip.CallBoss("LordThermidor"); }
	ACrowd& C = *Trip.Crowd();
	if (T > 5.f && Last > 0. && (Levels <= 1 || Ready > 5.f))
	{
		FParts& P = Parts[Trip.BossId ? 1 : 0];
		P.Ms.Add(float((Now - Last) * 1000.)); P.Alive += C.Alive(); for (int32 i = 0; i < Count; ++i) P.Took[i] += Took[i]; P.Draw += C.DrawMs;
		P.Game += FPlatformTime::ToMilliseconds(GGameThreadTime); P.Render += FPlatformTime::ToMilliseconds(GRenderThreadTime); P.Gpu += FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles());
		const float Ms = float((Now - Last) * 1000.);
		Times.Add(Ms);
		if (bUploaded || LastBuilt != Built) WithTile.Add(Ms);
		if (Ms > 33.333f) ++Stalls;
	}
	// -PacePictures=300 counts that many pictures of the full crowd and as many with the boss, see PaceTest.h, and then it's over.
	if (Pace > 0 && Trip.Rank >= Levels && Ready > 5.f && !FPaceTest::IsRunning())
	{
		if (FPaceTest::Clocks.IsEmpty())
		{
			const TCHAR* const Names[] = { TEXT("trip_people"), TEXT("trip_weapons"), TEXT("trip_ground"), TEXT("trip_shows"), TEXT("trip_rest"), TEXT("trip_all") };
			static_assert(UE_ARRAY_COUNT(Names) == Count);
			for (int32 i = 0; i < Count; ++i) FPaceTest::Clocks.Add({ Names[i], &Ever[i] });
		}
		if (PaceStep == 0) { PaceStep = 1; FPaceTest::Start(Trip.GetWorld(), TEXT("trip-crowd"), Pace); }
		else if (PaceStep == 1) { PaceStep = 2; bSent = true; PaceWait = T; if (!Trip.BossId) Trip.CallBoss("LordThermidor"); FPaceTest::Hide(Trip.GetWorld(), true); }
		else if (PaceStep == 2 && T > PaceWait + 6.f) { PaceStep = 3; FPaceTest::Start(Trip.GetWorld(), TEXT("trip-boss"), Pace); }
		else if (PaceStep == 3) { Finish(Trip); return; }
	}
	C.MoveMs = C.DrawMs = 0;
	for (double& Ms : Took) Ms = 0.;
	bUploaded = LastBuilt != Built;
	LastBuilt = Built; Last = Now;
	++Frames;
	if (Trip.ZoneIndex != WasZone) { ++Zones; WasZone = Trip.ZoneIndex; }
	if (T <= 60.f) FirstMinute = Trip.Rank;
	const FVector Here = Car.GetActorLocation();
	Metres += FVector::Dist2D(LastAt, Here) * .01;
	LastAt = Here;
	WorstBelow = FMath::Max(WorstBelow, Trip.FloorAt(FVector2f(Here.X, Here.Y)) - float(Here.Z));
	if (Trip.Loot()->IsPicking()) Trip.Choose(0);
	if (Trip.bAtFinish) Trip.Press(EKeys::Enter);
	// Only the requested stress drive keeps a full crowd and repairs the car. The ordinary test can lose.
	if (Crowd > 0) Trip.HealCar(Trip.CarMax());
	const float Aim = 14.f * FMath::Sin(T * .21f);
	Car.AutoInput.Throttle = 1.f;
	Car.AutoInput.Steer = FMath::Clamp(FMath::UnwindDegrees(Aim - float(Car.GetActorRotation().Yaw)) * .023f, -.65f, .65f);
	Car.AutoInput.bBoost = FMath::Fmod(T, 5.f) < 2.5f;
	Car.LatchAutoInput();
	if (Tape.IsOn()) Tape.Frame(Trip.GetWorld());
	if (T >= Seconds || Trip.IsOver() || WorstBelow > 200.f) Finish(Trip);
}

void FTripTest::Finish(ARoadTrip& Trip)
{
	bDone = true;
	const bool bFilm = Tape.IsOn();
	Tape.Stop();
	auto Out = MakeShared<FJsonObject>();
	Out->SetNumberField(TEXT("seed"), Trip.Seed());
	Out->SetNumberField(TEXT("seconds"), Trip.News.RoundSeconds);
	Out->SetNumberField(TEXT("metres"), Metres);
	Out->SetNumberField(TEXT("zoneChanges"), Zones - 1);
	Out->SetNumberField(TEXT("tilesBuilt"), LastBuilt);
	Out->SetNumberField(TEXT("recoveries"), Trip.Car()->Recoveries);
	Out->SetNumberField(TEXT("belowGroundCm"), WorstBelow);
	Out->SetNumberField(TEXT("peakCrowd"), Trip.News.Peak);
	Out->SetNumberField(TEXT("kills"), Trip.News.Kills);
	Out->SetNumberField(TEXT("starsTaken"), Trip.News.DropsTaken);
	Out->SetNumberField(TEXT("firstUpgradeSeconds"), Trip.FirstPick);
	Out->SetNumberField(TEXT("upgradesInFirstMinute"), FirstMinute - 1);
	Out->SetNumberField(TEXT("level"), Trip.Rank);
	Out->SetNumberField(TEXT("bossesBeaten"), Trip.BossCount);
	Out->SetBoolField(TEXT("won"), Trip.bWonTrip);
	Out->SetBoolField(TEXT("wrecked"), Trip.IsOver());
	Out->SetBoolField(TEXT("filmed"), bFilm);
	Out->SetNumberField(TEXT("framesAbove33ms"), Stalls);
	auto Measure = [&](const FString& Prefix, TArray<float>& Samples)
	{
		if (Samples.IsEmpty()) return;
		Samples.Sort();
		double Sum = 0.;
		for (float Ms : Samples) Sum += Ms;
		Out->SetNumberField(Prefix + TEXT("Frames"), Samples.Num());
		Out->SetNumberField(Prefix + TEXT("FPS"), 1000. * Samples.Num() / FMath::Max(Sum, .001));
		Out->SetNumberField(Prefix + TEXT("P99ms"), Samples[FMath::CeilToInt(Samples.Num() * .99f) - 1]);
		Out->SetNumberField(Prefix + TEXT("WorstMs"), Samples.Last());
	};
	// Without a boss, then with one: what the processor, the drawing and the graphics card each need for a picture.
	for (int32 i = 0; i < 2; ++i) if (const double N = Parts[i].Ms.Num(); N > 0.)
	{
		const FString Who = i ? TEXT("boss") : TEXT("crowd"); const FParts& P = Parts[i];
		for (const auto& [Name, Sum] : { TPair<const TCHAR*, double>{ TEXT("Alive"), P.Alive }, { TEXT("GameMs"), P.Game }, { TEXT("RenderMs"), P.Render }, { TEXT("GpuMs"), P.Gpu }, { TEXT("PeopleMoveMs"), P.Took[People] }, { TEXT("PeopleDrawMs"), P.Draw }, { TEXT("WeaponsMs"), P.Took[Arms] }, { TEXT("GroundMs"), P.Took[Ground] }, { TEXT("LandEventsMs"), P.Took[Shows] }, { TEXT("RestMs"), P.Took[Rest] }, { TEXT("TripMs"), P.Took[All] } }) Out->SetNumberField(Who + Name, Sum / N);
		Measure(Who, Parts[i].Ms);
	}
	Measure(TEXT("all"), Times); Measure(TEXT("streaming"), WithTile);
	const FString Path = FPaths::ProjectSavedDir() / TEXT("TripTests");
	IFileManager::Get().MakeDirectory(*Path, true);
	const FString Json = FSafeFile::MakeText(Out);
	if (!FFileHelper::SaveStringToFile(Json, *(Path / TEXT("drive.json")))) UE_LOG(LogTemp, Error, TEXT("Road Trip test could not save drive.json"));
	UE_LOG(LogTemp, Display, TEXT("Road Trip finished: %s"), *Json);
	FPlatformMisc::RequestExit(false);
}
