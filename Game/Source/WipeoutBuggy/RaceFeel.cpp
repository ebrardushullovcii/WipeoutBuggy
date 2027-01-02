// What makes a race feel fast, and its F1 page. See RaceFeel.h.
#include "RaceFeel.h"

#include "BuggyPawn.h"
#include "BuggyTuning.h"
#include "CarModels.h"
#include "GameData.h"
#include "GameSettings.h"
#include "PhoneDetail.h"
#include "PhoneHeat.h"
#include "RaceClouds.h"
#include "RaceController.h"
#include "RaceGameMode.h"
#include "RaceMarks.h"
#include "RaceTrack.h"
#include "SharedSettings.h"
#include "SpeedSwitches.h"
#include "TunePanel.h"
#include "Misc/CoreDelegates.h"
#include "Misc/DelayedAutoRegister.h"
#include "Misc/PackageName.h"

void FRaceFeel::Update(const ABuggyPawn& Car, FNow& Now, float Dt)
{
	if (Strength <= 0.f || !Cast<ARaceController>(Car.GetController()))
	{
		if (Now.bOn) { Now = FNow(); GiveBack(); }
		return;
	}
	const FBuggyState& State = Car.GetState();
	const float Share = float(State.Velocity.Size2D()) * 0.01f / FMath::Max(Car.Tuning().TopSpeed, 1.f);
	const float Fast = FMath::SmoothStep(0.15f, 1.f, Share);
	// Up at once, and down a bit slower, so a bump doesn't make the picture pump.
	Now.Fast = FMath::FInterpTo(Now.Fast, Fast, Dt, Fast > Now.Fast ? 4.5f : 2.f);
	Now.Boost = FMath::FInterpTo(Now.Boost, State.bBoosting ? 1.f : 0.f, Dt, State.bBoosting ? 11.f : 2.4f);
	Now.bOn = true;
	// With boost it also moves in: the view opens at the same time, so the car keeps its size while the road shoots away.
	Now.Near = FMath::Max((1.f + (Near - 1.f) * FMath::Min(Strength, 1.5f)) * (1.f - 0.12f * FMath::Min(Strength, 1.f) * Now.Boost), 0.25f);
	Now.Low = FMath::Max(1.f + (Low - 1.f) * FMath::Min(Strength, 1.5f), 0.2f);
	Now.Wide = Strength * FMath::Lerp(WideFast * Now.Fast, WideBoost, Now.Boost);
	// The faster the view turns, the less blur: in a bend the whole picture moves, and the road ahead and the rivals have to stay clear.
	const float Yaw = float(Car.CameraPlace().Rotator().Yaw), Swing = Dt > 0.f ? FMath::FindDeltaAngleDegrees(Now.WasYaw, Yaw) / Dt : 0.f, Rate = FMath::Abs(Swing);
	Now.WasYaw = Yaw;
	Now.Turning = FMath::FInterpTo(Now.Turning, FMath::Min(Rate, 400.f), Dt, 12.f);
	Now.Blur = FGameSettings::Live.bCalm ? 0.f : FMath::Clamp(Strength * Blur * (0.8f * Now.Fast + 0.1f * Now.Boost) / (1.f + Now.Turning / 50.f), 0.f, 1.f);
	const float Calm = FMath::Min(FGameSettings::Live.Shake, 1.f);
	// Only with the bends of the road. When the player looks around, the view turns faster than any car.
	Now.Swing = FMath::FInterpTo(Now.Swing, Rate < 110.f && State.GroundedWheels ? Swing : 0.f, Dt, 3.5f);
	Now.Lean = FGameSettings::Live.bLevel ? 0.f : Strength * Calm * Lean * Now.Fast * FMath::Clamp(Now.Swing / 45.f, -1.f, 1.f);
	Now.Rumble = Strength * Rumble * Calm * (State.GroundedWheels ? 1.f : 0.f) * (0.35f * Now.Fast + 0.65f * Now.Boost);
	Now.Air = Strength * Air * (0.45f * Now.Fast * Now.Fast + 0.45f * Now.Boost);
	NeedBlur(Blur > 0.f && !FGameSettings::Live.bCalm);
	// The step is ready all race long, so the first boost doesn't have to wait for it.
	const float Bent = Bend > 0.f ? FMath::Clamp(Strength * Bend * FMath::GetRangePct(88.f, 130.f, Car.CameraFov()) * 0.6f, 0.02f, 0.9f) : 0.f;
	if (FMath::Abs(Bent - Now.Bent) > 0.008f) { Now.Bent = Bent; NeedBend(Bent); }
	const FTransform Place = Car.CameraPlace();
	Lens = Place.GetLocation(); bLens = true;
	LensWay = Place.GetUnitAxis(EAxis::X).GetSafeNormal2D();
	const bool bAhead = (LensWay | Car.GetActorForwardVector()) > 0.;
	ToCar = bAhead ? float((Car.GetActorLocation() - Lens) | LensWay) : 0.f;
}

float FRaceFeel::RivalSize(const FVector& At)
{
	if (ToCar < 100.f || Strength <= 0.f) return 1.f;
	const FVector To = At - Lens;
	const float Ahead = float(To | LensWay) / ToCar;
	if (Ahead < -0.5f) return 1.f;
	// Somebody beside the line to the car grows back early. Right behind the car they stay small until they nearly touch it, or they'd cover it from down here.
	const float Aside = FMath::Abs(float(To.X * LensWay.Y - To.Y * LensWay.X)) / FMath::Max(Ahead, 0.3f), InLine = 1.f - FMath::SmoothStep(130.f, 330.f, Aside);
	return FMath::Lerp(FMath::Clamp(RivalSmall, 0.05f, 1.f), 1.f, FMath::SmoothStep(0.4f, FMath::Lerp(0.78f, 0.98f, InLine), Ahead));
}

float FRaceFeel::FitLens(const FVector& From, const FVector& To, float Radius)
{
	return bLens && LensRoom > 0.f ? FMath::Clamp((float(FMath::PointDistToSegment(Lens, From, To)) - 30.f) / FMath::Max(Radius * LensRoom, 1.f), 0.01f, 1.f) : 1.f;
}

void FRaceFeel::Lift(FCarInfo& Info, bool bFaster)
{
	if (!bFaster || Base <= 0.f) return;
	const FCarInfo Best = FGameData::Get().Car(Info.Name, FCarModel::Levels(2));
	for (const TCHAR* Stat : { TEXT("TopSpeed"), TEXT("Acceleration"), TEXT("BoostSpeed"), TEXT("BoostAcceleration"), TEXT("CornerGrip"), TEXT("Steering"), TEXT("BrakePower"), TEXT("Damping") })
	{
		const float* To = Best.Stats.Find(Stat);
		if (float* Now = Info.Stats.Find(Stat); Now && To) *Now = FMath::Lerp(*Now, *To, FMath::Min(Base, 1.f));
	}
}

bool FRaceFeel::HasLong(FName Track)
{
	static TMap<FName, bool> Known; // the menu asks in every picture
	const bool* Had = Known.Find(Track);
	return Had ? *Had : Known.Add(Track, FPackageName::DoesPackageExist(TEXT("/Game/Maps/") + Track.ToString() + TEXT("Long")));
}

FName FRaceFeel::TrackOf(FName Level)
{
	FString Name = Level.ToString();
	return Name.RemoveFromEnd(TEXT("Long")) ? FName(*Name) : Level;
}

bool FRaceFeel::IsLong() { return Road.IsValid() && Road->BuiltLength > 0.f; }

float FRaceFeel::Built(float Station)
{
	const ARaceTrack* T = Road.Get();
	if (!T || T->BuiltStations.Num() < 2) return Station / LongerNow;
	const float K = FMath::Clamp((Station - T->First) / T->Step, 0.f, T->BuiltStations.Num() - 1.001f);
	return FMath::Lerp(T->BuiltStations[int32(K)], T->BuiltStations[int32(K) + 1], FMath::Frac(K));
}

float FRaceFeel::Station(float Built)
{
	const ARaceTrack* T = Road.Get();
	if (!T || T->BuiltStations.Num() < 2) return Built * LongerNow;
	const TArray<float>& L = T->BuiltStations;
	int32 First = 0, i = L.Num() - 1; // they only ever go up
	while (i - First > 1) { const int32 Mid = (First + i) / 2; (L[Mid] < Built ? First : i) = Mid; }
	return T->First + T->Step * (i - 1 + FMath::Clamp((Built - L[i - 1]) / FMath::Max(L[i] - L[i - 1], 0.001f), 0.f, 1.f));
}

FVector FRaceFeel::Place(const FVector& Built)
{
	const ARaceTrack* T = Road.Get();
	if (!T || T->BuiltPoints.Num() != T->Points.Num() || T->Points.IsEmpty()) return Built * LongerNow;
	// What the tables and the code put somewhere has its new place in race_moved.csv, from the tool that made the track longer. Only that knows what became of the shortcuts and of the land.
	for (const FDataRow& R : FGameData::Get().Table("race_moved").Rows)
		if (R.Name("Track") == T->TrackName && FMath::Abs(R.Num("X") * 100. - Built.X) < 5. && FMath::Abs(R.Num("Y") * -100. - Built.Y) < 5.) return FVector(R.Num("ToX") * 100., R.Num("ToY") * -100., Built.Z + R.Num("Up") * 100.);
	UE_LOG(LogTemp, Warning, TEXT("RaceFeel: nothing in race_moved.csv for %.2f, %.2f on %s. It moves along with the road"), Built.X * .01, Built.Y * -.01, *T->TrackName.ToString());
	int32 Best = 0;
	for (int32 i = 1; i < T->BuiltPoints.Num(); ++i) if (FVector::DistSquared2D(T->BuiltPoints[i], Built) < FVector::DistSquared2D(T->BuiltPoints[Best], Built)) Best = i;
	return Built + FVector(FVector2D(T->Points[Best] - T->BuiltPoints[Best]), 0.); // the road runs the same way there as before, so what stands beside it only moves along
}

void FRaceFeel::MakeFaster(UBuggyTuning& T, bool bFaster)
{
	if (!bFaster || RealSpeed == 1.f) return;
	for (float* V : { &T.TopSpeed, &T.BoostTopSpeed, &T.EngineAccel, &T.BoostAccel, &T.DriftHoldSpeed, &T.SideGrip, &T.BrakeAccel }) *V *= RealSpeed;
}

float FRaceFeel::LinesNow(const ABuggyPawn& Car)
{
	const FNow& Now = Car.RaceNow;
	return Now.bOn && !FGameSettings::Live.bCalm ? FMath::Clamp(Strength * Lines * (FPhoneHeat::On() ? FPhoneDetail::Lines : 1.f) * (0.3f * FMath::SmoothStep(0.75f, 1.f, Now.Fast) + 1.1f * Now.Boost), 0.f, 1.8f) : 0.f;
}

void FRaceFeel::NeedBend(float Much)
{
	bAskedBend = Much > 0.f;
	if (Much > 0.f) FSharedSettings::Want(FSharedSettings::EOwner::RaceFeel, TEXT("r.LensDistortion.Panini.D"), FString::SanitizeFloat(Much));
	else FSharedSettings::Drop(FSharedSettings::EOwner::RaceFeel, TEXT("r.LensDistortion.Panini.D"));
}

void FRaceFeel::NeedBlur(bool bNeed)
{
	if (bNeed == bAskedBlur) return;
	bAskedBlur = bNeed;
	if (bNeed) FSharedSettings::Want(FSharedSettings::EOwner::RaceFeel, TEXT("r.MotionBlurQuality"), TEXT("3"));
	else FSharedSettings::Drop(FSharedSettings::EOwner::RaceFeel, TEXT("r.MotionBlurQuality"));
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
#if !PLATFORM_IOS
		P.Switch(TEXT("FASTER RACES: faster cars on a longer track, from the next time a race loads"), "RaceFast", [] { return FRaceFeel::bFast; }, [](bool b) { FRaceFeel::bFast = b; }).EveryCar();
#endif
		Share(P, TEXT("Motion blur"), "RaceFeelBlur", 5, 100, FRaceFeel::Blur);
		Share(P, TEXT("Camera height, of your own"), "RaceFeelLow", 4, 130, FRaceFeel::Low);
		Share(P, TEXT("Camera distance, of your own"), "RaceFeelNear", 4, 130, FRaceFeel::Near);
		P.Number(TEXT("The view opens at full speed by"), TEXT("°"), "RaceFeelWide", 1, 0, 40, 0, [] { return FRaceFeel::WideFast; }, [](double V) { FRaceFeel::WideFast = float(V); }).Starts(FRaceFeel::WideFast).EveryCar();
		P.Number(TEXT("And with boost by"), TEXT("°"), "RaceFeelWideBoost", 1, 0, 60, 0, [] { return FRaceFeel::WideBoost; }, [](double V) { FRaceFeel::WideBoost = float(V); }).Starts(FRaceFeel::WideBoost).EveryCar();
		Share(P, TEXT("The picture bends towards its edges"), "RaceFeelBend", 10, 150, FRaceFeel::Bend);
		P.Number(TEXT("Clouds over a track that has none of its own"), TEXT(""), "RaceClouds", 10, 0, 120, 0, [] { return FRaceClouds::Most; }, [Me](double V) { FRaceClouds::Most = FMath::RoundToInt(V); if (Me->World() && Me->World()->GetAuthGameMode<ARaceGameMode>()) FRaceClouds::Show(Me->World()); }).EveryCar();
		P.Number(TEXT("The camera leans into bends by"), TEXT("°"), "RaceFeelLean", 1, 0, 12, 0, [] { return FRaceFeel::Lean; }, [](double V) { FRaceFeel::Lean = float(V); }).Starts(FRaceFeel::Lean).EveryCar();
		Share(P, TEXT("Streaks at the edges of the picture"), "RaceFeelLines", 10, 200, FRaceFeel::Lines);
		Share(P, TEXT("Specks that fly past beside the road"), "RaceFeelSpecks", 10, 300, FRaceFeel::Specks);
		Share(P, TEXT("Marks on the road: paint, tire tracks and bars"), "RaceFeelMarks", 10, 200, FRaceMarks::Many);
		Share(P, TEXT("A rival right in front of the lens keeps so much of their size"), "RaceFeelRival", 5, 100, FRaceFeel::RivalSmall);
		Share(P, TEXT("Rivals and riders make room for the lens, so nobody ever fills the picture (0 is off)"), "RaceFeelLensRoom", 10, 250, FRaceFeel::LensRoom);
		Share(P, TEXT("The road shakes the picture a little"), "RaceFeelRumble", 10, 300, FRaceFeel::Rumble);
		P.Number(TEXT("With faster races: a new car starts so much of the way to a finished one"), TEXT("%"), "RaceFeelBase", 10, 0, 100, 0, [] { return FMath::RoundToDouble(FRaceFeel::Base * 100.0); },
			[Me](double V) { FRaceFeel::Base = float(V / 100.0); ++Me->Version; }).Starts(FMath::RoundToDouble(FRaceFeel::Base * 100.0)).EveryCar();
		// A new Version makes a race that is running dress its cars again, so it counts right away.
		P.Number(TEXT("With faster races: top speed, push and grip of every car"), TEXT("%"), "RaceFeelReal", 5, 50, 200, 0, [] { return FMath::RoundToDouble(FRaceFeel::RealSpeed * 100.0); },
			[Me](double V) { FRaceFeel::RealSpeed = float(V / 100.0); ++Me->Version; }).Starts(FMath::RoundToDouble(FRaceFeel::UsualSpeed * 100.0)).EveryCar();
		Share(P, TEXT("Wind in your ears"), "RaceFeelAir", 10, 300, FRaceFeel::Air);
	}, [](UWorld* W) { return W && W->GetAuthGameMode<ARaceGameMode>() != nullptr; });
}

// What the look costs: -SpeedTest=race_saltrush -SpeedOwnCamera -SpeedCompare=RaceFeelCost
namespace RaceFeelCost
{
	static void Add(FName Key, const TCHAR* Title, float* Value)
	{
		FSpeedSwitch& Sw = FSpeedSwitches::All().AddDefaulted_GetRef();
		Sw.Key = Key; Sw.Category = TEXT("RaceFeelCost"); Sw.Title = Title;
		Sw.Choices = { { TEXT("As set"), 0.f }, { TEXT("Off"), 1.f } };
		// It gives back what was set before.
		Sw.Apply = [Value, Was = -1.f](float V) mutable
		{
			if (V > 0.5f && Was < 0.f) { Was = *Value; *Value = 0.f; }
			else if (V < 0.5f && Was >= 0.f) { *Value = Was; Was = -1.f; }
		};
	}

	static FDelayedAutoRegisterHelper Register(EDelayedRegisterRunPhase::ObjectSystemReady, []
	{
		FCoreDelegates::GetOnPostEngineInit().AddLambda([]
		{
			Add("RaceNoFeel", TEXT("Race: everything that makes it feel fast"), &FRaceFeel::Strength);
			Add("RaceNoBlur", TEXT("Race: motion blur"), &FRaceFeel::Blur);
			Add("RaceNoBend", TEXT("Race: the picture bends towards its edges"), &FRaceFeel::Bend);
			Add("RaceNoMarks", TEXT("Race: marks on the road"), &FRaceMarks::Many);
		});
	});
}
