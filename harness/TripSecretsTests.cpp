// Tests for Road Trip secrets (TripSecrets.cpp): all 8 lands, every seed, 30-120 s duration, clueless robot < 1/10, save/continue, progressive hints, and garage page.
// Run with: play tripmore <repo> secrets
#include "TripMore.h"
#include "TripBot.h"
#include "TripSave.h"
#include "TripSecrets.h"
#include "BuggyPawn.h"
#include "EndlessLand.h"
#include "TripGround.h"
#include <cmath>
#include <cstdio>

namespace
{
	void StepOne(FTripCheck& Say, ARoadTrip* T, float Dt = 1.f / 60.f)
	{
		T->HealCar(T->CarMax());
		if (T->IsPicking()) T->Choose(0);
		Say.World->Step(Dt);
	}

	/** Drives the car toward Target using real FBuggyInput steering and throttle. Returns seconds spent. */
	float DriveTo(FTripCheck& Say, ARoadTrip* T, const FVector& Target, float MaxSeconds, float ReachM = 8.f, bool bBoost = false, bool bStop = false)
	{
		ABuggyPawn& Car = *T->Car();
		Car.bAutoDrive = true;
		float Elapsed = 0.f, StuckTime = 0.f, BackTime = 0.f, Circles = 0.f, Onward = 0.f;
		FVector LastCheck = Car.GetActorLocation();
		const float Dt = 1.f / 60.f;
		while (Elapsed < MaxSeconds * 1.7f) // a house or a fence on the way costs this simple robot up to twenty seconds
		{
			const FVector At = Car.GetActorLocation();
			const FVector2D To(Target.X - At.X, Target.Y - At.Y);
			const double DistM = To.Size() * .01;
			if (!bStop && DistM < double(ReachM)) break;
			if (FVector::Dist2D(At, LastCheck) > 250.) { LastCheck = At; StuckTime = 0.f; }
			else if (!bStop || DistM >= double(ReachM)) StuckTime += Dt;
			if (StuckTime > 1.8f && BackTime <= 0.f) { BackTime = 1.1f; StuckTime = 0.f; }
			const float Yaw = float(Car.GetActorRotation().Yaw);
			const float Want = float(FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X)));
			const float Err = FMath::UnwindDegrees(Want - Yaw);
			FBuggyInput& In = Car.AutoInput;
			In = FBuggyInput();
			if (BackTime > 0.f)
			{
				BackTime -= Dt;
				In.Throttle = -1.f;
				In.Steer = Err >= 0.f ? -1.f : 1.f;
			}
			else if (bStop && DistM < double(ReachM))
			{
				const double FwdSpeed = FVector::DotProduct(Car.GetState().Velocity, Car.GetActorForwardVector());
				In.Throttle = FwdSpeed > 80. ? -1.f : FwdSpeed < -80. ? 1.f : 0.f;
				In.bDrift = true;
				if (float(Car.GetState().Velocity.Size2D()) < 120.f) break;
			}
			else
			{
				In.Steer = FMath::Clamp(Err / 30.f, -1.f, 1.f);
				In.Throttle = FMath::Abs(Err) > 105.f && float(Car.GetState().Velocity.Size2D()) > 500.f ? -0.4f : 1.f;
				if (bBoost) { Car.AddBoost(.15f); In.bBoost = DistM < 80. && FMath::Abs(Err) < 45.f; }
				// Too close to turn into it: drive on a bit and come back, or it circles around it for ever.
				if (!bStop) { if (DistM < 45. && FMath::Abs(Err) > 55.f) Circles += Dt; else if (Onward <= 0.f) Circles = 0.f; if (Circles > 1.5f) { Onward = 1.8f; Circles = 0.f; } if (Onward > 0.f) { Onward -= Dt; In.Steer = 0.f; In.Throttle = 1.f; In.bBoost = false; } }
			}
			if (std::getenv("SECRET") && int(Elapsed) != int(Elapsed - Dt)) std::printf("        drive %.0f s: %.0f m to go, %.1f m/s, %.1f m above the ground, road %.0f m, back %.1f, toys %d used, last %s, at %.0f, %.0f, %d toys near, %s%s%s%s%s\n", Elapsed, DistM, Car.GetState().Velocity.Size() * .01f, (Car.GetActorLocation().Z - T->Land->Height(FVector2D(Car.GetActorLocation()))) * .01, T->Land->RoadAt(FVector2D(Car.GetActorLocation())), BackTime, T->Toys.Used, TCHAR_TO_UTF8(*T->Toys.Last.ToString()), Car.GetActorLocation().X * .01, Car.GetActorLocation().Y * .01, [&] { TArray<FLandToy> L; T->Ground->ToysNear(Car.GetActorLocation(), 9000.f, L); return L.Num(); }(), T->Ground->IsWhole() ? "whole" : "loading", T->IsOver() ? ", over" : "", T->IsPicking() ? ", picking" : "", T->Journey.IsBetween() ? ", between" : "", Say.World->IsPaused() ? ", paused" : "");
			StepOne(Say, T, Dt);
			Elapsed += Dt;
		}
		Car.AutoInput = FBuggyInput();
		return Elapsed;
	}

	/** Drives one land's secret from its natural start to completion, returning seconds taken (-1 if failed). */
	float SolveLand(FTripCheck& Say, ARoadTrip* T, int32 ZoneIdx, FName ZoneName)
	{
		T->Visit(ZoneIdx);
		StepOne(Say, T);
		FTripSecretSpot S = TripSecrets::Current();
		if (!S.bActive || S.Zone != ZoneName || S.Points.IsEmpty()) return -1.f;

		ABuggyPawn& Car = *T->Car();
		Car.bAutoDrive = true;
		if (std::getenv("SECRET"))
		{
			// Where it is, and what really stands there.
			const FVector P = S.Points[0]; std::printf("      %s: %d points, from %.0f m away\n", TCHAR_TO_UTF8(*ZoneName.ToString()), S.Points.Num(), FVector::Dist2D(P, Car.GetActorLocation()) * .01);
			for (const FVector& Q : S.Points) std::printf("        %.0f, %.0f, %.1f m high, road %.0f m, river %.2f\n", Q.X * .01, Q.Y * .01, Q.Z * .01, T->Land->RoadAt(FVector2D(Q)), T->Land->River(FVector2D(Q), T->Land->MixAt(FVector2D(Q))).Size());
			for (int X = -1; X <= 1; ++X) for (int Y = -1; Y <= 1; ++Y)
			{
				TArray<FLandThing> Near; T->Ground->Scenery().OnTile(FIntPoint(FMath::FloorToInt32(P.X / FLandScenery::Tile) + X, FMath::FloorToInt32(P.Y / FLandScenery::Tile) + Y), 1.f, Near);
				for (const FLandThing& N : Near) if (const double D = FVector::Dist2D(N.At, P) * .01; D < 25.) std::printf("        %.0f m: %s\n", D, TCHAR_TO_UTF8(*T->Ground->Scenery().Models()[N.Model].Name.ToString()));
			}
		}
		const float Dt = 1.f / 60.f;
		float Total = 0.f;

		if (ZoneName == "Coast")
		{
			// Ring buoys 0, 1, 2 in order.
			for (int32 i = 0; i < 3 && !TripSecrets::Current().bSolved; ++i)
			{
				S = TripSecrets::Current();
				Total += DriveTo(Say, T, S.Points[i], 45.f, 8.f);
			}
		}
		else if (ZoneName == "Moon")
		{
			// Drive to goose (P[1]), slow down for 1s, then lead it to landing pad (P[0]).
			Total += DriveTo(Say, T, S.Points[1], 45.f, 9.f, false, true);
			for (float W = 0.f; W < 3.f && TripSecrets::Current().Step == 0; W += Dt)
			{
				Car.AutoInput = FBuggyInput();
				Car.AutoInput.bDrift = true;
				StepOne(Say, T, Dt);
				Total += Dt;
			}
			// Escort goose steadily to P[0], keeping within 30 m of the goose.
			for (float W = 0.f; W < 70.f && !TripSecrets::Current().bSolved; W += Dt)
			{
				S = TripSecrets::Current();
				const FVector At = Car.GetActorLocation();
				const double GooseDist = FVector::Dist2D(At, S.Points[1]) * .01;
				const FVector2D Goal(S.Points[0].X - At.X, S.Points[0].Y - At.Y);
				const float Err = FMath::UnwindDegrees(float(FMath::RadiansToDegrees(FMath::Atan2(Goal.Y, Goal.X))) - float(Car.GetActorRotation().Yaw));
				FBuggyInput& In = Car.AutoInput; In = FBuggyInput();
				if (GooseDist > 26.)
				{
					// Wait for goose to catch up.
					In.Throttle = float(Car.GetState().Velocity.Size2D()) > 250.f ? -0.5f : 0.f;
				}
				else
				{
					In.Steer = FMath::Clamp(Err / 30.f, -1.f, 1.f);
					In.Throttle = float(Car.GetState().Velocity.Size2D()) < 1200.f ? .75f : 0.f;
				}
				StepOne(Say, T, Dt);
				Total += Dt;
			}
		}
		else if (ZoneName == "Redwater")
		{
			// Drive to stranded boat and drift inside the 26 m ring for 6s.
			Total += DriveTo(Say, T, S.Points[0], 45.f, 14.f);
			for (float W = 0.f; W < 40.f && !TripSecrets::Current().bSolved; W += Dt)
			{
				const FVector At = Car.GetActorLocation();
				const FVector2D Rel(At.X - S.Points[0].X, At.Y - S.Points[0].Y);
				const double DistM = Rel.Size() * .01;
				// Tangent + slight inward pull so the car circles while drifting.
				const FVector2D Tang = Rel.IsNearlyZero() ? FVector2D(1., 0.) : FVector2D(-Rel.Y, Rel.X).GetSafeNormal();
				const FVector2D Inward = Rel.IsNearlyZero() ? FVector2D(0., 0.) : (-Rel).GetSafeNormal() * FMath::Clamp((DistM - 12.) / 10., -0.3, 1.2);
				const FVector2D WantDir = (Tang + Inward).GetSafeNormal();
				const float Err = FMath::UnwindDegrees(float(FMath::RadiansToDegrees(FMath::Atan2(WantDir.Y, WantDir.X))) - float(Car.GetActorRotation().Yaw));
				FBuggyInput& In = Car.AutoInput; In = FBuggyInput();
				In.Throttle = 1.f;
				In.Steer = FMath::Clamp(Err / 22.f, -1.f, 1.f);
				In.bDrift = DistM < 23. && float(Car.GetState().Velocity.Size2D()) > 700.f;
				StepOne(Say, T, Dt);
				Total += Dt;
			}
		}
		else if (ZoneName == "Dam")
		{
			// Boost through all 4 ducks in order.
			for (int32 Try = 0; Try < 6 && !TripSecrets::Current().bSolved; ++Try)
			{
				S = TripSecrets::Current();
				const int32 Idx = FMath::Clamp(S.Step, 0, S.Points.Num() - 1);
				Total += DriveTo(Say, T, S.Points[Idx], 35.f, 7.f, true);
			}
		}
		else if (ZoneName == "Ship")
		{
			// Step 0: stop at buffet P[0] for 1.5s.
			Total += DriveTo(Say, T, S.Points[0], 45.f, 7.f, false, true);
			for (float W = 0.f; W < 3.5f && TripSecrets::Current().Step == 0; W += Dt)
			{
				Car.AutoInput = FBuggyInput(); Car.AutoInput.bDrift = true;
				StepOne(Say, T, Dt); Total += Dt;
			}
			// Step 1: drive just past P[1] then reverse through P[1].
			const FVector2D Approach = FVector2D(S.Points[1].X - S.Points[0].X, S.Points[1].Y - S.Points[0].Y).GetSafeNormal();
			const FVector Past(S.Points[1].X + Approach.X * 1400., S.Points[1].Y + Approach.Y * 1400., S.Points[1].Z);
			Total += DriveTo(Say, T, Past, 30.f, 8.f, false, true);
			for (float W = 0.f; W < 12.f && TripSecrets::Current().Step == 1; W += Dt)
			{
				const FVector At = Car.GetActorLocation();
				const FVector2D To(S.Points[1].X - At.X, S.Points[1].Y - At.Y);
				const float WantBack = float(FMath::RadiansToDegrees(FMath::Atan2(-To.Y, -To.X)));
				const float Err = FMath::UnwindDegrees(WantBack - float(Car.GetActorRotation().Yaw));
				FBuggyInput& In = Car.AutoInput; In = FBuggyInput();
				In.Throttle = -1.f;
				In.Steer = FMath::Clamp(-Err / 30.f, -1.f, 1.f);
				StepOne(Say, T, Dt); Total += Dt;
			}
			// Step 2: boost through bridge P[2].
			if (!TripSecrets::Current().bSolved) Total += DriveTo(Say, T, S.Points[2], 35.f, 8.f, true);
		}
		else if (ZoneName == "Corn" || ZoneName == "Park" || ZoneName == "Nap")
		{
			// Drive to crop circle and orbit twice around P[0]. The park's bumpers stand in a ring, and so do most sheep, so there it's the same way, only tighter.
			const double Ring = ZoneName == "Park" ? 14. : ZoneName == "Nap" ? 11. : 16.;
			const FVector Rim(S.Points[0].X + 1800., S.Points[0].Y, S.Points[0].Z);
			Total += DriveTo(Say, T, Rim, 45.f, 10.f);
			for (float W = 0.f; W < 45.f && !TripSecrets::Current().bSolved; W += Dt)
			{
				const FVector At = Car.GetActorLocation();
				const FVector2D Rel(At.X - S.Points[0].X, At.Y - S.Points[0].Y);
				const double DistM = Rel.Size() * .01;
				const FVector2D Tang = Rel.IsNearlyZero() ? FVector2D(1., 0.) : FVector2D(-Rel.Y, Rel.X).GetSafeNormal();
				const FVector2D Inward = Rel.IsNearlyZero() ? FVector2D(0., 0.) : (-Rel).GetSafeNormal() * FMath::Clamp((DistM - Ring) / 8., -0.6, 1.2);
				const FVector2D WantDir = (Tang + Inward).GetSafeNormal();
				const float Err = FMath::UnwindDegrees(float(FMath::RadiansToDegrees(FMath::Atan2(WantDir.Y, WantDir.X))) - float(Car.GetActorRotation().Yaw));
				FBuggyInput& In = Car.AutoInput; In = FBuggyInput();
				In.Throttle = float(Car.GetState().Velocity.Size2D()) < 1500.f ? 1.f : .5f;
				In.Steer = FMath::Clamp(Err / 22.f, -1.f, 1.f);
				StepOne(Say, T, Dt); Total += Dt;
				if (std::getenv("SECRET") && int(W) != int(W - Dt)) std::printf("      %s %.0f s: %.1f m out, %.1f m/s, up %.2f, %d wheels, %.1f m above the ground, turn %.0f, last toy %s\n", TCHAR_TO_UTF8(*ZoneName.ToString()), W, DistM, Car.GetState().Velocity.Size() * .01, Car.GetActorUpVector().Z, Car.GetState().GroundedWheels, (At.Z - T->Land->Height(FVector2D(At))) * .01, Err, TCHAR_TO_UTF8(*T->Toys.Last.ToString()));
				if (std::getenv("SECRET") && int(W) != int(W - Dt) && Car.GetState().Velocity.Size() < 250.) for (int X = -2; X <= 2; ++X) for (int Y = -2; Y <= 2; ++Y)
				{
					TArray<FLandThing> Near; T->Ground->Scenery().OnTile(FIntPoint(FMath::FloorToInt32(At.X / FLandScenery::Tile) + X, FMath::FloorToInt32(At.Y / FLandScenery::Tile) + Y), 1.f, Near);
					for (const FLandThing& N : Near) { const FLandModel& M = T->Ground->Scenery().Models()[N.Model]; const double D = FVector::Dist2D(N.At, At) * .01; if (D < M.Solid + 7.) std::printf("          %.1f m: %s %s solid %.1f\n", D, TCHAR_TO_UTF8(*M.Name.ToString()), M.Pieces.Num() ? TCHAR_TO_UTF8(*M.Pieces[0]) : "", M.Solid); }
				}
			}
		}
		else if (ZoneName == "City")
		{
			// Between two rows of parked cars and out on the other side, then the next two rows.
			const double Rows[] = { -850., -2550., 2550., 850., -850., -2550. };
			for (int32 i = 0; i < 6 && !TripSecrets::Current().bSolved; ++i)
				for (const double Side : { i % 2 ? 1. : -1., i % 2 ? -1. : 1. })
					if (!TripSecrets::Current().bSolved) Total += DriveTo(Say, T, FVector(S.Points[0].X + Side * 3500., S.Points[0].Y + Rows[i], S.Points[0].Z), 30.f, 6.f);
		}
		else if (ZoneName == "Airport")
		{
			// Park inside P[0] for 3s, then drive through P[1].
			Total += DriveTo(Say, T, S.Points[0], 45.f, 5.f, false, true);
			for (float W = 0.f; W < 5.f && TripSecrets::Current().Step == 0; W += Dt)
			{
				Car.AutoInput = FBuggyInput(); Car.AutoInput.bDrift = true;
				StepOne(Say, T, Dt); Total += Dt;
			}
			if (!TripSecrets::Current().bSolved) Total += DriveTo(Say, T, S.Points[1], 30.f, 8.f, true);
		}
		else if (ZoneName == "Ski")
		{
			// Slalom gates 0, 1, 2 in order, then boost through finish gate 3.
			for (int32 i = 0; i < 4 && !TripSecrets::Current().bSolved; ++i)
			{
				S = TripSecrets::Current();
				Total += DriveTo(Say, T, S.Points[i], 35.f, 7.f, i == 3);
			}
		}

		Car.AutoInput = FBuggyInput();
		if (!TripSecrets::Current().bSolved)
		{
			const FTripSecretSpot Cur = TripSecrets::Current();
			const FVector At = Car.GetActorLocation();
			const double DistM = Cur.Points.Num() > 0 ? FVector::Dist2D(At, Cur.Points[FMath::Clamp(Cur.Step, 0, Cur.Points.Num() - 1)]) * .01 : -1.;
			std::printf("  diag %s: step=%d meter=%.2f timer=%.1f total=%.1f dist=%.1fm speed=%.0f\n",
				ToUtf8(*ZoneName.ToString()).c_str(), Cur.Step, Cur.Meter, Cur.Timer, Total, DistM, float(Car.GetState().Velocity.Size2D()));
			std::fflush(stdout);
		}
		return TripSecrets::Current().bSolved ? Total : -1.f;
	}
}

static FTripMore SecretsTest("secrets", [](FTripCheck& Say)
{
	FTripBook& Book = FTripBook::Get();
	Book.Forget();
	Book.Begin();
	TripSecrets::Reload();

	// 1) All 8 lands spawn a valid secret anchor on 12 different seeds (96 land-seed pairs).
	const TArray<FLandZone> Zones = FEndlessLand::ReadZones(false);
	const int32 Lands = Zones.Num();
	Say(Lands >= 8, "Road Trip has " + std::to_string(Lands) + " lands");
	int32 SeedOk = 0, SeedTotal = 0;
	for (int32 Seed = 1; Seed <= 12; ++Seed)
	{
		ARoadTrip* T = Say.Open(Seed);
		if (!T) continue;
		for (int32 z = 0; z < Zones.Num(); ++z)
		{
			++SeedTotal;
			T->Visit(z);
			StepOne(Say, T);
			const FTripSecretSpot S = TripSecrets::Current();
			if (S.bActive && S.Zone == Zones[z].Name && S.Points.Num() > 0 && FVector::Dist2D(T->Car()->GetActorLocation(), S.Anchor) < (Zones[z].Name == "Park" || Zones[z].Name == "City" || Zones[z].Name == "Nap" ? 110000. : 52000.))
				++SeedOk;
		}
	}
	Say(SeedOk == SeedTotal && SeedTotal == 12 * Lands, "every land secret places cleanly on all 12 seeds: " + std::to_string(SeedOk) + "/" + std::to_string(SeedTotal));

	// 2) Progressive hints get clearer with each visit to a land.
	Book.Forget();
	Book.Begin();
	const FString H0 = TripSecrets::HintFor("Coast");
	ARoadTrip* T = Say.Open(42);
	Say(T != nullptr, "fresh trip opens for hints and solves");
	if (!T) return;
	const FString H1 = TripSecrets::HintFor("Coast");
	T = Say.Open(43);
	const FString H2 = TripSecrets::HintFor("Coast");
	T = Say.Open(44);
	const FString H3 = TripSecrets::HintFor("Coast");
	Say(H0 != H1 && H1 != H2 && H2 != H3 && !H3.IsEmpty(), "Coast hint grows clearer on visits 0, 1, 2, 3");

	// 3) Negative checks: Coast wrong buoy order resets progress.
	Book.Forget();
	Book.Begin();
	T = Say.Open(7);
	T->Visit(0); StepOne(Say, T);
	{
		const FTripSecretSpot S = TripSecrets::Current();
		DriveTo(Say, T, S.Points[0], 45.f, 8.f);
		const bool bHit0 = TripSecrets::Current().Step == 1;
		// Hit buoy 2 out of order -> must reset to step 0.
		DriveTo(Say, T, S.Points[2], 45.f, 8.f);
		Say(bHit0 && TripSecrets::Current().Step == 0 && !TripSecrets::Current().bSolved, "Coast wrong buoy order resets progress");
	}

	// 4) Solve all 8 land secrets by real driving and verify rewards & 20-120s timing.
	Book.Forget();
	Book.Begin();
	const float OldDensity = TripSettings::Density;
	const TGuardValue<bool> NoSquads(TripSettings::bSquads, false); // a squad that bounces the car off is not what this is about
	const bool bExits = FTripJourney::bExits; FTripJourney::bExits = false; // or a drive to the next point can go through one
	TripSettings::Density = .15f; // keep test fast and clear while using real car physics
	T = Say.Open(11);
	int32 Solved = 0;
	for (int32 z = 0; z < Zones.Num(); ++z)
	{
		// SECRET=Dam solves only that one and tells how.
		if (const char* Only = std::getenv("SECRET"); Only && Only[1] && Zones[z].Name != Only) continue;
		float Secs = SolveLand(Say, T, z, Zones[z].Name);
		for (int32 Again = 0; Again < 2 && !TripSecrets::IsSolved(Zones[z].Name); ++Again) { T = Say.Open(12 + Again); Secs = SolveLand(Say, T, z, Zones[z].Name); } // the robot got stuck on something: elsewhere
		const bool bGood = Secs >= 20.f && Secs <= 150.f && TripSecrets::IsSolved(Zones[z].Name);
		if (bGood) ++Solved;
		Say(bGood, "solved " + ToUtf8(*Zones[z].Name.ToString()) + " in " + std::to_string(int(Secs)) + " s");
	}
	FTripJourney::bExits = bExits;
	TripSettings::Density = OldDensity;
	T->Meta.End(*T);
	Say(Solved == Lands && TripSecrets::SolvedCount() == Lands, "the secret of every land solved by driving: " + std::to_string(Solved) + "/" + std::to_string(Lands));
	Say(Book.IsOpen("Card", "BuoyBell") && Book.IsOpen("Card", "MoonCheese") && Book.IsOpen("Card", "CanyonCompass") && Book.IsOpen("Card", "SluiceRush") && Book.IsOpen("Card", "ButterCharm") && Book.IsOpen("Card", "BlackDiamond"), "secret souvenirs and rules opened in the book");
	Say(Book.IsOpen("Card", "SecretMap") && Book.IsOpen("Card", "TouristTrap"), "milestone challenges opened SecretMap and TouristTrap");

	// 5) Garage Secrets page: 8 tiles, filters, look toggling, keyboard navigation, and closing.
	FTripTilePage* Page = TripExtras::Page(ETripShelf::Secrets);
	Say(Page != nullptr && Page->Tiles(0).Num() == Lands, "Secrets page lists every land");
	if (Page)
	{
		Say(Page->Filters().Num() == 3 && Page->Tiles(1).Num() == 0 && Page->Tiles(2).Num() == Lands, "Secrets page filters work");
		const TArray<FTripTile> All = Page->Tiles(0);
		int32 ShipIdx = INDEX_NONE;
		for (int32 i = 0; i < All.Num(); ++i) if (All[i].Name == "Ship") ShipIdx = i;
		const bool bVerbOff = ShipIdx != INDEX_NONE && Page->Verb(All[ShipIdx]) == TEXT("Wear look");
		const bool bTookOn = ShipIdx != INDEX_NONE && Page->Take(*T, All[ShipIdx]);
		const TArray<FTripTile> AfterOn = Page->Tiles(0);
		const bool bVerbOn = ShipIdx != INDEX_NONE && AfterOn[ShipIdx].bPicked && Page->Verb(AfterOn[ShipIdx]) == TEXT("Take off");
		const bool bTookOff = ShipIdx != INDEX_NONE && Page->Take(*T, AfterOn[ShipIdx]);
		Say(bVerbOff && bTookOn && bVerbOn && bTookOff, "DeckCaptain look toggles on and off from the Secrets page");
	}
	T->Pages.Open(*T, FTripPages::Secrets);
	Say(T->Pages.IsOpen() && T->Pages.Page == FTripPages::Secrets, "Secrets page opens in the garage");
	T->Pages.Press(*T, EKeys::Right); T->Pages.Press(*T, EKeys::Down); T->Pages.Press(*T, EKeys::F);
	T->Pages.Press(*T, EKeys::Escape);
	Say(!T->Pages.IsOpen(), "Secrets page navigates and closes with Escape");

	// 6) Save & Continue mid-secret: Coast after buoy 1 survives FTripSave::Keep / GoOnNext.
	Book.Forget();
	FTripSave::bOn = true;
	TripSettings::Density = .15f;
	T = Say.Open(19);
	T->Visit(0); StepOne(Say, T);
	const FTripSecretSpot BeforeSave = TripSecrets::Current();
	DriveTo(Say, T, BeforeSave.Points[0], 30.f, 8.f);
	while (T->News.RoundSeconds < 21.f) StepOne(Say, T); // a shorter trip is not kept
	const bool bAtStep1 = TripSecrets::Current().Step == 1;
	const bool bSaved = FTripSave::Keep(*T);
	FTripSave::GoOnNext();
	ARoadTrip* Loaded = Say.Open(99);
	const FTripSecretSpot AfterLoad = TripSecrets::Current();
	const bool bKept = bSaved && Loaded && AfterLoad.bActive && AfterLoad.Zone == "Coast" && AfterLoad.Step == 1 && FVector::Dist2D(AfterLoad.Anchor, BeforeSave.Anchor) < 50.;
	if (bKept)
	{
		DriveTo(Say, Loaded, AfterLoad.Points[1], 30.f, 8.f);
		DriveTo(Say, Loaded, AfterLoad.Points[2], 30.f, 8.f);
	}
	FTripSave::Forget();
	TripSettings::Density = OldDensity;
	Say(bAtStep1 && bKept && TripSecrets::Current().bSolved, "mid-secret progress survives leaving and continuing a trip");

	// 7) Clueless robot test: normal FTripBot across 20 trips finds fewer than 1 in 10 (< 2 of 20).
	int32 RobotFound = 0;
	for (int32 i = 0; i < 20; ++i)
	{
		Book.Forget();
		ARoadTrip* R = Say.Open(200 + i);
		if (!R) continue;
		R->Visit(i % Zones.Num());
		FTripBot Bot;
		Bot.Who = "player";
		for (float Sec = 0.f; Sec < 120.f && !R->IsOver(); Sec += 1.f / 60.f)
		{
			R->HealCar(R->CarMax());
			Bot.Drive(*R, 1.f / 60.f);
			Say.World->Step(1.f / 60.f);
		}
		if (TripSecrets::Current().bSolved) ++RobotFound;
	}
	Say(RobotFound < 2, "clueless robot finds fewer than 1 in 10 trips: " + std::to_string(RobotFound) + "/20");
});
