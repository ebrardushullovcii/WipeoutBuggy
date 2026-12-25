// -MenuTest=cartricks: the trick of every car that has no trick test of its own. Each on the coast with a crowd around it, started the way the player's key does it,
// with a picture as it starts, in the middle and at the end. It checks that the trick starts and ends, what it did, and that the car stands on its wheels and drives on.
// Crowd surfing and the belly flop are in -MenuTest=tricks, the five home cars in -MenuTest=homecars and the two trucks in -MenuTest=trucks.
#include "MenuTest.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "CarTrick.h"
#include "Crowd.h"
#include "Engine/World.h"
#include "InputCoreTypes.h"
#include "Loadout.h"
#include "MenuScreens.h"
#include "NewCars.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "RoadMap.h"
#include "RoundController.h"
#include "RoundGame.h"

namespace TrickTest
{
	/** What one car's trick needs around it, and where it is looked at from. Metres, unless the name says cm. */
	struct FTrickScene
	{
		FName Car;
		const TCHAR* Title;
		/** Who is in the way: how many, this many in a row, the first row this far ahead, the rows this far apart, neighbours and the whole crowd this many cm to the side. */
		FName Enemy;
		int32 People, InRow;
		float Ahead, Apart, WideCm, BesideCm;
		/** How fast it drives when the button is pressed, and how long before that. */
		float Speed, RunUp;
		/** The three pictures, as shares of the trick's time. */
		float Shots[3];
		/** The camera: ahead of the car, beside it and above the road, and how far ahead of the car it looks. It stays where the trick began for a car that leaves that place. */
		FVector Eye;
		float LookAhead;
		bool bStays;
		/** How many of the crowd the trick has to hit. None for a trick that hits nobody. */
		int32 Least;
	};

	const FTrickScene TrickScenes[] = {
		// From the side, so the rear wheel and the road under it are in the picture. Its crowd stands well beside the road, on the far side and from behind the start on,
		// because the weapons need somebody to fire at all the way, and what they do there shouldn't hide the motorcycle.
		{ "Motorcycle", TEXT("Wheelie"), "Surfer", 60, 2, -12.f, 4.f, 110.f, 650.f, 10.f, 2.7f, { .12f, .5f, .65f }, FVector(1., 6., 1.1), 0.f, false, 0 },
		// These two drive into their crowd, so they are looked at from beside the road and from above the heads.
		{ "Lawnmower", TEXT("Fresh cut"), "SmallSurfer", 30, 5, 9.f, 1.4f, 80.f, 0.f, 6.f, .8f, { .12f, .5f, .92f }, FVector(2.5, 8., 4.5), 1.5f, false, 8 },
		{ "BumperCar", TEXT("Ding ding"), "Surfer", 30, 5, 8.f, 1.6f, 95.f, 0.f, 7.f, .8f, { .12f, .5f, .92f }, FVector(2.5, 8., 4.5), 1.5f, false, 8 },
		// It stops, turns and is gone within a second and a half, so the camera stays with the crowd.
		{ "Dragster", TEXT("Parasol brake"), "Surfer", 30, 5, 9.f, 1.4f, 95.f, 0.f, 14.f, .8f, { .1f, .33f, .9f }, FVector(5., 9., 3.5), 0.f, true, 8 },
		// The carpet is 25 m long, and the people have to fit on its 3 m.
		{ "StretchLimo", TEXT("Red carpet"), "Surfer", 30, 5, 8.f, 1.6f, 65.f, 0.f, 0.f, .8f, { .1f, .5f, .9f }, FVector(5., 18., 8.), 5.f, true, 8 },
		// The last one, because its flight counts as a jump, and the sign for that would still be in the next car's pictures. From far enough to see it and the people under it.
		{ "SwanBoat", TEXT("Ugly takeoff"), "Surfer", 30, 5, 12.f, 1.6f, 95.f, 0.f, 9.f, .8f, { .12f, .5f, .92f }, FVector(3., 12., 4.), 2.f, false, 8 } };

	/** What the test remembers from one stop to the next. */
	struct FTrickSeen
	{
		const FTrickScene* Scene = nullptr;
		/** Where the car is on the road, in metres along it, and the side the camera is on. */
		float Along = 0.f, Side = 1.f;
		/** The way it faced and where it was when the button was pressed. */
		FVector2f Went = FVector2f(1.f, 0.f);
		FVector Stays = FVector::ZeroVector;
		bool bSteer = false, bStaysNow = false, bWasOn = false;
		/** In the game's seconds: when the car was put on the road, when the trick ended, and since when shots are counted. */
		double Mark = 0, OffAt = -1, CountFrom = -1;
		int32 Used = 0, Refused = 0, Kills = 0, ShotsWere = 0;
		TSet<int32> Hit;
		/** While the trick ran: km/h, and metres above where it stood. */
		float Fastest = 0.f, Slowest = 0.f, Highest = 0.f, StoodAt = 0.f;
		/** For a car that flies: once it was a metre up, how low it came again, and whether a wheel touched the road before the trick was over. */
		float Lowest = 0.f;
		bool bUp = false, bTouched = false;
		/** Shots a second and the weapons' extra fire rate without the wheelie, and shots a second with it. */
		float PlainRate = 0.f, PlainCharge = 0.f, UpRate = 0.f;
	};

	static FVector2f FlatPart(const FVector& V) { return FVector2f(float(V.X), float(V.Y)); }
	static float HeadingOf(const FVector2f& D) { return FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)); }
}

void AMenuTest::FillTricks()
{
	using namespace TrickTest;
	const TSharedRef<FTrickSeen> Seen = MakeShared<FTrickSeen>();
	const auto Clock = [this] { return GetWorld()->GetTimeSeconds(); };
	const auto Wheels = [this] { return Round->Car()->GetState().GroundedWheels; };
	const auto Speed = [this] { return Round->Car()->GetState().ForwardSpeed / 100.f; };
	/** How much of the trick is over, from 0 to 1. */
	const auto Done = [this] { return Round->Trick.IsOn() ? 1.f - Round->Trick.Charge() : 0.f; };
	const auto Shots = [this] { int32 All = 0; for (const TPair<FName, int32>& S : Round->Arms()->Shots) All += S.Value; return All; };
	const auto Arm = [this](TArray<FName> All) { FLoadout& L = Round->Arms()->Load; L.Clear(); for (const FName W : All) L.Give(W, 5); Round->Arms()->Refresh(); };
	const auto OnWheels = [this] { const ABuggyPawn* Car = Round->Car(); return Car->GetState().GroundedWheels > 2 && Car->GetActorUpVector().Z > .9 && !Car->IsStunting(); };
	// A step may take as long as it likes on a busy computer: every one of them waits for the game's own clock or for the trick, never for this time.
	const auto Add = [this](FString N, bool bPicture, TFunction<void()> Do, TFunction<bool()> When, TFunction<bool()> Check) { Stops.Add({ MoveTemp(N), 40.f, MoveTemp(Do), MoveTemp(Check), bPicture, false, MoveTemp(When) }); };

	// The car on the first road, facing the people who come down it.
	const auto Place = [this, Seen](float Fast, float Gas)
	{
		const FRoad& R = Round->Map().Roads[0];
		const float From = R.Length() * .55f;
		const FVector2f P = R.At(From), F = -R.Forward(From), Right(-F.Y, F.X);
		ABuggyPawn* Car = Round->Car();
		Car->PlaceAt(FVector(P.X, P.Y, Round->Crowd()->Ground(P, 3000.f) + 90.f), FVector(F.X, F.Y, 0), Fast);
		Car->bAutoDrive = true; Car->AutoInput = FBuggyInput(); Car->AutoInput.Throttle = Gas;
		Seen->Along = From; Seen->bSteer = true; Seen->bStaysNow = false;
		// The camera stands on the side where nobody is.
		Seen->Side = FVector2f::DotProduct(R.At(From, 100.f) - P, Right) > 0.f ? -1.f : 1.f;
		Seen->Mark = GetWorld()->GetTimeSeconds();
	};
	// The crowd ahead of where the car is now. Held, they stand where they are and can take a lot.
	const auto People = [this, Seen](const FTrickScene& S, bool bHeld)
	{
		ACrowd* C = Round->Crowd();
		C->Clear();
		for (int32 i = 0; i < S.People; ++i)
		{
			FSurfer& One = C->Spawn(S.Enemy, 0, FMath::Max(Seen->Along - S.Ahead - (i / S.InRow) * S.Apart, 1.f), S.BesideCm + (i % S.InRow - (S.InRow - 1) * .5f) * S.WideCm, bHeld ? 5000.f : 1.f, 0.f);
			if (bHeld) C->Stop(One, 60.f, false, INDEX_NONE, true);
		}
	};
	const auto Pressed = [this, Seen](const FTrickScene& S)
	{
		const ABuggyPawn* Car = Round->Car();
		const FVector At = Car->GetActorLocation();
		Seen->Used = Round->Trick.Used; Seen->Refused = Round->Trick.Refused; Seen->Kills = Round->News.Kills;
		Seen->Hit.Reset(); Seen->OffAt = -1.; Seen->bWasOn = false;
		Seen->Fastest = Seen->Highest = 0.f; Seen->Slowest = Seen->Lowest = 1000.f; Seen->bUp = Seen->bTouched = false;
		Seen->StoodAt = float(At.Z) - Round->Crowd()->Ground(FlatPart(At), float(At.Z));
		Seen->Went = FlatPart(Car->GetActorForwardVector()).GetSafeNormal(); Seen->Stays = At; Seen->bStaysNow = S.bStays;
		Press(EKeys::F);
	};

	// In every picture: the car follows the road, the camera follows the car, and what the trick does is written down.
	Always = [this, Seen]
	{
		ABuggyPawn* Car = Round->Car();
		ACrowd* C = Round->Crowd();
		if (!Seen->Scene || !Car || !C || !Player.IsValid() || !Round->Map().Roads.Num()) return;
		const FTrickScene& S = *Seen->Scene;
		const FRoad& R = Round->Map().Roads[0];
		const FVector P = Car->GetActorLocation();
		const FVector2f Here = FlatPart(P), Nose = FlatPart(Car->GetActorForwardVector()).GetSafeNormal();
		Seen->Along = R.Closest(Here, Seen->Along);
		if (Seen->bSteer)
		{
			// Whichever way it drives: the dragster leaves the way it came.
			const float Dir = FVector2f::DotProduct(Nose, R.Forward(Seen->Along)) >= 0.f ? 1.f : -1.f;
			const float Turn = FMath::FindDeltaAngleDegrees(HeadingOf(Nose), HeadingOf(R.At(FMath::Clamp(Seen->Along + Dir * 14.f, 0.f, R.Length())) - Here));
			Car->bAutoDrive = true; Car->AutoInput.Steer = FMath::Clamp(Turn / 25.f, -1.f, 1.f);
		}

		const FCarTrick& T = Round->Trick;
		const float Floor = C->Ground(Here, float(P.Z));
		if (T.IsOn())
		{
			Seen->bWasOn = true;
			const float Kmh = FMath::Abs(Car->GetState().ForwardSpeed) * .036f;
			Seen->Fastest = FMath::Max(Seen->Fastest, Kmh); Seen->Slowest = FMath::Min(Seen->Slowest, Kmh);
			const float Above = (float(P.Z) - Floor - Seen->StoodAt) / 100.f;
			Seen->Highest = FMath::Max(Seen->Highest, Above);
			Seen->bUp |= Above > 1.f;
			if (Seen->bUp) { Seen->Lowest = FMath::Min(Seen->Lowest, Above); Seen->bTouched |= Car->GetState().GroundedWheels > 0; }
		}
		else if (Seen->bWasOn) { Seen->bWasOn = false; Seen->OffAt = GetWorld()->GetTimeSeconds(); }
		// Whoever is beaten is gone at the end, so they are counted along the way.
		if (T.Used > Seen->Used) for (const FSurfer& One : C->Surfers) if (One.TrickUse == T.Used) Seen->Hit.Add(One.Id);

		const FVector2f Way = Seen->bStaysNow ? Seen->Went : Nose, Right(-Way.Y, Way.X);
		const FVector From = Seen->bStaysNow ? Seen->Stays : P;
		const FVector2f Flat = FlatPart(From) + Way * float(S.Eye.X) * 100.f + Right * float(S.Eye.Y) * 100.f * Seen->Side;
		const float Road = Seen->bStaysNow ? C->Ground(FlatPart(From), float(From.Z)) : Floor;
		// Never under a slope beside the road.
		const FVector Lens(Flat.X, Flat.Y, FMath::Max(Road + float(S.Eye.Z) * 100.f, C->Ground(Flat, float(From.Z) + 1000.f) + 100.f));
		// At the middle between the car and the road, so a car in the air and the people under it are both in the picture.
		const FVector Look = FVector(P.X, P.Y, (P.Z + Floor) * .5) + FVector(Way.X, Way.Y, 0.) * S.LookAhead * 100. + FVector(0., 0., 60.);
		Player->Watch = FTransform((Look - Lens).Rotation(), Lens);
	};

	Stops = { { TEXT("start"), 1.5f, [this] { Menu->Pick.Difficulty = "Easy"; Menu->StartRound(); }, [this] { return !Menu->IsOpen(); }, false },
		{ TEXT("crowd"), .5f, [this] { Round->bEndlessHealth = true; Round->StartWave(); Round->SkipQueue(); UE_LOG(LogTemp, Display, TEXT("MENU: the road is %.0f m long"), Round->Map().Roads[0].Length()); }, nullptr, false } };
	FString Only;
	FParse::Value(FCommandLine::Get(), TEXT("TrickCars="), Only);
	TArray<FString> Asked;
	Only.ParseIntoArray(Asked, TEXT("+"));
	for (const FTrickScene& S : TrickScenes)
	{
		const FString N = S.Car.ToString();
		if (Asked.Num() && !Asked.Contains(N)) continue;
		const bool bWheelie = S.Least == 0;
		// Up to speed, with the trick ready. The wheelie's crowd is there from here on, and the shots without it are counted.
		const auto RunUp = [this, Seen, &S, Place, People, Clock, Wheels, Speed, Shots, Add, bWheelie](const FString& Step)
		{
			Add(Step, false, [this, Seen, &S, Place, People, bWheelie] { Place(S.Speed, S.Speed > 0.f ? 1.f : 0.f); Round->Trick.MakeReady(); Round->Crowd()->Clear(); if (bWheelie) People(S, true); Seen->CountFrom = -1.; },
				[Seen, &S, Clock, Wheels, Speed, Shots]
				{
					const double T = Clock() - Seen->Mark;
					if (T > .6 && Seen->CountFrom < 0.) { Seen->CountFrom = Clock(); Seen->ShotsWere = Shots(); }
					return T > S.RunUp && Wheels() > 2 && Speed() >= S.Speed * .7f;
				},
				[this, &S, Wheels, Speed] { return Wheels() > 2 && Speed() >= S.Speed * .7f && !Round->Trick.IsOn() && Round->Trick.Charge() >= 1.f; });
		};
		const auto DrivesOn = [this, Speed, OnWheels, Add, N](const FString& Step)
		{
			Add(Step, false, [this] { Round->Car()->AutoInput.Throttle = 1.f; }, [Speed, OnWheels] { return OnWheels() && FMath::Abs(Speed()) >= 5.f; },
				[this, Speed, OnWheels, N] { const bool bGood = OnWheels() && FMath::Abs(Speed()) >= 5.f; UE_LOG(LogTemp, Display, TEXT("MENU: %s drives on at %.0f km/h, %d wheels on the road"), *N, FMath::Abs(Speed()) * 3.6f, Round->Car()->GetState().GroundedWheels); return bGood; });
		};

		Add(N + TEXT("_ready"), true, [this, Seen, &S, Place, Arm, bWheelie]
			{
				Seen->Scene = &S;
				Round->Car()->DriveThis(S.Car);
				Round->ResetTrick();
				Round->Crowd()->Clear();
				// Nothing but the trick may hit the crowd. The wheelie hits nobody, and makes these fire faster.
				Arm(bWheelie ? TArray<FName>{ "SharkPack", "CoconutMortar" } : TArray<FName>{});
				Place(0.f, 0.f);
			},
			[Seen, Clock, Wheels] { return Clock() - Seen->Mark > 1.5 && Wheels() > 2; },
			[this, &S, OnWheels] { const ABuggyPawn* Car = Round->Car(); return Car->Model().Name == S.Car && !Car->HasPlainLooks() && OnWheels() && Round->Trick.CarName() == S.Car && FString(Round->Trick.Title()) == S.Title; });
		RunUp(N + TEXT("_run_up"));
		Add(N + TEXT("_start"), true, [this, Seen, &S, People, Pressed, Shots, Clock, bWheelie]
			{
				if (bWheelie) { Seen->PlainRate = (Shots() - Seen->ShotsWere) / FMath::Max(float(Clock() - Seen->CountFrom), .1f); Seen->PlainCharge = Round->CarCharge(); }
				else People(S, false);
				Pressed(S);
			},
			[&S, Done] { return Done() >= S.Shots[0]; },
			[this, Seen] { return Round->Trick.IsOn() && Round->Trick.Used == Seen->Used + 1 && Round->Trick.Refused == Seen->Refused; });
		Add(N + TEXT("_middle"), true, [Seen, Shots, Clock] { Seen->CountFrom = Clock(); Seen->ShotsWere = Shots(); },
			[this, &S, Done] { return !Round->Trick.IsOn() || Done() >= S.Shots[1]; },
			[this, Seen, &S, Wheels, bWheelie, N]
			{
				const ABuggyPawn* Car = Round->Car();
				if (!Round->Trick.IsOn()) return false;
				if (S.Car == "SwanBoat") return Wheels() == 0 && Seen->Highest > 1.5f;
				if (!bWheelie) return true;
				// On the back wheel: the nose is up, and the car under it drives as always.
				UE_LOG(LogTemp, Display, TEXT("MENU: %s in the wheelie: nose %.0f degrees up, weapons fire %.0f%% faster, %d wheels of the car itself on the road"), *N, Car->StuntNose(), (Round->CarCharge() - Seen->PlainCharge) * 100.f, Wheels());
				// Upright, and not a count of wheels: at this speed the road's bumps lift one or two of them all the time.
				return Car->StuntNose() > 25.f && Round->CarCharge() > Seen->PlainCharge + .2f && Car->GetActorUpVector().Z > .9;
			});
		Add(N + TEXT("_end"), true, [] {}, [this, &S, Done] { return !Round->Trick.IsOn() || Done() >= S.Shots[2]; }, [this] { return Round->Trick.IsOn(); });
		if (bWheelie)
			// The button again, and he comes down. From that moment the weapons fire as before.
			Add(N + TEXT("_down"), true, [this, Seen, Shots, Clock] { Seen->UpRate = (Shots() - Seen->ShotsWere) / FMath::Max(float(Clock() - Seen->CountFrom), .1f); Press(EKeys::F); },
				[this, Seen, Clock] { return !Round->Trick.IsOn() && Seen->OffAt >= 0. && Clock() - Seen->OffAt >= .15; },
				[this, Seen, N]
				{
					UE_LOG(LogTemp, Display, TEXT("MENU: %s's weapons fired %.1f times a second on the back wheel and %.1f before it. After it they fire %.0f%% faster than before"), *N, Seen->UpRate, Seen->PlainRate, (Round->CarCharge() - Seen->PlainCharge) * 100.f);
					// The counted shots are only written down: two weapons fire five or six times in those two seconds, so one shot more or less turns the comparison around.
					// What the weapons read is the rate, and that is checked in the middle and here.
					return !Round->Trick.IsOn() && Round->Trick.Used == Seen->Used + 1 && Round->CarCharge() < Seen->PlainCharge + .01f;
				});
		Add(N + TEXT("_after"), true, [] {}, [this, Seen, Clock, Wheels] { return !Round->Trick.IsOn() && Seen->OffAt >= 0. && Wheels() > 0 && Clock() - Seen->OffAt >= .6; },
			[this, Seen, &S, N]
			{
				const bool bTurned = FVector2f::DotProduct(FlatPart(Round->Car()->GetActorForwardVector()).GetSafeNormal(), Seen->Went) < -.7f;
				UE_LOG(LogTemp, Display, TEXT("MENU: %s's %s hit %d of %d, %d are beaten. Between %.0f and %.0f km/h, at most %.1f m above where it stood, %s"), *N, S.Title, Seen->Hit.Num(), S.People, Round->News.Kills - Seen->Kills, Seen->Slowest, Seen->Fastest, Seen->Highest, bTurned ? TEXT("turned around") : TEXT("facing the same way"));
				if (Round->Trick.IsOn() || Round->Trick.Used != Seen->Used + 1 || Seen->Hit.Num() < S.Least) return false;
				// Low over the crowd, also where the road goes downhill, and never down on it where the hill ends.
				if (S.Car == "SwanBoat")
				{
					UE_LOG(LogTemp, Display, TEXT("MENU: %s flew between %.1f and %.1f m above the road once it was up, and %s"), *N, Seen->Lowest, Seen->Highest, Seen->bTouched ? TEXT("touched it before the trick was over") : TEXT("never touched it"));
					return Seen->Highest > 1.5f && Seen->Highest < FNewCars::FlyHigh * 1.5f && !Seen->bTouched;
				}
				// Down to walking pace, around, and away.
				if (S.Car == "Dragster") return bTurned && Seen->Slowest < 18.f;
				return true;
			});
		DrivesOn(N + TEXT("_drives_on"));
		if (!bWheelie) continue;

		// Held for too long: he falls on his back, lies there for a moment, and the motorcycle rolls on under him.
		RunUp(N + TEXT("_again"));
		Add(N + TEXT("_too_long"), true, [&S, Pressed] { Pressed(S); }, [this, Done] { return !Round->Trick.IsOn() || Done() >= .92f; }, [this, Seen] { return Round->Trick.IsOn() && Round->Trick.Used == Seen->Used + 1 && Round->Car()->StuntNose() > 40.f; });
		Add(N + TEXT("_on_his_back"), true, [] {}, [this, Seen, Clock] { return !Round->Trick.IsOn() && Seen->OffAt >= 0. && Clock() - Seen->OffAt >= .5; },
			[this, Seen, Wheels, N]
			{
				UE_LOG(LogTemp, Display, TEXT("MENU: %s fell over: nose %.0f degrees up, weapons fire %.0f%% faster than before, %d wheels of the car itself on the road"), *N, Round->Car()->StuntNose(), (Round->CarCharge() - Seen->PlainCharge) * 100.f, Wheels());
				return !Round->Trick.IsOn() && Round->Car()->StuntNose() > 80.f && Round->CarCharge() < Seen->PlainCharge + .01f && Round->Car()->GetActorUpVector().Z > .9;
			});
		Add(N + TEXT("_up_again"), true, [] {}, [this, Seen, Clock] { return !Round->Trick.IsOn() && Clock() - Seen->OffAt >= 1.8; }, [this] { return !Round->Car()->IsStunting() && Round->Car()->GetActorUpVector().Z > .9; });
		DrivesOn(N + TEXT("_drives_on_2"));
	}
}
