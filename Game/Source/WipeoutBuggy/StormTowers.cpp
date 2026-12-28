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

	const FName N_HurricaneEvery("HurricaneEvery"), N_Cat6("cat6"), N_HurricaneDamage("HurricaneDamage"), N_FanCategory6("FanCategory6");
	const FName N_TornadoEvery("TornadoEvery"), N_Nado("nado"), N_TornadoCount("TornadoCount"), N_TornadoSeconds("TornadoSeconds");
	const FName N_TornadoRadius("TornadoRadius"), N_TornadoDps("TornadoDps"), N_TornadoChases("TornadoChases"), N_FanTornado("FanTornado");
	const FName N_PullRange("PullRange"), N_GroundedDamageTaken("GroundedDamageTaken"), N_Interval("Interval"), N_ConeDegrees("ConeDegrees");
	const FName N_Push("Push"), N_GroundSeconds("GroundSeconds"), N_Damage("Damage"), N_LiftSeconds("LiftSeconds"), N_FallDamage("FallDamage");
	const FName N_StunRestSeconds("StunRestSeconds"), N_FanLift("FanLift"), N_FanGust("FanGust");
	const FName N_WetDamage("WetDamage"), N_BigBangEvery("BigBangEvery"), N_Bang("bang"), N_BigBangDamage("BigBangDamage"), N_BigBang("BigBang");
	const FName N_CloudCount("CloudCount"), N_CloudEvery("CloudEvery"), N_Cloud("cloud"), N_CloudReach("CloudReach");
	const FName N_CloudRadius("CloudRadius"), N_CloudDamage("CloudDamage"), N_LightningCloud("LightningCloud");
	const FName N_BatteryPerSecond("BatteryPerSecond"), N_BatteryRadius("BatteryRadius"), N_Battery("Battery");
	const FName N_Jumps("Jumps"), N_JumpRange("JumpRange"), N_StunSeconds("StunSeconds"), N_ShockRadius("ShockRadius"), N_ShockShare("ShockShare");
	const FName N_LightningBig("LightningBig"), N_Lightning("Lightning");
}

void ATowerActor::ThinkFan(float Dt, TArray<FSurfer*>& InRange)
{
	ACrowd* C = Round->Crowd();
	const double Now = C->Clock();
	const FDamageFrom Me{ Index, NAME_None };
	Cooldown = FMath::Max(Cooldown, -1.f);
	const FVector2f Here(Stand().X, Stand().Y);

	const float HurricaneEvery = Stat(N_HurricaneEvery);
	if (HurricaneEvery > 0.f && !FGameData::bOldNumbers && ARoundGame::Try(ARoundGame::HurricaneTry, "HurricaneShared") > 0.f)
	{
		// Category 6: all finished fans blow at the same moment, each takes those within its reach, and then it's calm until the next time.
		if (C->Alive() > 10 && (Now >= Round->HurricaneNext || Round->HurricaneNext > Now + HurricaneEvery / Rate + 1.)) { Round->HurricaneLast = Now; Round->HurricaneNext = Now + HurricaneEvery / Rate; }
		if (Round->HurricaneLast >= 0. && Now >= Round->HurricaneLast && Now - Round->HurricaneLast < 1. && Every(N_Cat6, 2.f))
		{
			const float HurricaneDmg = Stat(N_HurricaneDamage);
			int32 Together = 0;
			for (const FSurfer* S : InRange) Together += !S->bDead && !C->InAir(*S);
			for (FSurfer* S : InRange)
			{
				if (S->bDead || S->Mood == ESurferMood::Held || C->IsFresh(*S)) continue;
				S->HeldBy = Index; S->HeldUntil = Now + 3.;
				if (!C->InAir(*S) && Round->Map().Roads.IsValidIndex(S->Road) && C->MaySendBack(*S))
				{
					if (const float To = C->PlaceAtSea(*S, Together); To >= 0.f) C->BlowToSea(*S, To);
				}
				C->Hurt(*S, HurricaneDmg, Me);
			}
			if (Together)
			{
				for (float A = 0.f; A < 360.f; A += 45.f) { const FVector2f P = Here + FVector2f(Range() * .6f, 0.f).GetRotated(A); Round->Fx()->Ring(FVector(P.X, P.Y, C->Ground(P, Stand().Z) + 80.f), 900.f, Wind, 0.7f); }
				Round->Noise2D(N_FanCategory6);
			}
		}
	}
	else if (HurricaneEvery > 0.f && C->Alive() > 10 && Every(N_Cat6, HurricaneEvery / Rate))
	{
		// Category 6: a whole road goes back into the sea.
		const int32 Road = BusiestRoad(60.f);
		const FRoad& R = Round->Map().Roads[Road];
		const float HurricaneDmg = Stat(N_HurricaneDamage);
		const double HoldUntil = Now + 3.0;
		int32 Together = 0;
		for (const FSurfer& S : C->Surfers) Together += ACrowd::IsFoe(S) && S.Road == Road && S.Mood != ESurferMood::Held && !C->InAir(S);
		for (int32 i = 0; i < C->Surfers.Num(); ++i)
		{
			FSurfer& S = C->Surfers[i];
			if (!ACrowd::IsFoe(S) || S.Road != Road || S.Mood == ESurferMood::Held) continue;
			S.HeldBy = Index; S.HeldUntil = HoldUntil;
			if (C->InAir(S)) { C->Hurt(S, HurricaneDmg, Me); continue; }
			if (const float To = C->PlaceAtSea(S, Together); To >= 0.f) C->BlowToSea(S, To);
			C->Hurt(S, HurricaneDmg, Me);
		}
		for (float A = 10.f; A < R.Length(); A += 16.f) { const FVector2f P = R.At(A); Round->Fx()->Ring(FVector(P.X, P.Y, C->RoadGround(Road, A) + 80.f), 900.f, Wind, 0.7f); }
		Round->Noise2D(N_FanCategory6);
	}
	if (const float TornadoEvery = Stat(N_TornadoEvery); TornadoEvery > 0.f && InRange.Num() && Every(N_Nado, TornadoEvery / Rate))
	{
		const int32 TornadoCount = FMath::RoundToInt(Stat(N_TornadoCount, 1.f));
		const double TornadoUntil = Now + Stat(N_TornadoSeconds, 10.f);
		const float TornadoRadius = Stat(N_TornadoRadius, 5.f) * 100.f;
		const float TornadoDps = Stat(N_TornadoDps);
		const bool bTornadoChases = Stat(N_TornadoChases) > 0.f;
		for (int32 i = 0; i < TornadoCount; ++i)
		{
			const FSurfer* S = i ? InRange[Dice.RandHelper(InRange.Num())] : First(InRange);
			if (!S) continue;
			FTornado T;
			T.At = S->Flat(); T.Road = S->Road; T.Along = S->Along; T.Until = TornadoUntil;
			T.Radius = TornadoRadius; T.Dps = TornadoDps; T.Tower = Index; T.bChases = bTornadoChases; T.bAir = C->InAir(*S);
			Round->Tornadoes.Add(T);
		}
		Round->Noise(N_FanTornado, GetActorLocation());
	}
	// Tailwind 3 keeps everyone with a kite around the fan on the ground.
	if (const float Pull = Stat(N_PullRange); Pull > 0.f)
	{
		const float GroundedTaken = Stat(N_GroundedDamageTaken, 1.f);
		const double HoldUntil = Now + 3.0;
		C->Near(Here, Pull * 100.f * Reach, [&](FSurfer& S) { if (S.Info->bFlies) { C->Ground(S, 1.f, GroundedTaken); S.HeldBy = Index; S.HeldUntil = HoldUntil; } });
	}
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
	Cooldown = Stat(N_Interval, 2.f);
	Kick = 1.f;
	const FVector2f To = (Main->Flat() - Here).GetSafeNormal();
	const float ConeDeg = Stat(N_ConeDegrees, 60.f);
	const float Half = FMath::Cos(FMath::DegreesToRadians(ConeDeg * 0.5f));
	const float PushVal = Stat(N_Push);
	const float GroundSec = Stat(N_GroundSeconds);
	const float BaseDmg = Stat(N_Damage);
	const float LiftSec = Stat(N_LiftSeconds);
	const float FallDmg = LiftSec > 0.f ? Stat(N_FallDamage) : 0.f;
	const float StunRest = LiftSec > 0.f ? Round->Rule(N_StunRestSeconds) : 0.f;
	for (FSurfer* S : InRange)
	{
		if (S->bDead || FVector2f::DotProduct((S->Flat() - Here).GetSafeNormal(), To) < Half) continue;
		C->Push(*S, PushVal, FVector2f::ZeroVector, Index);
		C->Ground(*S, GroundSec);
		float D = BaseDmg;
		if (LiftSec > 0.f && S->Info->PushTaken >= 0.8f && !S->Info->bBoss)
		{
			// Up they go, and down again. Then they get a short break: once back on their feet they can walk a bit before a fan lifts them again. It still hurts and pushes them.
			D += FallDmg;
			if (C->CanStop(*S) && S->Mood != ESurferMood::Fly && S->Mood != ESurferMood::Held)
			{
				constexpr float Rise = 980.f, Air = 2.f * Rise / 1500.f, GettingUp = 0.6f;
				C->Stop(*S, LiftSec, false, Index);
				C->KnockDown(*S, FVector(To.X * 260.f, To.Y * 260.f, Rise));
				S->StopRest = Now + Air + GettingUp + StunRest;
				Round->Noise(N_FanLift, S->Pos);
			}
		}
		C->Hurt(*S, D, Me);
	}
	// Gusts of air along the cone
	const float Far = Range();
	const FVector From = Muzzle();
	for (int32 i = -5; i <= 5; ++i)
	{
		const FVector2f U = To.GetRotated((i + FMath::FRandRange(-0.4f, 0.4f)) * ConeDeg * 0.09f);
		const FVector2f E = Here + U * Far * FMath::FRandRange(0.7f, 0.95f);
		Gusts.Add({ From, FVector(E.X, E.Y, C->Ground(E, From.Z) + FMath::FRandRange(80.f, 420.f)), 0.f });
	}
	Round->Noise(N_FanGust, Stand());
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
	const float WetTimes = Stat(N_WetDamage, 1.f);
	const FVector2f Here(Stand().X, Stand().Y);

	if (const float BigBangEvery = Stat(N_BigBangEvery); BigBangEvery > 0.f && C->Alive() > 8 && Every(N_Bang, BigBangEvery / Rate))
	{
		const float BigBangDmg = Stat(N_BigBangDamage);
		int32 Shown = 0;
		for (int32 i = 0; i < C->Surfers.Num(); ++i)
		{
			FSurfer& S = C->Surfers[i];
			if (!ACrowd::IsFoe(S)) continue;
			if (Shown++ < 36) Zap(Up(S.Pos, 3200.f), S.Pos, 60.f, Spark, 0.45f);
			C->Hurt(S, BigBangDmg * (Now < S.WetUntil ? WetTimes : 1.f), Me);
		}
		Round->Fx()->Ring(GetActorLocation(), 20000.f, Spark, 0.9f);
		Round->Noise2D(N_BigBang);
	}
	if (const float CloudCountF = Stat(N_CloudCount); CloudCountF > 0.f && Every(N_Cloud, Stat(N_CloudEvery, 1.2f) / Rate))
	{
		const int32 CloudCount = FMath::RoundToInt(CloudCountF);
		const float CloudRad = Stat(N_CloudRadius, 5.f) * 100.f;
		const float CloudDmg = Stat(N_CloudDamage);
		TArray<FSurfer*> Near = C->Gather(Here, Stat(N_CloudReach, 54.f) * 100.f * Reach);
		TArray<int32> Roads;
		for (const FSurfer* S : Near) if (Roads.Num() < CloudCount) Roads.AddUnique(S->Road);
		for (const int32 R : Roads)
		{
			TArray<FSurfer*> On = Near.FilterByPredicate([R](const FSurfer* S) { return !S->bDead && S->Road == R; });
			if (On.IsEmpty()) continue;
			const FVector At = On[Dice.RandHelper(On.Num())]->Pos;
			Zap(Up(At, 2400.f), At, 75.f, Spark, 0.3f);
			RainAt = At; RainUntil = Now + 1.1;
			Round->Fx()->Cloud(Up(At, 2500.f));
			Round->Fx()->Ring(At, CloudRad, Spark, 0.25f);
			for (FSurfer* S : C->Gather(FVector2f(At.X, At.Y), CloudRad)) C->Hurt(*S, CloudDmg, Me);
			Round->Noise(N_LightningCloud, At);
		}
	}
	if (const float BatteryPerSec = Stat(N_BatteryPerSecond); BatteryPerSec > 0.f && !bReleased)
	{
		// The battery saves up all wave and lets go when it gets crowded or the last ones are here.
		Charge += BatteryPerSec * Dt;
		if (Round->QueueLeft() == 0 || C->Alive() > 200)
		{
			TArray<FSurfer*> Near = C->Gather(Here, Stat(N_BatteryRadius, 60.f) * 100.f);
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
				Round->Noise2D(N_Battery);
			}
		}
	}
	FSurfer* S = First(InRange);
	if (S) AimAt(S->Pos);
	if (Cooldown > 0.f || !S) return;
	Cooldown = Stat(N_Interval, 2.f);
	Kick = 1.f;
	FVector From = Muzzle();
	float D = Stat(N_Damage);
	TSet<int32> Done;
	const bool bHuge = D > 600.f;
	const int32 Jumps = !FGameData::bSingleBolt && Tier[1] >= 3 ? 1 : FMath::RoundToInt(Stat(N_Jumps));
	const float JumpRange = Stat(N_JumpRange, 8.f) * 100.f;
	const float StunSec = Stat(N_StunSeconds);
	const float ShockRad = Stat(N_ShockRadius);
	const float ShockShare = ShockRad > 0.f ? Stat(N_ShockShare) : 0.f;
	for (int32 j = 0; j <= Jumps && S; ++j)
	{
		Done.Add(S->Id);
		const bool bWet = Now < S->WetUntil;
		const float X = D * (bWet ? WetTimes : 1.f);
		const FVector At = S->Pos;
		const int32 Id = S->Id;
		Zap(From, Up(At, 90.f), (bHuge ? 110.f : 55.f) * (j ? 0.7f : 1.f), bHuge ? Gold : Spark, 0.22f);
		// Only the first hop and the first real stun of a volley need an accent.
		if (j == 1) Round->Detail("bolt_jump", At, .4f, false, 1.06f);
		if (StunSec > 0.f)
		{
			const double BeforeStop = S->StopUntil;
			C->Stop(*S, StunSec, false, Index);
			if (S->StopUntil > BeforeStop) Round->Detail("bolt_stun", At, .8f);
		}
		C->Hurt(*S, X, Me);
		if (bWet && ShockRad > 0.f)
		{
			Round->Detail("bolt_wet", At, .6f);
			Round->Fx()->Ring(At, ShockRad * 100.f, Spark, 0.2f);
			for (FSurfer* K : C->Gather(FVector2f(At.X, At.Y), ShockRad * 100.f)) if (K->Id != Id) C->Hurt(*K, X * ShockShare, Me);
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
	Round->Noise(bHuge ? N_LightningBig : N_Lightning, Stand());
}
