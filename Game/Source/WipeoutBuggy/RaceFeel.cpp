// What makes a race feel fast, and its F1 page. See RaceFeel.h.
#include "RaceFeel.h"

#include "BuggyPawn.h"
#include "BuggyTuning.h"
#include "CarModels.h"
#include "FastMode.h"
#include "GameData.h"
#include "GameSettings.h"
#include "RaceController.h"
#include "RaceGameMode.h"
#include "RaceMarks.h"
#include "SharedSettings.h"
#include "TunePanel.h"

void FRaceFeel::Update(const ABuggyPawn& Car, FNow& Now, float Dt)
{
	if (Strength <= 0.f || !Cast<ARaceController>(Car.GetController()))
	{
		if (Now.bOn) { Now = FNow(); NeedBlur(false); ToCar = 0.f; }
		return;
	}
	const FBuggyState& State = Car.GetState();
	const float Share = float(State.Velocity.Size2D()) * 0.01f / FMath::Max(Car.Tuning().TopSpeed, 1.f);
	const float Fast = FMath::SmoothStep(0.15f, 1.f, Share);
	// Up at once, and down a bit slower, so a bump doesn't make the picture pump.
	Now.Fast = FMath::FInterpTo(Now.Fast, Fast, Dt, Fast > Now.Fast ? 3.f : 1.8f);
	Now.Boost = FMath::FInterpTo(Now.Boost, State.bBoosting ? 1.f : 0.f, Dt, State.bBoosting ? 6.f : 2.2f);
	Now.bOn = true;
	Now.Near = 1.f + (FMath::Max(Near, 0.2f) - 1.f) * FMath::Min(Strength, 1.5f);
	Now.Low = FMath::Max(1.f + (Low - 1.f) * FMath::Min(Strength, 1.5f), 0.2f);
	Now.Wide = Strength * FMath::Lerp(WideFast * Now.Fast, WideBoost, Now.Boost);
	// The faster the view turns, the less blur: in a bend the whole picture moves, and the road ahead and the rivals have to stay clear.
	const float Yaw = float(Car.CameraPlace().Rotator().Yaw), Rate = Dt > 0.f ? FMath::Abs(FMath::FindDeltaAngleDegrees(Now.WasYaw, Yaw)) / Dt : 0.f;
	Now.WasYaw = Yaw;
	Now.Turning = FMath::FInterpTo(Now.Turning, FMath::Min(Rate, 400.f), Dt, 12.f);
	Now.Blur = FMath::Clamp(Strength * Blur * (0.7f * Now.Fast + 0.5f * Now.Boost) / (1.f + Now.Turning / 35.f), 0.f, 1.f);
	const float Calm = FMath::Min(FGameSettings::Live.Shake, 1.f);
	Now.Rumble = Strength * Rumble * Calm * (State.GroundedWheels ? 1.f : 0.f) * (0.35f * Now.Fast + 0.65f * Now.Boost);
	Now.Air = Strength * Air * (0.45f * Now.Fast * Now.Fast + 0.45f * Now.Boost);
	NeedBlur(Blur > 0.f);
	const FTransform Place = Car.CameraPlace();
	Lens = Place.GetLocation();
	LensWay = Place.GetUnitAxis(EAxis::X).GetSafeNormal2D();
	const bool bAhead = (LensWay | Car.GetActorForwardVector()) > 0.;
	ToCar = bAhead ? float((Car.GetActorLocation() - Lens) | LensWay) : 0.f;
}

float FRaceFeel::RivalSize(const FVector& At)
{
	if (ToCar < 100.f || Strength <= 0.f) return 1.f;
	const float Ahead = float((At - Lens) | LensWay) / ToCar;
	return Ahead < -0.5f ? 1.f : FMath::Lerp(FMath::Clamp(RivalSmall, 0.05f, 1.f), 1.f, FMath::SmoothStep(0.4f, 0.82f, Ahead));
}

void FRaceFeel::Lift(FCarInfo& Info)
{
	if (Base <= 0.f) return;
	const FCarInfo Best = FGameData::Get().Car(Info.Name, FCarModel::Levels(2));
	for (const TCHAR* Stat : { TEXT("TopSpeed"), TEXT("Acceleration"), TEXT("BoostSpeed"), TEXT("BoostAcceleration"), TEXT("CornerGrip"), TEXT("Steering"), TEXT("BrakePower"), TEXT("Damping") })
	{
		const float* To = Best.Stats.Find(Stat);
		if (float* Now = Info.Stats.Find(Stat); Now && To) *Now = FMath::Lerp(*Now, *To, FMath::Min(Base, 1.f));
	}
}

void FRaceFeel::MakeFaster(UBuggyTuning& T)
{
	if (RealSpeed == 1.f) return;
	for (float* V : { &T.TopSpeed, &T.BoostTopSpeed, &T.EngineAccel, &T.BoostAccel, &T.DriftHoldSpeed, &T.SideGrip, &T.BrakeAccel }) *V *= RealSpeed;
}

float FRaceFeel::LinesNow(const ABuggyPawn& Car)
{
	const FNow& Now = Car.RaceNow;
	return Now.bOn ? FMath::Clamp(Strength * Lines * (0.22f * FMath::Square(Now.Fast) + 0.78f * Now.Boost), 0.f, 1.5f) : 0.f;
}

void FRaceFeel::NeedBlur(bool bNeed)
{
	static bool bHas = false;
	if (bNeed == bHas) return;
	bHas = bNeed;
	if (bNeed) FSharedSettings::Want(FSharedSettings::EOwner::RaceFeel, TEXT("r.MotionBlurQuality"), TEXT("3"));
	else FSharedSettings::DropAll(FSharedSettings::EOwner::RaceFeel);
}

namespace RaceFeelPage
{
	static void Share(FTunePage& P, const TCHAR* Name, FName Key, double Step, double Most, float& Value)
	{
		float* V = &Value;
		const double Was = FMath::RoundToDouble(Value * 100.0);
		P.Number(Name, TEXT("%"), Key, Step, 0, Most, 0, [V] { return FMath::RoundToDouble(*V * 100.0); }, [V](double New) { *V = float(New / 100.0); }).Starts(Was).EveryCar();
	}

	static FTunePageMaker Page(TEXT("Race feel"), 38, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		Share(P, TEXT("ALL OF IT: how fast a race feels (0 is as it was before)"), "RaceFeel", 10, 200, FRaceFeel::Strength);
		Share(P, TEXT("Motion blur"), "RaceFeelBlur", 5, 100, FRaceFeel::Blur);
		Share(P, TEXT("Camera height, of your own"), "RaceFeelLow", 4, 130, FRaceFeel::Low);
		Share(P, TEXT("Camera distance, of your own"), "RaceFeelNear", 4, 130, FRaceFeel::Near);
		P.Number(TEXT("The view opens at full speed by"), TEXT("°"), "RaceFeelWide", 1, 0, 30, 0, [] { return FRaceFeel::WideFast; }, [](double V) { FRaceFeel::WideFast = float(V); }).Starts(FRaceFeel::WideFast).EveryCar();
		P.Number(TEXT("And with boost by"), TEXT("°"), "RaceFeelWideBoost", 1, 0, 45, 0, [] { return FRaceFeel::WideBoost; }, [](double V) { FRaceFeel::WideBoost = float(V); }).Starts(FRaceFeel::WideBoost).EveryCar();
		Share(P, TEXT("Streaks at the edges of the picture"), "RaceFeelLines", 10, 200, FRaceFeel::Lines);
		Share(P, TEXT("Specks that fly past beside the road"), "RaceFeelSpecks", 10, 300, FRaceFeel::Specks);
		Share(P, TEXT("Marks on the road: paint, tire tracks and bars"), "RaceFeelMarks", 10, 200, FRaceMarks::Many);
		Share(P, TEXT("A rival right in front of the lens keeps so much of their size"), "RaceFeelRival", 5, 100, FRaceFeel::RivalSmall);
		Share(P, TEXT("The road shakes the picture a little"), "RaceFeelRumble", 10, 300, FRaceFeel::Rumble);
		P.Number(TEXT("Races start from a faster car: so much of the way to a finished one"), TEXT("%"), "RaceFeelBase", 10, 0, 100, 0, [] { return FMath::RoundToDouble(FRaceFeel::Base * 100.0); },
			[Me](double V) { FRaceFeel::Base = float(V / 100.0); ++Me->Version; }).Starts(FMath::RoundToDouble(FRaceFeel::Base * 100.0)).EveryCar();
		Share(P, TEXT("Really faster: top speed, push and grip of every car"), "RaceFeelReal", 5, 200, FRaceFeel::RealSpeed);
		Share(P, TEXT("Wind in your ears"), "RaceFeelAir", 10, 300, FRaceFeel::Air);
	}, [](UWorld* W) { return W && W->GetAuthGameMode<ARaceGameMode>() != nullptr; });
}
