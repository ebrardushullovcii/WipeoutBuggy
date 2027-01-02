// The bosses of Road Trip. Each has a list of moves in data/trip_bosses.csv and does them in turn. Every move shows on the ground first.
// They get angrier at two thirds and at a third of their health: less rest, and more of everything.
#include "TripFoes.h"
#include "BossMoves.h"
#include "BuggyPawn.h"
#include "FxField.h"
#include "RoadTrip.h"
#include "TripGround.h"
#include "TripSettings.h"
#include "TripSound.h"

FSurfer& FTripFoes::SendBoss(ARoadTrip& Trip, float Metres, FName Want)
{
	const int32 Turn = Trip.BossCount;
	const FName Land = Trip.Land->AllZones()[Trip.Land->MainLand()].Name; // whatever small patch of another land the car is on
	const FTripBossInfo* Who = nullptr;
	if (!Want.IsNone()) Who = Bosses.FindByPredicate([Want](const FTripBossInfo& B) { return B.Name == Want; });
	// The king waits at the end. Before him, whoever lives in this land, or else somebody new.
	if (!Who && Turn == TripSettings::BossGoal - 1) Who = Bosses.FindByPredicate([](const FTripBossInfo& B) { return B.Land == "Last"; });
	if (!Who) Who = Bosses.FindByPredicate([&](const FTripBossInfo& B) { return B.Land == Land && B.From <= Turn && !Met.Contains(B.Name); });
	if (!Who)
	{
		TArray<const FTripBossInfo*> Can;
		for (const FTripBossInfo& B : Bosses) if (B.From <= Turn && !Met.Contains(B.Name) && (B.Land != "Last" || Turn >= TripSettings::BossGoal)) Can.Add(&B);
		if (Can.IsEmpty()) { Met.Reset(); for (const FTripBossInfo& B : Bosses) if (B.From <= Turn && (B.Land != "Last" || Turn >= TripSettings::BossGoal)) Can.Add(&B); }
		if (Can.Num()) Who = Can[Trip.Dice.RandRange(0, Can.Num() - 1)];
	}
	const FName Name = Who ? Who->Name : FName("SurfVan");
	Met.Add(Name);
	// How long a fight should last is what counts, so all of them start from the same health, whatever they have on the maps.
	const float Minute = Trip.Heat(), Wants = 400000.f * FMath::Min(FMath::Pow(1.43f, FMath::Max(0.f, Minute - 2.4f)), 1e20f) * (Who ? Who->Health : 1.f) * TripSettings::BossTough * Trip.Journey.Level.Boss;
	FSurfer& S = Trip.Send(Name, Trip.Ahead(Metres), Wants / FGameData::Get().Enemy(Name).Health);
	if (Who) S.Size *= Who->Size; // seen from a car next to him, and not from across a map
	FTripBoss& B = Alive.AddDefaulted_GetRef();
	B.Id = S.Id; B.Began = Trip.News.RoundSeconds;
	if (Who) { B.Acts = Who->Acts; B.Pace = Who->Pace; B.Lasts = Who->Lasts; }
	if (B.Acts.Num()) B.Moves = B.Acts[0];
	for (const TArray<FName>& Act : B.Acts) B.bDives |= Act.Contains("Dive");
	if (B.Moves.IsEmpty()) B.Moves = { "Charge" };
	B.Born = S.MaxHealth;
	S.Boss.Act = EBossAct::None;
	Trip.Say(S.Info->DisplayName + TEXT("   /   ") + (Who ? Who->Line : FString(TEXT("Watch for the charge"))), true);
	TripSound::Comes(Trip, Name);
	Trip.BossLands(S, Who ? Who->Line : FString(TEXT("Watch for the charge")));
	return S;
}

/** Seconds a boss is in the air when he jumps ahead of the car. */
static constexpr float LeapTime = 1.15f;

bool FTripFoes::StartMove(ARoadTrip& Trip, FSurfer& S, FTripBoss& B, FName Act)
{
	const FVector2f Here = Soon(Trip, 0.f), To = Here - S.Flat();
	const FName By = S.Info->Name;
	const float Far = To.Size() * .01f;
	B.Act = Act; B.Time = 0.f; B.State = 0; B.Left = 0;
	if (IsPattern(Act)) return Far < (Stands(Act) ? 31.f : 60.f);
	if (Act == "Charge")
	{
		// Two in a row when he's angry, three at the end.
		if (Far > 60.f) return false;
		B.Left = B.Phase;
		B.Way = (Soon(Trip, FMath::Min(Far / 33.f + .7f, 1.8f)) - S.Flat()).GetSafeNormal();
		Lane(Trip, S.Flat(), B.Way, 4300.f, 280.f, .85f, By, S.Id);
		TripSound::Warns(Trip, S, Act);
		Trip.Effects->Ring(S.Pos, 650.f, FLinearColor(1.f, .18f, .03f), .7f);
		return true;
	}
	if (Act == "Slam")
	{
		if (Far > 27.f) return false;
		B.Left = B.Phase;
		Mark(Trip, FTripDanger::EKind::Front, S.Flat(), 2600.f, 1.1f, 13.f, By, S.Id);
		TripSound::Warns(Trip, S, Act);
		return true;
	}
	if (Act == "Rain") { B.Left = 7 + 4 * B.Phase; TripSound::Warns(Trip, S, Act); return true; }
	if (Act == "Leap")
	{
		// The car outran him, so he lands in front of it, where the player can see him.
		const float Flight = LeapTime * TripSettings::Warning;
		B.Aim = Soon(Trip, Flight) + (Soon(Trip, 1.f) - Here).GetSafeNormal() * 3600.f;
		if (B.Court > 0.f) B.Aim = B.Middle + (B.Aim - B.Middle).GetClampedToMaxSize(B.Court - 500.f);
		B.Way = S.Flat();
		B.Behind = 0.f;
		Mark(Trip, FTripDanger::EKind::Circle, B.Aim, 420.f, LeapTime, 9.f, By, S.Id).Kick = 700.f;
		const bool bUnder = B.bDives;
		TripSound::Near(Trip, bUnder ? "SharkDives" : "CaptainSwitch", S.Pos);
		return true;
	}
	if (Act == "Swoop" || Act == "Dive")
	{
		B.Aim = Soon(Trip, 1.9f * TripSettings::Warning);
		B.Way = S.Flat();
		B.Left = B.Phase;
		Mark(Trip, FTripDanger::EKind::Circle, B.Aim, 520.f, 1.9f, 15.f, By, S.Id).Kick = 900.f;
		TripSound::Warns(Trip, S, Act);
		return true;
	}
	if (Act == "Wave")
	{
		if (Far > 45.f) return false;
		TripSound::Warns(Trip, S, Act);
		return true;
	}
	if (Act != "Summon" && Act != "Drop" && Act != "Arena") return false;
	TripSound::Warns(Trip, S, Act);
	return true;
}

void FTripFoes::MoveBoss(ARoadTrip& Trip, FSurfer& S, float Dt)
{
	FTripBoss* Found = Alive.FindByPredicate([&S](const FTripBoss& X) { return X.Id == S.Id; });
	if (!Found) return;
	FTripBoss& B = *Found;
	ACrowd& C = *Trip.Surfers;
	const FVector2f Here = Soon(Trip, 0.f), To = Here - S.Flat(), Way = To.GetSafeNormal();
	const float Far = To.Size() * .01f, Slow = S.WalkShare(C.Clock()), Drive = float(Trip.Buggy->GetState().Velocity.Size2D());
	const FVector Nose = Trip.Buggy->GetActorForwardVector();
	const FVector2f Ahead = Drive > 700.f ? (Soon(Trip, 1.f) - Here).GetSafeNormal() : FVector2f(Nose.X, Nose.Y).GetSafeNormal();
	const int32 Id = S.Id;
	const FName By = S.Info->Name;
	ARoadTrip* T = &Trip;
	B.Time += Dt;
	if (const int32 Phase = S.Health < S.MaxHealth * .33f ? 2 : S.Health < S.MaxHealth * .66f ? 1 : 0; Phase > B.Phase)
	{
		B.Phase = Phase;
		if (B.Acts.Num()) { B.Moves = B.Acts[FMath::Min(Phase, B.Acts.Num() - 1)]; B.Next = 0; }
		Trip.Say(S.Info->DisplayName + (Phase == 1 ? TEXT(" is getting angry") : TEXT(" is furious")), true);
		TripSound::Angry(Trip, S);
		Trip.Effects->Ring(S.Pos, 1100.f, FLinearColor(1.f, .1f, .1f), .6f);
		// A breath for the car too: every act of a fight can be survived on its own.
		Trip.HealCar(Trip.MaxHealth * (B.Lasts > 2.f ? .35f : .15f));
	}
	if (FTripSecondHalf::Step(Trip, *this, S, B, Dt)) return;
	const auto Done = [&] { B.Act = NAME_None; B.Time = 0.f; B.Rest = (2.6f - .7f * B.Phase) * TripSettings::BossRest; S.Boss.Act = EBossAct::None; S.Lift = 0.f; S.bUnder = false; }; // who stops in the middle of a dive comes up again
	const auto Kids = [&](FName Who, int32 Count, float Ring)
	{
		const FVector2f At = S.Flat();
		Later.Add([T, Who, Count, Ring, At]
		{
			for (int32 i = 0; i < Count && T->Surfers->Alive() < TripSettings::Limit + 150; ++i)
			{
				const float A = i * UE_TWO_PI / Count;
				T->Send(Who, At + FVector2f(FMath::Cos(A), FMath::Sin(A)) * Ring);
			}
		});
	};
	// A crowd can hold the car nearly still. Then he may circle it for a moment, but he doesn't stay out of the picture either.
	const bool bPassed = Drive > 150.f && FVector2f::DotProduct(To, Ahead) > 0.f && Far > 10.f;
	B.Behind = bPassed ? B.Behind + Dt : FMath::Max(0.f, B.Behind - Dt * 2.f);
	// Between his moves he keeps ahead of a car that drives, a little to the side, so the fight stays in the picture.
	const auto Escort = [&]
	{
		const FVector2f Side(-Ahead.Y, Ahead.X);
		FVector2f Goal = Here + Ahead * (TripSettings::BossAhead * 100.f) + Side * (FVector2f::DotProduct(To, Side) > 0.f ? -850.f : 850.f);
		if (B.Court > 0.f) Goal = B.Middle + (Goal - B.Middle).GetClampedToMaxSize(B.Court - 700.f);
		const FVector2f Go = Goal - S.Flat();
		Walk(Trip, S, Go.GetSafeNormal(), FMath::Clamp(Drive * .9f + Go.Size() * .8f, 500.f, 3100.f) * Slow * TripSettings::Speed, Dt);
		// He looks at you while he does. Vans and carts can't.
		if (By != "SurfVan" && By != "ExcessBaggage") S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Way.Y, Way.X));
	};
	// He's open where the player can see him. If the car has passed him, he jumps ahead first and lands badly.
	const auto OpenUp = [&]
	{
		if ((FVector2f::DotProduct(To, Ahead) > 0.f || Far > 45.f) && Far > 6.f) { StartMove(Trip, S, B, "Leap"); B.bOpensNext = true; }
		else Opens(Trip, S, B);
		B.bAgain = true;
	};
	if (B.Act.IsNone())
	{
		// Too far behind: he turns up ahead again, like everybody else.
		if (TripSettings::BossAhead > 0.f && B.Behind > (Drive > 700.f ? .4f : 1.f) && Far <= 110.f) { StartMove(Trip, S, B, "Leap"); return; }
		if (Far > 110.f)
		{
			const FVector2f P = Trip.Ahead(55.f, Trip.Dice.FRandRange(-15.f, 15.f));
			C.SetMood(S, ESurferMood::GetUp);
			S.Pos = S.Was = FVector(P.X, P.Y, Trip.FloorAt(P));
			return;
		}
		if (B.Time > B.Rest && !(bPassed && TripSettings::BossAhead > 0.f))
		{
			const FName Next = B.Moves[B.Next % B.Moves.Num()];
			if (StartMove(Trip, S, B, Next)) ++B.Next;
			else { B.Act = NAME_None; B.Time = FMath::Max(0.f, B.Rest - .4f); if (Far < 40.f) ++B.Next; }
			return;
		}
		if (Drive > 350.f && TripSettings::BossAhead > 0.f) { Escort(); return; }
		// Stays close without standing on the bonnet.
		const float Pace = Far > 26.f ? FMath::Clamp(Drive * 1.12f + (Far - 26.f) * 30.f, 700.f, 2650.f) : Far > 10.f ? S.Info->Speed * 170.f : S.Info->Speed * 100.f;
		Walk(Trip, S, (Soon(Trip, FMath::Min(Far / 25.f, 1.2f)) - S.Flat()).GetSafeNormal(), Pace * B.Pace * Slow * TripSettings::Speed, Dt);
		return;
	}
	// Whatever carried him or the car off in the middle of a move: he gives it up, and turns up ahead again at once.
	if (Far > 130.f) { Done(); return; }
	const float Warn = TripSettings::Warning;
	// Waves, slams and calls are for somebody in front of him. Once the car is past, he comes along instead of finishing them.
	if ((B.Act == "Wave" || B.Act == "Slam" || B.Act == "Summon") && B.Behind > .8f && Far > 14.f && TripSettings::BossAhead > 0.f)
	{
		Dangers.RemoveAll([Id](const FTripDanger& D) { return D.Owner == Id && D.Kind == FTripDanger::EKind::Front; });
		Done(); StartMove(Trip, S, B, "Leap"); return;
	}
	if (IsPattern(B.Act))
	{
		if (Stands(B.Act)) Walk(Trip, S, Way, 0.f, Dt);
		else if (B.Act != "Donuts") Escort();
		// A show without anybody in front of it ends early: he comes after the car instead.
		const bool bAlone = Stands(B.Act) && B.Behind > 1.f && Far > 18.f;
		if (bAlone) Dangers.RemoveAll([Id](const FTripDanger& D) { return D.Owner == Id; });
		if (Pattern(Trip, S, B, Dt) || bAlone) { Done(); OpenUp(); FTripSecondHalf::AfterMove(Trip, *this, S, B); }
	}
	else if (B.Act == "Charge")
	{
		if (B.Time < .85f * Warn) { Walk(Trip, S, B.Way, 0.f, Dt); C.Play(S, ESurferClip::SpecialIn); return; }
		S.Boss.Act = EBossAct::Charge; // whoever stands in front of him gets thrown, see ACrowd::BossMeetsCar
		Walk(Trip, S, B.Way, 3300.f, Dt);
		if (B.Time < .85f * Warn + 1.2f) return;
		S.Boss.Act = EBossAct::None;
		if (B.Left > 0)
		{
			--B.Left; B.Time = 0.f;
			B.Way = (Soon(Trip, FMath::Min(Far / 33.f + .7f, 1.8f)) - S.Flat()).GetSafeNormal();
			Lane(Trip, S.Flat(), B.Way, 4300.f, 280.f, .85f, By, Id);
			TripSound::Warns(Trip, S, B.Act, 1);
			return;
		}
		// Out of breath, and open for everything you have.
		Done();
		OpenUp();
		FTripSecondHalf::AfterMove(Trip, *this, S, B);
	}
	else if (B.Act == "Slam")
	{
		Walk(Trip, S, Way, 0.f, Dt);
		C.Play(S, ESurferClip::Attack);
		if (B.Time < 1.25f * Warn) return;
		Trip.Splash(S.Pos, 2.2f);
		TripSound::Near(Trip, "TripHitsBig", S.Pos);
		if (B.Left-- > 0) { B.Time = .2f; Mark(Trip, FTripDanger::EKind::Front, S.Flat(), 2600.f, 1.05f, 13.f, By, Id); return; }
		Done();
	}
	else if (B.Act == "Rain")
	{
		if (Drive > 700.f && TripSettings::BossAhead > 0.f) Escort();
		else Walk(Trip, S, Way, 0.f, Dt);
		C.Play(S, ESurferClip::SpecialLoop);
		// One for where you're going, the others around it, so that a steady bend always gets out.
		const float Every = .34f - .06f * B.Phase;
		if (B.Time >= Every && B.Left > 0)
		{
			B.Time -= Every; --B.Left;
			const float Flight = 1.35f, Wide = B.Left % 3 == 0 ? 0.f : 1100.f, A = Trip.Dice.FRand() * UE_TWO_PI;
			Throw(Trip, S.Pos + FVector(0, 0, 300), Soon(Trip, Flight * Warn) + FVector2f(FMath::Cos(A), FMath::Sin(A)) * Wide, Flight, 340.f, 10.f, By, Id);
		}
		if (B.Left <= 0 && B.Time > .8f) Done();
	}
	else if (B.Act == "Dive" || B.Act == "Swoop" || B.Act == "Leap")
	{
		// Under the ground or high above it, and down exactly in the circle.
		const bool bLeaps = B.Act == "Leap";
		const float Whole = (bLeaps ? LeapTime : 1.9f) * Warn, Part = FMath::Clamp(B.Time / Whole, 0.f, 1.f);
		const bool bDives = B.Act == "Dive" || (bLeaps && B.bDives);
		const FVector2f P = FMath::Lerp(B.Way, B.Aim, FMath::SmoothStep(0.f, 1.f, Part));
		S.bUnder = bDives && Part > .12f && Part < .97f;
		S.Lift = bDives ? 0.f : 900.f * FMath::Sin(Part * UE_PI);
		S.Pos = FVector(P.X, P.Y, Trip.FloorAt(P) + S.Lift);
		const FVector2f Go = B.Aim - B.Way;
		S.Yaw = FMath::RadiansToDegrees(FMath::Atan2(Go.Y, Go.X));
		C.Play(S, bDives ? ESurferClip::Dive : ESurferClip::Attack);
		if (bDives && FMath::FloorToInt(B.Time * 9.f) != FMath::FloorToInt((B.Time - Dt) * 9.f)) Trip.Effects->Splash(S.Pos, .8f, EFxLook::Water);
		if (Part < 1.f) return;
		S.bUnder = false; S.Lift = 0.f;
		Trip.Splash(S.Pos, 2.6f);
		if (bDives) TripSound::Near(Trip, "SharkRises", S.Pos);
		if (bLeaps)
		{
			// Straight into his next move, while the car is still coming towards him.
			Done();
			B.Rest = .15f;
			if (B.bOpensNext) { B.bOpensNext = false; Opens(Trip, S, B); }
			return;
		}
		if (B.Left > 0)
		{
			--B.Left; B.Time = 0.f; B.Way = S.Flat(); B.Aim = Soon(Trip, Whole);
			Mark(Trip, FTripDanger::EKind::Circle, B.Aim, 520.f, 1.9f, 15.f, By, Id).Kick = 900.f;
			return;
		}
		Done();
		OpenUp();
	}
	else if (B.Act == "Wave")
	{
		Walk(Trip, S, Way, 0.f, Dt);
		C.Play(S, ESurferClip::BigWave);
		const int32 Rolls = 1 + B.Phase;
		if (B.State < Rolls && B.Time > 1.1f * Warn + .7f * B.State)
		{
			FBossWave W;
			W.Boss = By; W.At = S.Flat() + Way * 300.f; W.Way = (Soon(Trip, .8f) - S.Flat()).GetSafeNormal();
			W.CarDamage = 12.f * TripSettings::Danger * (1.f + .05f * Trip.Heat()) * LateHits(Trip); W.Speed = 19.f; W.Reach = 60.f; W.Pos = S.Pos;
			C.SendWave(W);
			Lane(Trip, W.At, W.Way, 6000.f, 900.f, .3f, By, Id);
			TripSound::Near(Trip, "KingWave", S.Pos);
			++B.State;
		}
		if (B.State >= Rolls && B.Time > 1.6f * Warn + .7f * Rolls) Done();
	}
	else if (B.Act == "Summon")
	{
		Walk(Trip, S, Way, 0.f, Dt);
		C.Play(S, ESurferClip::Cheer);
		if (B.Time < .9f) return;
		Kids(B.Phase > 1 ? "CarHunter" : B.Phase ? "SurferNoodles" : "Surfer", 14 + 6 * B.Phase, 700.f);
		Trip.Effects->Ring(S.Pos, 800.f, FLinearColor(.9f, .3f, 1.f), .5f);
		Done();
	}
	else if (B.Act == "Drop")
	{
		// People fall off the back while he drives past.
		Walk(Trip, S, (Soon(Trip, 1.f) - S.Flat()).GetSafeNormal(), FMath::Max(Drive * 1.15f, 900.f), Dt);
		if (B.State < 4 + 2 * B.Phase && B.Time > .35f * (B.State + 1)) { ++B.State; Kids(B.State % 3 == 2 ? "CarHunter" : "Surfer", 4, 420.f); }
		if (B.Time > .35f * (6 + 2 * B.Phase)) Done();
	}
	else if (B.Act == "Arena")
	{
		Walk(Trip, S, Way, 0.f, Dt);
		C.Play(S, ESurferClip::Cheer);
		if (B.Time < .8f) return;
		// His court ropes off a place for the two of you, and nobody leaves it.
		if (TripSettings::KingCourt > 0.f && B.Court <= 0.f)
		{
			B.Middle = (Here + S.Flat()) * .5f; B.Court = TripSettings::KingCourt * 100.f;
			// A fair start: nobody meets him with a wreck.
			Trip.HealCar(FMath::Max(Trip.MaxHealth * .8f - Trip.Health, 0.f));
			Later.Add([T, Middle = B.Middle, Wide = B.Court]
			{
				// Whoever is inside makes room, and becomes one of the fans around it.
				for (FSurfer* O : T->Surfers->Gather(Middle, Wide)) if (!O->Info->bBoss)
				{
					if (FTripFoes::InGroups(O->Info->Name) && !T->Foes.Keeps(*O)) { T->Foes.Mates.Remove(O->Id); T->Foes.Rejoin(*T, *O); continue; }
					const FVector2f Out = (O->Flat() - Middle).GetSafeNormal() * 1500.f;
					T->Surfers->KnockDown(*O, FVector(Out.X, Out.Y, 800.));
				}
			});
		}
		Trip.Say(TEXT("The king wants an audience"), true);
		Done();
	}
	else Done();
}
