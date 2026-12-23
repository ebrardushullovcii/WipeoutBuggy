#pragma once

#include "FxField.h"
#include "WeaponTrick.h"

/** One number from data/rules.csv. The F1 menu wins over it, and the whale as she was on 23 December wins over both. */
struct FWhaleNumber
{
	FWhaleNumber(const TCHAR* InRule, float InBefore) : Rule(InRule), Before(InBefore) {}
	const TCHAR* Rule;
	const float Before;
	/** From the F1 menu. Below 0 is what the table says. */
	float Mine = -1.f;
	float Usual() const { return FGameData::Get().Rule(Rule); }
	float Now() const { return AArsenal::bOldWhale ? Before : Mine >= 0.f ? Mine : Usual(); }
};

/**
 * What the whale drop and its mini evolution share: how big a whale is, where she aims, her ring and shadow, and the belly flop.
 *
 * Two circles count. Whoever is under her belly gets all the damage and goes flat. Around it, out to the ring, the splash only throws people and does a small part of the damage.
 * One shot has one big whale. Every other one, from level 5 or More at once, is a calf: smaller and lighter, so more whales never cover the whole road.
 */
class FBellyFlopAct : public FTrickAct
{
public:
	static inline FWhaleNumber Belly = FWhaleNumber(TEXT("WhaleBelly"), 0.72f), Edge = FWhaleNumber(TEXT("WhaleEdgeDamage"), 1.f), CalfSize = FWhaleNumber(TEXT("WhaleCalfSize"), 1.f), CalfDamage = FWhaleNumber(TEXT("WhaleCalfDamage"), 1.f);

protected:
	/** The shot of one whale out of several. The first is the big one. */
	static FShot OneOf(const FShot& W, int32 i)
	{
		FShot One = W;
		if (i > 0) { One.Radius *= CalfSize.Now(); One.Damage *= CalfDamage.Now(); }
		return One;
	}

	/** 1 is the whale from the pictures, 16.1 m from flipper to flipper. */
	static float BodySize(const FShot& W) { return W.Radius / 800.f * W.Look; }

	/** Her taste: the group that can take the most, so the big ones first. The mortar counts heads. */
	const FSurfer* Heaviest(const FShot& W, int32 Tries) const
	{
		return Choose(Near(CarFlat(), W.Reach, W), Tries, [&](const FSurfer& O)
		{
			float Sum = 0.f;
			for (const FSurfer* V : Near(O.Pos, W.Radius, W)) Sum += V->Health;
			return Sum;
		});
	}

	/** Before she lands: the ring is as big as the splash, the shadow as big as she is. T is her own clock, and she lands at 1. */
	void Marks(const FShot& W, const FVector& To, float Yaw, float T) const
	{
		if (T >= 1.f || T <= -0.3f) return;
		const float Area = W.Radius / 800.f;
		Put("Warning_Ring", FTransform(OnSlope(To, 0.f) * FQuat(FVector::UpVector, Clock() * 0.6f), To + Skyward(22), FVector(Area)), NAME_None, 0.f, nullptr, FMath::Clamp((T + 0.3f) * 6.f, 0.f, 1.f));
		Put("Whale_Shadow", FTransform(OnSlope(To, Yaw), To + Skyward(18), FVector((AArsenal::bOldWhale ? Area : BodySize(W)) * FMath::Lerp(0.2f, 1.f, FMath::Clamp(T, 0.f, 1.f)))));
	}

	/** She lands. W, To and Yaw have to be copies, because a hit can end the round and clear the list they came from. */
	void Flop(const FShot W, const FVector To, float Yaw, bool bSeen, bool bCalf)
	{
		for (FSurfer* S : Near(To, W.Radius, W))
		{
			const bool bUnder = FVector::Dist2D(S->Pos, To) < W.Radius * Belly.Now();
			FBlow Blow;
			if (bUnder) Blow.bFlat = true;
			else { Blow.End = ESurferClip::Blasted; Blow.Kick = (S->Pos - To).GetSafeNormal2D() * 900. + Skyward(Dice().FRandRange(900.f, 1400.f)); }
			Strike(*S, W.Damage * (bUnder ? 1.f : Edge.Now()), W, Blow);
		}
		const float Area = W.Radius / 800.f;
		if (bSeen)
		{
			// A small whale makes a small splash.
			Show("Splash", "Splash_Burst", FTransform(FPropArt::Facing(Yaw), To, FVector(Area * FMath::Lerp(0.35f, 1.f, FMath::Min(W.Look, 1.f)))), 1.2f, 0.2f);
			Show("Whale_Puddle", NAME_None, FTransform(OnSlope(To, Yaw), To + Skyward(14), FVector(AArsenal::bOldWhale ? Area : BodySize(W))), 7.f, 1.5f);
			const float Wet = AArsenal::bOldWhale ? 1.f : FMath::Clamp(Area, 0.4f, 1.f);
			Fx().Splash(To, 2.6f * Wet); Fx().Splash(To, 2.2f * Wet);
			Fx().Ring(To, W.Radius * 1.25f, Froth, 0.5f);
		}
		const bool bLight = bCalf && !AArsenal::bOldWhale;
		Say("WhaleFlop", To, bLight ? 0.7f : 1.f, bLight ? 1.3f : 1.f);
		Shake(To, bLight ? 0.4f : 0.95f);
	}
};
