#include "TripArms.h"

/**
 * Blockbuster: pass the corn and the popcorn cannon. One corn cob, as tall as a house. It lands in the middle of the crowd, gets hot, and pops for seconds: kernels in all directions, in a spiral, like a fountain.
 *
 * Its effect, The Big Finish: at last the cob goes up as a whole. Whoever stood close won't need any snacks.
 */
class FBlockbusterAct : public FTripArmAct
{
	struct FCob { FShot W; FVector From = FVector::ZeroVector, At = FVector::ZeroVector; float T = 0, Next = 0, Yaw = 0; bool bDown = false; FPropMemo Memo; };
	struct FKernel { FShot W; FVector From = FVector::ZeroVector, To = FVector::ZeroVector; float T = 0, Flight = 0.5f; FPropMemo Memo; };
	TArray<FCob> Cobs; TArray<FKernel> Kernels;
	FPropMemo Carried;
	static constexpr float FallFor = 0.8f;
	static constexpr int32 Most = 3, MostKernels = 110;

public:
	virtual TArray<FName> Pieces() const override { return { "HotEar", "ButterFlake", "Pop_Burst" }; }
	virtual void Forget() override { Cobs.Reset(); Kernels.Reset(); }

	virtual bool Fire(const FShot& W) override
	{
		if (!Car() || Cobs.Num() >= Most) return false;
		const FVector Mid = Thickest(W.Reach, 900.f, W, 12, FallFor);
		if (Mid.IsZero() && !Always()) return false;
		FCob C; C.W = W; C.From = Seat().GetLocation() + Skyward(80); C.At = Grounded(Mid.IsZero() ? CarAt() + Ahead() * 1800. : Mid); C.Yaw = Dice().FRandRange(0.f, 360.f);
		Cobs.Add(C);
		Say("trip_corn_throw", C.From, 1.3f, 0.7f);
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		if (Level() == 0) { Forget(); return; }
		for (int32 i = Cobs.Num() - 1; i >= 0; --i)
		{
			FCob& C = Cobs[i];
			C.T += Dt;
			if (C.T < FallFor) continue;
			const FShot W = C.W; const FVector At = C.At;
			if (!C.bDown)
			{
				C.bDown = true; C.Next = 0.15f;
				Say("trip_cob_lands", At); Shake(At, 0.45f);
				if (!Blast(At, W.Radius * 1.6f, W.Damage * 2.f, W, Sun)) return;
				continue;
			}
			if (C.T > FallFor + W.Seconds)
			{
				Cobs.RemoveAtSwap(i);
				Show("Pop_Burst", "Pop_Burst", FTransform(FQuat::Identity, At + Skyward(120), FVector(EffectOn() ? 2.3f : 1.4f)), ClipSeconds("Pop_Burst", "Pop_Burst"), 0.1f);
				if (!EffectOn()) continue;
				Say("trip_cob_blast", At); Shake(At, 0.6f); Fx().Confetti(At + Skyward(300), 26);
				if (!Blast(At, Far(TEXT("Metres")), W.Damage * Effect(TEXT("Damage")), W, FLinearColor(1.f, 0.9f, 0.55f), 980.f, 1000.f)) return;
				continue;
			}
			// Two arms of a spiral, and every third one aims.
			for (int32 k = 0; k < 4 && Every(C.Next, k ? 0.f : Dt, W.L->Seconds / FMath::Max(W.Count, 1)); ++k) // Longer lasting: more of them, and not the same few farther apart
			{
				if (Kernels.Num() >= MostKernels) break;
				C.Yaw += 137.5f;
				FKernel N; N.W = W; N.From = At + Skyward(330); N.Flight = Dice().FRandRange(0.42f, 0.7f);
				const float Wide = Effect(TEXT("Throw")) * 100.f;
				const FSurfer* S = k % 2 == 0 ? Any(Near(At, Wide, W)) : nullptr;
				N.To = S ? Meet(*S, N.Flight) : Grounded(At + Toward(C.Yaw) * Wide * Dice().FRandRange(0.35f, 1.f));
				Kernels.Add(N);
				// Few at first, then all of them.
				if (const float U = (C.T - FallFor) / FMath::Max(W.Seconds, 0.1f); Dice().FRand() < 0.2f + 0.8f * U) Say("trip_cob_pops", N.From, 0.7f + 0.3f * U, Dice().FRandRange(0.9f, 1.1f) + 0.25f * U);
			}
		}
		for (int32 i = Kernels.Num() - 1; i >= 0; --i)
		{
			if ((Kernels[i].T += Dt) < Kernels[i].Flight) continue;
			const FKernel K = Kernels[i]; Kernels.RemoveAtSwap(i);
			Fx().Burst(K.To + Skyward(40), 4, 0.8f, FLinearColor(1.f, 0.93f, 0.65f), Sun, 0.5f); Fx().Ring(K.To, K.W.Radius, Sun, 0.22f);
			if (!Smack(K.To, K.W.Radius, K.W.Damage, K.W, [&](const FSurfer& S) { return Away(S, K.To, 380.f, 600.f); })) return;
		}
	}

	virtual void Draw() override
	{
		const float Idle = FMath::Max(ClipSeconds("HotEar", "HotEar_Idle"), 0.1f);
		OnCar("HotEar", 0.55f, 0.f, Carried, "HotEar_Idle", FMath::Fmod(Clock(), Idle));
		for (FCob& C : Cobs)
		{
			const float U = FMath::Clamp(C.T / FallFor, 0.f, 1.f), Heat = FMath::Clamp((C.T - FallFor) / C.W.Seconds, 0.f, 1.f), Size = 2.3f * C.W.Look * FMath::Lerp(0.2f, 1.f, U), Wob = C.bDown ? 0.06f * FMath::Sin(C.T * 31.f) * (0.5f + Heat) : 0.f;
			const FVector At = Arc(C.From, C.At, U, 1500.f);
			Put("HotEar", FTransform(FPropArt::Facing(YawAlong(CarAt() - C.At)) * FQuat(FVector::ForwardVector, Wob + (1.f - U) * 7.f), At, FVector(Size * (1.f + 0.03f * FMath::Sin(C.T * 24.f)), Size * (1.f + 0.03f * FMath::Sin(C.T * 24.f)), Size)), "HotEar_Idle", FMath::Fmod(Clock(), Idle), &C.Memo, 1.f, 0.1f + 0.35f * Heat);
			const float Wide = EffectOn() ? Far(TEXT("Metres")) : C.W.Radius * 1.6f;
			Fx().Disc(Grounded(C.At, 11.f), C.bDown ? Wide : C.W.Radius * 1.6f, FMath::Lerp(Sun, Fiery, Heat), C.bDown ? 0.08f + 0.25f * Heat * Heat : 0.35f * U);
		}
		for (FKernel& K : Kernels)
		{
			const float U = FMath::Clamp(K.T / K.Flight, 0.f, 1.f);
			const FVector At = Arc(K.From, K.To, U, 330.f);
			Put("ButterFlake", FTransform(FQuat(FRotator(U * 500.f, U * 300.f, 0)), At, FVector(4.2f * K.W.Look)), NAME_None, 0.f, &K.Memo);
			FWeaponStage::Tail(Fx(), At, (K.To - K.From).GetSafeNormal(), 240.f, 34.f, Sun, Froth);
		}
	}
};

static TTripArm<FBlockbusterAct> Blockbuster(TEXT("Blockbuster"), TEXT("Kernels"));
static FMergeEffect BlockbusterEffect(TEXT("Blockbuster"), TEXT("The Big Finish"));
