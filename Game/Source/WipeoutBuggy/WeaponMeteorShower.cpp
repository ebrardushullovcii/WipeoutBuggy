#include "FxField.h"
#include "RoundGame.h"
#include "WeaponMapShow.h"
#include "WeaponMerge.h"
#include "PhoneRealCpu.h"
#include "WeaponStage.h"

/**
 * Meteor shower: coconut mortar and meteor landing. The little T-rex finally gets to throw them: five giant coconuts leave the top of the screen, and come down on a crowd each. They land as a cocktail.
 * Round effect, moon gravity: now and then the moon is so close that everybody floats, and the car's jumps go on forever.
 */
class FMeteorShowerAct : public FMergeAct
{
	/** One coconut. It waits below 0, then goes up, is out of sight for a moment, and comes down. */
	struct FNut { FShot W; FVector From = FVector::ZeroVector, To = FVector::ZeroVector; int32 Target = 0; float T = 0, Turn = 0; bool bSeen = true, bUp = false, bFell = false, bHit = false; FPropMemo Memo; };
	TArray<FNut> Nuts;
	double NextMoon = -1, NextSlow = 0;
	bool bEnding = false;

	static constexpr int32 MostSeen = 7;
	/** The mortar fires on frames 5, 10, 15, 20 and 25. The fall takes as long as its sound. */
	static constexpr float Frame = 1.f / 30.f, Rises = 0.45f, Falls = 0.8f, Down = 1.f, Lands = Down + Falls, Sinks = 2.f;
	static constexpr float Top = 6500.f, MadeFor = 700.f, FirstMoon = 8.f, EndsEarly = 0.4f;

public:
	virtual TArray<FName> Pieces() const override { return { "CocoMeteor", "Warning_Ring" }; }
	virtual FPartClips Part() const override { return { TEXT("RexMortar_Idle"), TEXT("RexMortar_Fire"), 1.f }; }
	virtual void Clear() override { FMergeAct::Clear(); Nuts.Reset(); NextMoon = -1; NextSlow = 0; bEnding = false; FMoonTime::Clear(); }

	virtual bool Fire(const FShot& W) override
	{
		TArray<FVector> Taken;
		int32 Out = 0;
		for (const FNut& N : Nuts) Out += N.bSeen;
		for (int32 i = 0; i < W.Count; ++i)
		{
			// Every coconut takes the biggest crowd that hasn't got one yet.
			const FSurfer* S = Choose(Near(CarFlat(), W.Reach, W), i ? 10 : 16, [&](const FSurfer& O)
			{
				float Heads = Around(O.Flat(), W.Radius);
				for (const FVector& P : Taken) if (FVector::Dist2D(P, O.Pos) < W.Radius * 1.6f) Heads *= 0.12f;
				return Heads;
			});
			if (!S) break;
			FNut N;
			N.W = W; N.Target = S->Id; N.T = -Frame * (4.f + 5.f * FMath::Min(i, 4) + 2.f * FMath::Max(i - 4, 0)); N.To = Lead(*S, Lands - N.T);
			N.Turn = Dice().FRandRange(0.f, 360.f); N.bSeen = Out++ < MostSeen;
			Taken.Add(N.To);
			Nuts.Add(MoveTemp(N));
		}
		if (Taken.IsEmpty()) return false;
		Say("shower_fire", CarAt());
		return true;
	}

	virtual void Move(float Dt) override
	{
		for (int32 k = 0; k < Nuts.Num(); ++k)
		{
			FNut& N = Nuts[k];
			N.T += Dt;
			if (const FSurfer* S = Who(N.Target); S && N.T < Lands - 0.3f) N.To = FMath::VInterpTo(N.To, Lead(*S, Lands - N.T), Dt, 8.f);
			if (N.T >= 0.f && !N.bUp)
			{
				N.bUp = true;
				N.From = PartPoint("Meteor_Spawn", FVector(0, 0, 90));
				if (N.bSeen) { Fx().Burst(N.From, 5, 0.6f, Sun, Dirt, 0.4f); Shake(N.From, 0.08f); }
			}
			if (N.T >= Down && !N.bFell) { N.bFell = true; if (N.bSeen) Say("shower_fall", N.To); }
			if (N.bSeen && N.T > Down && !N.bHit && FMath::FRand() < Dt * 40.f) Fx().Puff(Falling(N), 90.f * N.W.Look, FMath::RandBool() ? Fiery : Sun, 0.4f, 0.9f, 2.f);
			if (N.bHit || N.T < Lands) continue;
			N.bHit = true;
			Land(k);
			if (!Nuts.IsValidIndex(k)) return;
		}
		Nuts.RemoveAll([](const FNut& N) { return N.T >= Lands + (N.bSeen ? Sinks : 0.f); });
		Moon();
	}

	virtual void Draw() override
	{
		for (FNut& N : Nuts)
		{
			if (!N.bSeen || N.T < 0.f) continue;
			const float Size = N.W.Radius / MadeFor * N.W.Look;
			// Small on its way up, because it comes out of a small mortar.
			if (N.T < Rises) { const float U = N.T / Rises; Put(WB_HOT_NAME("CocoMeteor"), FTransform(FQuat(FRotator(0, N.Turn, 0)), N.From + Skyward(Top * U * (0.35f + 0.65f * U)), FVector(Size * FMath::Lerp(0.18f, 0.6f, U))), WB_HOT_NAME("Coco_Fall"), N.T, &N.Memo); continue; }
			if (!N.bHit) Put(WB_HOT_NAME("Warning_Ring"), FTransform(OnSlope(N.To, 0.f) * FQuat(FVector::UpVector, Clock() * 0.6f), N.To + Skyward(22), FVector(N.W.Radius / 800.f)), NAME_None, 0.f, nullptr, FMath::Clamp((N.T - Rises) * 4.f, 0.f, 1.f));
			if (N.T < Down) continue;
			// A tail of fire from far up. Without it, a coconut that falls 65 metres in 0.8 seconds is gone before anybody looks up.
			if (!N.bHit) FWeaponStage::Tail(Fx(), Falling(N), -(Toward(N.Turn) * 900. + Skyward(Top)).GetSafeNormal(), 2600.f, 260.f * Size, Fiery, Sun);
			const TGuardValue<bool> Clearly(FWeaponShow::bSolid, FWeaponStage::Aside(Car(), Crowd(), N.To, MadeFor * Size));
			if (!N.bHit) Put(WB_HOT_NAME("CocoMeteor"), FTransform(FQuat(FRotator(0, N.Turn, 0)), Falling(N), FVector(Size)), WB_HOT_NAME("Coco_Fall"), N.T - Down, &N.Memo);
			else Put(WB_HOT_NAME("CocoMeteor"), FTransform(OnSlope(N.To, N.Turn), N.To, FVector(Size)), WB_HOT_NAME("Coco_Land"), N.T - Lands, &N.Memo);
		}
	}

private:
	/** Straight down, a little from the side of the car. */
	FVector Falling(const FNut& N) const
	{
		const float U = FMath::Clamp((N.T - Down) / Falls, 0.f, 1.f);
		return N.To + (Toward(N.Turn) * 900. + Skyward(Top)) * double(1.f - U);
	}

	void Land(int32 k)
	{
		// Copies, because a hit can end the round and clear the list.
		const FShot W = Nuts[k].W;
		const FVector To = Nuts[k].To = OnFloor(FVector2f(Nuts[k].To.X, Nuts[k].To.Y), Nuts[k].To.Z);
		if (Nuts[k].bSeen)
		{
			Say("shower_land", To);
			Fx().Burst(To + Skyward(40), 14, 1.3f, Dirt, Fiery, 0.8f);
			Shake(To, 0.35f);
		}
		Fx().Ring(To, W.Radius, Sun, 0.35f);
		for (FSurfer* S : Near(To, W.Radius, W))
		{
			FBlow Blow; Blow.End = ESurferClip::Blasted;
			Blow.Kick = (S->Pos - To).GetSafeNormal2D() * Dice().FRandRange(600.f, 1050.f) + Skyward(Dice().FRandRange(750.f, 1200.f));
			Strike(*S, W.Damage, W, Blow);
			if (!Nuts.IsValidIndex(k)) return;
		}
	}

	// ---- the round effect: moon gravity. The hopping and the car's jumps are in WeaponMapShow.h, here is only when.

	void Moon()
	{
		const double T = Now();
		const bool bAsked = AskedFor();
		if (FMoonTime::On(T))
		{
			if (Round().IsOver() || !EffectOn()) { FMoonTime::Clear(); NextMoon = -1.0; return; }
			Hum("moon_loop", CarAt());
			if (!bEnding && T >= FMoonTime::Until - EndsEarly) { bEnding = true; Say("moon_ends", CarAt()); }
			if (T < NextSlow) return;
			NextSlow = T + 0.25;
			const float Slow = FMath::Clamp(Effect(TEXT("Slow")), 0.f, 0.95f);
			for (FSurfer& S : Crowd().Surfers)
			{
				// Set directly, because this is the moon, and nobody has a thick skin against that.
				if (S.bDead || S.Info->bBoss || (T < S.SlowUntil && S.Slow > Slow)) continue;
				S.Slow = Slow; S.SlowUntil = FMath::Max(T + 0.4, S.SlowUntil);
			}
			return;
		}
		if (!EffectOn()) { NextMoon = -1.0; return; }
		if (NextMoon < 0.0) NextMoon = T + FirstMoon;
		if (!bAsked && (T < NextMoon || !Fighting() || Crowd().Alive() <= Effect(TEXT("Enemies")))) return;
		FMoonTime::From = T; FMoonTime::Until = T + Effect(TEXT("MoonSeconds")); FMoonTime::CarGravity = FMath::Clamp(Effect(TEXT("CarGravity")), 0.05f, 1.f);
		NextMoon = T + FMath::Max(Effect(TEXT("Every")), Effect(TEXT("MoonSeconds")) + 1.f);
		bEnding = false; NextSlow = 0;
		Say("moon_starts", CarAt());
		Fx().Ring(CarAt(), 6000.f, FLinearColor(0.75f, 0.8f, 1.f), 1.2f);
	}
};

static TWeaponAct<FMeteorShowerAct> MeteorShower(TEXT("MeteorShower"), TEXT("Coconuts"));
static FMergeEffect MoonGravity(TEXT("MeteorShower"), TEXT("moon gravity, everybody floats"));
