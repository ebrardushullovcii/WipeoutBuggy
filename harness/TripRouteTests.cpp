// The routes, the two exits after every boss, the picture in between and the jobs on the road. Part of: play tripkeys <repo>
#include "Stage.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "EndlessLand.h"
#include "LootField.h"
#include "RoadTrip.h"
#include "TripBook.h"
#include "TripSettings.h"
#include <cstdio>

int TestTripRoutes()
{
	int Failed = 0;
	const auto Say = [&](bool bGood, const std::string& What) { Failed += !bGood; std::printf("%s  %s\n", bGood ? "ok  " : "FAIL", What.c_str()); std::fflush(stdout); };
	const bool bLocks = TripSettings::bChallenges; TripSettings::bChallenges = false;
	const auto Go = [](ARoadTrip& T, UWorld* W, float S) { for (; S > 0.f; S -= 1.f / 60.f) { T.HealCar(T.CarMax()); if (T.IsPicking()) T.Choose(0); W->Step(1.f / 60.f); } };
	const float Density = TripSettings::Density; TripSettings::Density = .1f;
	for (const FTripRoute& Want : TripRoutes::All())
	{
		const std::string Name = ToUtf8(*Want.Title);
		if (!FTripBook::Get().Pick("Route", Want.Name)) { Say(false, Name + " can be picked"); continue; }
		UWorld* W = FStage::Open(TEXT("-TripSeed=3"), 3); ARoadTrip* T = ARoadTrip::In(W); if (!T) return 1;
		T->Meta.Decide = [](const TArray<FTripCard>&) { return 0; };
		const TArray<FLandZone> Z = T->Land->AllZones(); FTripJourney& J = T->Journey; bool bRight = Z[T->Land->MainLand()].Name == Want.Start; std::string Way = ToUtf8(*Want.Start.ToString());
		if (!Want.Rule.IsNone() && Want.Rule != "None") bRight &= T->Meta.Rule(Want.Rule);
		for (int32 Boss = 1; Boss < TripSettings::BossGoal && bRight; ++Boss)
		{
			T->BossCount = Boss; Go(*T, W, 1.f); J.Open(*T);
			if (J.Exits.Num() != 2) { bRight = false; break; }
			const bool bLast = Boss == TripSettings::BossGoal - 1;
			for (const FTripExit& X : J.Exits) bRight &= bLast ? Z[X.Zone].Name == Want.End : Want.Lands.IsEmpty() || Want.Lands.Contains(Z[X.Zone].Name);
			if (!bLast && Want.Lands.Num() > 2) bRight &= J.Exits[0].Zone != J.Exits[1].Zone; bRight &= bLast || J.Exits[0].Perk != J.Exits[1].Perk;
			const int32 To = J.Exits[Boss % 2].Zone; J.Take(*T, Boss % 2); bRight &= J.IsBetween();
			for (int i = 0; i < 900 && J.IsBetween(); ++i) W->Step(1.f / 60.f);
			bRight &= !J.IsBetween() && T->Land->MainLand() == To && J.Lands.Last() == To && J.Stretch() == Boss; Way += " " + ToUtf8(*Z[To].Name.ToString());
		}
		Say(bRight, Name + ": " + Way);
	}
	{
		UWorld* W = FStage::Open(TEXT("-TripSeed=4"), 4); ARoadTrip* T = ARoadTrip::In(W); if (!T) return 1; T->Meta.Decide = [](const TArray<FTripCard>&) { return 0; }; Go(*T, W, 1.f);
		for (const FTripJobInfo& I : FTripJobs::All())
		{
			const std::string Name = ToUtf8(*I.Title); FTripJobs& Jobs = T->Jobs; const int32 Done = Jobs.Done, Lost = Jobs.Failed; Go(*T, W, .5f);
			Jobs.Offer(*T, I.Name); bool bGood = Jobs.IsOffered() && Jobs.Info() && Jobs.Info()->Name == I.Name && Jobs.Places.Num() == 1;
			const FVector At = Jobs.Places.Num() ? Jobs.Places[0] : FVector::ZeroVector; T->Car()->PlaceAt(At + FVector(0, 0, 120), FVector(1, 0, 0)); Go(*T, W, .3f); bGood &= Jobs.IsRunning() && Jobs.Left > 0.f && Jobs.Progress().IsEmpty() == (I.Kind == ETripTask::Deliver || I.Kind == ETripTask::Clean);
			Jobs.Finish(*T, true); bGood &= !Jobs.IsRunning() && Jobs.Done == Done + 1; Go(*T, W, .5f);
			Jobs.Offer(*T, I.Name); Jobs.Start(*T); T->BossId = 0; Jobs.Left = .01f; Go(*T, W, .5f); bGood &= !Jobs.IsRunning() && (I.Kind == ETripTask::Clean ? Jobs.Done == Done + 2 : Jobs.Failed == Lost + 1); // staying clean until the end is the job
			Say(bGood, "a job: " + Name);
		}
	}
	TripSettings::Density = Density; TripSettings::bChallenges = bLocks; FTripBook::Get().Forget();
	return Failed;
}
