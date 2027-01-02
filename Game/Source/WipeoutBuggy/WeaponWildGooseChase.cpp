#include "TripArms.h"

/**
 * Wild goose chase: the angry goose and the seagull swarm. A whole flock in a V sweeps low over the road, out through the thickest part of the crowd, round in a wide bend and back again. Nobody knows where they want to go. They don't either.
 *
 * Its effect, After Her: a part of the crowd runs after the last goose, so they are all in one place when the flock comes back.
 */
class FWildGooseChaseAct : public FTripArmAct
{
	struct FBird { FVector At = FVector::ZeroVector, Was = FVector::ZeroVector; FPropMemo Memo; };
	struct FFlock { FShot W; FVector At = FVector::ZeroVector, Goal = FVector::ZeroVector; float Yaw = 0, T = 0, Turning = 0; int32 Lure = 0, Turns = 0; TArray<FBird> Birds; };
	TArray<FFlock> Flocks;
	static constexpr int32 Most = 2;

public:
	virtual TArray<FName> Pieces() const override { return { "GooseMarshal" }; }
	virtual void Forget() override { Flocks.Reset(); }

	virtual bool Fire(const FShot& W) override
	{
		if (!Car() || Flocks.Num() >= Most) return false;
		const FVector Mid = Thickest(W.Reach, 900.f, W);
		if (Mid.IsZero() && !Always()) return false;
		FFlock F; F.W = W; F.At = Grounded(CarAt() - Ahead() * 900.); F.Goal = Mid.IsZero() ? CarAt() + Ahead() * 3000. : Mid; F.Yaw = YawAlong(F.Goal - F.At); F.Birds.SetNum(FMath::Clamp(W.Count, 3, 13));
		Flocks.Add(MoveTemp(F));
		Say("trip_geese_honk", CarAt());
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		for (int32 i = Flocks.Num() - 1; i >= 0; --i)
		{
			FFlock& F = Flocks[i];
			F.T += Dt;
			if (F.T > F.W.Seconds || Level() == 0) { if (F.Lure) Crowd().StopAttracting(F.Lure); Flocks.RemoveAtSwap(i); continue; }
			const FVector To = F.Goal - F.At;
			if (To.SizeSquared2D() < FMath::Square(700.) || (F.Turning += Dt) > 2.6f)
			{
				// Through, and off to the next place. In between they fly a bend, because geese don't turn on the spot.
				F.Turning = 0.f; ++F.Turns;
				const FVector Mid = Thickest(F.W.Reach, 900.f, F.W);
				F.Goal = Mid.IsZero() ? CarAt() + Ahead() * 2200. : Mid + (Mid - F.At).GetSafeNormal2D() * 900.;
				Say("trip_geese_honk", F.At, 0.8f, 1.05f);
				if (EffectOn() && !F.Lure)
				{
					FAttraction A; A.Kind = "Flock"; A.At = F.At; A.Reach = Effect(TEXT("Metres")); A.Ring = 2.f; A.Holds = FMath::RoundToInt(Effect(TEXT("Chasers"))); A.Speed = 2.f; A.Stay = 2.f; A.Rest = 5.f; A.Walk = 5.f; A.bHunters = true; A.Clip = ESurferClip::Cheer;
					F.Lure = Crowd().Attract(MoveTemp(A));
				}
				else if (F.Lure) { Crowd().StopAttracting(F.Lure); F.Lure = 0; }
			}
			F.Yaw += FMath::Clamp(FMath::FindDeltaAngleDegrees(F.Yaw, YawAlong(F.Goal - F.At)), -Dt * 210.f, Dt * 210.f);
			const float Speed = Effect(TEXT("Speed")) * 100.f;
			F.At = Grounded(F.At + Toward(F.Yaw) * Speed * Dt);
			Hum("trip_geese_loop", F.At, 1.f);
			TArray<int32, TInlineAllocator<64>> Ids;
			const FShot W = F.W; const float Gap = W.Radius * 1.35f;
			for (int32 k = 0; k < F.Birds.Num(); ++k)
			{
				FBird& B = F.Birds[k];
				const int32 Row = (k + 1) / 2; const float Side = k % 2 ? 1.f : -1.f;
				const FVector Place = Grounded(F.At - Toward(F.Yaw) * Gap * Row * 0.9 + Toward(F.Yaw + 90.f) * Side * Gap * Row);
				B.Was = B.At.IsZero() ? Place : B.At;
				B.At = B.At.IsZero() ? Place : Grounded(FMath::VInterpTo(B.At, Place, Dt, 9.f));
				for (const int32 Id : Along2D(B.Was, B.At, W.Radius, W)) if (!Ids.Contains(Id) && Due(Id, 0.3f)) Ids.Add(Id);
			}
			if (Ids.IsEmpty()) continue;
			Say("trip_goose_peck", F.At, 1.f, Dice().FRandRange(0.9f, 1.2f));
			const FVector Way = Toward(F.Yaw), From = F.At;
			if (!SmackThese(Ids, W.Damage, W, [&](const FSurfer& S) { FBlow Blow = Away(S, From, 420.f, 560.f, ESurferClip::Swatted); Blow.Kick += Way * 700.; return Blow; })) return;
		}
	}

	virtual void Draw() override
	{
		const float Clip = FMath::Max(ClipSeconds("GooseMarshal", "Marshal_Clear"), 0.1f);
		for (FFlock& F : Flocks)
		{
			const float Size = 1.15f * F.W.Look * FMath::Clamp(FMath::Min(F.T, F.W.Seconds - F.T) / 0.25f, 0.05f, 1.f);
			for (int32 k = 0; k < F.Birds.Num(); ++k)
			{
				FBird& B = F.Birds[k];
				const float Flap = Clock() * 15.f + k * 1.1f;
				Put("GooseMarshal", FTransform(FPropArt::Facing(F.Yaw) * FQuat(FVector::ForwardVector, -0.55f) * FQuat(FVector::RightVector, 0.16f * FMath::Sin(Flap)), B.At + Skyward(70.f + 45.f * FMath::Abs(FMath::Sin(Flap))), FVector(Size * (k ? 1.f : 1.3f))), "Marshal_Clear", FMath::Fmod(Clock() + k * 0.17f, Clip), &B.Memo);
				const FVector Way = Toward(F.Yaw);
				FWeaponStage::Tail(Fx(), B.At + Skyward(120), Way, 520.f, 60.f, k % 2 ? Froth : Sun, Froth);
				if (k < 7) Fx().Disc(Grounded(B.At, 11.f), F.W.Radius, Sun, 0.18f);
			}
		}
	}
};

static TTripArm<FWildGooseChaseAct> WildGooseChase(TEXT("WildGooseChase"), TEXT("Geese"));
static FMergeEffect WildGooseChaseEffect(TEXT("WildGooseChase"), TEXT("After Her"));
