// How the lands drive: every one has its own grip beside its roads, nobody gets slow on loose ground, roads feed the boost, and the river carries the car. play tripmore <repo> drive
#include "TripMore.h"
#include "BuggyPawn.h"
#include "EndlessLand.h"
#include "TripDrive.h"
#include "TripGround.h"

static FTripMore Drive("drive", [](FTripCheck& Say)
{
	ARoadTrip* T = Say.Open(5); if (!T) { Say(false, "a trip opens"); return; }
	TripSettings::Density = 0.f;
	for (int32 Zone = 0; Zone < T->Land->AllZones().Num(); ++Zone)
	{
		T->Visit(Zone); Say.Drive(T, .2f);
		const FEndlessLand& Land = *T->Land; const std::string Name = TCHAR_TO_UTF8(*Land.AllZones()[Zone].DisplayName);
		float Grip[2] = { 9.f, 9.f }, Fast[2] = { 0.f, 0.f };
		for (int32 On = 0; On < 2; ++On) for (int32 Try = 0; Try < 400; ++Try)
		{
			FVector2D P = FVector2D(Land.Start().GetLocation()) + FVector2D(4000. + Try * 90., 0.).GetRotated(Try * 137.5); float Yaw = 0.f;
			if (!Land.ToRoad(P, On ? 0. : 26., Yaw)) continue;
			const FLandMix Mix = Land.MixAt(P); if (Mix.Main != Zone || Mix.ShareOf(Zone) < .98f || (!On && FMath::Abs(Land.RoadLine(Mix, P.X / 100., P.Y / 100.)) < 15.) || Land.PoolShare(P, Mix, Land.Height(P)) > 0.f) continue;
			const FVector Where(P.X, P.Y, Land.Height(P) + 90.f); T->Ground->PrepareLanding(Where); T->Car()->PlaceAt(Where, FRotator(0., Yaw, 0.).Vector());
			Say.World->Step(1.f / 60.f); Say.World->Step(1.f / 60.f); Grip[On] = T->Car()->GetMapForces().Grip;
			for (int i = 0; i < 150; ++i) { ABuggyPawn& Car = *T->Car(); Car.bAutoDrive = true; Car.AutoInput = FBuggyInput(); Car.AutoInput.Throttle = 1.f; T->HealCar(T->CarMax()); if (T->IsPicking()) T->Choose(0); Say.World->Step(1.f / 60.f); Fast[On] = FMath::Max(Fast[On], float(Car.GetState().Velocity.Size2D()) * .01f); }
			break;
		}
		char B[300]; std::snprintf(B, sizeof B, "%s: grip %.2f beside a road and %.2f on it, %.0f and %.0f m/s after 2.5 s", Name.c_str(), Grip[0], Grip[1], Fast[0], Fast[1]);
		Say(Grip[0] >= .5f && Grip[1] >= Grip[0] - .01f && Grip[1] < 1.3f && Fast[1] > 9.f && Fast[0] > Fast[1] * .85f, B);
		if (Land.AllZones()[Zone].Channels <= 0.f) continue;
		float Most = 0.f; int32 Wet = 0;
		for (int32 Try = 0; Try < 4000; ++Try) { const FVector2D P = FVector2D(Land.Start().GetLocation()) + FVector2D(2000. + Try * 9., 0.).GetRotated(Try * 137.5); const FLandMix Mix = Land.MixAt(P); const float F = Land.River(P, Mix).Size(); Most = FMath::Max(Most, F); Wet += F > .5f; }
		std::snprintf(B, sizeof B, "%s: its river flows, at most %.2f of its speed, at %d of 4000 places", Name.c_str(), Most, Wet);
		Say(Most > .9f && Most < 1.01f && Wet > 40, B);
	}
	TripSettings::Density = 1.f;
});
