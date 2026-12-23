// What the two thrown items do once they're on the ground: Grandpa wants to sleep, and the goat looks for whoever is closest to the tank.
// Their numbers are in data/items.csv and the plan is docs/road-items.md. Until the models are imported, two boxes play them.
#include "Items.h"

#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Components/StaticMeshComponent.h"
#include "Crowd.h"
#include "FxField.h"
#include "GameData.h"
#include "RoundGame.h"

namespace
{
	const FLinearColor Loud(1.f, .85f, .3f), Star(1.f, .9f, .15f), Sand(.85f, .72f, .5f);
	constexpr float Shouting = 1.4f, Folding = 2.2f, GoatWakes = .5f, ButtPause = .5f, GoatGoes = 1.5f, Reach = 260.f;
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

void AItemThrower::Land(FBox& B)
{
	B.Clock = B.Quiet = B.Life = 0.f; B.Uses = 0; B.Prey = INDEX_NONE; B.Near = MAX_flt; B.NoGain = 0.f; B.bWoken = false; B.Butted.Reset();
	B.At = B.To;
	if (!bReal) { B.Act = EAct2::Box; return; }
	if (B.Slot) { B.Act = EAct2::Mad; B.Life = 0.f; Round->Noise("GoatLands", B.At); return; }
	B.Act = EAct2::Sleep;
	// Too few people for a shout? Then he goes on sleeping, so a bad throw isn't lost.
	B.bWoken = PeopleNear(B.At, RingOf(0)) >= SleepsBelow;
	B.SeenLandings = Round->News.Landings;
	Round->Noise("GrandpaLands", B.At);
}

void AItemThrower::Grandpa(FBox& B, float Dt)
{
	const bool bFight = Round->GetPhase() == ERoundPhase::Fighting;
	B.Clock += Dt;
	if (B.Act == EAct2::Sleep)
	{
		if (!B.bWoken)
		{
			if (!bFight) { B.Act = EAct2::Leave; B.Clock = 0.f; return; }
			B.Quiet = PeopleNear(B.At, InData(0, "WakeReach")) >= FMath::Max(SleepsBelow, 1) ? B.Quiet + Dt : 0.f;
			// A boost or a big landing right beside him does it too.
			const ABuggyPawn* Car = Round->Car();
			const bool bLanded = Round->News.Landings != B.SeenLandings && Round->News.LastAir > .45f;
			B.SeenLandings = Round->News.Landings;
			const bool bNoise = Car && FVector::Dist2D(Car->GetActorLocation(), B.At) < 800. && (Car->GetState().bBoosting || bLanded);
			if (B.Quiet < InData(0, "WakeSeconds") && !bNoise) { Show(B, 1.f, 1.f + .03f * FMath::Sin(B.Clock * 2.6f), B.Yaw); return; }
			B.bWoken = true; B.Clock = 0.f;
		}
		const float After = ShoutAfter >= 0.f ? ShoutAfter : InData(0, "WorksAfter");
		if (B.Clock < After)
		{
			// He jumps up and fills his lungs.
			if (B.Clock - Dt <= After * .3f && B.Clock > After * .3f) Round->Noise("GrandpaWakes", B.At);
			const float In = FMath::Clamp((B.Clock - After * .5f) / FMath::Max(After * .5f, .01f), 0.f, 1.f);
			Show(B, 1.f + .12f * In, 1.f + .25f * In, B.Yaw);
			return;
		}
		B.Act = EAct2::Shout; B.Clock = 0.f;
		const float Ring1 = RingOf(0);
		for (FSurfer* S : Round->Crowd()->Gather(Flat(B.At), Ring1 * 100.f)) if (!S->bDead) Hit(0, *S, (S->Flat() - Flat(B.At)).GetSafeNormal());
		for (int32 k = 1; k <= 3; ++k) Round->Fx()->Ring(B.At + FVector(0, 0, 30.f * k), Ring1 * 100.f * k / 3.f, Loud, .25f + .15f * k);
		Round->Noise("GrandpaShouts", B.At, 1.3f);
		if (Round->Car()) Round->Car()->Shake(FMath::GetMappedRangeValueClamped(FVector2f(600.f, 3000.f), FVector2f(.7f, 0.f), (float)FVector::Dist2D(Round->Car()->GetActorLocation(), B.At)));
		return;
	}
	if (B.Act == EAct2::Shout)
	{
		const float Tremble = 1.f - FMath::Clamp(B.Clock / Shouting, 0.f, 1.f);
		Show(B, 1.1f, 1.f + .2f * Tremble + .06f * FMath::Sin(B.Clock * 70.f) * Tremble, B.Yaw);
		if (B.Clock > Shouting) { B.Act = EAct2::Leave; B.Clock = 0.f; Round->Noise("GrandpaFolds", B.At); }
		return;
	}
	// Folds everything and stomps off, away from the tank.
	if (B.Clock > Folding) { Gone(B); return; }
	if (B.Clock > Folding * .35f)
	{
		const FVector2f Out = (Flat(B.At) - Round->Map().Tank).GetSafeNormal();
		B.Yaw = YawOf(Out);
		B.At += FVector(Out.X, Out.Y, 0) * 370. * Dt; B.At.Z = Height(Flat(B.At), B.At.Z);
	}
	Show(B, FMath::Min(1.f, (Folding - B.Clock) * 3.f), 1.f + .08f * FMath::Abs(FMath::Sin(B.Clock * 9.f)), B.Yaw);
}

const FSurfer* AItemThrower::PickPrey(const FBox& B) const
{
	const double Now = Round->Crowd()->Clock();
	const FSurfer* Best = nullptr; float Least = MAX_flt;
	for (const FSurfer& S : Round->Crowd()->Surfers)
	{
		// Car hunters and flyers are somebody else's business.
		if (S.bDead || S.Info->bHuntsCar || S.Info->bFlies || S.Mood == ESurferMood::Fly || S.Mood == ESurferMood::Held || S.Id == B.Shunned) continue;
		if (const double* When = B.Butted.Find(S.Id); When && Now - *When < 3.0) continue;
		// Protects the tank, but doesn't run across the whole map for one step.
		if (const float Far = S.Left + .5f * FVector2f::Distance(S.Flat(), Flat(B.At)) / 100.f; Far < Least) { Least = Far; Best = &S; }
	}
	return Best;
}

void AItemThrower::GoatRuns(FBox& B, float Dt)
{
	B.Clock += Dt; B.Life += Dt;
	const bool bOver = Round->GetPhase() != ERoundPhase::Fighting || B.Uses >= FMath::RoundToInt(GoatButts) || B.Life > GoatSeconds;
	if (B.Act == EAct2::Leave)
	{
		if (B.Clock > GoatGoes) { Gone(B); return; }
		Show(B, FMath::Min(1.f, (GoatGoes - B.Clock) * 3.f), 1.f, B.Yaw + (B.Clock > .6f ? 180.f : 0.f));
		return;
	}
	if (B.Act == EAct2::Butt)
	{
		// Bounces back a little, and off to the next one.
		Show(B, 1.f, 1.f + .25f * FMath::Sin(FMath::Min(B.Clock / ButtPause, 1.f) * PI), B.Yaw);
		if (B.Clock < ButtPause) return;
		B.Act = EAct2::Mad; B.Clock = GoatWakes;
	}
	if (bOver) { B.Act = EAct2::Leave; B.Clock = 0.f; Round->Noise("GoatLeaves", B.At); return; }
	const FSurfer* Prey = B.Act == EAct2::Run ? Round->Crowd()->Surfers.FindByPredicate([&B](const FSurfer& S) { return S.Id == B.Prey && !S.bDead && S.Mood != ESurferMood::Fly && S.Mood != ESurferMood::Held; }) : nullptr;
	if (!Prey)
	{
		B.Act = EAct2::Mad;
		if (B.Clock < GoatWakes) { Show(B, 1.f, 1.f + .1f * FMath::Sin(B.Clock * 40.f), B.Yaw); return; }
		Prey = PickPrey(B);
		B.Shunned = INDEX_NONE;
		// Nobody there: he stands and scrapes the ground.
		if (!Prey) { Show(B, 1.f, 1.f + .05f * FMath::Abs(FMath::Sin(B.Clock * 5.f)), B.Yaw + 12.f * FMath::Sin(B.Clock * 1.7f)); return; }
		B.Prey = Prey->Id; B.Act = EAct2::Run; B.Clock = 0.f; B.Near = MAX_flt; B.NoGain = 0.f;
		Round->Noise("GoatMad", B.At, .8f);
	}
	const FVector2f To = Prey->Flat() - Flat(B.At);
	const float Far = To.Size();
	B.Yaw = FMath::FixedTurn(B.Yaw, YawOf(To), 900.f * Dt);
	if (Far < Reach)
	{
		FSurfer* S = Round->Crowd()->Surfers.FindByPredicate([&B](const FSurfer& X) { return X.Id == B.Prey; });
		B.Butted.Add(B.Prey, Round->Crowd()->Clock());
		++B.Uses; B.Act = EAct2::Butt; B.Clock = 0.f;
		const FVector At = S->Pos + FVector(0, 0, 130);
		// Back the way he came, on the road and off it
		Hit(1, *S, Round->Crowd()->Uphill(*S));
		Round->Fx()->Burst(At, 10, .8f, Star, FLinearColor::White, 2.f, 300.f);
		Round->Fx()->Ring(At - FVector(0, 0, 110), 220.f, Star, .25f);
		Round->Noise("GoatButts", At);
		return;
	}
	// Not getting any closer for a second, for example because of a wall: somebody else, then.
	if (Far < B.Near - 40.f) { B.Near = Far; B.NoGain = 0.f; } else if ((B.NoGain += Dt) > 1.f) { B.Shunned = B.Prey; B.Prey = INDEX_NONE; B.Act = EAct2::Mad; B.Clock = GoatWakes; }
	const FVector2f Step = To / Far * FMath::Min(GoatSpeed * 100.f * Dt, Far);
	B.At += FVector(Step.X, Step.Y, 0); B.At.Z = Height(Flat(B.At), B.At.Z);
	const float Hop = FMath::Abs(FMath::Sin(B.Life * 11.7f));
	if (Hop < .12f) Round->Fx()->Puff(B.At, 34.f, Sand, .35f, .5f, .05f);
	Show(B, 1.f, 1.f + .12f * (Hop - .5f), B.Yaw, 60.f * Hop);
}

void AItemThrower::Gone(FBox& B)
{
	Round->Fx()->Puff(B.At + FVector(0, 0, 60), 120.f, Sand, .5f, .6f, .05f);
	B.bUsed = false;
	if (B.Mesh) B.Mesh->SetVisibility(false);
}

void AItemThrower::Show(FBox& B, float Size, float Tall, float Yaw, float Up)
{
	if (!B.Mesh) return;
	const float S = SizeOf(B.Slot) * Size;
	B.Mesh->SetWorldTransform(FTransform(FRotator(0, Yaw, 0), B.At + FVector(0, 0, S * Tall * 50.f + Up), FVector(S, S * (B.Slot ? .6f : 1.f), S * Tall)));
}
