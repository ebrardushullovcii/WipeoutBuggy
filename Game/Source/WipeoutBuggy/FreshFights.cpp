// The five fights of the new maps' bosses, one after the other: lobster, hen, suitcase, clock, mouse. What they share is in FreshBosses.cpp.
// Frames are those of the art, 30 a second, the first one is 1. The numbers in Num() are only for a table without that row.
#include "Crowd.h"
#if defined(WB_FRESH_BOSSES) // from Crowd.h, once docs/new-bosses/hooks.patch is in
#include "FreshBosses.h"
#include "Arsenal.h"
#include "BuggyPawn.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "FxField.h"
#include "GameData.h"
#include "MapTrick.h"
#include "MergedTowers.h"
#include "RoundGame.h"
#include "ShoreKit.h"
#include "TowerActor.h"

namespace
{
	constexpr float Art30 = 1.f / 30.f;
	const FLinearColor Butter(1.f, .62f, .08f), Leather(.4f, .13f, .03f), Pink(1.f, .05f, .3f), EggWhite(.95f, .88f, .75f), Ink(.02f, .03f, .1f), Gold(1.f, .55f, .08f), Cheese(1.f, .6f, .08f), Dust(.8f, .6f, .3f);
	const TCHAR* RingPieces[] = { TEXT("Gouda_Ring_Cheese_A"), TEXT("Gouda_Ring_DeckChair"), TEXT("Gouda_Ring_ParkingMeter"), TEXT("Gouda_Ring_Cheese_B"), TEXT("Gouda_Ring_Surfer"), TEXT("Gouda_Ring_PedalBoat"), TEXT("Gouda_Ring_Popcorn"), TEXT("Gouda_Ring_Cheese_C"), TEXT("Gouda_Ring_Satellite"), TEXT("Gouda_Ring_Goldfish") };
	/** What the round writes down for a hit that the car did with its own metal. */
	FDamageFrom ByCar() { return { INDEX_NONE, "Ram" }; }
}

// ================================================================ what hits them

float FFreshBosses::Takes(FSurfer& S, float Damage, const FDamageFrom& From)
{
	if (bOnlyLooks) return S.Info->bBoss ? FMath::Min(Damage, S.MaxHealth * .08f) : Damage; // and no single hit may end a boss's visit
	if (!Knows(S)) return Damage;
	FMind& M = Meet(S);
	if (!M.bArrived) return Damage * 0.5f;
	const bool bLoud = Damage > S.MaxHealth * 0.002f && Dice.FRand() < 0.15f;
	switch (M.Who)
	{
	case EFreshBoss::Lobster:
		if (bLoud) Round->Noise(M.bDown ? "ThermidorHurt" : "ThermidorHit", S.Pos);
		return Damage * M.Taken;
	case EFreshBoss::Hen:
	{
		const FVector2f To = (Round->SourceOf(From) - S.Flat()).GetSafeNormal();
		const bool bBehind = FVector2f::DotProduct(To, Forward(S)) < -0.5f;
		if (bLoud) Round->Noise(bBehind ? "BrendaBehind" : "BrendaHurt", S.Pos);
		return Damage * M.Taken * (bBehind ? Num(M.Who, TEXT("BehindTaken"), 1.3f) : 1.f);
	}
	case EFreshBoss::Baggage:
	{
		if (M.Does == "Burst_1" || M.Does == "Burst_2") return 0.f;
		if (bLoud) Round->Noise(M.Stage == 2 ? "BaggageYap" : M.Stage == 1 ? "BaggageShell" : "BaggageHurt", S.Pos);
		Damage *= M.Taken;
		// Nobody gets shot straight through two suitcases. The next one has to come out first.
		if (M.Stage < 2) Damage = FMath::Min(Damage, FMath::Max(S.Health - S.MaxHealth * Num(M.Who, M.Stage ? TEXT("MiddleUntil") : TEXT("BigUntil"), M.Stage ? .18f : .5f), 0.f));
		return Damage;
	}
	case EFreshBoss::Clock:
		if (bLoud) Round->Noise("KlausHurt", S.Pos);
		return Damage * M.Taken;
	case EFreshBoss::Mouse:
	{
		const bool bBelly = M.bDown || M.Does == "Float", bOpen = bBelly || Left(M) < FMath::RoundToInt(Num(M.Who, TEXT("RingHolds"), 4.f));
		if (bLoud) Round->Noise(bBelly ? "GoudaBelly" : bOpen ? "GoudaHurt" : "GoudaBlock", S.Pos);
		if (bOpen) return Damage * M.Taken;
		// The ring takes the rest, and that costs it a piece now and then.
		const float Piece = S.MaxHealth * FMath::Max(Num(M.Who, TEXT("PieceHealth"), .04f), .001f);
		for (M.Broken += Damage; M.Broken >= Piece && Left(M) > 0; M.Broken -= Piece)
		{
			TArray<int32> There;
			for (int32 i = 0; i < M.Ring.Num(); ++i) if (M.Ring[i]) There.Add(i);
			BreakPiece(S, M, There[Dice.RandRange(0, There.Num() - 1)]);
		}
		return Damage * Num(M.Who, TEXT("RingTaken"), .4f);
	}
	default: return Damage;
	}
}

bool FFreshBosses::Pushed(FSurfer& S, float Metres, const FVector2f& Direction, int32 ByTower, bool bForce)
{
	if (!Knows(S) || Metres <= 0.f) return false;
	FMind& M = Meet(S);
	if (!M.bArrived) return false;
	if (M.Who == EFreshBoss::Lobster && !M.bDown && M.Does != "Tip_Up")
	{
		// Water and wind roll him like anything else on wheels, but not again and again, or he would never arrive.
		if (const float* Rest = M.Rest.Find("Water"); Rest && *Rest > 0.f) return true;
		M.Rest.Add("Water", Num(M.Who, TEXT("RollRest"), 10.f));
		const ATowerActor* T = Round->Tower(ByTower);
		FVector2f Way = Direction;
		if (T && Way.IsNearlyZero()) Way = S.Flat() - FVector2f(T->GetActorLocation().X, T->GetActorLocation().Y);
		if (Way.IsNearlyZero()) Way = -Forward(S);
		S.PushRest = Now() + Round->Rule("PushRestSeconds");
		StartRoll(S, M, Way.GetSafeNormal(), Num(M.Who, TEXT("RollWater"), 6.f));
		return true;
	}
	// The ski valley's avalanche pushes bosses without a tower behind it. It fills the clock.
	if (M.Who == EFreshBoss::Clock && bForce && ByTower == INDEX_NONE && Round->MapName() == "Ski")
	{
		if (M.Does != "Stopped") { Do(S, M, "Stopped"); Round->Noise("KlausStopped", S.Pos); }
		M.Snow = Num(M.Who, TEXT("SnowSeconds"), 8.f);
		return true;
	}
	return false;
}

void FFreshBosses::MeetsCar(FSurfer& S)
{
	ABuggyPawn* C = Car();
	if (!C || S.bDead) return;
	FMind& M = Meet(S);
	if (M.Does == "Hang" || M.Does == "Air" || M.Does == "Float") return;
	const FVector D = C->GetActorLocation() - S.Pos;
	const FVector2f F = Forward(S);
	const float X = D.X * F.X + D.Y * F.Y, Y = D.Y * F.X - D.X * F.Y, Speed = CarSpeed();
	if (M.Who == EFreshBoss::Clock && !(S.Smash > 0.f && Now() < S.FrozenUntil))
	{
		// There's room for a car between his legs, and that's where the pendulum swings.
		if (FMath::Abs(Y) < 185.f && D.Z > -200.f && D.Z < 520.f) { if (FMath::Abs(X) < 260.f && Speed > 4.f) HitPendulum(S, M); return; }
	}
	if (Now() < S.RammedUntil) return;
	float Long = 300.f, Wide = 260.f, High = 900.f;
	switch (M.Who)
	{
	case EFreshBoss::Lobster: Long = 480.f; Wide = 330.f; break;
	case EFreshBoss::Baggage: Long = M.Stage == 0 ? 250.f : M.Stage == 1 ? 170.f : 80.f; Wide = M.Stage == 0 ? 475.f : M.Stage == 1 ? 300.f : 130.f; High = M.Stage == 2 ? 240.f : 700.f; break;
	case EFreshBoss::Clock: Long = 200.f; Wide = 330.f; High = 400.f; break;
	case EFreshBoss::Mouse: Long = Wide = 480.f; break;
	default: break;
	}
	if (FMath::Abs(X) > Long + 150.f || FMath::Abs(Y) > Wide + 110.f || D.Z < -300.f || D.Z > High) return;
	S.RammedUntil = Now() + (M.Stage == 2 && M.Who == EFreshBoss::Baggage ? 0.7 : 1.2);
	if (C->GetState().GroundedWheels == 0 && C->GetState().AirTime > .4f && C->GetState().Velocity.Z < 0.) Round->News.bOnBoss = true;
	const bool bSide = FMath::Abs(X) / Long < FMath::Abs(Y) / Wide;
	const FVector2f Out = bSide ? FVector2f(-F.Y, F.X) * FMath::Sign(Y) : F * FMath::Sign(X);
	const FCarInfo& Info = Round->CarStats();
	if (S.Smash > 0.f && Now() < S.FrozenUntil && Speed > Info.RamMinSpeed * 0.8f)
	{
		// Frozen solid by Absolute Zero, the same as for the other bosses.
		const float Damage = S.Smash;
		S.Smash = 0.f;
		Crowd->Hurt(S, Damage, { S.FrozenBy, NAME_None });
		S.FrozenUntil = S.StopUntil = Now();
		Round->BossSmashed(S.Pos);
		if (!S.bDead) C->Toss(FVector(Out.X * 700.f, Out.Y * 700.f, 520.f));
		return;
	}
	if (Speed > Info.RamMinSpeed * 0.8f)
	{
		const bool bSmall = M.Who == EFreshBoss::Baggage && M.Stage == 2;
		// The small suitcase is for hunting: every hit takes the same bite, whatever the car.
		const float Damage = bSmall ? S.MaxHealth * Num(M.Who, TEXT("MiddleUntil"), .18f) * Num(M.Who, TEXT("SmallRam"), .34f) : Info.RamDamage * Speed / FMath::Max(C->Tuning().TopSpeed, 1.f);
		Crowd->Hurt(S, Damage, ByCar());
		if (!bSmall) Round->HurtCar(S.Info->RamHurtsCar * Info.RamDamageTaken, S.Info->Name.ToString() + TEXT(" rammed"));
		Round->Noise("Ram", C->GetActorLocation());
		if (S.bDead) return;
		if (M.Who == EFreshBoss::Lobster && M.bArrived && bSide && !M.bDown && M.Does != "Tip_Up" && Speed >= Num(M.Who, TEXT("RollFrom"), 10.f))
		{
			StartRoll(S, M, -Out, Num(M.Who, TEXT("RollCar"), 18.f));
			C->Bump(0.5f, 3.f);
			return;
		}
		if (bSmall) { C->Bump(0.85f, 3.f); return; }
	}
	C->Toss(FVector(Out.X * 850.f, Out.Y * 850.f, 300.f));
	Round->FoamPuff(C->GetActorLocation(), 1.f);
}

// ================================================================ Lord Thermidor: billiards

void FFreshBosses::StartRoll(FSurfer& S, FMind& M, const FVector2f& Way, float Metres)
{
	if (M.Stage == 2) Metres *= Num(M.Who, TEXT("RollBroken"), 1.5f);
	const FVector2f F = Forward(S);
	const FName Clip = Way.Y * F.X - Way.X * F.Y > 0.f ? FName("Slide_R") : FName("Slide_L");
	M.RollWay = Way; M.Rolls = Metres;
	if (M.Does != Clip) { Do(S, M, Clip); Round->Noise("ThermidorSqueak", S.Pos); }
	// He leaves the tank or the tower alone until he has found his way back.
	if (S.Mood == ESurferMood::HitTank || S.Mood == ESurferMood::HitTower) FromHere(S);
}

void FFreshBosses::RollOn(FSurfer& S, FMind& M)
{
	Over(S, M);
	FromHere(S);
	// Back to the road on a slant and not straight across, so that rolling costs him time but no ground.
	const FRoad& R = Round->Map().Roads[S.Road];
	const float Aside = FVector2f::Distance(R.At(S.Along), S.Flat()) / 100.f;
	S.Along = FMath::Min(S.Along + Aside * .8f, FMath::Max(R.Length() - 14.f, S.Along));
}

bool FFreshBosses::Lobster(FSurfer& S, FMind& M, float Dt)
{
	const auto N = [&M](const TCHAR* Stat, float Or) { return Num(M.Who, Stat, Or); };
	M.Taken = N(TEXT("WheelsTaken"), .5f);
	M.bDown = false;

	// ---- on his back
	if (M.Does == "Tip" || M.Does == "Belly_Loop")
	{
		M.bDown = true;
		if (M.Does == "Belly_Loop" || M.Time > 17.f * Art30) M.Taken = N(TEXT("BellyTaken"), 2.f);
		Settle(S, Dt);
		if (M.Does == "Tip") { if (M.Time >= 29.f * Art30) { Do(S, M, "Belly_Loop"); M.bDown = true; } }
		else if (M.Time >= N(TEXT("BellySeconds"), 6.f)) { Do(S, M, "Tip_Up"); M.Rest.Add("Tip", N(TEXT("TipRest"), 12.f)); }
		return true;
	}
	if (M.Does == "Tip_Up") { Settle(S, Dt); if (M.Time >= 35.f * Art30) RollOn(S, M); return true; }

	// ---- the deck leans, and he goes
	const FVector2f Low = Pull();
	const float Degrees = FMath::RadiansToDegrees(FMath::Asin(FMath::Clamp(Low.Size() / 981.f, 0.f, 1.f)));
	if (Degrees < 0.6f) M.Leant = M.Gives = 0.f;
	else if (Degrees > M.Leant + 0.02f)
	{
		const float More = (Degrees - M.Leant) / 6.f * N(TEXT("RollLean"), 14.f);
		M.Leant = Degrees;
		const FVector2f Way = Low.GetSafeNormal();
		const float* Rest = M.Rest.Find("Lean");
		if (M.Rolls > 0.f && FVector2f::DotProduct(M.RollWay, Way) > 0.3f) M.Rolls += More;
		else if (!Rest || *Rest <= 0.f)
		{
			// The wheels let go every 2 degrees, so he goes in a few long rolls and not in a hundred tiny ones.
			M.Gives += More;
			if (M.Gives >= N(TEXT("RollLean"), 14.f) * .32f) { const float Far = M.Gives; M.Gives = 0.f; StartRoll(S, M, Way, Far); }
		}
	}

	// ---- rolling
	if (M.Rolls > 0.f)
	{
		const float Speed = FMath::Clamp(FMath::Sqrt(2.f * 5.f * M.Rolls), 1.5f, 16.f), Step = Speed * Dt;
		const bool bButter = Puddles.ContainsByPredicate([&](const FPuddle& P) { return Now() >= P.Since && FVector::Dist2D(P.At, S.Pos) < P.Radius + 200.f; });
		M.Rolls -= Step / (bButter ? FMath::Max(N(TEXT("RollButter"), 2.f), 0.1f) : 1.f);
		const FVector2f Ahead = S.Flat() + M.RollWay * (Step * 100.f + 400.f);
		const bool bBlocked = Crowd->Grid.CanWalk(S.Flat()) ? !Crowd->Grid.CanWalk(Ahead) : !FShore::Straight(*Round, S.Pos, FVector(Ahead.X, Ahead.Y, S.Pos.Z), 140.f);
		bool bSolid = bBlocked || FVector2f::Distance(Ahead, Round->Map().Tank) < 1050.f;
		for (const ATowerActor* T : Round->AllTowers())
			if (T)
			{
				const FVector2f D = FVector2f(T->GetActorLocation().X, T->GetActorLocation().Y) - S.Flat();
				bSolid |= D.Size() < T->Girth() * 0.7f + 420.f && FVector2f::DotProduct(D, M.RollWay) > 0.f;
			}
		if (bSolid)
		{
			M.Rolls = M.Gives = 0.f;
			M.Rest.Add("Lean", 5.f); // already leans on something
			const float* Rest = M.Rest.Find("Tip");
			if (Speed > 2.5f && (!Rest || *Rest <= 0.f)) { Do(S, M, "Tip"); M.bDown = true; Round->Noise("ThermidorTip", S.Pos); Round->FoamPuff(S.Pos + FVector(0, 0, 200), 2.f); }
			else { Round->Noise("ThermidorBump", S.Pos); RollOn(S, M); }
			return true;
		}
		S.Pos.X += M.RollWay.X * Step * 100.f; S.Pos.Y += M.RollWay.Y * Step * 100.f;
		Settle(S, Dt);
		// Whoever stands in the way is flat. They're his own people.
		if (Speed > 3.f)
			for (FSurfer* O : Crowd->Gather(S.Flat(), 380.f))
				if (!O->Info->bBoss && O->Mood != ESurferMood::Fly && O->Mood != ESurferMood::Held && !Crowd->InAir(*O))
				{
					Crowd->KnockDown(*O, FVector(M.RollWay.X, M.RollWay.Y, 0) * Speed * 90.f + FVector(0, 0, 380));
					Crowd->Hurt(*O, N(TEXT("RollDamage"), 60.f), ByCar());
				}
		if (M.Rolls <= 0.f) { M.Rolls = 0.f; RollOn(S, M); }
		return true;
	}
	if (M.Does == "Slide_L" || M.Does == "Slide_R") RollOn(S, M);

	// ---- his three attacks
	const FVector2f To = ToCar(S);
	if (M.Does == "Snip")
	{
		const ATowerActor* T = To.Size() < 1700.f ? nullptr : ClosestTower(S.Pos, 15.f, false);
		const FVector2f Look = T ? FVector2f(T->GetActorLocation().X, T->GetActorLocation().Y) - S.Flat() : To;
		Settle(S, Dt);
		if (M.Time < 30.f * Art30) TurnTo(S, Look, 90.f, Dt);
		if (M.Time < 39.f * Art30) Mark(M, 4.f, N(TEXT("SnipReach"), 10.f), 2.5f, M.Time / (39.f * Art30));
		if (Frame(M, 14.f) || Frame(M, 26.f)) Round->Noise("ThermidorClack", S.Pos);
		if (Frame(M, 40.f)) Strike(S, 4.f, N(TEXT("SnipReach"), 10.f), 2.5f, N(TEXT("SnipDamage"), 16.f), 900.f, N(TEXT("SnipTower"), 45.f), "ThermidorSnip");
		if (M.Time >= 71.f * Art30) { ++M.Strikes; Over(S, M); M.Rest.Add("Snip", M.Stage == 2 && M.Strikes % 2 ? 0.05f : N(TEXT("SnipEvery"), 5.f)); }
		return true;
	}
	if (M.Does == "Butter")
	{
		Settle(S, Dt);
		if (M.Time < 30.f * Art30) TurnTo(S, To, 70.f, Dt);
		if (Frame(M, 36.f))
		{
			const FVector2f P = S.Flat() + Forward(S) * 950.f;
			Puddles.Add({ FVector(P.X, P.Y, Crowd->Ground(P, S.Pos.Z + 200.f)), Now(), Now() + N(TEXT("ButterSeconds"), 10.f), N(TEXT("ButterWide"), 10.f) * 50.f });
			Round->Noise("ThermidorButter", S.Pos);
		}
		if (M.Time >= 59.f * Art30) Over(S, M);
		return true;
	}
	if (M.Does == "Ring")
	{
		Settle(S, Dt);
		if (Frame(M, 12.f) || Frame(M, 24.f) || Frame(M, 36.f)) Round->Noise("ThermidorBell", S.Pos);
		if (Frame(M, 45.f)) WaitersDue.Add({ S.Id, FMath::RoundToInt(N(TEXT("Waiters"), 6.f)) });
		if (M.Time >= 59.f * Art30) Over(S, M);
		return true;
	}
	if (M.Asked == "Tip") { Do(S, M, "Tip"); M.bDown = true; Round->Noise("ThermidorTip", S.Pos); return true; }
	if (S.bSwinging) return false;
	const bool bWalks = ACrowd::IsWalking(S);
	if (Wants(M, "Ring", bWalks && M.Stage > 0)) { Do(S, M, "Ring"); M.Rest.Add("Ring", N(TEXT("RingEvery"), 22.f)); return true; }
	if (Wants(M, "Butter", bWalks && To.Size() < 4500.f && S.Along > 12.f)) { Do(S, M, "Butter"); M.Rest.Add("Butter", N(TEXT("ButterEvery"), 15.f)); return true; }
	const bool bCarClose = CarDown() && To.Size() < N(TEXT("SnipReach"), 10.f) * 100.f + 100.f;
	if (Wants(M, "Snip", bCarClose || (bWalks && ClosestTower(S.Pos, N(TEXT("SnipReach"), 10.f) + 1.f, false)))) { Do(S, M, "Snip"); return true; }
	return false;
}

void FFreshBosses::RunWaiters()
{
	if (Round->IsOver()) { WaitersDue.Reset(); return; }
	if (WaitersDue.IsEmpty()) return;
	const TArray<FWaiterOrder> Orders = MoveTemp(WaitersDue);
	WaitersDue.Reset();
	for (const FWaiterOrder& Order : Orders)
	{
		if (Order.Count <= 0) continue;
		const FSurfer* Him = ById(Order.BossId);
		const int32 Count = Order.Count, Lord = Order.BossId;
		if (!Him || Him->bDead) continue;
		// Adding surfers moves the list, so everything about him is taken down first.
		const FVector2f At = Him->Flat();
		const float Z = Him->Pos.Z, Along = Him->Along, Health = HealthForOthers(*Him), Hits = Him->Hits, Heals = Num(EFreshBoss::Lobster, TEXT("WaiterHeals"), .01f);
		const int32 Road = Him->Road;
		for (int32 i = WaiterCalls.Num() - 1; i >= 0; --i)
			if (WaiterCalls[i].BossId == Lord) { Crowd->StopAttracting(WaiterCalls[i].Call); WaiterCalls.RemoveAtSwap(i); }
		FAttraction A;
		A.Kind = "Waiter"; A.At = FVector(At.X, At.Y, Z); A.bPulls = false; A.Holds = 99; A.Ring = 4.5f; A.Speed = 1.5f; A.Stay = .2f; A.Rest = 0.f; A.Walk = 20.f; A.Seconds = 21.f;
		A.Where = [this, Lord] { const FSurfer* H = ById(Lord); return H ? H->Pos : FVector::ZeroVector; };
		A.Arrives = [this, Lord, Heals](FSurfer& W)
		{
			if (FSurfer* H = ById(Lord); H && !H->bDead)
			{
				// Never back over the two thirds or the third he is already below.
				const FMind* Mind = Find(*H);
				const float Most = H->MaxHealth * (Mind && Mind->Stage == 2 ? .33f : .66f);
				if (H->Health < Most) H->Health = FMath::Min(H->Health + H->MaxHealth * Heals, Most);
				Round->Fx()->Ring(H->Pos + FVector(0, 0, 60), 600.f, FLinearColor(.2f, 1.f, .4f), .5f);
				Round->Noise("ThermidorBell", H->Pos, .5f, 1.4f);
			}
			Crowd->Leave(W, .3f);
		};
		const int32 Call = Crowd->Attract(MoveTemp(A));
		WaiterCalls.Add({ Lord, Call });
		for (int32 i = 0; i < Count; ++i)
		{
			const float Turn = (i + .5f) / Count * 2.f * PI;
			FVector2f P = At + FVector2f(FMath::Cos(Turn), FMath::Sin(Turn)) * 2600.f;
			if (!Crowd->Grid.CanWalk(P)) P = At + (P - At) * .5f;
			FSurfer& W = Crowd->Spawn("Surfer", Road, Along, 0.f, Health, Hits);
			W.Pos = W.Was = FVector(P.X, P.Y, Crowd->Ground(P, Z + 300.f));
			Crowd->Lure(W, Call);
		}
	}
}

// ================================================================ Big Brenda: eggs and lines

bool FFreshBosses::SeesLine(const FSurfer& S, FMind& M) const
{
	const float Long = Num(M.Who, TEXT("LineLength"), 14.f) * 100.f, Fast = FMath::Max(Num(M.Who, TEXT("LineSpeed"), 12.f), 1.f), Close = Num(M.Who, TEXT("LineWithin"), 12.f) * 100.f;
	if (Trail.Num() < 4 || CarSpeed() < Fast || !CarDown() || Now() - Trail.Last().When > .4) return false;
	const FStepped B = Trail.Last();
	int32 i = Trail.Num() - 2;
	while (i > 0 && FVector2f::Distance(Trail[i].At, B.At) < Long) --i;
	const FStepped A = Trail[i];
	const FVector2f Line = B.At - A.At;
	if (Line.Size() < Long || B.When - A.When > Long / 100.f / Fast * 1.4f) return false;
	const FVector2f U = Line.GetSafeNormal();
	for (int32 k = i; k < Trail.Num(); ++k) { const FVector2f D = Trail[k].At - A.At; if (FMath::Abs(D.X * U.Y - D.Y * U.X) > 90.f) return false; } // a curve is no line
	const FVector2f F = Forward(S), Beak = S.Flat() + F * 710.f;
	for (float K = 0.f; K <= 1.f; K += .125f)
	{
		const FVector2f P = A.At + Line * K;
		if (FVector2f::Distance(P, Beak) < Close && FVector2f::DotProduct(P - S.Flat(), F) > 250.f) { M.LineA = A.At; M.LineB = B.At; return true; }
	}
	return false;
}

bool FFreshBosses::Hen(FSurfer& S, FMind& M, float Dt)
{
	const auto N = [&M](const TCHAR* Stat, float Or) { return Num(M.Who, Stat, Or); };
	M.Taken = 1.f; M.bDown = false;
	const FVector2f To = ToCar(S), F = Forward(S);

	// How far the car has come around her without turning back.
	const float Angle = FMath::RadiansToDegrees(FMath::Atan2(To.Y, To.X));
	const float Turned = M.bHasCarAngle ? FMath::FindDeltaAngleDegrees(M.CarAngle, Angle) : 0.f;
	M.CarAngle = Angle; M.bHasCarAngle = true;
	if (To.Size() > 4500.f || CarSpeed() < 4.f || (Turned * M.Around < 0.f && FMath::Abs(Turned) > .5f)) M.Around = 0.f;
	else M.Around += Turned;

	// ---- cross-eyed
	if (M.Does == "Stare_In" || M.Does == "Stare_Loop")
	{
		M.bDown = true; M.Taken = N(TEXT("StareTaken"), 1.75f);
		Settle(S, Dt);
		TurnTo(S, (M.LineA + M.LineB) * .5f - S.Flat(), 240.f, Dt);
		if (M.Does == "Stare_In") { if (M.Time >= 13.f * Art30) { Do(S, M, "Stare_Loop"); M.bDown = true; } }
		else if (M.Time >= N(TEXT("StareSeconds"), 5.f)) { Do(S, M, "Stare_Out"); M.Rest.Add("Stare_In", N(TEXT("StareRest"), 14.f)); }
		return true;
	}
	if (M.Does == "Stare_Out") { Settle(S, Dt); if (M.Time >= 19.f * Art30) Over(S, M); return true; }
	if (M.Does == "Lifted")
	{
		Settle(S, Dt);
		if (Frame(M, 64.f))
		{
			Round->Noise("BrendaDrops", S.Pos); Round->FoamPuff(S.Pos, 2.5f);
			Crowd->Hurt(S, S.MaxHealth * N(TEXT("LiftDamage"), .06f), ByCar());
			if (S.bDead) return true;
		}
		if (M.Time >= 89.f * Art30) Over(S, M);
		return true;
	}

	// ---- what she does herself
	if (M.Does == "Lay")
	{
		Settle(S, Dt);
		if (Frame(M, 46.f))
		{
			const int32 Most = FMath::RoundToInt(N(TEXT("EggsMost"), 5.f)), Count = FMath::Min(M.Stage + 1, Most - Eggs.Num());
			for (int32 i = 0; i < Count; ++i)
			{
				const FVector2f Way = (-F).GetRotated((i - (Count - 1) * .5f) * 50.f + Dice.FRandRange(-25.f, 25.f));
				const float Far = Dice.FRandRange(.5f, 1.f) * N(TEXT("EggRolls"), 16.f), V = FMath::Sqrt(2.f * 300.f * Far * 100.f); // held back by 3 m/s2
				const FVector2f P = S.Flat() - F * 490.f; // where it comes out of her
				Eggs.Add({ FVector(P.X, P.Y, Crowd->Ground(P, S.Pos.Z + 200.f)), FVector(Way.X * V, Way.Y * V, 0), Now() + N(TEXT("EggHatches"), 9.f), S.Road, S.Along, HealthForOthers(S), S.Hits });
			}
			Round->Noise("BrendaLay", S.Pos);
		}
		if (M.Time >= 74.f * Art30) Over(S, M);
		return true;
	}
	if (M.Does == "Peck")
	{
		Settle(S, Dt);
		if (M.Time < 26.f * Art30) TurnTo(S, To, 100.f, Dt);
		static const float Hits[3] = { 32.f, 44.f, 56.f }, Fars[3] = { 7.f, 9.f, 11.f };
		for (int32 i = 0; i < 3; ++i)
		{
			if (M.Count == i && M.Time < (Hits[i] - 1.f) * Art30) { Mark(M, Fars[i] - 1.5f, Fars[i] + 1.5f, 1.5f, i ? .7f : M.Time / (31.f * Art30)); break; }
			if (Frame(M, Hits[i])) { M.Count = i + 1; Strike(S, Fars[i] - 1.5f, Fars[i] + 1.5f, 1.5f, N(TEXT("PeckDamage"), 8.f), 500.f, N(TEXT("PeckTower"), 18.f), "BrendaPeck"); }
		}
		if (M.Time >= 71.f * Art30) Over(S, M);
		return true;
	}
	if (M.Does == "Flap")
	{
		Settle(S, Dt);
		const float Reach = N(TEXT("FlapReach"), 26.f) * 100.f;
		if (M.Time < 30.f * Art30) TurnTo(S, To, 80.f, Dt);
		if (M.Time < 36.f * Art30) Mark(M, 0.f, Reach / 100.f, 7.f, M.Time / (36.f * Art30) * .5f);
		if (Frame(M, 2.f)) Round->Noise("KeithCrows", S.Pos);
		if (Frame(M, 37.f))
		{
			Round->Noise("BrendaFlap", S.Pos);
			if (FMapTrick* Is = FMapTrick::Get()) Is->Flatten(S.Flat() + F * 300.f, S.Flat() + F * Reach, 700.f);
			for (FSurfer* O : Crowd->Gather(S.Flat() + F * Reach * .5f, Reach * .5f))
				if (!O->Info->bBoss && !Crowd->InAir(*O) && O->Mood != ESurferMood::Fly) Crowd->KnockDown(*O, FVector(F.X * 1100.f, F.Y * 1100.f, 420.f));
		}
		if (M.Time > 36.f * Art30 && M.Time < 95.f * Art30)
		{
			const float Ahead = FVector2f::DotProduct(To, F), Aside = FMath::Abs(To.X * F.Y - To.Y * F.X);
			if (Ahead > 0.f && Ahead < Reach && Aside < 700.f) Feels.Push += FVector(F.X, F.Y, 0) * N(TEXT("FlapPush"), 18.f) * 100.f * (1.f - .5f * Ahead / Reach);
			if (Dice.FRand() < Dt * 18.f && Feathers.Num() < 36)
			{
				const FVector2f P = S.Flat() + F * Dice.FRandRange(280.f, 750.f) + FVector2f(-F.Y, F.X) * Dice.FRandRange(-450.f, 450.f);
				const FVector Start(P.X, P.Y, S.Pos.Z + Dice.FRandRange(120.f, 520.f));
				const FVector Gust = (FVector(F.X, F.Y, 0) + FVector(-F.Y, F.X, 0) * Dice.FRandRange(-.22f, .22f)) * Dice.FRandRange(1600.f, 2400.f) + FVector(0, 0, Dice.FRandRange(60.f, 260.f));
				if (bArt && Art.Has("Brenda_Feather"))
					Feathers.Add({ Start, Gust, FRotator(Dice.FRandRange(-40.f, 40.f), Dice.FRandRange(0.f, 360.f), Dice.FRandRange(-40.f, 40.f)), FRotator(Dice.FRandRange(-320.f, 320.f), Dice.FRandRange(-420.f, 420.f), Dice.FRandRange(-320.f, 320.f)), float(Dice.FRandRange(.75f, 1.35f)), 0.f, float(Dice.FRandRange(.85f, 1.35f)) });
				else
					Round->Fx()->Puff(Start, Dice.FRandRange(18.f, 34.f), EggWhite, .55f, .35f, .05f, Gust);
			}
		}
		if (M.Time >= 99.f * Art30) Over(S, M);
		return true;
	}

	if (M.Stage == 2) S.Boss.Haste = N(TEXT("LastHaste"), 1.25f);
	if (S.bSwinging) return false;
	const bool bWalks = ACrowd::IsWalking(S);
	const float* StareRest = M.Rest.Find("Stare_In");
	if ((!StareRest || *StareRest <= 0.f) && SeesLine(S, M)) { Do(S, M, "Stare_In"); M.bDown = true; return true; }
	if (M.Asked == "Stare_In") { M.LineA = S.Flat() + F * 1100.f + FVector2f(-F.Y, F.X) * 700.f; M.LineB = S.Flat() + F * 1100.f - FVector2f(-F.Y, F.X) * 700.f; Do(S, M, "Stare_In"); M.bDown = true; return true; }
	const bool bCircled = FMath::Abs(M.Around) > 340.f && Round->MapName() == "Corn" && M.LiftedIn != Round->Wave();
	if (Wants(M, "Lifted", bCircled)) { M.Around = 0.f; M.LiftedIn = Round->Wave(); Do(S, M, "Lifted"); Round->Noise("BrendaLift", S.Pos); return true; }
	if (Wants(M, "Flap", M.Stage > 0 && bWalks && To.Size() < N(TEXT("FlapReach"), 26.f) * 100.f)) { Do(S, M, "Flap"); M.Rest.Add("Flap", N(TEXT("FlapEvery"), 18.f)); return true; }
	if (Wants(M, "Lay", bWalks && S.Along > 14.f && Eggs.Num() < FMath::RoundToInt(N(TEXT("EggsMost"), 5.f)))) { Do(S, M, "Lay"); M.Rest.Add("Lay", N(TEXT("EggEvery"), 12.f)); return true; }
	if (Wants(M, "Peck", CarDown() && To.Size() < 1300.f && FVector2f::DotProduct(To.GetSafeNormal(), F) > 0.f)) { Do(S, M, "Peck"); M.Rest.Add("Peck", N(TEXT("PeckEvery"), 6.f)); return true; }
	return false;
}

void FFreshBosses::RunEggs(float Dt)
{
	if (Round->IsOver()) { Eggs.Reset(); return; }
	const ABuggyPawn* C = Car();
	for (int32 i = Eggs.Num() - 1; i >= 0; --i)
	{
		FEgg& E = Eggs[i];
		const float V = E.Vel.Size2D();
		if (V > 5.f)
		{
			const FVector2f P(E.At.X + E.Vel.X * Dt, E.At.Y + E.Vel.Y * Dt);
			if (Crowd->Grid.CanWalk(FVector2f(E.At.X, E.At.Y)) && !Crowd->Grid.CanWalk(P)) E.Vel = FVector::ZeroVector;
			else
			{
				E.At = FVector(P.X, P.Y, Crowd->Ground(P, E.At.Z + 100.f));
				E.Turned += V * Dt / 90.f;
				E.Vel *= FMath::Max(1.f - 300.f * Dt / V, 0.f);
			}
		}
		if (C && FVector::Dist2D(C->GetActorLocation(), E.At) < 210.f && FMath::Abs(C->GetActorLocation().Z - E.At.Z) < 260.f)
		{
			Round->Noise("EggOmelette", E.At);
			Round->Fx()->Burst(E.At + FVector(0, 0, 60), 18, .9f, FLinearColor::White, Gold);
			Round->DropXp(E.At, Num(EFreshBoss::Hen, TEXT("EggXp"), 12.f));
			Litter.Add({ "Brenda_Omelette", E.At, float(Dice.FRandRange(0.f, 360.f)), Now(), Now() + 12., 150.f, Gold });
			Eggs.RemoveAtSwap(i);
			continue;
		}
		if (Now() < E.Hatches) { if (E.Hatches - Now() < 3. && Dice.FRand() < Dt * 1.5f) Round->Noise("EggWobble", E.At, .7f); continue; }
		Round->Noise("EggHatch", E.At);
		Round->Fx()->Burst(E.At + FVector(0, 0, 90), 14, .7f, FLinearColor::White, EggWhite);
		const int32 Count = FMath::RoundToInt(Num(EFreshBoss::Hen, TEXT("EggSurfers"), 6.f));
		for (int32 k = 0; k < Count; ++k)
		{
			const float A = (k + Dice.FRand() * .5f) * 2.f * PI / FMath::Max(Count, 1);
			Crowd->Births.Add({ "SmallSurfer", E.Road, E.Along, E.Health, E.Hits, E.At + FVector(FMath::Cos(A) * 60.f, FMath::Sin(A) * 60.f, 60.f), Now(), FVector(FMath::Cos(A) * 330.f, FMath::Sin(A) * 330.f, 420.f) });
		}
		Litter.Add({ "Brenda_Shell", E.At, float(Dice.FRandRange(0.f, 360.f)), Now(), Now() + 15., 70.f, EggWhite });
		Eggs.RemoveAtSwap(i);
	}
}

// ================================================================ Excess Baggage: three in one

void FFreshBosses::PlaceRamp(bool bBig, const FVector& At, float Yaw, double Until)
{
	Litter.Add({ bBig ? FName("Baggage_Shell_Big") : FName("Baggage_Shell_Middle"), At, Yaw, Now(), Until, bBig ? 450.f : 300.f, bBig ? Leather : FLinearColor(.1f, .5f, .8f) });
	// Flat at the front, 2.6 and 1.8 m high at the back: a board that leans by 15 degrees and sits half in the ground. It lies behind him, so the next one has room.
	TWeakObjectPtr<UStaticMeshComponent>& Ramp = Ramps[bBig ? 0 : 1];
	if (!Ramp.IsValid())
	{
		UStaticMeshComponent* R = NewObject<UStaticMeshComponent>(Crowd);
		R->SetMobility(EComponentMobility::Movable);
		R->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cube.Cube")));
		R->SetVisibility(false);
		R->SetGenerateOverlapEvents(false);
		R->SetCanEverAffectNavigation(false);
		R->SetCollisionObjectType(ECC_WorldDynamic);
		R->SetCollisionResponseToAllChannels(ECR_Ignore);
		R->SetCollisionResponseToChannel(ECC_Vehicle, ECR_Block);
		R->RegisterComponent();
		Crowd->AddInstanceComponent(R);
		Ramp = R;
	}
	Ramp->SetWorldScale3D(bBig ? FVector(9.8, 9.2, .4) : FVector(6.6, 5.9, .4));
	Ramp->SetWorldLocationAndRotation(At + FVector(0, 0, bBig ? 112 : 72), FRotator(-15., Yaw, 0.), false, nullptr, ETeleportType::TeleportPhysics);
	Ramp->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics);
}

bool FFreshBosses::Baggage(FSurfer& S, FMind& M, float Dt)
{
	const auto N = [&M](const TCHAR* Stat, float Or) { return Num(M.Who, Stat, Or); };
	const auto Named = [&M](const TCHAR* Clip) { return FName(*((M.Stage == 0 ? FString() : M.Stage == 1 ? FString(TEXT("Mid_")) : FString(TEXT("Small_"))) + Clip)); };
	M.Taken = 1.f; M.bDown = false;
	const FVector2f To = ToCar(S), F = Forward(S);
	S.Boss.Haste = M.Stage == 0 ? 1.f : (M.Stage == 1 ? N(TEXT("MiddleSpeed"), 4.2f) : N(TEXT("SmallSpeed"), 10.f)) / FMath::Max(S.Info->Speed, .1f);
	if (M.Stage > 0) { S.Weak = M.Stage == 1 ? N(TEXT("MiddleHits"), .6f) : N(TEXT("SmallHits"), .25f); S.WeakUntil = Now() + .5; }

	// The gap to the bumper is horizontal. A grounded car may be on a
	// bridge above us. Check the small shell's height again at contact.
	const auto CanBite = [&](float Gap)
	{
		if (!CarDown() || Round->GapToCar(S.Pos) >= Gap) return false;
		const double Z = Car()->GetActorLocation().Z - S.Pos.Z;
		return Z >= -300. && Z <= 240.;
	};

	// ---- bursting: the next one jumps out
	if (M.Does == "Burst_1" || M.Does == "Burst_2")
	{
		Settle(S, Dt);
		if (Frame(M, 24.f))
		{
			const bool bBig = M.Stage == 0;
			Round->Noise(bBig ? "BaggageBurst" : "BaggageBurstSmall", S.Pos);
			Round->Fx()->Burst(S.Pos + FVector(0, 0, 400), 30, 1.5f, bBig ? Leather : FLinearColor(.1f, .5f, .8f), Pink);
			// The empty one stays as a ramp for a while.
			const FVector2f Behind = S.Flat() - F * (bBig ? 900.f : 600.f);
			PlaceRamp(bBig, FVector(Behind.X, Behind.Y, Crowd->Ground(Behind, S.Pos.Z + 300.f)), S.Yaw, Now() + N(TEXT("ShellSeconds"), 60.f));
			++M.Stage;
			S.Model = M.Stage;
		}
		if (M.Time >= 59.f * Art30) { Over(S, M); FromHere(S); }
		return true;
	}
	if (M.Stage < 2 && S.Health <= S.MaxHealth * (N(M.Stage ? TEXT("MiddleUntil") : TEXT("BigUntil"), M.Stage ? .18f : .5f) + .002f))
	{
		Do(S, M, M.Stage ? FName("Burst_2") : FName("Burst_1"));
		Round->Noise("BaggageLid", S.Pos);
		return true;
	}

	// ---- the attacks
	if (M.Does == "Check_In")
	{
		const float Flies = M.Stage ? 34.f : 42.f;
		Settle(S, Dt);
		if (Frame(M, Flies))
			if (ATowerActor* T = ClosestTower(S.Pos, N(TEXT("PackWithin"), 60.f), true)) { Quiet(*T, .9f + N(TEXT("PackSeconds"), 15.f), true, S.Pos + FVector(0, 0, M.Stage ? 700.f : 1100.f)); Round->Noise("BaggagePack", T->GetActorLocation()); }
		if (M.Time >= (M.Stage ? 49.f : 71.f) * Art30) Over(S, M);
		return true;
	}
	if (M.Does == "Timber")
	{
		Settle(S, Dt);
		if (M.Time < 30.f * Art30) TurnTo(S, To.Size() < 2200.f ? To : F, 55.f, Dt);
		if (M.Time < 43.f * Art30) Mark(M, 0.f, 13.f, 4.5f, M.Time / (43.f * Art30));
		if (Frame(M, 44.f)) { Strike(S, 0.f, 13.f, 4.5f, N(TEXT("TimberDamage"), 22.f), 1000.f, N(TEXT("TimberTower"), 50.f), "BaggageTimber"); Round->Splash(S.Pos + FVector(F.X, F.Y, 0) * 700.f, 2.f); }
		if (M.Time >= 59.f * Art30) { Do(S, M, "Timber_Loop"); M.bDown = true; }
		return true;
	}
	if (M.Does == "Timber_Loop")
	{
		M.bDown = true; M.Taken = N(TEXT("TimberTaken"), 1.5f);
		if (M.Time >= N(TEXT("TimberSeconds"), 3.f)) Do(S, M, "Timber_Up");
		return true;
	}
	if (M.Does == "Timber_Up") { if (M.Time >= 44.f * Art30) Over(S, M); return true; }
	if (M.Does == "Laundry")
	{
		Settle(S, Dt);
		if (M.Time < 22.f * Art30) TurnTo(S, To, 140.f, Dt);
		if (Frame(M, 28.f))
		{
			const int32 Count = FMath::RoundToInt(N(TEXT("Socks"), 10.f));
			for (int32 i = 0; i < Count; ++i)
			{
				const FVector2f Way = F.GetRotated((i + .5f - Count * .5f) * 8.f);
				const float V = Dice.FRandRange(1500.f, 2300.f);
				Socks.Add({ S.Pos + FVector(Way.X * 200.f, Way.Y * 200.f, 420.f), FVector(Way.X * V, Way.Y * V, Dice.FRandRange(120.f, 360.f)) });
			}
			Round->Noise("BaggageSocks", S.Pos);
		}
		if (M.Time >= 53.f * Art30) Over(S, M);
		return true;
	}
	if (M.Does == "Bite")
	{
		Settle(S, Dt);
		TurnTo(S, To, 300.f, Dt);
		if (Frame(M, 19.f))
		{
			if (CanBite(330.f)) { Round->HurtCar(N(TEXT("BiteDamage"), 5.f) * S.Hits, S.Info->Name.ToString(), &S); Round->Noise("BaggageBite", S.Pos); Do(S, M, "Hang"); M.Clip = "Small_Hang"; return true; }
			Round->Noise("BaggageBite", S.Pos);
		}
		if (M.Time >= 29.f * Art30) { Over(S, M); FromHere(S); }
		return true;
	}
	if (M.Does == "Hang")
	{
		// By its teeth on the rear bumper, until you drift, jump, or it has had enough.
		const ABuggyPawn* C = Car();
		const bool bOff = !C || C->GetState().bDrifting || C->GetState().AirTime > .35f || M.Time > N(TEXT("HangSeconds"), 8.f);
		if (bOff) { Over(S, M); S.RammedUntil = Now() + 1.; Settle(S, 1.f); FromHere(S); Round->Noise("BaggageYap", S.Pos); return true; }
		const FVector Back = -C->GetActorForwardVector().GetSafeNormal2D();
		S.Pos = C->GetActorLocation() + Back * (C->Model().Box.X * C->GetSize() + 90.f) - FVector(0, 0, 50);
		S.Yaw = (-Back).Rotation().Yaw;
		if (FMath::FloorToInt(M.Time) > FMath::FloorToInt(M.Was)) Round->HurtCar(N(TEXT("HangDamage"), 1.f) * S.Hits, S.Info->Name.ToString(), &S);
		return true;
	}

	// ---- on a belt it's luggage
	if (S.Mood == ESurferMood::Walk && !S.bSwinging)
	{
		const FRoad& R = Round->Map().Roads[S.Road];
		const FVector2f Moves = Belt(S.Flat());
		if (!Moves.IsNearlyZero(5.f))
		{
			const bool bBack = FVector2f::DotProduct(Moves, R.Forward(S.Along)) < 0.f;
			M.BackFor = bBack ? M.BackFor + Dt : 0.f;
			if (!bBack || M.Stage == 0 || (M.Stage == 1 && M.BackFor < N(TEXT("MiddleNotices"), 4.f)))
			{
				if (M.Clip.IsNone()) { M.Clip = Named(TEXT("Belt")); M.ClipTime = 0.f; }
				const FVector2f Spot = R.At(S.Along, S.Off), Step = (Spot - S.Flat()) * FMath::Min(12.f * Dt, 1.f);
				S.Pos.X += Step.X; S.Pos.Y += Step.Y; Settle(S, Dt);
				TurnTo(S, R.Forward(S.Along), 120.f, Dt);
				return true;
			}
			if (M.Stage == 2) S.Boss.Haste = Moves.Size() / 100.f / FMath::Max(S.Info->Speed, .1f); // runs against it and stays in one place
		}
		else M.BackFor = 0.f;
	}
	if (M.Does.IsNone()) M.Clip = NAME_None;

	if (M.Stage == 2)
	{
		if (S.Mood == ESurferMood::HitTower) FromHere(S); // too small for that
		if (S.Mood == ESurferMood::Walk)
		{
			// Zigzag, too quick for anything that takes a while to arrive.
			const float Room = Crowd->Room(S.Road, S.Along);
			S.Off = FMath::Clamp(FMath::Sin((float)Now() * N(TEXT("ZigzagPace"), 3.2f)) * N(TEXT("ZigzagWide"), 3.5f) * 100.f, -Room, Room);
		}
		if (Wants(M, "Bite", CanBite(260.f) && Now() > S.RammedUntil && !S.bSwinging)) { Do(S, M, "Bite"); M.Clip = "Small_Bite"; M.Rest.Add("Bite", N(TEXT("BiteEvery"), 7.f)); return true; }
		return false;
	}
	if (S.bSwinging) return false;
	const int32 Packed = Hushed.FilterByPredicate([](const FQuiet& Q) { return Q.bCase; }).Num();
	if (Wants(M, "Check_In", Packed < FMath::RoundToInt(N(TEXT("PackMost"), 2.f)) && S.Along > 14.f && ClosestTower(S.Pos, N(TEXT("PackWithin"), 60.f), true) != nullptr))
	{
		Do(S, M, "Check_In"); M.Clip = Named(TEXT("Check_In")); M.Rest.Add("Check_In", N(TEXT("PackEvery"), 14.f));
		Round->Noise("BaggageLid", S.Pos);
		return true;
	}
	if (M.Stage == 0)
	{
		const bool bAhead = FVector2f::DotProduct(To.GetSafeNormal(), F) > .3f;
		if (Wants(M, "Timber", (CarDown() && To.Size() < 1350.f && bAhead) || (ACrowd::IsWalking(S) && ClosestTower(S.Pos + FVector(F.X, F.Y, 0) * 700.f, 6.f, false)))) { Do(S, M, "Timber"); M.Rest.Add("Timber", N(TEXT("TimberEvery"), 9.f)); return true; }
	}
	else if (Wants(M, "Laundry", CarDown() && To.Size() < 3000.f)) { Do(S, M, "Laundry"); M.Clip = "Mid_Laundry"; M.Rest.Add("Laundry", N(TEXT("LaundryEvery"), 9.f)); return true; }
	return false;
}

void FFreshBosses::RunSocks(float Dt)
{
	if (Round->IsOver()) { Socks.Reset(); return; }
	const ABuggyPawn* C = Car();
	int32 Stuck = 0;
	for (int32 i = Socks.Num() - 1; i >= 0; --i)
	{
		FSock& K = Socks[i];
		if (K.bStuck) { if (Now() >= K.StuckUntil || !C) Socks.RemoveAtSwap(i); else ++Stuck; continue; }
		K.Vel.Z -= 700.f * Dt; K.At += K.Vel * Dt;
		if (C && FVector::Dist(C->GetActorLocation(), K.At) < 230.f)
		{
			K.bStuck = true; K.StuckUntil = Now() + Num(EFreshBoss::Baggage, TEXT("SockSeconds"), 5.f);
			Round->HurtCar(Num(EFreshBoss::Baggage, TEXT("SockDamage"), 3.f), TEXT("ExcessBaggage"));
			Round->Noise("BaggageSockSticks", K.At);
			++Stuck;
		}
		else if (K.At.Z < Crowd->Ground(FVector2f(K.At.X, K.At.Y), K.At.Z + 100.f)) Socks.RemoveAtSwap(i);
	}
	if (Stuck) Feels.Pace *= FMath::Max(1.f - Stuck * Num(EFreshBoss::Baggage, TEXT("SockSlows"), .04f), .5f);
}

// ================================================================ Cuckoo Klaus: a clock you can read

void FFreshBosses::HitPendulum(FSurfer& S, FMind& M)
{
	const float* Rest = M.Rest.Find("Pendulum");
	if ((Rest && *Rest > 0.f) || !M.bArrived || !(M.Does.IsNone() || M.Does == "Boot")) return;
	const float Last = Num(M.Who, TEXT("BackfireLast"), 4.f) / FMath::Max(Num(M.Who, TEXT("HandSeconds"), 12.f), 1.f);
	M.Rest.Add("Pendulum", Num(M.Who, TEXT("PendulumRest"), 6.f));
	Round->Noise("KlausPendulum", S.Pos);
	Round->Fx()->Burst(S.Pos + FVector(0, 0, 250), 12, .7f, Pink, Gold);
	if (M.Hand >= 1.f - Last) { M.Hand = 0.f; ++M.Strikes; Do(S, M, "Backfire"); }
	else M.Hand = FMath::Max(M.Hand - Last, 0.f);
}

bool FFreshBosses::Clock(FSurfer& S, FMind& M, float Dt)
{
	const auto N = [&M](const TCHAR* Stat, float Or) { return Num(M.Who, Stat, Or); };
	M.Taken = 1.f; M.bDown = false;
	const FVector2f To = ToCar(S), F = Forward(S);

	// ---- nothing ticks
	if (M.Does == "Stopped") { M.bDown = true; Settle(S, Dt); M.Snow -= Dt; if (M.Snow <= 0.f) { M.Snow = 0.f; Over(S, M); } return true; }
	if (M.Does == "Backfire")
	{
		Settle(S, Dt);
		if (Frame(M, 34.f))
		{
			Round->FoamPuff(S.Pos + FVector(0, 0, 1300), 2.f); Round->Noise("KlausBonk", S.Pos);
			Crowd->Hurt(S, S.MaxHealth * N(TEXT("BackfireDamage"), .05f), ByCar());
			if (S.bDead) return true;
		}
		if (M.Time >= 59.f * Art30) { Do(S, M, "Dizzy"); M.Clip = "Stunned"; M.bDown = true; }
		return true;
	}
	if (M.Does == "Dizzy") { M.bDown = true; M.Taken = N(TEXT("DizzyTaken"), 1.75f); Settle(S, Dt); if (M.Time >= N(TEXT("DizzySeconds"), 4.f)) Over(S, M); return true; }

	// ---- the strike
	const float Reach = N(TEXT("PunchReach"), 18.f);
	if (M.Does == "Door")
	{
		const ATowerActor* T = To.Size() < Reach * 100.f + 400.f ? nullptr : ClosestTower(S.Pos, Reach + 4.f, false);
		Settle(S, Dt);
		TurnTo(S, T ? FVector2f(T->GetActorLocation().X, T->GetActorLocation().Y) - S.Flat() : To, 200.f, Dt);
		Mark(M, 3.f, 3.f + Reach, 2.f, M.Time / .7f);
		if (M.Time >= 20.f * Art30) Do(S, M, "Cuckoo");
		return true;
	}
	if (M.Does == "Cuckoo")
	{
		const float Each = 24.f * Art30, Out = 6.f * Art30;
		Settle(S, Dt);
		const float Since = M.Time - M.Count * Each;
		if (Since < Out) Mark(M, 3.f, 3.f + Reach, 2.f, 1.f);
		else if (M.Was - M.Count * Each < Out)
		{
			Round->Noise("KlausCuckoo", S.Pos, 1.f, 1.f + M.Count * .15f);
			Strike(S, 3.f, 3.f + Reach, 2.f, N(TEXT("PunchDamage"), 14.f), 1100.f, N(TEXT("PunchTower"), 40.f), "KlausPunch");
		}
		if (Since >= Each)
		{
			++M.Count; M.ClipTime = 0.f;
			if (M.Count >= M.Punches) { M.Punches = M.Punches % 3 + 1; ++M.Strikes; Do(S, M, "Door_Shut"); }
		}
		else if (Since > .45f) TurnTo(S, To, 70.f, Dt); // between two punches he follows you a little
		return true;
	}
	if (M.Does == "Door_Shut") { Settle(S, Dt); if (M.Time >= 14.f * Art30) Over(S, M); return true; }
	if (M.Does == "Midnight")
	{
		Settle(S, Dt);
		if (Frame(M, 62.f))
		{
			const float Around = N(TEXT("MidnightReach"), 24.f);
			Round->Noise("KlausMidnight", S.Pos);
			for (int32 i = 1; i < 4; ++i) Round->Fx()->Ring(S.Pos + FVector(0, 0, 120), Around * 100.f * i / 3.f, Gold, .3f + i * .2f);
			for (ATowerActor* T : Round->AllTowers()) if (T && !T->IsKnockedOut() && !MergedTowers::Whole(*Round, *T) && TowerHeight(*T, S.Pos.Z) && FVector::Dist2D(T->GetActorLocation(), S.Pos) < Around * 100.f) Quiet(*T, N(TEXT("MidnightSeconds"), 3.f), false, FVector::ZeroVector);
		}
		if (Frame(M, 75.f)) Drop(S, "Surfer", FMath::RoundToInt(N(TEXT("MidnightSurfers"), 10.f)), S.Pos + FVector(F.X, F.Y, 0) * 450.f, 420.f);
		if (M.Time >= 149.f * Art30) { ++M.Strikes; Over(S, M); }
		return true;
	}

	// ---- tick, tock
	const float Whole = FMath::Max(N(TEXT("HandSeconds"), 12.f), 1.f), Before = M.Step;
	M.Step = FMath::Fmod(M.Step + Dt, 2.f);
	if (FMath::FloorToInt(M.Step) != FMath::FloorToInt(Before)) Round->Noise(M.Step < 1.f ? "KlausTick" : "KlausTock", S.Pos, M.Hand > 1.f - 4.f / Whole ? 1.4f : .7f);
	// With a spring hanging out it goes slow, slow, fast. All in all about as long as before.
	M.Hand += Dt / Whole * (M.Stage < 2 ? 1.f : M.Hand < 2.f / 3.f ? .75f : 2.f);
	if (M.Does == "Boot")
	{
		Settle(S, Dt);
		if (M.Time < 32.f * Art30) TurnTo(S, To, 60.f, Dt);
		const float Radius = N(TEXT("BootReach"), 6.f);
		if (M.Time < 33.f * Art30) Mark(M, -Radius, Radius, Radius, M.Time / (33.f * Art30));
		if (Frame(M, 34.f)) { Round->Noise("KlausBoot", S.Pos); Round->FoamPuff(S.Pos, 3.f); Blast(S, S.Pos, Radius, N(TEXT("BootDamage"), 12.f), 800.f, 0.f, 0.f); }
		if (M.Time >= 53.f * Art30) Over(S, M);
		return true;
	}
	if (M.Asked == "Midnight") { M.Hand = 0.f; Do(S, M, "Midnight"); return true; }
	if (M.Asked == "Door" || M.Hand >= 1.f)
	{
		M.Hand = 0.f;
		if (M.Asked != "Door" && M.Stage > 0 && M.Strikes % 4 == 3) { Do(S, M, "Midnight"); return true; }
		Do(S, M, "Door"); Round->Noise("KlausDoor", S.Pos);
		return true;
	}
	if (M.Asked == "Backfire") { Do(S, M, "Backfire"); return true; }
	if (S.bSwinging) return false;
	if (Wants(M, "Boot", CarDown() && To.Size() < N(TEXT("BootReach"), 6.f) * 100.f + 50.f && M.Hand < .85f)) { Do(S, M, "Boot"); M.Rest.Add("Boot", N(TEXT("BootEvery"), 7.f)); return true; }
	if (!ACrowd::IsWalking(S)) return false;
	// He moves in the first 11 frames of every second and stands still for the rest, with the same speed all in all.
	// A step starts and ends softly, exactly like in the clip Tick, or his boots would slide.
	const float Step = FMath::Fmod(M.Step, 1.f) / (11.f * Art30);
	if (Step >= 1.f && FMath::Fmod(Before, 1.f) < 11.f * Art30) Round->Noise("KlausStep", S.Pos);
	if (Step < 1.f) { S.Boss.Haste = FMath::Max(6.f * Step * (1.f - Step) / (11.f * Art30), .01f); return false; }
	Crowd->Play(S, ESurferClip::Run); Settle(S, Dt);
	return true;
}

// ================================================================ Planet Gouda: gravity

void FFreshBosses::FillRing(FMind& M) const { M.Ring.Init(true, FMath::Max(FMath::RoundToInt(Num(M.Who, M.Stage == 2 ? TEXT("RingLast") : TEXT("RingPieces"), M.Stage == 2 ? 14.f : 10.f)), 1)); M.Broken = 0.f; }
int32 FFreshBosses::Left(const FMind& M) const { int32 N = 0; for (const bool b : M.Ring) N += b; return N; }

int32 FFreshBosses::InFirst(const FMind& M) { const int32 All = FMath::Max(M.Ring.Num(), 1); return All > 11 ? (All + 1) / 2 : All; }

FTransform FFreshBosses::RingPlane(const FSurfer& S, const FMind& M, bool bSecond, float& Wide) const
{
	// Its low side is where she looks, or it would go through her eyes. Two rings cross right in front of her.
	const float Apart = InFirst(M) < M.Ring.Num() ? (bSecond ? 40.f : -40.f) : 0.f;
	const float Low = FMath::DegreesToRadians(S.Yaw + Num(M.Who, TEXT("RingLowSide"), 0.f) + Apart);
	Wide = Num(M.Who, TEXT("RingWide"), 12.5f) * 100.f * (M.Does == "Float" ? 1.5f : 1.f) * Bigger;
	return FTransform(FQuat(FVector(-FMath::Sin(Low), FMath::Cos(Low), 0), FMath::DegreesToRadians(Num(M.Who, TEXT("RingTilt"), 25.f))), S.Pos + FVector(0, 0, 700 * Bigger)); // the middle of the ball
}

FVector FFreshBosses::RingAt(const FSurfer& S, const FMind& M, int32 Piece) const
{
	const int32 All = FMath::Max(M.Ring.Num(), 1), First = InFirst(M);
	const bool bSecond = Piece >= First;
	const float A = (bSecond ? -M.Turned : M.Turned) + (bSecond ? (float)(Piece - First) / FMath::Max(All - First, 1) : (float)Piece / First) * 2.f * PI;
	float Wide;
	const FTransform Plane = RingPlane(S, M, bSecond, Wide);
	return Plane.GetLocation() + Plane.GetRotation().RotateVector(FVector(FMath::Cos(A), FMath::Sin(A), 0) * Wide);
}

void FFreshBosses::BreakPiece(FSurfer& S, FMind& M, int32 Piece)
{
	if (!M.Ring.IsValidIndex(Piece) || !M.Ring[Piece]) return;
	const FVector At = RingAt(S, M, Piece);
	M.Ring[Piece] = false;
	Round->Noise("GoudaRing", At, 1.f, 1.f + (M.Ring.Num() - Left(M)) * .08f);
	Round->Fx()->Burst(At, 14, 1.f, Cheese, FLinearColor::White);
}

bool FFreshBosses::Mouse(FSurfer& S, FMind& M, float Dt)
{
	const auto N = [&M](const TCHAR* Stat, float Or) { return Num(M.Who, Stat, Or); };
	M.Taken = 1.f; M.bDown = false;
	M.Turned = FMath::Fmod(M.Turned + Dt * N(TEXT("RingTurns"), .45f), 2.f * PI);
	const FVector2f To = ToCar(S), F = Forward(S);
	const float Far = To.Size();
	ABuggyPawn* C = Car();

	// Through a piece of the ring, on wheels or in the air.
	if (C) for (int32 i = 0; i < M.Ring.Num(); ++i)
		if (M.Ring[i] && FVector::Dist(C->GetActorLocation(), RingAt(S, M, i)) < N(TEXT("RingTouch"), 3.2f) * 100.f)
		{
			Round->DropXp(FVector(C->GetActorLocation().X, C->GetActorLocation().Y, Crowd->Ground(FVector2f(C->GetActorLocation().X, C->GetActorLocation().Y), C->GetActorLocation().Z + 100.f)), N(TEXT("RingXp"), 5.f));
			BreakPiece(S, M, i);
		}
	// The swing around her goes on for a moment.
	if (M.Flung > 0.f && C)
	{
		M.Flung -= Dt;
		const FVector V = C->GetState().Velocity.GetSafeNormal2D();
		Feels.Pace *= 1.f + N(TEXT("SwingFaster"), .4f);
		Feels.Push += V * 900.f;
	}

	// ---- WHY: no gravity
	if (Weightless() && M.Does != "Float" && M.Does != "Air") { Do(S, M, "Float"); M.From = S.Pos; }
	if (M.Does == "Float")
	{
		M.Taken = N(TEXT("BellyTaken"), 1.5f);
		const float High = Crowd->Ground(S.Flat(), M.From.Z + 200.f);
		S.Pos.Z = FMath::FInterpTo(S.Pos.Z, High + (Weightless() ? 900.f : 0.f), Dt, Weightless() ? .8f : 2.5f);
		if (!Weightless() && S.Pos.Z < High + 60.f) { Over(S, M); FromHere(S); Round->Noise("GoudaLand", S.Pos); }
		return true;
	}

	// ---- too few things left: she sits down and holds her belly
	if (M.Does == "Belly_In" || M.Does == "Belly_Loop")
	{
		M.bDown = true; M.Taken = N(TEXT("BellyTaken"), 1.5f);
		Settle(S, Dt);
		if (M.Does == "Belly_In") { if (M.Time >= 19.f * Art30) { Do(S, M, "Belly_Loop"); M.bDown = true; } }
		else
		{
			// She hiccups on frames 15 and 44 of every round.
			for (const float Hic : { 14.f * Art30, 43.f * Art30 }) if (FMath::FloorToInt((M.Time - Hic) / 2.f) > FMath::FloorToInt((M.Was - Hic) / 2.f)) Round->Noise("GoudaHiccup", S.Pos);
			if (M.Time >= N(TEXT("BellySeconds"), 8.f)) Do(S, M, "Belly_Out");
		}
		return true;
	}
	if (M.Does == "Belly_Out") { Settle(S, Dt); if (M.Time >= 23.f * Art30) { Over(S, M); M.Asked = "Inhale"; M.bRefills = true; } return true; }

	// ---- breathe in, burp
	if (M.Does == "Inhale")
	{
		constexpr float Warn = 1.2f;
		const float Reach = N(TEXT("InhaleReach"), 40.f) * 100.f, Long = N(TEXT("InhaleSeconds"), 3.f);
		if (M.Time <= Dt * 1.5f) M.Clip = "Inhale_In";
		Settle(S, Dt);
		if (M.Time < Warn) { TurnTo(S, To, 60.f, Dt); return true; }
		if (M.Was < Warn) { M.Clip = "Inhale_Loop"; M.ClipTime = 0.f; }
		if (C && Far < Reach && Far > 100.f)
		{
			const FVector2f In = -To / Far;
			Feels.Push += FVector(In.X, In.Y, 0) * N(TEXT("InhalePull"), 11.f) * 100.f * (1.f - .6f * Far / Reach);
			const FVector2f V(C->GetState().Velocity.X, C->GetState().Velocity.Y);
			// Past her side and not at her mouth: she swings you round and lets go.
			if (!(M.Count & 1) && M.Flung <= 0.f && Far > 600.f && Far < 1900.f && V.Size() > 1000.f && FMath::Abs(FVector2f::DotProduct(V.GetSafeNormal(), In)) < .45f)
			{
				M.Count |= 1; M.Flung = N(TEXT("SwingSeconds"), 2.f);
				Round->Noise("GoudaSwing", C->GetActorLocation());
			}
			if (!(M.Count & 2) && Far < 850.f && FVector2f::DotProduct(-In, F) > .75f)
			{
				M.Count |= 2;
				Round->Noise("GoudaSwallow", S.Pos);
				Round->HurtCar(N(TEXT("MouthDamage"), 18.f) * S.Hits, S.Info->Name.ToString(), &S);
				C->Toss(FVector(-In.X * 1500.f, -In.Y * 1500.f, 700.f));
			}
		}
		// Her own people come along, and end up in the ring.
		if (FMath::FloorToInt(M.Time / .4f) > FMath::FloorToInt(M.Was / .4f))
		{
			int32 Caught = M.Count / 4; // the two lowest bits are about the car, see above
			for (FSurfer* O : Crowd->Gather(S.Flat(), Reach))
			{
				if (O->Info->bBoss || O->Mood == ESurferMood::Held || O->Mood == ESurferMood::Fly || Crowd->InAir(*O)) continue;
				const FVector2f In = (S.Flat() - O->Flat()).GetSafeNormal();
				if (FVector2f::Distance(S.Flat(), O->Flat()) > 900.f) { if (O->Info->PushTaken > .3f) Crowd->KnockDown(*O, FVector(In.X * 750.f, In.Y * 750.f, 220.f)); continue; }
				const int32 Hole = M.Ring.Find(false);
				// Swallowed surfers leave without dropping loot. Keep the prize hunt playable.
				if (O->bChestCarrier || O->Info->Name == "SurferLeader") continue;
				if (Hole == INDEX_NONE || O->Info->PushTaken < .5f || Caught >= FMath::RoundToInt(N(TEXT("InhaleCatches"), 3.f))) continue;
				M.Ring[Hole] = true;
				Round->Noise("GoudaCatches", S.Pos);
				M.Count += 4;
				++Caught;
				Crowd->Leave(*O, .15f);
			}
		}
		if (Dice.FRand() < Dt * 45.f)
		{
			const FVector2f P = S.Flat() + F.GetRotated(Dice.FRandRange(-70.f, 70.f)) * Dice.FRandRange(900.f, 2600.f);
			Round->Fx()->Puff(FVector(P.X, P.Y, S.Pos.Z + Dice.FRandRange(60.f, 400.f)), Dice.FRandRange(40.f, 100.f), Dust, .6f, .5f, .1f, (S.Pos + FVector(0, 0, 450) - FVector(P.X, P.Y, S.Pos.Z)) * 1.4f);
		}
		if (M.Time >= Warn + Long)
		{
			if (M.bRefills) { FillRing(M); M.bRefills = false; Round->Noise("GoudaRingBack", S.Pos); }
			Do(S, M, "Burp");
		}
		return true;
	}
	if (M.Does == "Burp")
	{
		Settle(S, Dt);
		const float Reach = N(TEXT("BurpReach"), 30.f);
		if (M.Time < 34.f * Art30) Mark(M, -Reach, Reach, Reach, .4f * M.Time / (34.f * Art30));
		if (Frame(M, 35.f))
		{
			Round->Noise("GoudaBurp", S.Pos);
			for (int32 i = 1; i < 4; ++i) Round->Fx()->Ring(S.Pos + FVector(0, 0, 150), Reach * 100.f * i / 3.f, Cheese, .25f + i * .15f);
			Blast(S, S.Pos, Reach, N(TEXT("BurpDamage"), 8.f), 1900.f, N(TEXT("BurpTowerReach"), 18.f), N(TEXT("BurpTower"), 30.f));
			for (FSurfer* O : Crowd->Gather(S.Flat(), Reach * 100.f))
				if (!O->Info->bBoss && !Crowd->InAir(*O)) { const FVector2f Out = (O->Flat() - S.Flat()).GetSafeNormal(); Crowd->KnockDown(*O, FVector(Out.X * 1100.f, Out.Y * 1100.f, 480.f)); }
		}
		if (M.Time >= 65.f * Art30) Over(S, M);
		return true;
	}

	// ---- the hop
	if (M.Does == "Flat")
	{
		Settle(S, Dt);
		if (M.Time >= 39.f * Art30)
		{
			const FRoad& R = Round->Map().Roads[S.Road];
			M.From = S.Pos;
			M.Landing = FMath::Max(FMath::Min(S.Along + N(TEXT("HopFar"), 40.f), R.Length() - 24.f), S.Along);
			const FVector2f P = R.At(M.Landing);
			const TArray<float>& High = Crowd->Levels[S.Road];
			const float RoadZ = High.IsValidIndex(0) ? High[FMath::Clamp(FMath::RoundToInt(M.Landing), 0, High.Num() - 1)] : (float)S.Pos.Z;
			M.To = FVector(P.X, P.Y, Crowd->Ground(P, FMath::Max(RoadZ, (float)S.Pos.Z) + 600.f));
			Do(S, M, "Air");
			Round->Noise("GoudaBounce", S.Pos);
		}
		return true;
	}
	if (M.Does == "Air")
	{
		const float Long = FMath::Max(N(TEXT("HopSeconds"), 3.5f), .5f), K = FMath::Clamp(M.Time / Long, 0.f, 1.f);
		S.Pos = FMath::Lerp(M.From, M.To, K) + FVector(0, 0, FMath::Sin(K * PI) * 1500.f);
		TurnTo(S, FVector2f(M.To.X - M.From.X, M.To.Y - M.From.Y), 90.f, Dt);
		if (K >= 1.f)
		{
			S.Pos = M.To; S.Along = M.Landing; S.Off = 0.f;
			Do(S, M, "Land");
			Round->Noise("GoudaLand", S.Pos); Round->FoamPuff(S.Pos, 4.f);
			Round->Fx()->Ring(S.Pos + FVector(0, 0, 40), N(TEXT("HopReach"), 14.f) * 100.f, Dust, .5f);
			Blast(S, S.Pos, N(TEXT("HopReach"), 14.f), N(TEXT("HopDamage"), 24.f), 1100.f, N(TEXT("HopReach"), 14.f), N(TEXT("HopTower"), 50.f));
		}
		return true;
	}
	if (M.Does == "Land") { Settle(S, Dt); if (M.Time >= 35.f * Art30) Over(S, M); return true; }

	if (S.bSwinging) return false;
	if (M.Asked == "Belly_In" || (!M.bRefills && M.Asked != "Inhale" && Left(M) < FMath::RoundToInt(N(TEXT("RingHolds"), 4.f)))) { Do(S, M, "Belly_In"); M.bDown = true; return true; }
	const bool bWalks = S.Mood == ESurferMood::Walk && S.Along > 14.f;
	if (M.bRefills || Wants(M, "Inhale", bWalks || S.Mood == ESurferMood::HitTank)) { Do(S, M, "Inhale"); M.Rest.Add("Inhale", N(TEXT("InhaleEvery"), 17.f) * (M.Stage == 2 ? .5f : 1.f) + 4.2f); return true; }
	if (Wants(M, "Flat", M.Stage > 0 && bWalks && S.Along < Round->Map().Roads[S.Road].Length() - 45.f) && S.Mood == ESurferMood::Walk) { Do(S, M, "Flat"); Round->Noise("GoudaFlat", S.Pos); M.Rest.Add("Flat", N(TEXT("HopEvery"), 16.f)); return true; }
	return false;
}

// ================================================================ what lies and flies around

void FFreshBosses::DrawFights()
{
	const double T = Now();
	AFxField* Fx = Round->Fx();
	for (const FPuddle& P : Puddles)
	{
		const float Grown = FMath::Clamp((float)(T - P.Since) * 4.f, 0.f, 1.f) * FMath::Clamp((float)(P.Until - T) * 1.5f, 0.f, 1.f);
		Show("Thermidor_Butter", P.At + FVector(0, 0, 4), FQuat::Identity, FMath::Max(P.Radius / 500.f * Grown, .01f), 500.f, Butter, true);
	}
	for (const FEgg& E : Eggs)
	{
		const float Tired = FMath::Clamp(3.f - (float)(E.Hatches - T), 0.f, 3.f) / 3.f; // it wobbles before it opens
		const FVector Way = E.Vel.IsNearlyZero(5.) ? FVector::ForwardVector : E.Vel.GetSafeNormal2D();
		const FQuat Turn = FQuat(FVector(-Way.Y, Way.X, 0), E.Turned) * FQuat(FVector::ForwardVector, FMath::Sin((float)T * 26.f) * .22f * Tired);
		Show(Tired > 0.f ? "Brenda_Egg_Cracked" : "Brenda_Egg", E.At + FVector(0, 0, 90), Turn, 1.f, 85.f, EggWhite);
	}
	for (const FLitter& L : Litter)
	{
		FTransform Debris(FPropArt::Facing(L.Yaw), L.At);
		// The suitcase shells are driveable ramps with matching collision. Only tilt loose debris.
		if (L.Piece != "Baggage_Shell_Big" && L.Piece != "Baggage_Shell_Middle") Round->Arms()->RestOnSlope(Debris, L.At, 5.f);
		Show(L.Piece, Debris.GetLocation() + FVector(0, 0, 3), Debris.GetRotation(), FMath::Clamp((float)(L.Until - T) * 2.f, .01f, 1.f), L.Radius, L.Color, true);
	}
	for (const FQuiet& Q : Hushed)
	{
		const ATowerActor* W = Q.Who.Get();
		if (!W) continue;
		const FVector Foot = W->GetActorLocation();
		if (!Q.bCase) { for (int32 i = 0; i < 3; ++i) { const float A = (float)T * 5.f + i * 2.1f; Fx->Star(Foot + FVector(FMath::Cos(A) * 160.f, FMath::Sin(A) * 160.f, 620.f), A * 57.f, 1.f, false); } continue; }
		const float K = (float)(T - Q.Since) / .9f;
		if (K < 1.f)
		{
			const FVector At = FMath::Lerp(Q.From, Foot + FVector(0, 0, 500), K) + FVector(0, 0, FMath::Sin(K * PI) * 900.f);
			Show("Baggage_Flying", At, FQuat(FRotator(K * 720.f, 0, 0)), 1.f, 80.f, Leather);
			continue;
		}
		const float Pops = 1.f + .15f * FMath::Exp(-6.f * (K - 1.f)) * FMath::Sin((K - 1.f) * 20.f), Wide = FMath::Max(W->Girth() / 190.f, 1.f);
		if (bArt && Art.Has("Baggage_Case")) Art.Put("Baggage_Case", FTransform(FPropArt::Facing(W->GetActorRotation().Yaw), Foot, FVector(Wide, Wide, 1.2f) * Pops));
		else { Fx->Beam(Foot, Foot + FVector(0, 0, 560), 440.f * Wide * Pops, Leather, .1f); Fx->Beam(Foot + FVector(0, 0, 560), Foot + FVector(0, 0, 620), 160.f, Gold, .2f); }
	}
	if (const ABuggyPawn* C = Car())
	{
		int32 On = 0;
		for (const FSock& K : Socks)
		{
			static const FVector Places[5] = { { 90, 60, 60 }, { 110, -50, 45 }, { -70, 40, 95 }, { -100, -60, 60 }, { 10, 0, 110 } };
			const FVector At = K.bStuck ? C->OnDrawn(Places[On % 5] * (1.f + On / 5 * .25f)) : K.At;
			On += K.bStuck;
			Show("Baggage_Sock", At, FQuat(FRotator(K.bStuck ? 0.f : float(FMath::Fmod(T * 500.0, 360.0)), On * 77.f, 0)), 1.f, 30.f, On % 2 ? Pink : FLinearColor(.05f, .6f, .55f));
		}
	}
	if (WaiterCalls.Num())
		for (const FSurfer& W : Crowd->Surfers)
			if (!W.bDead && W.Lure && WaiterCalls.ContainsByPredicate([Lure = W.Lure](const FWaiterCall& C) { return C.Call == Lure; }))
			{
				Show("Thermidor_Tray", W.Pos + FVector(0, 0, 205), FPropArt::Facing(W.Yaw), 1.f, 45.f, FLinearColor(.75f, .8f, .85f), true);
				if (bArt && Art.Has("Thermidor_BowTie")) Art.Put("Thermidor_BowTie", FTransform(FPropArt::Facing(W.Yaw), W.Pos + FVector(Forward(W).X * 8.f, Forward(W).Y * 8.f, 125.f)));
			}

	for (FFeather& Fl : Feathers)
		if (bArt && Art.Has("Brenda_Feather")) Art.Put("Brenda_Feather", FTransform(FQuat(Fl.Rot), Fl.At, FVector(Fl.Size)), NAME_None, 0.f, &Fl.Memo, FMath::Clamp((Fl.Life - Fl.Age) * 4.f, 0.f, 1.f));
	for (const TPair<int32, FMind>& P : Minds)
	{
		const FSurfer* S = ById(P.Key);
		if (!S) continue;
		const FMind& M = P.Value;
		// The farmer's judge takes her rosette. From frame 60 on he has it and she doesn't, so he runs exactly with her last clip.
		if (M.Who == EFreshBoss::Hen && S->bDead && bArt && Art.Has("Brenda_Judge", "Judge")) Art.Put("Brenda_Judge", FTransform(FPropArt::Facing(S->Yaw), S->Pos, FVector(S->Size)), "Judge", S->MoodTime);
		// An old lady comes for the last suitcase. She walks in her clip, from the same spot and at the same moment.
		if (M.Who == EFreshBoss::Baggage && S->bDead && bArt && Art.Has("Granny", "Granny_Fetch")) Art.Put("Granny", FTransform(FPropArt::Facing(S->Yaw), S->Pos, FVector(S->Size)), "Granny_Fetch", S->MoodTime);
		if (M.Who == EFreshBoss::Hen && !S->bDead)
		{
			if (M.Does == "Stare_In" || M.Does == "Stare_Loop")
				for (int32 i = 0; i <= 14; ++i) { const FVector2f At = FMath::Lerp(M.LineA, M.LineB, i / 14.f); Fx->Disc(FVector(At.X, At.Y, Crowd->Ground(At, S->Pos.Z + 200.f)), 45.f, FLinearColor::White, .9f); }
			if (M.Does == "Lifted" && M.Time > .3f && M.Time < 2.2f)
			{
				const float BeamFade = FMath::Clamp((M.Time - .3f) * 5.f, 0.f, 1.f) * FMath::Clamp((2.2f - M.Time) * 5.f, 0.f, 1.f);
				const FLinearColor AlienGreen(.2f, 1.f, .45f);
				const FVector Base(S->Pos.X, S->Pos.Y, Crowd->Ground(S->Flat(), S->Pos.Z + 200.f));
				Fx->LightBeam(Base, Base + FVector(0, 0, 3500), 640.f, AlienGreen, 0.9f, 0.34f * BeamFade);
				Fx->LightBeam(Base, Base + FVector(0, 0, 3500), 300.f, FLinearColor(.65f, 1.f, .78f), 1.4f, 0.28f * BeamFade);
				for (int32 k = 0; k < 3; ++k)
				{
					const float Rise = float(FMath::Frac(T * 0.85 + k / 3.0));
					Fx->Disc(Base + FVector(0, 0, 40.f + Rise * 1100.f), 320.f - 90.f * Rise, AlienGreen, 0.4f * (1.f - Rise) * BeamFade);
				}
			}
		}
		if (M.Who == EFreshBoss::Clock && (!S->bDead || S->MoodTime < 95.f * Art30))
		{
			// The face hangs on the same bone as the place for a hat, so it's always the same way from there.
			const FQuat Stands(FRotator(0, S->Yaw - 90.f, 0));
			FTransform Face(Stands, S->Pos + Stands.RotateVector(FVector(0, 320, 920)) * S->Size), Hat;
			if (S->Kind && Crowd->Hat(*S, Hat))
			{
				Face = FTransform(FVector(0, Num(M.Who, TEXT("FaceAhead"), 3.2f) * 100.f, -Num(M.Who, TEXT("FaceBelowHat"), 6.3f) * 100.f)) * FTransform(Hat.GetRotation(), Hat.GetLocation()) * FTransform(Stands, S->Pos, FVector(S->Size));
			}
			const auto Hand = [&](FName Piece, float Share, float Long, float Wide)
			{
				const FQuat Turn = Face.GetRotation() * FQuat(FVector::RightVector, Share * 2.f * PI);
				if (bArt && Art.Has(Piece)) Art.Put(Piece, FTransform(Turn, Face.GetLocation(), FVector(S->Size)));
				else Fx->Beam(Face.GetLocation(), Face.GetLocation() + Turn.RotateVector(FVector(0, 0, Long)), Wide, Ink, .1f);
			};
			Hand("Klaus_Hand_Big", M.Hand, 195.f, 26.f);
			Hand("Klaus_Hand_Small", M.Punches / 12.f, 120.f, 34.f); // one, two or three o'clock: that many punches
		}
		if (M.Who == EFreshBoss::Mouse && !S->bDead)
		{
			const float RingSpin = float(FMath::Fmod(T * 0.7, 2.0 * PI));
			for (int32 i = 0; i < M.Ring.Num(); ++i)
				if (M.Ring[i]) Show(RingPieces[i % UE_ARRAY_COUNT(RingPieces)], RingAt(*S, M, i), FQuat(FVector(.3f, .5f, .8f).GetSafeNormal(), RingSpin + i * 1.7f), 1.f, 130.f, i % 3 ? Cheese : FLinearColor(.1f, .55f, .8f));
			// Crumbs fill the circle, so it's a ring from far away. They fall out where a piece is gone.
			const int32 First = InFirst(M), Crumbs = FMath::RoundToInt(Num(M.Who, TEXT("RingCrumbs"), 17.f));
			if (bArt && Art.Has("Gouda_Ring_Crumbs")) for (int32 Of = 0; Of < (First < M.Ring.Num() ? 2 : 1); ++Of)
			{
				float Wide;
				const FTransform Plane = RingPlane(*S, M, Of == 1, Wide);
				const int32 Start = Of ? First : 0, Many = Of ? M.Ring.Num() - First : First;
				for (int32 i = 0; i < Crumbs; ++i)
				{
					const float Share = (i + .5f) / Crumbs, A = (Of ? -M.Turned : M.Turned) + Share * 2.f * PI;
					if (!M.Ring.IsValidIndex(Start) || !M.Ring[Start + FMath::RoundToInt(Share * Many) % Many]) continue;
					Art.Put("Gouda_Ring_Crumbs", FTransform(Plane.GetRotation() * FQuat(FVector::UpVector, A + PI / 2.f), Plane.GetLocation() + Plane.GetRotation().RotateVector(FVector(FMath::Cos(A), FMath::Sin(A), 0) * Wide)));
				}
			}
			if (M.Does == "Air" && bWarnings)
				Fx->Disc(M.To, Num(M.Who, TEXT("HopReach"), 14.f) * 100.f, FLinearColor(1.f, .22f, .05f), .2f + .4f * FMath::Clamp(M.Time / FMath::Max(Num(M.Who, TEXT("HopSeconds"), 3.5f), .5f), 0.f, 1.f));
			// King Kelvin lost to you halfway through the moon. Now he goes round her with everything else, and waves.
			if (Round->MapName() == "Moon")
				if (const int32 King = Crowd->KindOf("SurferKing"); King > 0 && !Crowd->Kinds[King].Looks.IsEmpty() && Crowd->Kinds[King].Looks[0].Pools[1].Mesh)
				{
					const ACrowd::FClip& Waves = Crowd->Kinds[King].Clips[(int32)ESurferClip::Cheer];
					const float A = -M.Turned * .6f, At = Waves.Start + FMath::Fmod((float)T * Waves.Fps, FMath::Max(Waves.Count - 1.f, 1.f));
					const FVector Place = S->Pos + FVector(FMath::Cos(A) * 1750.f, FMath::Sin(A) * 1750.f, 520.f + FMath::Sin(A) * 260.f);
					Crowd->Kinds[King].Looks[0].Pools[1].Add(FTransform(FQuat(FRotator(0, FMath::RadiansToDegrees(A), 12.f)), Place, FVector(.45f)), { At, At, 1.f, At, 0.f, 0.f, 0.f, .5f, 1.f });
				}
		}
	}
}
#endif
