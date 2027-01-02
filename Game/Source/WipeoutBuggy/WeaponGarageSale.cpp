#include "TripArms.h"

/**
 * Garage sale: lost property and the tornado drift. A whirlwind full of old junk wanders through the crowd by itself, always to where most people are. It pulls them in, and what flies around in there hits them on the head.
 *
 * Its effect, Clearance: at the end the wind lets go, and everything in it flies out in all directions and hits whoever stands there.
 */
class FGarageSaleAct : public FTripArmAct
{
	struct FStorm { FShot W; FVector At = FVector::ZeroVector, Goal = FVector::ZeroVector; float T = 0, Next = 0, Look = 0, Spin = 0; FPropMemo Memo[8]; };
	struct FJunk { FShot W; FVector From = FVector::ZeroVector, To = FVector::ZeroVector; float T = 0; int32 Kind = 0; FPropMemo Memo; };
	TArray<FStorm> Storms; TArray<FJunk> Junk;
	static constexpr int32 Most = 3, MostJunk = 40;
	static constexpr float FlyFor = 0.55f;
	struct FKind { const TCHAR* Piece; float Size, Half; };
	static const FKind& Of(int32 i)
	{
		static const FKind All[8] = { { TEXT("Fridge"), 0.75f, 85.f }, { TEXT("LeftBoot"), 0.6f, 85.f }, { TEXT("OldBathtub"), 0.7f, 60.f }, { TEXT("TireLoose"), 1.2f, 50.f }, { TEXT("Flowerpot"), 1.6f, 40.f }, { TEXT("WeedyChest"), 1.f, 70.f }, { TEXT("Melon"), 1.5f, 45.f }, { TEXT("Sofa"), 0.6f, 60.f } };
		return All[(i % 8 + 8) % 8];
	}

public:
	virtual TArray<FName> Pieces() const override { TArray<FName> All; for (int32 i = 0; i < 8; ++i) All.Add(Of(i).Piece); return All; }
	virtual void Forget() override { Storms.Reset(); Junk.Reset(); }

	virtual bool Fire(const FShot& W) override
	{
		if (!Car() || Storms.Num() >= Most) return false;
		const FVector Mid = Thickest(W.Reach, W.Radius, W);
		if (Mid.IsZero() && !Always()) return false;
		FStorm S; S.W = W; S.At = Grounded(CarAt() - Ahead() * 700.); S.Goal = Mid.IsZero() ? CarAt() + Ahead() * 2000. : Mid;
		Storms.Add(S);
		Say("trip_sale_clears", S.At, 0.8f, 0.8f);
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		if (Level() == 0) { Forget(); return; }
		for (int32 i = Storms.Num() - 1; i >= 0; --i)
		{
			FStorm& S = Storms[i];
			S.T += Dt; S.Spin += Dt * 5.5f;
			const FShot W = S.W;
			if (S.T > W.Seconds) { const FVector At = S.At; Storms.RemoveAtSwap(i); if (EffectOn()) Clear2(At, W); continue; }
			if ((S.Look -= Dt) <= 0.f) { S.Look = 1.2f; if (const FVector Mid = Thickest(W.Reach * 1.3f, W.Radius, W, 12, 0.5f); !Mid.IsZero()) S.Goal = Mid; }
			if (const FVector To = S.Goal - S.At; To.SizeSquared2D() > 1.) S.At = Grounded(S.At + To.GetSafeNormal2D() * FMath::Min(double(Effect(TEXT("Speed")) * 100.f * Dt), To.Size2D()));
			Hum("trip_sale_loop", S.At, 1.f);
			if (!Every(S.Next, Dt, 0.25f)) continue;
			Tug(S.At, W.Radius * 1.7f, 0.9f, W);
			const FVector Mid = S.At;
			if (Dice().FRand() < 0.5f) Say("surfer_bonk", Mid, 0.5f, Dice().FRandRange(0.8f, 1.2f));
			if (!Smack(Mid, W.Radius, W.Damage, W, [&](const FSurfer& O)
			{
				// Round and round, and always a bit back in.
				const FVector Out = (O.Pos - Mid).GetSafeNormal2D();
				FBlow Blow; Blow.End = ESurferClip::Swatted; Blow.Kick = FVector(-Out.Y, Out.X, 0) * 620. - Out * 160. + Skyward(620); return Blow;
			})) return;
		}
		for (int32 i = Junk.Num() - 1; i >= 0; --i)
		{
			FJunk& J = Junk[i];
			if ((J.T += Dt) < FlyFor) continue;
			const FJunk Done = J; Junk.RemoveAtSwap(i);
			Say("trip_sale_lands", Done.To, 1.f, Dice().FRandRange(0.85f, 1.2f));
			if (!Blast(Done.To, Far(TEXT("Metres")), Done.W.Damage * Effect(TEXT("Damage")), Done.W, Dirt)) return;
		}
	}

	virtual void Draw() override
	{
		for (FStorm& S : Storms)
		{
			const float Grow = FMath::Clamp(FMath::Min(S.T / 0.4f, (S.W.Seconds - S.T) / 0.2f), 0.05f, 1.f), High = 1150.f * S.W.Look * Grow;
			FWeaponStage::Twister(Fx(), S.At, S.W.Radius * Grow, High, S.Spin, FLinearColor(0.62f, 0.5f, 0.34f), Froth, FMath::Max(FWeaponStage::Twist(), 1.3f), 2.f);
			for (int32 k = 0; k < 8; ++k)
			{
				const FKind& K = Of(k);
				const float U = (k + 0.5f) / 8.f, A = S.Spin * (1.25f - 0.4f * U) + k * 2.4f, R = S.W.Radius * (0.35f + 0.65f * U) * Grow;
				Put(K.Piece, FTransform(FQuat(FRotator(S.Spin * 40.f + k * 50.f, FMath::RadiansToDegrees(A), k * 35.f)), S.At + FVector(FMath::Cos(A) * R, FMath::Sin(A) * R, 120.f + High * 0.75f * U), FVector(K.Size * 0.85f * S.W.Look * Grow)), NAME_None, 0.f, &S.Memo[k]);
			}
			Fx().Disc(Grounded(S.At, 11.f), S.W.Radius * Grow, Dirt, 0.3f);
		}
		for (FJunk& J : Junk)
		{
			if (J.T < 0.f) continue;
			const FKind& K = Of(J.Kind); const float U = J.T / FlyFor; const FVector Way = (J.To - J.From).GetSafeNormal2D(), At = Arc(J.From, J.To, U, 420.f) + Skyward(K.Half * K.Size);
			Put(K.Piece, FTransform(FPropArt::Facing(YawAlong(Way)) * FQuat(FVector::ForwardVector, -U * 9.f), At, FVector(K.Size * 1.1f)), NAME_None, 0.f, &J.Memo);
			FWeaponStage::Tail(Fx(), At, Way, 420.f, 70.f, Sun, Froth);
			Fx().Disc(Grounded(J.To, 12.f), Far(TEXT("Metres")), Sun, 0.1f + 0.2f * U);
		}
	}

private:
	void Clear2(const FVector& At, const FShot& W)
	{
		Say("trip_sale_clears", At); Shake(At, 0.3f); Fx().Ring(At, W.Radius * 2.f, Dirt, 0.5f);
		const TArray<FSurfer*> List = Near(At, W.Radius * 4.f, W);
		const int32 Num = FMath::RoundToInt(Effect(TEXT("Pieces")));
		for (int32 k = 0; k < Num && Junk.Num() < MostJunk; ++k)
		{
			const FSurfer* S = k % 3 ? Any(List) : nullptr;
			FJunk J; J.W = W; J.Kind = k; J.From = At + Skyward(500); J.T = -0.03f * k;
			J.To = S ? Meet(*S, FlyFor) : Grounded(At + Toward(360.f * k / Num) * W.Radius * 2.2f);
			Junk.Add(J);
		}
	}
};

static TTripArm<FGarageSaleAct> GarageSale(TEXT("GarageSale"), TEXT("Whirlwinds"));
static FMergeEffect GarageSaleEffect(TEXT("GarageSale"), TEXT("Clearance"));
