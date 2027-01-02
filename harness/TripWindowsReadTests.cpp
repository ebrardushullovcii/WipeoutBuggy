// Regression tests for Road Trip statics that survive leaving a trip (job 4-10: Windows and Shipping, by reading).
// Run with: play tripmore <repo> winread
#include "TripMore.h"
#include "BuggyPawn.h"
#include "EndlessLand.h"
#include "TripDares.h"
#include "TripLadders.h"
#include "TripSecrets.h"

namespace
{
	int32 ZoneIndexOf(const ARoadTrip& Trip, FName ZoneName)
	{
		const auto& Zones = Trip.Land->AllZones();
		for (int32 i = 0; i < Zones.Num(); ++i) if (Zones[i].Name == ZoneName) return i;
		return INDEX_NONE;
	}
}

static FTripMore WinRead("winread", [](FTripCheck& Say)
{
	FTripBook& Book = FTripBook::Get();
	Book.Forget();

	// 1. TripSecrets::ToysWere must reset between trips so the first toy hit in a new trip is not swallowed.
	{
		ARoadTrip* T1 = Say.Open(7);
		const int32 Park = ZoneIndexOf(*T1, "Park");
		if (Park != INDEX_NONE)
		{
			T1->Visit(Park);
			Say.Drive(T1, .05f);
			T1->Toys.Used = 6;
			Say.World->Step(1.f / 60.f);
			T1->Meta.Leave();

			ARoadTrip* T2 = Say.Open(8);
			T2->Visit(Park);
			T2->Toys.Used = 1;
			Say.World->Step(1.f / 60.f); // SetupForCurrentLand runs here, then Toys case sees Used=1 vs stale ToysWere=6
			const FTripSecretSpot Spot = TripSecrets::Current();
			if (Spot.bActive && Spot.Points.Num())
			{
				// Re-test cleanly from a fresh Visit(Park) with car already at Points[0] on the first step:
				T2->Meta.Leave();
				T1 = Say.Open(7);
				T1->Visit(Park);
				Say.Drive(T1, .05f);
				T1->Toys.Used = 6;
				Say.World->Step(1.f / 60.f);
				T1->Meta.Leave();

				T2 = Say.Open(8);
				T2->Car()->PlaceAt(Spot.Points[0] + FVector(0., 0., 40.), FVector::ForwardVector);
				T2->Visit(Park);
				for (int32 i = 1; i <= 6 && !TripSecrets::Current().bSolved; ++i)
				{
					T2->Toys.Used = i;
					Say.World->Step(1.f / 60.f);
				}
			}
			Say(TripSecrets::Current().bSolved, "TripSecrets resets ToysWere between trips (6 bumper hits solve ParkPinball)");
			T2->Meta.Leave();
		}
	}

	// 2. TripDares must clear active dare state and rules on Leave().
	{
		TripDares::Want("BumperCars");
		ARoadTrip* T = Say.Open(11);
		Say.Drive(T, .1f);
		TripDares::FOver Before;
		const bool bWasDare = TripDares::Is(Before) && TripDares::Running() == "BumperCars" && TripDares::HasRule("Unarmed");
		TripDares::Want(NAME_None);
		T->Meta.Leave();
		TripDares::FOver After;
		Say(bWasDare && !TripDares::Is(After) && TripDares::Running().IsNone() && !TripDares::HasRule("Unarmed") && TripDares::Packed() == 0.f,
			"TripDares clears active dare, rules and luggage pay on Leave()");
	}

	// 3. TripDriverRanks::Leave() must clear Used so Seconds() does not survive leaving a trip.
	{
		Book.Forget();
		Book.OpenAll();
		const FName Driver = "NanaNitro";
		Book.Pick("Driver", Driver);
		Book.SetNote(FName(*(TEXT("Rank.Miles.") + Driver.ToString())), 5000.f);
		Book.SetNote(FName(*(TEXT("Rank.Special.") + Driver.ToString())), 1.f);
		ARoadTrip* T = Say.Open(12);
		Say.Drive(T, .1f);
		T->Meta.Special.Charge = 1.f;
		T->Meta.Special.Press(*T, T->Meta);
		const int32 During = TripDriverRanks::Seconds();
		T->Meta.Leave();
		Say(During >= 1 && TripDriverRanks::Seconds() == 0, "TripDriverRanks clears second-special count on Leave()");
	}

	// 4. FTripBook::Forget() must clear Loan as well as saved progress.
	{
		TripDares::Want("BumperCars");
		const bool bHadLoan = !Book.Loan.Dare.IsNone();
		Book.Forget();
		Say(bHadLoan && Book.Loan.Dare.IsNone(), "FTripBook::Forget() clears pending dare Loan");
	}
});
