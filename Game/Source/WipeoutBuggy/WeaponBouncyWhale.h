#pragma once

#include "RoundGame.h"
#include "WeaponBellyFlop.h"
#include "WeaponCarPart.h"

/**
 * Bouncy Whale, the mini evolution of the whale drop. All that belly flopping makes tired: one of the whales rolls onto her back, pops on a sleep mask and takes a nap.
 * Until she wakes up she is a bouncy castle. Surfers who walk into her fly off in a big arc, and the car gets a huge jump out of her belly.
 * She jumps out of a whirlpool like the whale drop and only lies down beside the car's way. When she wakes up, she sinks into a whirlpool under her.
 */
class FBouncyWhaleAct : public FBellyFlopAct
{
	/** One whale. T is her own clock, like in FWhaleAct: she falls from 0 to 1. NapFrom: when the nap's clip started over, because somebody landed on her. */
	struct FSleeper
	{
		FShot W; FVector To; int32 Target = 0;
		float T = -0.4f, Yaw = 0, NapFrom = 0, Boing = -100, CarRest = 0, Clear = 1;
		bool bCalf = false, bSeen = true, bNaps = false, bFalling = false, bLanded = false, bRolled = false, bWoke = false, bLeft = false, bSinks = false;
		FPropMemo Memo, Bubble, Hole;
	};
	/** A surfer on his way through the air. */
	struct FHop { FShot W; int32 Id = 0; FVector From, To; float T = 0; };
	TArray<FSleeper> Whales;
	TArray<FHop> Hops;
	double NextBounce = 0;

	/** From the art, at 30 a second: she rolls over 1.7 s after she starts to fall, and sleeps when Bouncy_Drop is over. After waking up she takes off 1.4 s later. */
	static constexpr float RollsAt = 1.7f, SleepsAt = 100 / 30.f, WakingUp = 110 / 30.f, LeavesAt = 1.4f, Sinking = 0.9f, UsualEnd = 5.2f;
	/** Her belly at size 1, in cm: half as wide and half as long as she is, and how high. The flippers and the tail aren't bouncy. */
	static constexpr float Wide = 450.f, Long = 650.f, Top = 480.f;
	static constexpr int32 MostSeen = 3, MostHops = 16;
	static constexpr float HopTime = 1.f;
	static constexpr ESurferClip StarJump = WeaponClips::Boing<ESurferClip>();

public:
	/** The numbers of the mini evolution. A row in data/weapon_evolution_stats.csv wins, and the F1 page wins over that. */
	static inline FTrickNumber NapSeconds = FTrickNumber(TEXT("NapSeconds"), 6.f);
	static inline FTrickNumber NapsAtOnce = FTrickNumber(TEXT("NapsAtOnce"), 1.f); // the others leave right away
	static inline FTrickNumber BounceDamage = FTrickNumber(TEXT("BounceDamage"), 0.4f); // whoever bounces off her, when he lands, as a share of Damage
	static inline FTrickNumber BounceMetres = FTrickNumber(TEXT("BounceMetres"), 9.f);
	static inline FTrickNumber JumpSpeed = FTrickNumber(TEXT("JumpSpeed"), 17.f); // m/s, straight up, for the car
	/** From the F1 menu: one takes a nap right in front of the car. */
	static inline bool bNapNow = false;

	virtual TArray<FName> Pieces() const override { return { "BouncyWhale", "BouncyWhale_Bubble" }; }
	virtual void Clear() override { Whales.Reset(); Leaps.Reset(); Hops.Reset(); NextBounce = 0; bNapNow = false; }

	virtual bool Fire(const FShot& W) override
	{
		bool bAny = false;
		if (Jumps())
		{
			int32 Naps = 0;
			for (const FSleeper& B : Whales) Naps += B.bNaps;
			for (const FLeap& L : Leaps) Naps += L.bStays && !L.bLanded;
			for (int32 i = 0; i < W.Count; ++i)
			{
				const FShot One = OneOf(W, i);
				// No room for a nap beside the road? Then she only jumps this time.
				if ((!i && Naps < FMath::RoundToInt(Tuned(NapsAtOnce)) && Jump(One, false, 0.f, 16, true)) || Jump(One, i > 0, 0.45f * i, i ? 6 : 16)) bAny = true;
				else if (!i) break;
			}
			return bAny;
		}
		for (int32 i = 0; i < W.Count; ++i)
		{
			const FShot One = OneOf(W, i);
			const FSurfer* S = Heaviest(One, i ? 5 : 14);
			if (!S) break;
			bAny = true;
			Drop(One, Lead(*S, 1.4f), S->Id, -0.4f - 0.7f * i, i == 0);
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
		MoveLeaps(Dt, IsOn());
		const float Nap = FMath::Max(Tuned(NapSeconds), 0.5f);
		const FSleeper* Snores = nullptr; double Closest = MAX_flt;
		for (int32 k = 0; k < Whales.Num(); ++k)
		{
			FSleeper& B = Whales[k];
			B.T += Dt;
			if (Car()) FDriversView(*Car()).Soften(B.Clear, B.To + Skyward(Top * 0.5f * BodySize(B.W)), BodyGirth * BodySize(B.W), Dt);
			// She follows her target until halfway down. After that you can count on the shadow.
			if (const FSurfer* S = Who(B.Target); S && B.T < 0.45f) B.To = FMath::VInterpTo(B.To, Lead(*S, 1.f - B.T), Dt, 5.f);
			if (!B.bLanded) B.To.Z = Floor(FVector2f(B.To.X, B.To.Y), B.To.Z);
			if (B.T >= 0.f && !B.bFalling) { B.bFalling = true; Say("WhaleFall", B.To); }
			if (B.T >= 1.f && !B.bLanded)
			{
				B.bLanded = true;
				Flop(B.W, B.To, B.Yaw, B.bSeen, B.bCalf); // a hit can end the round and clear the list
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
			if (B.T >= Wakes + LeavesAt && !B.bLeft) { B.bLeft = true; if (B.bSinks) Fx().Splash(B.To, 0.8f); else Say("WhaleExit", B.To); }
		}
		if (Snores) Hum("bouncy_snore_loop", Snores->To);
		Whales.RemoveAll([Nap](const FSleeper& B) { return B.T > (B.bSinks ? SleepsAt + Nap + LeavesAt + Sinking : B.bNaps ? SleepsAt + Nap + WakingUp : UsualEnd); });
		MoveHops(Dt);
	}

	virtual void Draw() override
	{
		DrawLeaps();
		const float Wakes = SleepsAt + FMath::Max(Tuned(NapSeconds), 0.5f);
		for (FSleeper& B : Whales)
		{
			if (!B.bSeen) continue;
			Marks(B.W, B.To, B.Yaw, B.T);
			if (B.T < 0.f) continue;
			FTransform At(FPropArt::Facing(B.Yaw), B.To, FVector(BodySize(B.W)));
			if (const float Down = B.T - Wakes - LeavesAt; B.bSinks && Down > -0.5f)
			{
				// The whirlpool opens under her while she rolls over, and down she goes.
				Pool(B.To, 860.f * BodySize(B.W) * Eased((Down + 0.5f) / 0.4f) * (1.f - Eased((Down - 0.5f) / 0.4f)), &B.Hole);
				if (Down > 0.f) At.AddToTranslation(Skyward(-900.f * BodySize(B.W) * FMath::Square(FMath::Min(Down / 0.6f, 1.2f))));
			}
			if (!B.bNaps) { Put("Whale", At, "Whale_Drop", B.T, &B.Memo); continue; }
			FName Clip = "Bouncy_Drop"; float Time = B.T;
			if (B.T >= Wakes) { Clip = "Bouncy_WakeUp"; Time = B.bSinks ? FMath::Min(B.T - Wakes, LeavesAt) : B.T - Wakes; }
			else if (B.T >= SleepsAt && B.Boing > B.NapFrom) { Clip = "Bouncy_Boing"; Time = B.T - B.Boing; }
			else if (B.T >= SleepsAt) { Clip = "Bouncy_Nap_Loop"; Time = B.T - B.NapFrom; }
			Put("BouncyWhale", At, Clip, Time, &B.Memo, B.Clear);
			if (B.T > RollsAt) Put("BouncyWhale_Bubble", At, Clip, Time, &B.Bubble, B.Clear);
		}
	}

protected:
	/** She has just landed on her belly and lies down. The rest is the nap as always. */
	virtual void Stays(const FLeap& L) override
	{
		FSleeper B;
		B.W = L.W; B.To = L.To; B.T = 1.f; B.Yaw = YawAlong(L.To - L.From); B.Clear = L.Seen;
		B.bNaps = B.bSinks = B.bFalling = B.bLanded = true;
		Whales.Add(MoveTemp(B));
	}

private:
	void Drop(const FShot& W, const FVector& To, int32 Target, float Start, bool bMayNap, bool bSurely = false)
	{
		int32 Out = 0, Naps = 0;
		for (const FSleeper& O : Whales) { Out += O.bSeen; Naps += O.bNaps; }
		FSleeper B;
		B.W = W; B.Target = Target; B.To = To; B.T = Start;
		B.Yaw = YawAlong(CarAt() - To); // she looks at you, and later the mask does
		B.bCalf = !bMayNap; // the big one naps
		B.bNaps = bSurely || (bMayNap && Naps < FMath::RoundToInt(Tuned(NapsAtOnce)));
		B.bSeen = B.bNaps || Out < MostSeen;
		Whales.Add(MoveTemp(B));
	}

	/** Where somebody is on her: 0 in the middle, 1 at the edge of the belly. */
	static double OnBelly(const FSleeper& B, const FVector& P)
	{
		const FVector D = (P - B.To) / BodySize(B.W), Nose = Toward(B.Yaw);
		return FMath::Sqrt(FMath::Square((D | Nose) / Long) + FMath::Square((D.X * Nose.Y - D.Y * Nose.X) / Wide));
	}

	/** She sleeps, and everybody bounces. */
	void Castle(FSleeper& B, float Dt)
	{
		const float Size = BodySize(B.W);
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
