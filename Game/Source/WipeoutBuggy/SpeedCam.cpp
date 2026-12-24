// The camera of a speed test scene: the driving camera or one that flies around the fight. See SpeedCam.h.
#include "SpeedCam.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "RoundController.h"
#include "RoundGame.h"
#include "TowerActor.h"
#include "TunePanel.h"

namespace SpeedCamLocal
{
	/** Where the flight goes around, and how it began. All of it follows from the scene, so every run flies the same path. */
	static FName FlyScene;
	static float LastClock = 0.f, StartTurn = 0.f, Height = 0.f;
	static FVector Middle = FVector::ZeroVector;

	static void ReadCommandLine()
	{
		static bool bRead = false;
		if (bRead) return;
		bRead = true;
		FString Given;
		if (!FParse::Value(FCommandLine::Get(), TEXT("SpeedCam="), Given)) return;
		if (Given.Equals(TEXT("drive"), ESearchCase::IgnoreCase)) FSpeedCam::Mode = FSpeedCam::Drive;
		else if (Given.Equals(TEXT("fly"), ESearchCase::IgnoreCase)) FSpeedCam::Mode = FSpeedCam::Fly;
		else if (Given.Equals(TEXT("auto"), ESearchCase::IgnoreCase)) FSpeedCam::Mode = FSpeedCam::Auto;
		else UE_LOG(LogTemp, Warning, TEXT("SpeedCam: '%s' is not drive, fly or auto"), *Given);
		FParse::Value(FCommandLine::Get(), TEXT("SpeedCamCircle="), FSpeedCam::CircleSeconds);
		FSpeedCam::CircleSeconds = FMath::Clamp(FSpeedCam::CircleSeconds, 4.f, 120.f);
		UE_LOG(LogTemp, Display, TEXT("SpeedCam: %s"), *Given);
	}

	static bool HasRound(UWorld* W)
	{
		const ARoundController* C = W ? Cast<ARoundController>(W->GetFirstPlayerController()) : nullptr;
		return C && C->GetRound();
	}

	/**
	 * Where the towers are the scene: from far over them down between them, and out again. The flight of Film-Look.ps1 (PR 241),
	 * so one tool films towers too.
	 */
	static void OverTowers(ARoundController& Player, const ARoundGame& Round, const ASpeedTest::FSceneInfo& Scene, float Clock)
	{
		const TArray<TObjectPtr<ATowerActor>>& Towers = Round.AllTowers();
		if (Towers.IsEmpty()) return;
		if (Scene.Name != FlyScene || Clock < LastClock)
		{
			FlyScene = Scene.Name;
			// The tower that has the most others around it is the middle of the flight.
			double Best = MAX_dbl;
			for (const TObjectPtr<ATowerActor>& Tower : Towers)
			{
				TArray<double> Gaps;
				for (const TObjectPtr<ATowerActor>& Other : Towers) Gaps.Add(FVector::Dist2D(Tower->GetActorLocation(), Other->GetActorLocation()));
				Gaps.Sort();
				const double Tenth = Gaps[FMath::Min(9, Gaps.Num() - 1)];
				if (Tenth < Best) { Best = Tenth; Middle = Tower->GetActorLocation(); }
			}
		}
		LastClock = Clock;
		// The film begins after the test's three seconds of warming up, far out.
		const float Along = FMath::Max(Clock - 3.f, 0.f) / FMath::Max(FSpeedCam::CircleSeconds, 1.f);
		const float In = FMath::Abs(FMath::Sin(Along * UE_PI));
		const float Away = FMath::Lerp(17000.f, 4200.f, In), Above = FMath::Lerp(5500.f, 1500.f, In);
		const float Turn = FMath::DegreesToRadians(20.f + Along * 210.f);
		FVector Eye(Middle.X + FMath::Cos(Turn) * Away, Middle.Y + FMath::Sin(Turn) * Away, Middle.Z + Above);
		// Never into a hill or a tower.
		const float Ground = FMath::Clamp(Round.Arms()->Floor(FVector2f(float(Eye.X), float(Eye.Y)), float(Middle.Z) + 9000.f), float(Middle.Z) - 3000.f, float(Middle.Z) + 6000.f);
		Eye.Z = FMath::Max(Eye.Z, double(Ground) + 500.0);
		double Lift = 0.0;
		for (const TObjectPtr<ATowerActor>& Tower : Towers)
		{
			const FVector Foot = Tower->GetActorLocation();
			const double Close = FMath::SmoothStep(0.0, 1.0, 1.6 - FVector::Dist2D(Foot, Eye) / 2500.0);
			Lift = FMath::Max(Lift, Close * (Foot.Z + 2600.0 - Eye.Z));
		}
		Eye.Z += Lift;
		Player.Watch = FTransform((Middle + FVector(0.0, 0.0, 600.0) - Eye).Rotation(), Eye);
	}

	// Two more lines on the page that SpeedTestPage.cpp makes.
	static FTunePageMaker CamLines(TEXT("Speed test"), 49, [](FTunePage& P, UTunePanel&)
	{
		P.Choice(TEXT("Test camera"), "SpeedCam",
			[] { return TArray<FString>{ TEXT("As usual"), TEXT("Driving camera"), TEXT("Flies around the fight or over the towers"), TEXT("Drives on maps, flies elsewhere") }; },
			[] { return FSpeedCam::Mode; },
			[](int32 To) { FSpeedCam::Mode = FMath::Clamp(To, 0, 3); }).Starts(0).EveryCar();
		P.Number(TEXT("Flying camera: one circle takes"), TEXT("s"), "SpeedCamCircle", 1, 4, 60, 0,
			[] { return double(FSpeedCam::CircleSeconds); },
			[](double V) { FSpeedCam::CircleSeconds = float(V); }).Starts(14).EveryCar();
	}, HasRound);
}

void FSpeedCam::Frame(ARoundController* Player, ARoundGame* Round, const ABuggyPawn* Car, const ASpeedTest::FSceneInfo& Scene, float Clock, float Dt)
{
	using namespace SpeedCamLocal;
	ReadCommandLine();
	if (Mode == AsUsual || !Player || !Round || !Car || !Round->Arms()) return;

	int32 Now = Mode;
	if (Now == Auto)
	{
		// A parked car in an empty scene has nothing to follow or to fly around.
		if (Scene.Like == "quiet") return;
		Now = Scene.Group == "maps" ? Drive : Fly;
	}
	if (Now == Drive) { Player->Watch.Reset(); return; }
	if (Scene.Like == "towers_35") { OverTowers(*Player, *Round, Scene, Clock); return; }

	const FVector CarAt = Car->GetActorLocation();
	const bool bBegins = Scene.Name != FlyScene || Clock < LastClock;
	LastClock = Clock;
	if (bBegins)
	{
		FlyScene = Scene.Name;
		Middle = CarAt;
		StartTurn = FMath::DegreesToRadians(Car->GetActorRotation().Yaw + 180.f); // starts behind the car
	}

	const float Turn = StartTurn + UE_TWO_PI * Clock / FMath::Max(CircleSeconds, 1.f);
	const float Away = 3000.f + 1200.f * FMath::Sin(UE_TWO_PI * Clock / 9.f);          // 18 to 42 m away
	const float Above = 1300.f + 600.f * FMath::Sin(UE_TWO_PI * Clock / 11.f + 1.f);  // 7 to 19 m over the fight
	FVector Eye(Middle.X + FMath::Cos(Turn) * Away, Middle.Y + FMath::Sin(Turn) * Away, 0.0);

	// Never inside a cliff or a wall of the dam: at least 5 m over the ground at the camera's own place.
	const float Ground = FMath::Clamp(Round->Arms()->Floor(FVector2f(float(Eye.X), float(Eye.Y)), float(Middle.Z) + 6000.f), float(Middle.Z) - 3000.f, float(Middle.Z) + 4000.f);
	const float Wanted = FMath::Max(float(Middle.Z) + Above, Ground + 500.f);
	Height = bBegins ? Wanted : FMath::FInterpTo(Height, Wanted, Dt, 2.5f);
	Eye.Z = Height;

	// Looks at the middle of the fight, and a little after the car, so the car stays in the picture.
	const FVector LookAt = FMath::Lerp(Middle, CarAt, 0.35) + FVector(0.0, 0.0, 200.0);
	Player->Watch = FTransform((LookAt - Eye).Rotation(), Eye);
}
