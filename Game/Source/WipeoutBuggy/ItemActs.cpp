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
void AItemThrower::Hit(int32 Slot, FSurfer& S, FVector2f Way)
{
	ACrowd* C = Round->Crowd();
	const FDamageFrom By{ INDEX_NONE, NAME_None, Slot ? FName("Goat") : FName("Grandpa") };
	++Beaten[Slot]; ++Tally[Slot]; TallyAge[Slot] = 0.f;
	C->Hurt(S, S.MaxHealth * FMath::Min(InStep(Slot, S.Info->bBoss ? FName("BossShare") : FName("HealthShare")) * Grown(), .9f) * Power[Slot], By);
	if (S.bDead || S.Info->bBoss) return;
	if (Way.IsNearlyZero()) Way = C->Uphill(S);
	// Nobody gets a free ride to the tank: whoever stands on that side doesn't fly as far.
	const float Helps = FMath::Max(Way | (Round->Map().Tank - S.Flat()).GetSafeNormal(), 0.f);
	const float Metres = InStep(Slot, "PushBack") * Grown() * PushScale[Slot] * (1.f - .7f * Helps), Dazed = InStep(Slot, "StopSeconds");
	// Flyers can't be pushed. They fall out of the sky instead.
	if (C->InAir(S)) { C->Ground(S, Dazed + 2.f); return; }
	// Up and away, and the rest of the way on the bottom. The heavy ones only slide.
	if (bFly && Metres > 1.f && S.Info->PushTaken >= .8f && S.Mood != ESurferMood::Held)
	{
		const float Up = (440.f + 14.f * Metres + 160.f * FMath::Frac(S.Look * 13.f)) * FMath::Sqrt(FMath::Max(FlyHigh, .05f)), Air = 2.f * Up / 1500.f;
		const float Fast = 1500.f * (FMath::Sqrt(Air * Air + Metres * 100.f / 750.f) - Air);
		C->KnockDown(S, FVector(Way.X * Fast, Way.Y * Fast, Up));
		C->Stop(S, Dazed + Air + Fast / 1500.f, false, INDEX_NONE, true);
		return;
	}
	C->Push(S, Metres, Way, INDEX_NONE, true);
	// Sitting there dazed starts when the sliding ends.
	C->Stop(S, Dazed + FMath::Sqrt(2.f * Metres * 100.f / 1500.f), false, INDEX_NONE, true);
}

void AItemThrower::Land(FThrown& B)
{
	B.Clock = B.Quiet = B.Life = 0.f; B.Uses = 0; B.Prey = INDEX_NONE; B.Near = MAX_flt; B.NoGain = 0.f; B.bWoken = false; B.Butted.Reset();
	B.At = B.To; B.Front = -1.f;
	if (!bReal) { B.Act = EAct2::Dummy; return; }
	if (B.Slot) { B.Act = EAct2::Mad; B.Life = 0.f; if (!B.bFriend) Round->Noise("GoatLands", B.At); return; }
	B.Act = EAct2::Sleep;
	// Too few people for a shout? Then he goes on sleeping, so a bad throw isn't lost.
	B.bWoken = PeopleNear(B.At, RingOf(0)) >= SleepsBelow;
	B.SeenLandings = Round->News.Landings;
	Round->Noise("GrandpaLands", B.At);
}

FVector2f AItemThrower::PlaceOf(int32 Friend, float Yaw)
{
	// A row across the picture, a chair apart: right, left, right, left. The outer ones stand a little closer to whoever looks at them.
	if (Friend <= 0) return FVector2f::ZeroVector;
	const FVector F = FRotator(0, Yaw, 0).Vector();
	const float Out = (Friend + 1) / 2, Side = Friend % 2 ? 1.f : -1.f;
	return FVector2f(-F.Y, F.X) * (Side * Out * 440.f) + FVector2f(F.X, F.Y) * (Out * Out * 70.f);
}

void AItemThrower::RunShout(FThrown& B, float Dt)
{
	const float Wide = RingOf(0) * 100.f, Was = B.Front;
	B.Front = FMath::Min(B.Front + 4500.f * Dt, Wide);
	for (FSurfer* S : Round->Crowd()->Gather(Flat(B.At), B.Front))
	{
		if (S->bDead || B.Butted.Contains(S->Id)) continue;
		// Somebody who has flown off already may not be hit again by the end of the same shout.
		B.Butted.Add(S->Id, 0.);
		Hit(0, *S, (S->Flat() - Flat(B.At)).GetSafeNormal());
	}
	// The sand jumps up where the shout is right now.
	const int32 Clouds = FMath::Clamp(FMath::CeilToInt((B.Front - Was) / 25.f), 1, 8);
	for (int32 k = 0; k < Clouds; ++k)
	{
		const float A = FMath::FRandRange(0.f, 2.f * PI);
		const FVector Out(FMath::Cos(A), FMath::Sin(A), 0.);
		Round->Fx()->Puff(B.At + Out * B.Front + FVector(0, 0, 50), 130.f, Sand, .55f, .6f, .05f, Out * 700. + FVector(0, 0, 220));
	}
	if (B.Front >= Wide) B.Front = -1.f;
}

void AItemThrower::Grandpa(FThrown& B, float Dt)
{
	if (B.Front >= 0.f) RunShout(B, Dt);
	const bool bFight = Round->GetPhase() == ERoundPhase::Fighting;
	const float Jump = Seconds("Grandpa_Wake"), After = ShoutAfter >= 0.f ? ShoutAfter : InData(0, "WorksAfter");
	// The breath keeps its length, so it fits the sound. Lying there and jumping up share the rest.
	const float In = FMath::Min(Breath, After * .6f), Up = FMath::Max(After - In, .001f), Fast = (Lies + Jump) / Up;
	const auto Now = [&B, Dt](float When) { return B.Clock > When && B.Clock - Dt <= When; };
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
		B.Butted.Reset(); B.Front = 0.f;
		RunShout(B, Dt);
		Round->Fx()->Burst(B.At + FVector(0, 0, 260), 10 + 6 * B.Crew, 1.f + .15f * B.Crew, FLinearColor(1.f, .5f, .04f), FLinearColor::White, 1.f, 500.f);
		if (Round->Car()) Round->Car()->Shake(FMath::GetMappedRangeValueClamped(FVector2f(600.f, 3000.f), FVector2f(.7f, 0.f), (float)FVector::Dist2D(Round->Car()->GetActorLocation(), B.At)));
	}
	if (B.Act == EAct2::Shout)
	{
		Show(B, "Grandpa_Shout", Breath + B.Clock);
		// One ring for a single Grandpa, three for a choir
		for (int32 k = 0; k < FMath::Min(B.Crew, 3); ++k) if (Now(.02f + .16f * k)) Round->Fx()->Ring(B.At + FVector(0, 0, 25), RingOf(0) * 100.f, FLinearColor(1.f, .5f, .04f), .6f);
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

const FSurfer* AItemThrower::PickPrey(const FVector& From, int32 Shunned, const TMap<int32, double>* Butted, TConstArrayView<int32> Taken) const
{
	const double Now = Round->Crowd()->Clock();
	const FSurfer* Best = nullptr; float Least = MAX_flt;
	for (const FSurfer& S : Round->Crowd()->Surfers)
	{
		// Car hunters and flyers are somebody else's business.
		if (S.bDead || S.bUnder || S.Info->bHuntsCar || S.Info->bFlies || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Held || S.Id == Shunned || Taken.Contains(S.Id)) continue;
		if (const double* When = Butted ? Butted->Find(S.Id) : nullptr; When && Now - *When < 3.0) continue;
		// He fights where he was thrown. Once nobody is left there, he protects the tank, but doesn't run across the whole map for one step.
		const float Away = FVector2f::Distance(S.Flat(), Flat(From)) / 100.f;
		if (const float Far = S.Left + .5f * Away + (Away > GoatStays ? 10000.f : 0.f); Far < Least) { Least = Far; Best = &S; }
	}
	return Best;
}

void AItemThrower::GoatRuns(FThrown& B, float Dt)
{
	B.Clock += Dt; B.Life += Dt;
	const float Reaches = Horns * GoatBig();
	const float Wakes = GoatAfter >= 0.f ? GoatAfter : InData(1, "WorksAfter");
	const bool bOver = Round->GetPhase() != ERoundPhase::Fighting || B.Uses >= FMath::Max(FMath::RoundToInt(InStep(1, "Uses") * GoatButts), 1) || B.Life > GoatSeconds;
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
		if (S && B.Clock < ButtHits) RunAt(S->Flat() - Flat(B.At), Reaches);
		if (!B.bHit && B.Clock >= ButtHits)
		{
			B.bHit = true;
			// Somebody else got him first, or he flew off.
			if (!S || FVector2f::Distance(S->Flat(), Flat(B.At)) > Reaches * 2.f) B.Shunned = B.Prey;
			else
			{
				B.Butted.Add(B.Prey, Round->Crowd()->Clock());
				++B.Uses;
				const FVector Front = FRotator(0, B.Yaw, 0).Vector();
				B.StarAt = B.At + (Front * 200. + FVector(0, 0, 130)) * GoatBig(); B.StarAge = 0.f;
				// Back the way he came, on the road and off it
				const FVector2f Way = Round->Crowd()->Uphill(*S), Middle = S->Flat();
				LastButt = Flat(B.At);
				Hit(1, *S, Way);
				// In a herd each of them runs right through: everybody close by goes flying too, a little to the side.
				if (const float Wide = InStep(1, "ButtReach") * 100.f; Wide > 0.f)
					for (FSurfer* O : Round->Crowd()->Gather(Middle, Wide))
					{
						if (O->bDead || O->Id == B.Prey) continue;
						if (const double* When = B.Butted.Find(O->Id); When && Round->Crowd()->Clock() - *When < 3.) continue;
						B.Butted.Add(O->Id, Round->Crowd()->Clock());
						Hit(1, *O, (Way + (O->Flat() - Middle).GetSafeNormal() * .6f).GetSafeNormal());
					}
				Round->Fx()->Burst(B.StarAt, 10, .8f * GoatBig(), Star, FLinearColor::White, 2.f, 300.f);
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
		// Two goats never run for the same one.
		TArray<int32, TInlineAllocator<24>> Taken;
		for (const FThrown& O : Flying) if (&O != &B && O.bUsed && O.bDown && O.Slot && (O.Act == EAct2::Run || O.Act == EAct2::Butt)) Taken.Add(O.Prey);
		Prey = PickPrey(B.At, B.Shunned, &B.Butted, Taken);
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
	if (Far < Reaches + GoatSpeed * 100.f * ButtHits)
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
	const float RunSpan = Seconds("Goat_Run") / 3.f;
	// Three clouds for every jump, and they stay long enough to be a trail.
	if (RunSpan > 0.f && FMath::Fmod(B.Life * Rate, RunSpan) < Dt * Rate) Round->Fx()->Puff(B.At + FVector(0, 0, 30), (bGoatMark ? 85.f : 40.f) * GoatBig(), bGoatMark ? FLinearColor(1.f, .94f, .78f) : Sand, bGoatMark ? .8f : .35f, .6f, .05f, FVector(0, 0, 60));
	Show(B, "Goat_Run", B.Life * Rate);
}

void AItemThrower::Gone(FThrown& B)
{
	Round->Fx()->Puff(B.At + FVector(0, 0, 60), 120.f, Sand, .5f, .6f, .05f);
	B.bUsed = false;
}
