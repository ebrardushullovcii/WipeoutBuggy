// Cars without upgrades: how weak they are, and the F1 page to try it out.
#include "CarStart.h"
#include "CarModels.h"
#include "GameData.h"
#include "RaceRunUp.h"
#include "TunePanel.h"

float FCarStart::Strength = 1.f;
float FCarStart::Share[FCarStart::HowMany] = { 1.f, 1.f, 1.f, 1.f, 1.f, 1.f, 1.f, 1.f, 1.f };
int32 FCarStart::Try = -1;
bool FCarStart::bOldBoost = false;

float FCarStart::OldBoost(FName Stat, int32 Level)
{
	// The buggy's numbers. The other cars have the same shares to within a few percent.
	if (!bOldBoost) return 1.f;
	if (Stat == "BoostSpeed") return Level == 0 ? 17.3f / 20.5f : Level == 2 ? 21.8f / 23.3f : 1.f;
	if (Stat == "BoostAcceleration") return Level == 0 ? 9.5f / 14.f : Level == 2 ? 14.2f / 16.2f : 1.f;
	if (Stat == "BoostSeconds") return Level == 0 ? 1.8f / 3.f : Level == 3 ? 2.9f / 3.8f : 1.f;
	return 1.f;
}

bool FCarStart::IsUsual()
{
	for (const float S : Share) if (!FMath::IsNearlyEqual(S, 1.f, 0.0001f)) return false;
	return FMath::IsNearlyEqual(Strength, 1.f, 0.0001f);
}

void FCarStart::Change(TMap<FName, float>& Stats, const TMap<FName, float>& New, const TMap<FName, float>& Later)
{
	static const TMap<FName, EWhat> Which = { { "TopSpeed", Fast }, { "Acceleration", Pull }, { "BoostSpeed", BoostFast }, { "BoostAcceleration", BoostFast }, { "BoostSeconds", BoostLong },
		{ "CornerGrip", Grip }, { "Steering", Steer }, { "BrakePower", Brakes }, { "AirControl", InAir }, { "Health", Tough } };
	for (const TPair<FName, float>& Goal : Later)
	{
		const float* First = New.Find(Goal.Key);
		float* Now = Stats.Find(Goal.Key);
		if (!First || !Now) continue;
		// Only what is still worse than later on moves. Better can be more or less: a repair should take less time.
		const float Gap = *First - Goal.Value, Left = *Now - Goal.Value;
		if (FMath::Abs(Gap) < 0.0001f || Gap * Left <= 0.f) continue;
		const EWhat* What = Which.Find(Goal.Key);
		const float Wider = What ? FMath::Max((*First * Share[*What] - Goal.Value) / Gap, 0.f) : 1.f;
		*Now = Goal.Value + Left * Wider * Strength;
		// However far the sliders go, the car still drives.
		if (Gap < 0.f) *Now = FMath::Max(*Now, Goal.Value * 0.25f);
	}
}

TMap<FName, int32> FCarStart::Levels(const TMap<FName, int32>& Own)
{
	if (Try < 0) return Own;
	return { { "Engine", Try }, { "Suspension", Try }, { "Tires", Try }, { "Armor", Try } };
}

namespace CarStartPage
{
	/** A slider moved. The car gets its new numbers once per frame, not once per line when a saved file is read. */
	static bool bMoved = false;

	static float NewCar(const UTunePanel* Me, const TCHAR* Stat)
	{
		const FCarInfo Info = FGameData::Get().Car(Me->Vehicle(), {});
		const float* V = Info.Stats.Find(Stat);
		return V ? *V : 0.f;
	}

	static void Line(FTunePage& P, UTunePanel* Me, const TCHAR* Text, FName Key, FCarStart::EWhat What, const TCHAR* Stat, const TCHAR* Unit, float Times, int32 Digits)
	{
		const auto Get = [What] { return double(FCarStart::Share[What]) * 100.0; };
		P.Number(Text, TEXT("%"), Key, 5, 40, 160, 0, Get, [What](double V) { FCarStart::Share[What] = float(V / 100.0); bMoved = true; }).Starts(100)
			.Text = [Me, Get, Stat, Unit, Times, Digits] { return FString::Printf(TEXT("%.*f %s (%.0f%%)"), Digits, NewCar(Me, Stat) * Times, Unit, Get()); };
	}

	static FTunePageMaker Page(TEXT("Brand new cars"), 11, [](FTunePage& P, UTunePanel& Panel)
	{
		UTunePanel* Me = &Panel;
		P.Choice(TEXT("Drive it"), NAME_None, [] { return TArray<FString>{ TEXT("New, no upgrades"), TEXT("As usual"), TEXT("Fully upgraded") }; }, [Me] { return Me->PickedCar(); }, [Me](int32 I) { Me->PickCar(I); });
		P.Choice(TEXT("Try every upgrade at level"), NAME_None, []
			{
				TArray<FString> L = { TEXT("your garage") };
				for (int32 i = 0; i <= 10; ++i) L.Add(FString::FromInt(i));
				return L;
			}, [] { return FCarStart::Try + 1; }, [Me](int32 I) { FCarStart::Try = I - 1; Me->PickCar(1); }).Starts(0);
		P.Number(TEXT("How much weaker new cars are"), TEXT("%"), "NewCarStrength", 10, 0, 200, 0, [] { return FCarStart::Strength * 100.0; }, [](double V) { FCarStart::Strength = float(V / 100.0); bMoved = true; }).Starts(100);
		Line(P, Me, TEXT("New car: top speed"), "NewCarFast", FCarStart::Fast, TEXT("TopSpeed"), TEXT("km/h"), 3.6f, 0);
		Line(P, Me, TEXT("New car: acceleration"), "NewCarPull", FCarStart::Pull, TEXT("Acceleration"), TEXT("m/s²"), 1.f, 1);
		Line(P, Me, TEXT("New car: speed and push of the boost"), "NewCarBoostFast", FCarStart::BoostFast, TEXT("BoostSpeed"), TEXT("km/h"), 3.6f, 0);
		Line(P, Me, TEXT("New car: a full boost lasts"), "NewCarBoostLong", FCarStart::BoostLong, TEXT("BoostSeconds"), TEXT("s"), 1.f, 1);
		P.Switch(TEXT("New car: the weak boost it had until 28 December"), "NewCarOldBoost", [] { return FCarStart::bOldBoost; }, [](bool b) { FCarStart::bOldBoost = b; bMoved = true; }).Starts(0).EveryCar();
		Line(P, Me, TEXT("New car: grip in corners"), "NewCarGrip", FCarStart::Grip, TEXT("CornerGrip"), TEXT("of 1"), 1.f, 2);
		Line(P, Me, TEXT("New car: how quickly it steers"), "NewCarSteer", FCarStart::Steer, TEXT("Steering"), TEXT("of 1"), 1.f, 2);
		Line(P, Me, TEXT("New car: brakes"), "NewCarBrakes", FCarStart::Brakes, TEXT("BrakePower"), TEXT("of 1"), 1.f, 2);
		Line(P, Me, TEXT("New car: steering in the air"), "NewCarAir", FCarStart::InAir, TEXT("AirControl"), TEXT("of 1"), 1.f, 2);
		Line(P, Me, TEXT("New car: health"), "NewCarTough", FCarStart::Tough, TEXT("Health"), TEXT(""), 1.f, 0);
		P.Number(TEXT("Push before race jumps, for cars that are too slow"), TEXT("%"), "RaceRunUp", 5, 0, 130, 0, [] { return FRaceRunUp::Help * 100.0; }, [](double V) { FRaceRunUp::Help = float(V / 100.0); }).Starts(100).EveryCar();
		Me->EveryFrame([Me](float)
		{
			if (!bMoved) return;
			bMoved = false;
			Me->PickCar(Me->PickedCar());
		});
	});
}
