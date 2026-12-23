#pragma once

#include "RoundGame.h"
#include "WeaponCarPart.h"

/**
 * Bouncy Whale, the mini evolution of the whale drop. All that belly flopping makes tired: one of the whales rolls onto her back, pops on a sleep mask and takes a nap.
 * Until she wakes up she is a bouncy castle. Surfers who walk into her fly off in a big arc, and the car gets a huge jump out of her belly.
 */
class FBouncyWhaleAct : public FTrickAct
{
	/** One whale. T is her own clock, like in FWhaleAct: she falls from 0 to 1. NapFrom: when the nap's clip started over, because somebody landed on her. */
	struct FSleeper
	{
		FShot W; FVector To; int32 Target = 0;
		float T = -0.4f, Yaw = 0, NapFrom = 0, Boing = -100, CarRest = 0;
		bool bSeen = true, bNaps = false, bFalling = false, bLanded = false, bRolled = false, bWoke = false, bLeft = false;
		FPropMemo Memo, Bubble;
	};
	/** A surfer on his way through the air. */
	struct FHop { FShot W; int32 Id = 0; FVector From, To; float T = 0; };
	TArray<FSleeper> Whales;
	TArray<FHop> Hops;
	double NextBounce = 0;

	/** From the art, at 30 a second: she rolls over 1.7 s after she starts to fall, and sleeps when Bouncy_Drop is over. After waking up she takes off 1.4 s later. */
	static constexpr float RollsAt = 1.7f, SleepsAt = 100 / 30.f, WakingUp = 110 / 30.f, LeavesAt = 1.4f, UsualEnd = 5.2f;
	/** Her belly at size 1, in cm: half as wide and half as long as she is, and how high. The flippers and the tail aren't bouncy. */
	static constexpr float Wide = 450.f, Long = 650.f, Top = 480.f;
	static constexpr int32 MostSeen = 3, MostHops = 16;
	static constexpr float HopTime = 1.f;
	static constexpr ESurferClip StarJump = WeaponClips::Boing<ESurferClip>();

public:
	/** The numbers of the mini evolution. A row in data/weapon_evolution_stats.csv wins, and the F1 page wins over that. */
	static inline FTrickNumber NapSeconds = FTrickNumber(TEXT("NapSeconds"), 6.f);
	static inline FTrickNumber NapsAtOnce = FTrickNumber(TEXT("NapsAtOnce"), 2.f); // the others fall and leave as before
	static inline FTrickNumber BounceDamage = FTrickNumber(TEXT("BounceDamage"), 0.4f); // whoever bounces off her, when he lands, as a share of Damage
	static inline FTrickNumber BounceMetres = FTrickNumber(TEXT("BounceMetres"), 9.f);
	static inline FTrickNumber JumpSpeed = FTrickNumber(TEXT("JumpSpeed"), 17.f); // m/s, straight up, for the car
	/** From the F1 menu: one takes a nap right in front of the car. */
	static inline bool bNapNow = false;

	virtual TArray<FName> Pieces() const override { return { "BouncyWhale", "BouncyWhale_Bubble" }; }
	virtual void Clear() override { Whales.Reset(); Hops.Reset(); NextBounce = 0; bNapNow = false; }

	virtual bool Fire(const FShot& W) override
	{
		bool bAny = false;
		for (int32 i = 0; i < W.Count; ++i)
		{
			// The same taste as before: the group that can take the most.
			const FSurfer* S = Choose(Near(CarFlat(), W.Reach, W), i ? 5 : 14, [&](const FSurfer& O)
			{
				float Sum = 0.f;
				for (const FSurfer* V : Near(O.Pos, W.Radius, W)) Sum += V->Health;
				return Sum;
			});
			if (!S) break;
			bAny = true;
			Drop(W, Lead(*S, 1.4f), S->Id, -0.4f - 0.7f * i, i == 0);
		}
		return bAny;
	}

	virtual void Move(float Dt) override
	{
		if (bNapNow)
		{
			bNapNow = false;
			if (IsOn() && Car()) Drop(FTricks::Stronger(Shot()), CarAt() + Ahead() * 3500., 0, 0.f, true, true);
		}
		const float Nap = FMath::Max(Tuned(NapSeconds), 0.5f);
		const FSleeper* Snores = nullptr; double Closest = MAX_flt;
		for (int32 k = 0; k < Whales.Num(); ++k)
		{
			FSleeper& B = Whales[k];
			B.T += Dt;
			// She follows her target until halfway down. After that you can count on the shadow.
			if (const FSurfer* S = Who(B.Target); S && B.T < 0.45f) B.To = FMath::VInterpTo(B.To, Lead(*S, 1.f - B.T), Dt, 5.f);
			if (!B.bLanded) B.To.Z = Floor(FVector2f(B.To.X, B.To.Y), B.To.Z);
			if (B.T >= 0.f && !B.bFalling) { B.bFalling = true; Say("WhaleFall", B.To); }
			if (B.T >= 1.f && !B.bLanded)
			{
				B.bLanded = true;
				Flop(FSleeper(B)); // a copy, because a hit can end the round and clear the list
				if (!Whales.IsValidIndex(k)) return;
				continue;
			}
			if (!B.bNaps) { if (B.T >= 2.97f && !B.bLeft) { B.bLeft = true; if (B.bSeen) Say("WhaleExit", B.To); } continue; }
			if (B.T >= RollsAt && !B.bRolled) { B.bRolled = true; Say("bouncy_rolls", B.To); }
			if (B.T < SleepsAt) { B.NapFrom = B.T; continue; }
			const float Wakes = SleepsAt + Nap;
			if (B.T < Wakes)
			{
				if (B.T - B.Boing > ClipSeconds("BouncyWhale", "Bouncy_Boing") && B.Boing > B.NapFrom) B.NapFrom = B.T; // the push ends where the nap starts
				if (const double D = FVector::DistSquared(B.To, CarAt()); D < Closest) { Closest = D; Snores = &B; }
				Castle(B, Dt);
				continue;
			}
			if (!B.bWoke) { B.bWoke = true; Say("bouncy_wakes", B.To); }
			if (B.T >= Wakes + LeavesAt && !B.bLeft) { B.bLeft = true; Say("WhaleExit", B.To); }
		}
		if (Snores) Hum("bouncy_snore_loop", Snores->To);
		Whales.RemoveAll([Nap](const FSleeper& B) { return B.T > (B.bNaps ? SleepsAt + Nap + WakingUp : UsualEnd); });
		MoveHops(Dt);
	}

	virtual void Draw() override
	{
		const float Wakes = SleepsAt + FMath::Max(Tuned(NapSeconds), 0.5f);
		for (FSleeper& B : Whales)
		{
			if (!B.bSeen) continue;
			// Ring and shadow show the area that counts, as before.
			const float Area = B.W.Radius / 800.f;
			if (B.T < 1.f && B.T > -0.3f)
			{
				Put("Warning_Ring", FTransform(OnSlope(B.To, 0.f) * FQuat(FVector::UpVector, Clock() * 0.6f), B.To + Skyward(22), FVector(Area)), NAME_None, 0.f, nullptr, FMath::Clamp((B.T + 0.3f) * 6.f, 0.f, 1.f));
				Put("Whale_Shadow", FTransform(OnSlope(B.To, B.Yaw), B.To + Skyward(18), FVector(Area * FMath::Lerp(0.2f, 1.f, FMath::Clamp(B.T, 0.f, 1.f)))));
			}
			if (B.T < 0.f) continue;
			const FTransform At(FPropArt::Facing(B.Yaw), B.To, FVector(BodySize(B)));
			if (!B.bNaps) { Put("Whale", At, "Whale_Drop", B.T, &B.Memo); continue; }
			FName Clip = "Bouncy_Drop"; float Time = B.T;
			if (B.T >= Wakes) { Clip = "Bouncy_WakeUp"; Time = B.T - Wakes; }
			else if (B.T >= SleepsAt && B.Boing > B.NapFrom) { Clip = "Bouncy_Boing"; Time = B.T - B.Boing; }
			else if (B.T >= SleepsAt) { Clip = "Bouncy_Nap_Loop"; Time = B.T - B.NapFrom; }
			Put("BouncyWhale", At, Clip, Time, &B.Memo);
			if (B.T > RollsAt) Put("BouncyWhale_Bubble", At, Clip, Time, &B.Bubble);
		}
	}

private:
	static float BodySize(const FSleeper& B) { return B.W.Radius / 800.f * B.W.Look; }

	void Drop(const FShot& W, const FVector& To, int32 Target, float Start, bool bMayNap, bool bSurely = false)
	{
		int32 Out = 0, Naps = 0;
		for (const FSleeper& O : Whales) { Out += O.bSeen; Naps += O.bNaps; }
		FSleeper B;
		B.W = W; B.Target = Target; B.To = To; B.T = Start;
		B.Yaw = YawAlong(CarAt() - To); // she looks at you, and later the mask does
		B.bNaps = bSurely || (bMayNap && Naps < FMath::RoundToInt(Tuned(NapsAtOnce)));
		B.bSeen = B.bNaps || Out < MostSeen;
		Whales.Add(MoveTemp(B));
	}

	/** The belly flop itself is the one of the whale drop. */
	void Flop(const FSleeper& B)
	{
		for (FSurfer* S : Near(B.To, B.W.Radius, B.W))
		{
			FBlow Blow;
			// Under her belly they go flat. At the edge the splash throws them.
			if (FVector::Dist2D(S->Pos, B.To) < B.W.Radius * 0.72f) Blow.bFlat = true;
			else { Blow.End = ESurferClip::Blasted; Blow.Kick = (S->Pos - B.To).GetSafeNormal2D() * 900. + Skyward(Dice().FRandRange(900.f, 1400.f)); }
			Strike(*S, B.W.Damage, B.W, Blow);
		}
		if (B.bSeen)
		{
			const float Area = B.W.Radius / 800.f;
			Show("Splash", "Splash_Burst", FTransform(FPropArt::Facing(B.Yaw), B.To, FVector(Area * FMath::Lerp(0.35f, 1.f, FMath::Min(B.W.Look, 1.f)))), 1.2f, 0.2f);
			Show("Whale_Puddle", NAME_None, FTransform(OnSlope(B.To, B.Yaw), B.To + Skyward(14), FVector(Area)), 7.f, 1.5f);
			Fx().Splash(B.To, 2.6f); Fx().Splash(B.To, 2.2f);
			Fx().Ring(B.To, B.W.Radius * 1.25f, Froth, 0.5f);
		}
		Say("WhaleFlop", B.To);
		Shake(B.To, 0.95f);
	}

	/** Where somebody is on her: 0 in the middle, 1 at the edge of the belly. */
	static double OnBelly(const FSleeper& B, const FVector& P)
	{
		const FVector D = (P - B.To) / BodySize(B), Nose = Toward(B.Yaw);
		return FMath::Sqrt(FMath::Square((D | Nose) / Long) + FMath::Square((D.X * Nose.Y - D.Y * Nose.X) / Wide));
	}

	/** She sleeps, and everybody bounces. */
	void Castle(FSleeper& B, float Dt)
	{
		const float Size = BodySize(B);
		// The car: a dome that throws it up again. Nothing solid, so there are no bumps in the way.
		B.CarRest -= Dt;
		if (const double U = OnBelly(B, CarAt()); U < 0.85 && B.CarRest <= 0.f && CarAt().Z < B.To.Z + Top * Size * FMath::Sqrt(1. - U * U) + 60.)
		{
			const FVector Speed = Car()->GetState().Velocity * FVector(1, 1, 0);
			// Whoever just stands there rolls off.
			const FVector Off = Speed.Size() < 500. ? ((CarAt() - B.To).GetSafeNormal2D() * 500. + Ahead() * 200.) : Speed;
			Car()->Toss(Off + Skyward(Tuned(JumpSpeed) * 100.f));
			B.CarRest = 0.6f; B.Boing = B.T;
			Say("bouncy_jump", CarAt());
			Shake(CarAt(), 0.5f);
			Fx().Ring(CarAt(), 350.f, Pinky, 0.35f);
		}
		for (FSurfer* S : Near(B.To, Long * Size * 1.1f, B.W))
		{
			const double U = OnBelly(B, S->Pos);
			if (U > 1. || S->bDead || S->Mood == ESurferMood::Held || S->Mood == ESurferMood::Fly || TooHeavy(*S) || Crowd().Clock() < S->FlatUntil || S->Pos.Z > B.To.Z + Top * Size) continue;
			const FVector Out = (S->Pos - B.To).GetSafeNormal2D();
			if (Hops.Num() >= MostHops || !Grab(*S, HopTime + 0.3f, StarJump != ESurferClip::Num && S->Kind == 0 ? StarJump : ESurferClip::Dropped))
			{
				// He has just been thrown, so this time he walks around her.
				const FVector Side(Out.Y, -Out.X, 0);
				S->Pos += (Out * 1.2 + Side * (S->Id % 2 ? 0.8 : -0.8)) * (350. * Dt);
				continue;
			}
			FHop H;
			H.W = B.W; H.Id = S->Id; H.From = S->Pos;
			H.To = B.To + Out.RotateAngleAxis(Dice().FRandRange(-25.f, 25.f), FVector::UpVector) * (FMath::Max(Wide, Long) * Size + Tuned(BounceMetres) * 100.f * Dice().FRandRange(0.7f, 1.2f));
			H.To.Z = Floor(FVector2f(H.To.X, H.To.Y), B.To.Z);
			if (FMath::Abs(H.To.Z - B.To.Z) > 500.) H.To = S->Pos + Out * 300.; // not over the edge of the gorge
			Hops.Add(MoveTemp(H));
			if (Now() < NextBounce) continue;
			NextBounce = Now() + 0.5;
			if (B.T - B.Boing > 0.5f) B.Boing = B.T;
			Say("bouncy_bounce", S->Pos);
		}
	}

	void MoveHops(float Dt)
	{
		for (int32 k = 0; k < Hops.Num(); ++k)
		{
			FHop& H = Hops[k];
			H.T += Dt;
			FSurfer* S = Who(H.Id);
			if (!S || S->Mood != ESurferMood::Held) { Hops.RemoveAt(k--); continue; }
			const float U = FMath::Min(H.T / HopTime, 1.f), Middle = (S->HoldClip == StarJump ? 85.f : 0.f) * S->Size; // the star jump turns around the middle of the body
			S->Pos = FMath::Lerp(H.From, H.To, (double)U) + Skyward(Middle + 420.f * 4.f * U * (1.f - U));
			S->Yaw += 200.f * Dt;
			S->Vel = FVector::ZeroVector;
			if (U < 1.f) continue;
			const FShot W = H.W; const FVector Way = (H.To - H.From).GetSafeNormal2D();
			S->Pos = H.To;
			Hops.RemoveAt(k--);
			FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = Way * 300. + Skyward(300);
			Release(*S, Blow.Kick);
			Wound(*S, W.Damage * Tuned(BounceDamage), W, Blow);
		}
	}
};

static FTunePageMaker BouncyWhaleLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Whale, Bouncy Whale: how long she sleeps"), TEXT("s"), TEXT("WhaleDrop"), FBouncyWhaleAct::NapSeconds, 0.5, 1, 20, 1);
	FTricks::Line(P, TEXT("Whale, Bouncy Whale: how many sleep at once"), TEXT(""), TEXT("WhaleDrop"), FBouncyWhaleAct::NapsAtOnce, 1, 1, 4, 0);
	FTricks::Line(P, TEXT("Whale, Bouncy Whale: how hard she throws the car up"), TEXT("m/s"), TEXT("WhaleDrop"), FBouncyWhaleAct::JumpSpeed, 1, 5, 35, 0);
	FTricks::Line(P, TEXT("Whale, Bouncy Whale: how far surfers bounce"), TEXT("m"), TEXT("WhaleDrop"), FBouncyWhaleAct::BounceMetres, 1, 2, 25, 0);
	FTricks::Line(P, TEXT("Whale, Bouncy Whale: damage of a bounce"), TEXT("of the belly flop"), TEXT("WhaleDrop"), FBouncyWhaleAct::BounceDamage, 0.1, 0, 3, 1);
	P.Action(TEXT("Whale, Bouncy Whale: one takes a nap ahead of the car"), [] { FBouncyWhaleAct::bNapNow = true; });
}, FTricks::Shown);
