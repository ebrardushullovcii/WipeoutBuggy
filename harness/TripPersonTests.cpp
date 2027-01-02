// Tests for the human-like Road Trip drivers (harness/TripPerson.cpp). Part of: play tripmore <repo> person
#include "TripMore.h"
#include "TripPerson.h"
#include "BuggyPawn.h"
#include "LootField.h"
#include "TripFoes.h"
#include <cmath>
#include <set>

static FTripMore Person("person", [](FTripCheck& Say)
{
	// 1. Driver name parsing: three human profiles, old bots stay untouched.
	Say(FTripPerson::Parse("evening") == EPersonKind::Evening, "evening parses as first-evening driver");
	Say(FTripPerson::Parse("regular") == EPersonKind::Regular, "regular parses as regular driver");
	Say(FTripPerson::Parse("fan") == EPersonKind::Fan, "fan parses as genre-fan driver");
	Say(!FTripPerson::IsPerson("player") && !FTripPerson::IsPerson("good") && !FTripPerson::IsPerson("new"), "old robot names are not captured by TripPerson");

	// 2. Digital keyboard steering (-1 / 0 / +1), deterministic replay, and non-zero human stats.
	FTripBook::Get().OpenAll();
	for (const FName Who : { FName("evening"), FName("regular"), FName("fan") })
	{
		ARoadTrip* T = Say.Open(11);
		if (!T) { Say(false, "trip opens for person driver"); return; }
		T->Meta.Decide = nullptr;
		FTripPerson Driver;
		Driver.Reset(Who, 11);
		bool bDigitalSteer = true;
		bool bDigitalThrottle = true;
		for (int32 i = 0; i < 60 * 35 && !T->IsOver(); ++i)
		{
			T->HealCar(T->CarMax());
			Driver.Drive(*T, 1.f / 60.f);
			const FBuggyInput& In = T->Car()->AutoInput;
			bDigitalSteer &= (In.Steer == -1.f || In.Steer == 0.f || In.Steer == 1.f);
			bDigitalThrottle &= (In.Throttle == -1.f || In.Throttle == 0.f || In.Throttle == 1.f);
			Say.World->Step(1.f / 60.f);
		}
		Say(bDigitalSteer && bDigitalThrottle, std::string(ToUtf8(*Who.ToString())) + " steers and throttles only with keyboard values (-1/0/+1)");
		Say(Driver.Stats.Frames > 1000 && Driver.Stats.FocusSwitches > 3, std::string(ToUtf8(*Who.ToString())) + " runs and switches focus over time");
	}

	// 3. Camera-only sight + reaction delay: a danger placed behind the car is NOT seen.
	{
		ARoadTrip* T = Say.Open(17);
		if (!T) { Say(false, "trip opens for off-screen danger test"); return; }
		T->Meta.Decide = nullptr;
		FTripPerson Driver;
		Driver.Reset("fan", 17);
		// Drive a moment so camera settles behind the car.
		for (int32 i = 0; i < 90; ++i) { T->HealCar(T->CarMax()); while (T->IsPicking()) T->Choose(0); Driver.Drive(*T, 1.f / 60.f); Say.World->Step(1.f / 60.f); }
		const FVector At = T->Car()->GetActorLocation();
		const FVector Fwd = T->Car()->GetActorForwardVector();
		// A shockwave starting 18 m behind the car sits behind the camera (To.X < 0) so it is NOT in the picture,
		// yet reaches the car within 0.65 s (just like an Avalanche or off-screen boss wave from behind).
		const FVector Behind = At - Fwd * 1800.;
		FTripDanger BackWave;
		BackWave.Kind = FTripDanger::EKind::Front;
		BackWave.At = FVector2f(Behind.X, Behind.Y);
		BackWave.Radius = 2400.f;
		BackWave.Pace = 3600.f;
		BackWave.Born = T->Crowd()->Clock();
		BackWave.Lands = BackWave.Born + 0.05;
		BackWave.Ends = BackWave.Lands + 1.2;
		BackWave.Damage = 5.f;
		T->Enemies().Dangers.Add(BackWave);
		const int32 BeforeOff = Driver.Stats.OffscreenDangers;
		for (int32 i = 0; i < 6; ++i) { T->HealCar(T->CarMax()); while (T->IsPicking()) T->Choose(0); Driver.Drive(*T, 1.f / 60.f); Say.World->Step(1.f / 60.f); }
		Say(Driver.Stats.OffscreenDangers > BeforeOff, "danger behind the camera is counted as off-screen and not magically seen");
	}

	// 4. Forgets the special: charging the special to 100% does NOT fire it on the first frame.
	{
		ARoadTrip* T = Say.Open(23);
		if (!T) { Say(false, "trip opens for special forgetfulness test"); return; }
		T->Meta.Decide = nullptr;
		FTripPerson Driver;
		Driver.Reset("evening", 23);
		T->Meta.Special.Charge = 1.f;
		for (int32 i = 0; i < 180; ++i) { T->HealCar(T->CarMax()); while (T->IsPicking()) T->Choose(0); Driver.Drive(*T, 1.f / 60.f); Say.World->Step(1.f / 60.f); }
		Say(Driver.Stats.SpecialsUsed == 0 && Driver.Stats.SpecialReadySeconds > 2.f, "first-evening driver forgets a ready special for seconds");
	}

	// 5. Picks cards by what sounds fun (prefers fun/shiny cards on level-ups).
	{
		ARoadTrip* T = Say.Open(29);
		if (!T) { Say(false, "trip opens for fun card test"); return; }
		T->Meta.Decide = nullptr;
		FTripPerson Driver;
		Driver.Reset("evening", 29);
		for (int32 L = 0; L < 6; ++L)
		{
			T->GiveLevel();
			for (int32 i = 0; i < 60 && !T->Loot()->IsPicking(); ++i) { T->HealCar(T->CarMax()); Say.World->Step(1.f / 60.f); }
			for (int32 i = 0; i < 90 && T->Loot()->IsPicking(); ++i) { Driver.Drive(*T, 1.f / 60.f); Say.World->Step(1.f / 60.f); }
		}
		Say(Driver.Stats.CardsPicked >= 4 && Driver.Stats.FunCardsPicked >= 2, "evening driver picks cards that sound fun");
	}

	// 6. Determinism: same seed produces identical car position after 15 seconds.
	{
		auto RunPos = [&](int32 Seed)
		{
			ARoadTrip* T = Say.Open(Seed);
			T->Meta.Decide = nullptr;
			FTripPerson Driver;
			Driver.Reset("regular", Seed);
			for (int32 i = 0; i < 60 * 15; ++i) { T->HealCar(T->CarMax()); while (T->IsPicking()) T->Choose(0); Driver.Drive(*T, 1.f / 60.f); Say.World->Step(1.f / 60.f); }
			return T->Car()->GetActorLocation();
		};
		const FVector A = RunPos(41);
		const FVector B = RunPos(41);
		Say(FVector::Dist(A, B) < 1.0, "same seed drives deterministically for regular person driver");
	}
});
