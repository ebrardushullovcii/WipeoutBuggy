#include "TripArms.h"

/**
 * Conference call: hold the line and the loud speakers. Five phone boxes come down around the thickest part of the crowd, all of them connected with each other, and everybody talks at the same time.
 * The cords form a star, and with every ring it pulls together a bit, with everybody in it.
 *
 * Its effect, Bad Connection: in the end all five hang up at once, and the harder the more people are still on the line.
 */
class FConferenceCallAct : public FTripArmAct
{
	struct FCall { FShot W; FVector At = FVector::ZeroVector; float T = 0, Ring = 0, Yaw = 0, Wide = 0; int32 Rings = 0; FPropMemo Memo[5]; };
	TArray<FCall> Calls;
	static constexpr float Landed = 0.35f;
	static constexpr int32 Most = 3;

public:
	virtual TArray<FName> Pieces() const override { return { "TelephoneBox" }; }
	virtual void Forget() override { Calls.Reset(); }

	virtual bool Fire(const FShot& W) override
	{
		if (Calls.Num() >= Most) return false;
		const FVector Mid = Thickest(W.Reach, W.Radius * 0.7f, W, 12, Landed);
		if (Mid.IsZero() && !Always()) return false;
		FCall C; C.W = W; C.At = Mid.IsZero() ? Grounded(CarAt() + Ahead() * 1500.) : Mid; C.Yaw = Dice().FRandRange(0.f, 72.f); C.Wide = W.Radius; C.Ring = Landed;
		Calls.Add(C);
		Say("trip_phone_lands", C.At, 1.f, 0.9f);
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		if (Level() == 0) { Forget(); return; }
		for (int32 i = Calls.Num() - 1; i >= 0; --i)
		{
			FCall& C = Calls[i];
			C.T += Dt; C.Yaw += Dt * 24.f;
			const FShot W = C.W; const FVector At = C.At;
			if (C.T > W.Seconds)
			{
				const int32 On = Around(FVector2f(At.X, At.Y), C.Wide * 1.2f);
				Calls.RemoveAtSwap(i);
				if (!EffectOn()) continue;
				Say("trip_call_ends", At); Shake(At, 0.5f);
				if (!Blast(At, Far(TEXT("Metres")), W.Damage * Effect(TEXT("Damage")) * (1.f + FMath::Min(Effect(TEXT("Each")) * On, Effect(TEXT("Most")))), W, FLinearColor(1.f, 0.15f, 0.1f), 900.f, 900.f)) return;
				continue;
			}
			if (!Every(C.Ring, Dt, 0.42f)) continue;
			++C.Rings;
			C.Wide = W.Radius * FMath::Lerp(1.f, 0.42f, FMath::Clamp(C.T / W.Seconds, 0.f, 1.f));
			Say("trip_call_rings", At, 1.f, 0.92f + 0.035f * C.Rings);
			Tug(At, W.Radius * 1.25f, 1.1f, W);
			// The cords hit whoever touches them, and the ring in the middle hits all who listen.
			TArray<int32, TInlineAllocator<64>> Ids;
			for (int32 k = 0; k < 5; ++k) for (const int32 Id : Along2D(Foot(C, k), Foot(C, k + 2), 130.f, W)) Ids.AddUnique(Id);
			for (const FSurfer* S : Near(At, C.Wide * 0.6f, W)) Ids.AddUnique(S->Id);
			for (int32 k = 0; k < 5; ++k) Fx().Ring(Foot(C, k), 330.f, Sun, 0.3f);
			if (!SmackThese(Ids, W.Damage, W, [&](const FSurfer& S) { FBlow Blow; Blow.End = ESurferClip::Loud; Blow.bAlone = true; Blow.Kick = Skyward(300); return Blow; })) return;
		}
	}

	virtual void Draw() override
	{
		for (FCall& C : Calls)
		{
			const float Fall = FMath::Clamp(C.T / Landed, 0.f, 1.f), Size = 0.8f * C.W.Look, Hop = FMath::Max(0.f, 1.f - (C.Ring > 0.f ? (0.42f - C.Ring) / 0.16f : 0.f));
			for (int32 k = 0; k < 5; ++k)
			{
				const FVector Foot1 = Foot(C, k);
				Put("TelephoneBox", FTransform(FPropArt::Facing(YawAlong(C.At - Foot1)) * FQuat(FVector::ForwardVector, 0.12f * FMath::Sin(Clock() * 40.f) * Hop), Foot1 + Skyward(175.f * Size + 2600.f * (1.f - Fall * Fall) + 40.f * Hop), FVector(Size)), NAME_None, 0.f, &C.Memo[k]);
				if (Fall < 1.f) { Fx().Disc(Grounded(Foot1, 12.f), 220.f, Fiery, 0.3f * Fall); continue; }
				Rope(Foot1 + Skyward(190), Foot(C, k + 2) + Skyward(190), 40.f, 26.f + 16.f * Hop, FMath::Lerp(FLinearColor(1.f, 0.5f, 0.05f), Froth, Hop * 0.7f), 5, 20.f, 0.5f + Hop);
			}
			Fx().Disc(Grounded(C.At, 11.f), C.Wide, FLinearColor(1.f, 0.25f, 0.15f), 0.2f + 0.2f * Hop);
		}
	}

private:
	FVector Foot(const FCall& C, int32 k) const { return Grounded(C.At + Toward(C.Yaw + 72.f * k) * C.Wide); }
};

static TTripArm<FConferenceCallAct> ConferenceCall(TEXT("ConferenceCall"), TEXT("Calls"));
static FMergeEffect ConferenceCallEffect(TEXT("ConferenceCall"), TEXT("Bad Connection"));
