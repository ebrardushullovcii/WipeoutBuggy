// The giant fan and the lightning tower. Both follow sim/game.mjs, like the other two in TowerActor.cpp.
#include "BuggyPawn.h"
#include "Crowd.h"
#include "FxField.h"
#include "MaxAct.h"
#include "GameData.h"
#include "RoundGame.h"
#include "TowerActor.h"

namespace
{
	const FLinearColor Wind(0.85f, 0.97f, 1.f), Spark(0.55f, 0.85f, 1.f), Gold(1.f, 0.78f, 0.2f);
	FVector Up(const FVector& P, float Z) { return P + FVector(0, 0, Z); }
}

void ATowerActor::ThinkFan(float Dt, TArray<FSurfer*>& InRange)
{
	ACrowd* C = Round->Crowd();
	const FDamageFrom Me{ Index, NAME_None };
	Cooldown = FMath::Max(Cooldown, -1.f);
	const FVector2f Here(Stand().X, Stand().Y);

	if (Stat("HurricaneEvery") > 0.f && C->Alive() > 10 && Every("cat6", Stat("HurricaneEvery") / Rate))
	{
		// Category 6: a whole road goes back into the sea.
		const int32 Road = BusiestRoad(60.f);
		const FRoad& R = Round->Map().Roads[Road];
		for (int32 i = 0; i < C->Surfers.Num(); ++i)
		{
			FSurfer& S = C->Surfers[i];
			if (!ACrowd::IsFoe(S) || S.Road != Road || S.Mood == ESurferMood::Held) continue;
			S.HeldBy = Index; S.HeldUntil = C->Clock() + 3.0;
			if (C->InAir(S)) { C->Hurt(S, Stat("HurricaneDamage"), Me); continue; }
			C->BlowToSea(S, Dice.FRandRange(0.f, 14.f));
			C->Hurt(S, Stat("HurricaneDamage"), Me);
		}
		for (float A = 10.f; A < R.Length(); A += 16.f) { const FVector2f P = R.At(A); Round->Fx()->Ring(FVector(P.X, P.Y, C->Ground(P, 1500.f) + 80.f), 900.f, Wind, 0.7f); }
		Round->Noise2D("FanCategory6");
	}
	if (Stat("TornadoEvery") > 0.f && InRange.Num() && Every("nado", Stat("TornadoEvery") / Rate))
	{
		for (int32 i = 0; i < FMath::RoundToInt(Stat("TornadoCount", 1.f)); ++i)
		{
			const FSurfer* S = i ? InRange[Dice.RandHelper(InRange.Num())] : First(InRange);
			if (!S) continue;
			FTornado T;
			T.At = S->Flat(); T.Road = S->Road; T.Along = S->Along; T.Until = C->Clock() + Stat("TornadoSeconds", 10.f);
			T.Radius = Stat("TornadoRadius", 5.f) * 100.f; T.Dps = Stat("TornadoDps"); T.Tower = Index; T.bChases = Stat("TornadoChases") > 0.f; T.bAir = C->InAir(*S);
			Round->Tornadoes.Add(T);
		}
		Round->Noise("FanTornado", GetActorLocation());
	}
	// Tailwind 3 keeps everyone with a kite around the fan on the ground.
	if (const float Pull = Stat("PullRange"); Pull > 0.f)
		C->Near(Here, Pull * 100.f * Reach, [&](FSurfer& S) { if (S.Info->bFlies) { C->Ground(S, 1.f, Stat("GroundedDamageTaken", 1.f)); S.HeldBy = Index; S.HeldUntil = C->Clock() + 3.0; } });
	// Flyers first: nobody else can reach them.
	const FSurfer* BestFlyer = nullptr;
	const FSurfer* BestGround = nullptr;
	float FlyerLeft = TNumericLimits<float>::Max();
	float GroundLeft = TNumericLimits<float>::Max();
	for (const FSurfer* S : InRange)
	{
		if (S->bDead) continue;
		if (S->Info->bFlies) { if (S->Left < FlyerLeft) { FlyerLeft = S->Left; BestFlyer = S; } }
		else if (S->Left < GroundLeft) { GroundLeft = S->Left; BestGround = S; }
	}
	const FSurfer* Main = BestFlyer ? BestFlyer : BestGround;
	if (Main) AimAt(Main->Pos);
	if (Cooldown > 0.f || !Main) return;
	Cooldown = Stat("Interval", 2.f);
	Kick = 1.f;
	const FVector2f To = (Main->Flat() - Here).GetSafeNormal();
	const float Half = FMath::Cos(FMath::DegreesToRadians(Stat("ConeDegrees", 60.f) * 0.5f));
	for (FSurfer* S : InRange)
	{
		if (S->bDead || FVector2f::DotProduct((S->Flat() - Here).GetSafeNormal(), To) < Half) continue;
		C->Push(*S, Stat("Push"), FVector2f::ZeroVector, Index);
		C->Ground(*S, Stat("GroundSeconds"));
		float D = Stat("Damage");
		if (Stat("LiftSeconds") > 0.f && S->Info->PushTaken >= 0.8f && !S->Info->bBoss)
		{
			// Up they go, and down again. Then they get a short break: once back on their feet they can walk a bit before a fan lifts them again. It still hurts and pushes them.
			D += Stat("FallDamage");
			if (C->CanStop(*S) && S->Mood != ESurferMood::Fly && S->Mood != ESurferMood::Held)
			{
				constexpr float Rise = 980.f, Air = 2.f * Rise / 1500.f, GettingUp = 0.6f;
				C->Stop(*S, Stat("LiftSeconds"), false, Index);
				C->KnockDown(*S, FVector(To.X * 260.f, To.Y * 260.f, Rise));
				S->StopRest = C->Clock() + Air + GettingUp + Round->Rule("StunRestSeconds");
				Round->Noise("FanLift", S->Pos);
			}
		}
		C->Hurt(*S, D, Me);
	}
	// Gusts of air along the cone
	const float Far = Range();
	const FVector From = Muzzle();
	for (int32 i = -5; i <= 5; ++i)
	{
		const FVector2f U = To.GetRotated((i + FMath::FRandRange(-0.4f, 0.4f)) * Stat("ConeDegrees", 60.f) * 0.09f);
		const FVector2f E = Here + U * Far * FMath::FRandRange(0.7f, 0.95f);
		Gusts.Add({ From, FVector(E.X, E.Y, C->Ground(E, From.Z) + FMath::FRandRange(80.f, 420.f)), 0.f });
	}
	Round->Noise("FanGust", Stand());
}

void ATowerActor::DrawGusts(float Dt)
{
	for (FGust& G : Gusts)
	{
		G.Time += Dt * 2.4f;
		const float A = FMath::Clamp(G.Time - 0.25f, 0.f, 1.f), B = FMath::Clamp(G.Time, 0.f, 1.f);
		if (B > A) Round->Fx()->Beam(FMath::Lerp(G.From, G.To, A), FMath::Lerp(G.From, G.To, B), 7.f + 16.f * B, Wind, 0.7f);
	}
	Gusts.RemoveAll([](const FGust& G) { return G.Time > 1.25f; });
	for (FBolt& B : Bolts) { B.Time += Dt; Round->Fx()->Bolt(B.From, B.To, B.Width * (1.f - B.Time / B.Seconds), B.Color, B.Seed + FMath::FloorToInt(B.Time * 30.f)); }
	Bolts.RemoveAll([](const FBolt& B) { return B.Time >= B.Seconds; });
}

void ATowerActor::Zap(const FVector& From, const FVector& To, float Width, const FLinearColor& Color, float Seconds)
{
	if (Bolts.Num() < 40) Bolts.Add({ From, To, Width, Seconds, 0.f, Dice.RandRange(0, 100000), Color });
}

void ATowerActor::ThinkLightning(float Dt, TArray<FSurfer*>& InRange)
{
	ACrowd* C = Round->Crowd();
	const double Now = C->Clock();
	const FDamageFrom Me{ Index, NAME_None };
	const float WetTimes = Stat("WetDamage", 1.f);
	const FVector2f Here(Stand().X, Stand().Y);

	if (Stat("BigBangEvery") > 0.f && C->Alive() > 8 && Every("bang", Stat("BigBangEvery") / Rate))
	{
		int32 Shown = 0;
		for (int32 i = 0; i < C->Surfers.Num(); ++i)
		{
			FSurfer& S = C->Surfers[i];
			if (!ACrowd::IsFoe(S)) continue;
			if (Shown++ < 36) Zap(Up(S.Pos, 3200.f), S.Pos, 60.f, Spark, 0.45f);
			C->Hurt(S, Stat("BigBangDamage") * (Now < S.WetUntil ? WetTimes : 1.f), Me);
		}
		Round->Fx()->Ring(GetActorLocation(), 20000.f, Spark, 0.9f);
		Round->Noise2D("BigBang");
	}
	if (Stat("CloudCount") > 0.f && Every("cloud", Stat("CloudEvery", 1.2f) / Rate))
	{
		TArray<FSurfer*> Near = C->Gather(Here, Stat("CloudReach", 54.f) * 100.f * Reach);
		TArray<int32> Roads;
		for (const FSurfer* S : Near) if (Roads.Num() < FMath::RoundToInt(Stat("CloudCount"))) Roads.AddUnique(S->Road);
		for (const int32 R : Roads)
		{
			TArray<FSurfer*> On = Near.FilterByPredicate([R](const FSurfer* S) { return !S->bDead && S->Road == R; });
			if (On.IsEmpty()) continue;
			const FVector At = On[Dice.RandHelper(On.Num())]->Pos;
			Zap(Up(At, 2400.f), At, 75.f, Spark, 0.3f);
			Round->Fx()->Cloud(Up(At, 2500.f));
			Round->Fx()->Ring(At, Stat("CloudRadius", 5.f) * 100.f, Spark, 0.25f);
			for (FSurfer* S : C->Gather(FVector2f(At.X, At.Y), Stat("CloudRadius", 5.f) * 100.f)) C->Hurt(*S, Stat("CloudDamage"), Me);
			Round->Noise("LightningCloud", At);
		}
	}
	if (Stat("BatteryPerSecond") > 0.f && !bReleased)
	{
		// The battery saves up all wave and lets go when it gets crowded or the last ones are here.
		Charge += Stat("BatteryPerSecond") * Dt;
		if (Round->QueueLeft() == 0 || C->Alive() > 200)
		{
			TArray<FSurfer*> Near = C->Gather(Here, Stat("BatteryRadius", 60.f) * 100.f);
			Near.Sort([](const FSurfer& A, const FSurfer& B) { return A.Health > B.Health; });
			if (Near.Num() > 5 || Near.ContainsByPredicate([](const FSurfer* S) { return S->Info->bBoss; }))
			{
				bReleased = true;
				int32 Shown = 0;
				for (FSurfer* S : Near)
				{
					if (Charge <= 0.f) break;
					if (Shown++ < 30) Zap(Muzzle(), Up(S->Pos, 80.f), 80.f, Gold, 0.6f);
					Charge -= C->Hurt(*S, FMath::Min(Charge, S->Health + 1.f), Me) / FMax::Boost(*Round, Me); // help from Max Volume comes on top of what was saved up
				}
				Round->Noise2D("Battery");
			}
		}
	}
	if (const FSurfer* S = First(InRange)) AimAt(S->Pos);
	if (Cooldown > 0.f || InRange.IsEmpty()) return;
	FSurfer* S = First(InRange);
	if (!S) return;
	Cooldown = Stat("Interval", 2.f);
	Kick = 1.f;
	FVector From = Muzzle();
	float D = Stat("Damage");
	TSet<int32> Done;
	const bool bHuge = Stat("Damage") > 600.f;
	const int32 Jumps = FMath::RoundToInt(Stat("Jumps"));
	const float JumpRange = Stat("JumpRange", 8.f) * 100.f;
	for (int32 j = 0; j <= Jumps && S; ++j)
	{
		Done.Add(S->Id);
		const bool bWet = Now < S->WetUntil;
		const float X = D * (bWet ? WetTimes : 1.f);
		const FVector At = S->Pos;
		const int32 Id = S->Id;
		Zap(From, Up(At, 90.f), (bHuge ? 110.f : 55.f) * (j ? 0.7f : 1.f), bHuge ? Gold : Spark, 0.22f);
		if (Stat("StunSeconds") > 0.f) C->Stop(*S, Stat("StunSeconds"), false, Index);
		C->Hurt(*S, X, Me);
		if (bWet && Stat("ShockRadius") > 0.f)
		{
			Round->Fx()->Ring(At, Stat("ShockRadius") * 100.f, Spark, 0.2f);
			for (FSurfer* K : C->Gather(FVector2f(At.X, At.Y), Stat("ShockRadius") * 100.f)) if (K->Id != Id) C->Hurt(*K, X * Stat("ShockShare"), Me);
		}
		FSurfer* Next = nullptr;
		if (j < Jumps && JumpRange > 0.f)
		{
			float Best = FMath::Square(JumpRange);
			C->Near(FVector2f(At.X, At.Y), JumpRange, [&](FSurfer& K)
			{
				if (Done.Contains(K.Id)) return;
				const float Q = FVector::DistSquared2D(K.Pos, At);
				if (Q < Best || (Next && Q == Best && &K < Next)) { Best = Q; Next = &K; }
			});
		}
		From = Up(At, 90.f); S = Next; D *= 0.9f;
	}
	Round->Noise(bHuge ? "LightningBig" : "Lightning", Stand());
}
