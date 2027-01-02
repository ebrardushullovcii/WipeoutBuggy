#include "TripArms.h"

/**
 * Bathtub regatta: the bathtub express and the personal wave. A wide wave rolls over the road, and on top of it a row of tubs race each other. It takes along everybody in its way.
 *
 * Its effect, Photo Finish: where the race ends, all tubs tip over at once, and whoever was carried along is under them.
 */
class FBathtubRegattaAct : public FTripArmAct
{
	struct FWave { FShot W; FVector From = FVector::ZeroVector, At = FVector::ZeroVector, Way = FVector::ForwardVector; float Gone = 0, T = 0, Long = 0; FPropMemo Memo[9]; };
	TArray<FWave> Waves;
	FPropMemo Carried;
	static constexpr int32 Most = 4;

public:
	virtual TArray<FName> Pieces() const override { return { "OldBathtub" }; }
	virtual void Forget() override { Waves.Reset(); }

	virtual bool Fire(const FShot& W) override
	{
		if (!Car() || Waves.Num() >= Most) return false;
		const FVector Mid = Thickest(W.Reach, W.Radius, W);
		if (Mid.IsZero() && !Always()) return false;
		FWave V; V.W = W; V.Way = Mid.IsZero() ? Ahead() : (Mid - CarAt()).GetSafeNormal2D(); V.From = V.At = Grounded(CarAt() - V.Way * 500.); V.Long = W.Reach;
		Waves.Add(V);
		Say("whale_flop", V.At, 1.f, 1.1f);
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		if (Level() == 0) { Forget(); return; }
		for (int32 i = Waves.Num() - 1; i >= 0; --i)
		{
			FWave& V = Waves[i];
			V.T += Dt;
			const FShot W = V.W; const FVector Way = V.Way, Side(-Way.Y, Way.X, 0), Was = V.At;
			V.Gone += Effect(TEXT("Speed")) * 100.f * Dt;
			V.At = Grounded(V.From + Way * V.Gone);
			Hum("tide_wave_loop", V.At, 1.f);
			TArray<int32, TInlineAllocator<64>> Ids;
			for (const int32 Id : Along2D(V.At - Side * W.Radius, V.At + Side * W.Radius, 190.f, W)) if (Due(Id, 0.25f)) Ids.Add(Id);
			if (Ids.Num()) Say("joyride_scoop", V.At, 0.6f, Dice().FRandRange(0.9f, 1.15f));
			if (!SmackThese(Ids, W.Damage, W, [&](const FSurfer& S) { FBlow Blow; Blow.End = ESurferClip::Swatted; Blow.Kick = Way * 1150. + Skyward(430); return Blow; })) return;
			if (V.Gone < V.Long) continue;
			const FVector End = V.At; const int32 Num = Tubs(W);
			Waves.RemoveAtSwap(i);
			if (!EffectOn()) { Fx().Foam(End, 1.2f); continue; }
			Say("whale_flop", End, 1.f, 0.8f); Shake(End, 0.4f);
			for (int32 k = 0; k < Num; ++k)
			{
				const FVector At = Grounded(End + Side * Place(W, k, Num) + Way * 200.);
				Fx().Splash(At, 1.2f);
				if (!Blast(At, Far(TEXT("Metres")), W.Damage * Effect(TEXT("Damage")), W, Sea, 700.f, 820.f)) return;
			}
		}
	}

	virtual void Draw() override
	{
		OnCar("OldBathtub", 0.3f, 60.f, Carried);
		for (FWave& V : Waves)
		{
			const FVector Side(-V.Way.Y, V.Way.X, 0);
			const int32 Num = Tubs(V.W);
			const float Up = FMath::Clamp(FMath::Min(V.T / 0.3f, (V.Long - V.Gone) / 350.f), 0.05f, 1.f);
			// The wave: three combs of water, the front one the highest. Low enough that everybody behind it can still be seen.
			for (int32 Row = 0; Row < 3; ++Row)
			{
				const FVector At = V.At - V.Way * (150.f * Row - 90.f);
				FVector Last = FVector::ZeroVector;
				for (int32 k = 0; k <= 10; ++k)
				{
					const float X = (k / 5.f - 1.f) * V.W.Radius;
					const FVector P = Grounded(At + Side * X - V.Way * 190.f * FMath::Square(k / 5.f - 1.f), Up * (150.f - 45.f * Row + 26.f * FMath::Sin(V.T * 9.f + k * 1.3f + Row)));
					if (k) Fx().Beam(Last, P, 120.f - 22.f * Row, Row == 0 ? Froth : Sea, 0.35f);
					Last = P;
				}
			}
			Fx().Band(Grounded(V.At - V.Way * 1000., 9.f), Grounded(V.At, 9.f), Side, V.W.Radius * 2.f, Sea, 0.34f * Up);
			for (int32 k = 0; k < Num; ++k)
			{
				const FVector At = Grounded(V.At + Side * Place(V.W, k, Num) + V.Way * 110.f * FMath::Sin(V.T * 2.3f + k * 2.1f), 0.f) + Skyward(Up * (190.f + 35.f * FMath::Sin(V.T * 8.f + k)));
				Put("OldBathtub", FTransform(FPropArt::Facing(YawAlong(V.Way) + 90.f) * FQuat(FVector::ForwardVector, 0.16f * FMath::Sin(V.T * 7.f + k)), At, FVector(0.95f * V.W.Look * Up)), NAME_None, 0.f, &V.Memo[k]);
			}
		}
	}

private:
	static int32 Tubs(const FShot& W) { return FMath::Clamp(W.Count, 1, 9); }
	static float Place(const FShot& W, int32 k, int32 Num) { return Num > 1 ? (2.f * k / (Num - 1) - 1.f) * W.Radius * 0.86f : 0.f; }
};

static TTripArm<FBathtubRegattaAct> BathtubRegatta(TEXT("BathtubRegatta"), TEXT("Tubs"));
static FMergeEffect BathtubRegattaEffect(TEXT("BathtubRegatta"), TEXT("Photo Finish"));
