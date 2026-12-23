#include "FxField.h"
#include "WeaponAct.h"
#include "WeaponBouncyWhale.h"

/**
 * Whale drop, and the example for a weapon in its own file. WeaponAct.h explains how to write a new one.
 * A whale falls out of the sky onto the heaviest group, presses everybody under her flat, takes a bow and leaves.
 */
class FWhaleAct : public FWeaponAct
{
	/** One whale. T is her own clock: she waits below 0, falls from 0 to 1, and is gone at 5.2. */
	struct FWhale { FShot W; FVector To; int32 Target = 0; float T = -0.4f, Yaw = 0; bool bSeen = true, bLanded = false, bFalling = false, bLeft = false; FPropMemo Memo; };
	TArray<FWhale> Whales;
	static constexpr int32 MostSeen = 3;

public:
	virtual TArray<FName> Pieces() const override { return { "Whale", "Squashed", "Splash", "Warning_Ring", "Whale_Shadow", "Whale_Puddle" }; }
	virtual FPartClips Part() const override { return { TEXT("Signal_Rest"), TEXT("Signal_Call"), 1.f }; }
	virtual void Clear() override { Whales.Reset(); }

	virtual bool Fire(const FShot& W) override
	{
		int32 Out = 0;
		for (const FWhale& B : Whales) Out += B.bSeen;
		bool bAny = false;
		for (int32 i = 0; i < W.Count; ++i)
		{
			// Her taste: the group that can take the most, so the big ones first. The mortar counts heads.
			const FSurfer* S = Choose(Near(CarFlat(), W.Reach, W), i ? 5 : 14, [&](const FSurfer& O)
			{
				float Sum = 0.f;
				for (const FSurfer* V : Near(O.Flat(), W.Radius, W)) Sum += V->Health;
				return Sum;
			});
			if (!S) break;
			bAny = true;
			FWhale B;
			B.W = W; B.Target = S->Id; B.To = Lead(*S, 1.4f); B.T = -0.4f - 0.7f * i;
			B.Yaw = YawAlong(CarAt() - B.To); // she looks at you
			B.bSeen = Out++ < MostSeen; // more than three still do their damage, but nobody could make them out
			Whales.Add(MoveTemp(B));
		}
		return bAny;
	}

	virtual void Move(float Dt) override
	{
		for (int32 k = 0; k < Whales.Num(); ++k)
		{
			FWhale& B = Whales[k];
			B.T += Dt;
			// She follows her target until halfway down. After that you can count on the shadow.
			if (const FSurfer* S = Who(B.Target); S && B.T < 0.45f) B.To = FMath::VInterpTo(B.To, Lead(*S, 1.f - B.T), Dt, 5.f);
			B.To.Z = Floor(FVector2f(B.To.X, B.To.Y), B.To.Z);
			if (B.T >= 0.f && !B.bFalling) { B.bFalling = true; Say("WhaleFall", B.To); }
			if (B.T >= 2.97f && !B.bLeft) { B.bLeft = true; if (B.bSeen) Say("WhaleExit", B.To); }
			if (B.T < 1.f || B.bLanded) continue;
			B.bLanded = true;
			Flop(FWhale(B)); // a copy, because a hit can end the round and clear the list
		}
		Whales.RemoveAll([](const FWhale& B) { return B.T > 5.2f; });
	}

	virtual void Draw() override
	{
		for (FWhale& B : Whales)
		{
			if (!B.bSeen) continue;
			// Ring and shadow show the area that counts. Only she herself starts small and grows with the levels.
			const float Size = B.W.Radius / 800.f;
			if (B.T < 1.f && B.T > -0.3f)
			{
				Put("Warning_Ring", FTransform(OnSlope(B.To, 0.f) * FQuat(FVector::UpVector, Clock() * 0.6f), B.To + Skyward(22), FVector(Size)), NAME_None, 0.f, nullptr, FMath::Clamp((B.T + 0.3f) * 6.f, 0.f, 1.f));
				Put("Whale_Shadow", FTransform(OnSlope(B.To, B.Yaw), B.To + Skyward(18), FVector(Size * FMath::Lerp(0.2f, 1.f, FMath::Clamp(B.T, 0.f, 1.f)))));
			}
			if (B.T >= 0.f) Put("Whale", FTransform(FPropArt::Facing(B.Yaw), B.To, FVector(Size * B.W.Look)), "Whale_Drop", B.T, &B.Memo);
		}
	}

private:
	void Flop(const FWhale& B)
	{
		const FVector2f P(B.To.X, B.To.Y);
		for (FSurfer* S : Near(P, B.W.Radius, B.W))
		{
			FBlow Blow;
			// Under her belly they go flat. At the edge the splash throws them.
			if (FVector2f::Distance(S->Flat(), P) < B.W.Radius * 0.72f) Blow.bFlat = true;
			else { Blow.End = ESurferClip::Blasted; Blow.Kick = (S->Pos - B.To).GetSafeNormal2D() * 900. + Skyward(Dice().FRandRange(900.f, 1400.f)); }
			Strike(*S, B.W.Damage, B.W, Blow);
		}
		if (B.bSeen)
		{
			const float Size = B.W.Radius / 800.f;
			// A small whale makes a small splash.
			Show("Splash", "Splash_Burst", FTransform(FPropArt::Facing(B.Yaw), B.To, FVector(Size * FMath::Lerp(0.35f, 1.f, FMath::Min(B.W.Look, 1.f)))), 1.2f, 0.2f);
			Show("Whale_Puddle", NAME_None, FTransform(OnSlope(B.To, B.Yaw), B.To + Skyward(14), FVector(Size)), 7.f, 1.5f);
			Fx().Splash(B.To, 2.6f); Fx().Splash(B.To, 2.2f);
			Fx().Ring(B.To, B.W.Radius * 1.25f, Froth, 0.5f);
		}
		Say("WhaleFlop", B.To);
		Shake(B.To, 0.95f);
	}
};

static TWeaponAct<TEvolvingAct<FWhaleAct, FBouncyWhaleAct>> WhaleDrop(TEXT("WhaleDrop"), TEXT("Whales"));
