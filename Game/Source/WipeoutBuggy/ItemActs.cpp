// What the two thrown items do once they're on the ground: Grandpa wants to sleep, and the goat looks for whoever is closest to the tank.
// Their numbers are in data/items.csv and the plan is docs/road-items.md. Which clip fits when is in the guides of art/road-items and art/angry-goat.
#include "Items.h"

#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Crowd.h"
#include "FxField.h"
#include "GameData.h"
#include "RoundGame.h"

namespace
{
	const FLinearColor Star(1.f, .9f, .15f), Sand(.85f, .72f, .5f);
	// Grandpa touches the ground this far into his landing, and lies there for a moment before he jumps up. His breath comes before the shout.
	constexpr float Touches = 10.f / 30.f, Lies = .2f, Breath = 20.f / 30.f, Stomps = 2.f, StompSpeed = 370.f;
	// The goat's horns are 2 m ahead of him when he hits. His gallop fits 14 m/s.
	constexpr float ButtPause = .5f, ButtHits = 5.f / 30.f, Horns = 217.f, Gallop = 14.f;
	FVector2f Flat(const FVector& V) { return FVector2f(V.X, V.Y); }
	float YawOf(const FVector2f& D) { return FMath::RadiansToDegrees(FMath::Atan2(D.Y, D.X)); }
}

int32 AItemThrower::PeopleNear(const FVector& Where, float Metres) const
{
	int32 N = 0;
	Round->Crowd()->Near(Flat(Where), Metres * 100.f, [&N](const FSurfer&) { ++N; });
	return N;
}

/** Off his feet and away, with a share of his health gone. Bosses only lose a little and stay where they are. */
void AItemThrower::Hit(int32 Slot, FSurfer& S, const FVector2f& Way)
{
	ACrowd* C = Round->Crowd();
	const FDamageFrom By{ INDEX_NONE, NAME_None, Slot ? FName("Goat") : FName("Grandpa") };
	++Beaten[Slot];
	C->Hurt(S, S.MaxHealth * InData(Slot, S.Info->bBoss ? FName("BossShare") : FName("HealthShare")) * Power[Slot], By);
	if (S.bDead || S.Info->bBoss) return;
	const float Metres = InData(Slot, "PushBack") * PushScale[Slot], Dazed = InData(Slot, "StopSeconds");
	// Flyers can't be pushed. They fall out of the sky instead.
	if (C->InAir(S)) { C->Ground(S, Dazed + 2.f); return; }
	C->Push(S, Metres, Way, INDEX_NONE, true);
	// Sitting there dazed starts when the sliding ends.
	C->Stop(S, Dazed + FMath::Sqrt(2.f * Metres * 100.f / 1500.f), false, INDEX_NONE, true);
}

void AItemThrower::Land(FThrown& B)
{
	B.Clock = B.Quiet = B.Life = 0.f; B.Uses = 0; B.Prey = INDEX_NONE; B.Near = MAX_flt; B.NoGain = 0.f; B.bWoken = false; B.Butted.Reset();
	B.At = B.To;
	if (!bReal) { B.Act = EAct2::Dummy; return; }
	if (B.Slot) { B.Act = EAct2::Mad; B.Life = 0.f; Round->Noise("GoatLands", B.At); return; }
	B.Act = EAct2::Sleep;
	// Too few people for a shout? Then he goes on sleeping, so a bad throw isn't lost.
	B.bWoken = PeopleNear(B.At, RingOf(0)) >= SleepsBelow;
	B.SeenLandings = Round->News.Landings;
	Round->Noise("GrandpaLands", B.At);
}

void AItemThrower::Grandpa(FThrown& B, float Dt)
{
	const bool bFight = Round->GetPhase() == ERoundPhase::Fighting;
	const float Jump = Seconds("Grandpa_Wake"), After = ShoutAfter >= 0.f ? ShoutAfter : InData(0, "WorksAfter");
	// The breath keeps its length, so it fits the sound. Lying there and jumping up share the rest.
	const float In = FMath::Min(Breath, After * .6f), Up = FMath::Max(After - In, .001f), Fast = (Lies + Jump) / Up;
	const auto Now = [&B, Dt](float When) { return B.Clock >= When && B.Clock - Dt <= When; };
	B.Clock += Dt;
	if (B.Act == EAct2::Sleep)
	{
		if (!B.bWoken)
		{
			// The wave is over and nobody came: he gets up and goes.
			if (!bFight) { B.Act = EAct2::Fold; B.Clock = -Jump; return; }
			B.Quiet = PeopleNear(B.At, InData(0, "WakeReach")) >= FMath::Max(SleepsBelow, 1) ? B.Quiet + Dt : 0.f;
			// A boost or a big landing right beside him does it too.
			const ABuggyPawn* Car = Round->Car();
			const bool bLanded = Round->News.Landings != B.SeenLandings && Round->News.LastAir > .45f;
			B.SeenLandings = Round->News.Landings;
			const bool bNoise = Car && FVector::Dist2D(Car->GetActorLocation(), B.At) < 800. && (Car->GetState().bBoosting || bLanded);
			if (B.Quiet < InData(0, "WakeSeconds") && !bNoise)
			{
				const float Landed = Seconds("Grandpa_Drop") - Touches;
				if (B.Clock < Landed) Show(B, "Grandpa_Drop", Touches + B.Clock); else Show(B, B.Quiet > 0.f ? "Grandpa_Stir" : "Grandpa_Sleep", B.Clock - Landed);
				return;
			}
			B.bWoken = true; B.Clock = Lies / Fast;
		}
		if (Now(Lies / Fast)) Round->Noise("GrandpaWakes", B.At);
		if (Now(Up)) Round->Noise("GrandpaShouts", B.At, 1.3f);
		if (B.Clock < After)
		{
			const float X = B.Clock * Fast;
			if (X < Lies) Show(B, "Grandpa_Drop", Touches + X);
			else if (B.Clock < Up) Show(B, "Grandpa_Wake", X - Lies);
			else Show(B, "Grandpa_Shout", (B.Clock - Up) / FMath::Max(In, .001f) * Breath);
			return;
		}
		B.Act = EAct2::Shout; B.Clock = 0.f;
		for (FSurfer* S : Round->Crowd()->Gather(Flat(B.At), RingOf(0) * 100.f)) if (!S->bDead) Hit(0, *S, (S->Flat() - Flat(B.At)).GetSafeNormal());
		if (Round->Car()) Round->Car()->Shake(FMath::GetMappedRangeValueClamped(FVector2f(600.f, 3000.f), FVector2f(.7f, 0.f), (float)FVector::Dist2D(Round->Car()->GetActorLocation(), B.At)));
	}
	if (B.Act == EAct2::Shout)
	{
		Show(B, "Grandpa_Shout", Breath + B.Clock);
		if (B.Clock > Seconds("Grandpa_Shout") - Breath) { B.Act = EAct2::Fold; B.Clock = 0.f; }
		return;
	}
	// Folds everything and stomps off, away from the tank.
	const float Folds = Seconds("Grandpa_Fold"), Walks = B.Clock - Folds;
	if (Now(0.f)) Round->Noise("GrandpaFolds", B.At);
	if (B.Clock < 0.f) { Show(B, "Grandpa_Wake", Jump + B.Clock); return; }
	if (Walks < 0.f) { Show(B, "Grandpa_Fold", B.Clock); return; }
	if (Walks > Stomps) { Gone(B); return; }
	B.Yaw = FMath::FixedTurn(B.Yaw, YawOf(Flat(B.At) - Round->Map().Tank), 300.f * Dt);
	B.At += FRotator(0, B.Yaw, 0).Vector() * StompSpeed * Dt; B.At.Z = Height(Flat(B.At), B.At.Z);
	Show(B, "Grandpa_Stomp", Walks, FMath::Min(1.f, (Stomps - Walks) * 4.f));
}

const FSurfer* AItemThrower::PickPrey(const FThrown& B) const
{
	const double Now = Round->Crowd()->Clock();
	const FSurfer* Best = nullptr; float Least = MAX_flt;
	for (const FSurfer& S : Round->Crowd()->Surfers)
	{
		// Car hunters and flyers are somebody else's business.
		if (S.bDead || S.bUnder || S.Info->bHuntsCar || S.Info->bFlies || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Held || S.Id == B.Shunned) continue;
		if (const double* When = B.Butted.Find(S.Id); When && Now - *When < 3.0) continue;
		// Protects the tank, but doesn't run across the whole map for one step.
		if (const float Far = S.Left + .5f * FVector2f::Distance(S.Flat(), Flat(B.At)) / 100.f; Far < Least) { Least = Far; Best = &S; }
	}
	return Best;
}

void AItemThrower::GoatRuns(FThrown& B, float Dt)
{
	B.Clock += Dt; B.Life += Dt;
	const float Wakes = GoatAfter >= 0.f ? GoatAfter : InData(1, "WorksAfter");
	const bool bOver = Round->GetPhase() != ERoundPhase::Fighting || B.Uses >= FMath::RoundToInt(GoatButts) || B.Life > GoatSeconds;
	const auto Find = [this, &B]() -> FSurfer* { FSurfer* S = Round->Crowd()->Find(B.Prey); return S && !S->bUnder && S->Mood != ESurferMood::Fly && S->Mood != ESurferMood::Held ? S : nullptr; };
	const auto RunAt = [&](const FVector2f& To, float Stop)
	{
		B.Yaw = FMath::FixedTurn(B.Yaw, YawOf(To), 900.f * Dt);
		const FVector2f Step = To.GetSafeNormal() * FMath::Min(GoatSpeed * 100.f * Dt, FMath::Max(To.Size() - Stop, 0.f));
		B.At += FVector(Step.X, Step.Y, 0); B.At.Z = Height(Flat(B.At), B.At.Z);
	};
	if (B.Act == EAct2::Leave)
	{
		// He trots off and shrinks away by himself in this one.
		if (B.Clock > Seconds("Goat_Leave")) { Gone(B); return; }
		Show(B, "Goat_Leave", B.Clock);
		return;
	}
	if (B.Act == EAct2::Butt)
	{
		Show(B, "Goat_Butt", B.Clock);
		FSurfer* S = B.bHit ? nullptr : Find();
		if (S && B.Clock < ButtHits) RunAt(S->Flat() - Flat(B.At), Horns);
		if (!B.bHit && B.Clock >= ButtHits)
		{
			B.bHit = true;
			// Somebody else got him first, or he flew off.
			if (!S || FVector2f::Distance(S->Flat(), Flat(B.At)) > Horns * 2.f) B.Shunned = B.Prey;
			else
			{
				B.Butted.Add(B.Prey, Round->Crowd()->Clock());
				++B.Uses;
				const FVector Front = FRotator(0, B.Yaw, 0).Vector();
				B.StarAt = B.At + Front * 200. + FVector(0, 0, 130); B.StarAge = 0.f;
				// Back the way he came, on the road and off it
				Hit(1, *S, Round->Crowd()->Uphill(*S));
				Round->Fx()->Burst(B.StarAt, 10, .8f, Star, FLinearColor::White, 2.f, 300.f);
			}
		}
		if (B.Clock < ButtPause) return;
		B.Act = EAct2::Mad; B.Clock = Wakes;
	}
	if (bOver) { B.Act = EAct2::Leave; B.Clock = 0.f; Round->Noise("GoatLeaves", B.At); return; }
	const FSurfer* Prey = B.Act == EAct2::Run ? Find() : nullptr;
	if (!Prey)
	{
		B.Act = EAct2::Mad;
		if (B.Life < Wakes) { Show(B, "Goat_Land", InAir + B.Life); return; }
		Prey = PickPrey(B);
		B.Shunned = INDEX_NONE;
		// Nobody there: he stands and scrapes the ground.
		if (!Prey)
		{
			if (FMath::Fmod(B.Clock, 3.2f) < Dt) Round->Noise("GoatMad", B.At, .8f);
			Show(B, "Goat_Mad", B.Clock);
			return;
		}
		B.Prey = Prey->Id; B.Act = EAct2::Run; B.Clock = 0.f; B.Near = MAX_flt; B.NoGain = 0.f;
	}
	const FVector2f To = Prey->Flat() - Flat(B.At);
	const float Far = To.Size();
	if (Far < Horns + GoatSpeed * 100.f * ButtHits)
	{
		B.Act = EAct2::Butt; B.Clock = 0.f; B.bHit = false;
		Show(B, "Goat_Butt", 0.f);
		Round->Noise("GoatButts", B.At);
		return;
	}
	// Not getting any closer for a second, for example because of a wall: somebody else, then.
	if (Far < B.Near - 40.f) { B.Near = Far; B.NoGain = 0.f; } else if ((B.NoGain += Dt) > 1.f) { B.Shunned = B.Prey; B.Prey = INDEX_NONE; B.Act = EAct2::Mad; B.Clock = Wakes; }
	RunAt(To, 0.f);
	const float Rate = GoatSpeed / Gallop;
	if (FMath::Fmod(B.Life * Rate, Seconds("Goat_Run")) < Dt * Rate) Round->Fx()->Puff(B.At, 40.f, Sand, .35f, .5f, .05f);
	Show(B, "Goat_Run", B.Life * Rate);
}

void AItemThrower::Gone(FThrown& B)
{
	Round->Fx()->Puff(B.At + FVector(0, 0, 60), 120.f, Sand, .5f, .6f, .05f);
	B.bUsed = false;
}
