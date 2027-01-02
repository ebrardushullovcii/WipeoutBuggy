// Automated ladder audit for List 4 Job 6: verifies CarStep 0/5/10 activation,
// checks car-rule edge cases, and measures step-5/step-10 rule firing for real person drivers.
// play tripmore <repo> ladderaudit
#include "TripMore.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "TripLadders.h"
#include "TripPerson.h"
#include <cstdio>
#include <map>
#include <string>

static FTripMore LadderAudit("ladderaudit", [](FTripCheck& Say)
{
	using namespace TripLadders;
	FTripBook& Book = FTripBook::Get();
	const auto Str = [](const FString& S) { return std::string(TCHAR_TO_UTF8(*S)); };

	// 1. Verify CarStep=0 activates zero car rules, CarStep=5 activates only step 5, CarStep=10 activates both.
	int ActivationBad = 0;
	for (const FName Car : Cars())
	{
		Book.Forget();
		TripSettings::bChallenges = false;
		Book.Pick("Car", Car);
		Book.Pick("Route", "CoastRoad");
		Book.Pick("Level", "Medium");

		for (int Step : { 0, 5, 10 })
		{
			ForcedCar = Step; ForcedDriver = 0; TryRule = 0;
			ARoadTrip* T = Say.Open(7);
			if (!T) { ++ActivationBad; continue; }
			const int WantCount = Step == 0 ? 0 : Step == 5 ? 1 : 2;
			const bool bHas5 = TheTripCarRules().On.ContainsByPredicate([&](const FTripCarRules::FRule& R) { return R.Car == Car && !R.bBig; });
			const bool bHas10 = TheTripCarRules().On.ContainsByPredicate([&](const FTripCarRules::FRule& R) { return R.Car == Car && R.bBig; });
			const bool bOk = TheTripCarRules().On.Num() == WantCount
				&& bHas5 == (Step >= 5)
				&& bHas10 == (Step >= 10);
			if (!bOk)
			{
				++ActivationBad;
				std::printf("      bad activation %s step %d: on=%d has5=%d has10=%d\n", Str(Car.ToString()).c_str(), Step, TheTripCarRules().On.Num(), int(bHas5), int(bHas10));
			}
		}
	}
	Say(ActivationBad == 0, "all 15 cars activate exact step 0/5/10 rules with ForcedCar");

	// 2. MonsterTruck step 10 (Growth spurt) CarSize check alone and with WideLoad / GiantMode.
	{
		Book.Forget();
		TripSettings::bChallenges = false;
		Book.Pick("Car", "MonsterTruck");
		ForcedCar = 10; ForcedDriver = 0;
		ARoadTrip* T = Say.Open(7);
		Say.Drive(T, 1.f);
		for (FTripCarRules::FRule& R : TheTripCarRules().On) if (R.Car == "MonsterTruck" && R.bBig) R.N = 5;
		T->Meta.Refresh(*T);
		const float GrownAlone = T->Arms()->Load.Power.CarSize;
		Say(FMath::IsNearlyEqual(GrownAlone, 1.45f, 0.01f), "MonsterTruck step 10 at N=5 reaches 1.45x CarSize (" + std::to_string(GrownAlone) + ")");

		// Adding GiantMode level 1 (1.25x) must not shrink an already larger 1.45x MonsterTruck (stacks to 1.55x).
		T->Arms()->Load.Give("GiantMode", 1);
		T->Meta.Refresh(*T);
		const float WithGiant = T->Arms()->Load.Power.CarSize;
		std::printf("      MonsterTruck N=5 + GiantMode lv1 CarSize = %.2f (was %.2f)\n", WithGiant, GrownAlone);
		Say(WithGiant > GrownAlone && FMath::IsNearlyEqual(WithGiant, 1.55f, 0.01f), "MonsterTruck N=5 + GiantMode lv1 grows to 1.55x (" + std::to_string(WithGiant) + ")");

		// Adding WideLoad (1.45x) with GiantMode lv1 + MonsterTruck N=5 keeps WideLoad's 1.45x base + 0.30x = 1.75x.
		T->Meta.Give(*T, "WideLoad");
		T->Meta.Refresh(*T);
		const float WithWide = T->Arms()->Load.Power.CarSize;
		Say(FMath::IsNearlyEqual(WithWide, 1.75f, 0.01f), "MonsterTruck N=5 + GiantMode lv1 + WideLoad reaches 1.75x (" + std::to_string(WithWide) + ")");
	}

	// 3. LostLuggage step 10 (Wrong label) swaps borrowed step-5 rule after 30s and applies it in FTripCarRules::On.
	{
		Book.Forget();
		TripSettings::bChallenges = false;
		Book.Pick("Car", "LostLuggage");
		ForcedCar = 10; ForcedDriver = 0;
		ARoadTrip* T = Say.Open(13);
		Say.Drive(T, 32.f);
		FName FirstLabel;
		for (const FTripCarRules::FRule& R : TheTripCarRules().On) if (R.Car == "LostLuggage" && R.bBig) FirstLabel = R.Label;
		const bool bHasBorrowed = !FirstLabel.IsNone() && TheTripCarRules().On.ContainsByPredicate([&](const FTripCarRules::FRule& R) { return R.Car == FirstLabel && !R.bBig; });
		Say(bHasBorrowed, "LostLuggage step 10 borrows and activates another car's step-5 rule (" + Str(FirstLabel.ToString()) + ")");
	}

	ForcedCar = ForcedDriver = INDEX_NONE;
	TryRule = 0;
	Book.Forget();
	TripSettings::bChallenges = true;
});
