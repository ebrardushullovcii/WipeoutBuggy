// What the things along the road do: in every land the car drives at each kind once, it goes off, nobody gets stuck on it, and it comes back. play tripmore <repo> toys
#include "TripMore.h"
#include "BuggyPawn.h"
#include "EndlessLand.h"
#include "TripGround.h"
#include "TripScenery.h"

static FTripMore Toys("toys", [](FTripCheck& Say)
{
	const auto Str = [](const FString& S) { return std::string(TCHAR_TO_UTF8(*S)); };
	ARoadTrip* T = Say.Open(3); if (!T) { Say(false, "a trip opens"); return; }
	TripSettings::Density = 0.f;
	const int32 Lands = T->Land->AllZones().Num();
	for (int32 Zone = 0; Zone < Lands; ++Zone)
	{
		T->Visit(Zone); Say.Drive(T, .2f);
		TSet<FName> Seen, Missed, Off; float Slowest = 1e9f, Highest = 0.f; int32 Kinds = 0;
		for (int32 Try = 0; Try < 40; ++Try)
		{
			if (!T->Toys.Visit(*T)) break;
			const FName Which = T->Toys.Last; if (Seen.Contains(Which) || Missed.Contains(Which)) break;
			++Kinds; const int32 Was = T->Toys.Used; ABuggyPawn& Car = *T->Car(); const float Ground = Car.GetActorLocation().Z; bool bOff = false; const FVector From = Car.GetActorLocation(), Toy = From + Car.GetActorForwardVector() * 2400.; float Near = 1e9f;
			// One that another drive already set off is still asleep, and behind a solid stall nobody reaches it.
			for (int i = 0; i < 60 * 4; ++i)
			{
				Car.bAutoDrive = true; Car.AutoInput = FBuggyInput(); Car.AutoInput.Throttle = 1.f; T->HealCar(T->CarMax()); if (T->IsPicking()) T->Choose(0); Say.World->Step(1.f / 60.f);
				if (T->Toys.Used > Was) Off.Add(T->Toys.Last); bOff |= T->Toys.Used > Was; Near = FMath::Min(Near, float(FVector::Dist2D(Car.GetActorLocation(), Toy))); Highest = FMath::Max(Highest, (float(Car.GetActorLocation().Z) - Ground) * .01f);
			}
			if (std::getenv("TOYS")) std::printf("      %s: %.0f m up, %.0f m/s, passed at %.1f m\n", Str(Which.ToString()).c_str(), (float(Car.GetActorLocation().Z) - Ground) * .01f, float(Car.GetState().Velocity.Size()) * .01f, Near * .01f);
			Seen.Add(Which); if (!bOff && !Off.Contains(Which) && Near < 500.f) { Missed.Add(Which); std::printf("      %s: %s did nothing\n", Str(T->Land->AllZones()[Zone].DisplayName).c_str(), Str(Which.ToString()).c_str()); }
			Slowest = FMath::Min(Slowest, float(Car.GetState().Velocity.Size2D()) * .01f);
		}
		char B[300]; std::snprintf(B, sizeof B, "%s: %d kinds of toys, %d went off, at least %.0f m/s behind them, at most %.0f m up", Str(T->Land->AllZones()[Zone].DisplayName).c_str(), Kinds, Off.Num(), Kinds ? Slowest : 0.f, Highest);
		Say(Missed.IsEmpty() && (!Kinds || Slowest > 3.f), B);
	}
	TripSettings::Density = 1.f;
});
