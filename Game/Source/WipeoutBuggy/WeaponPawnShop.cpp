#include "TripArms.h"

/**
 * Pawn shop: the loan shark and lost property. A living old chest hops through the crowd and takes everything it can get, people included. It has already swallowed bigger ones than you.
 *
 * Its effect, No Returns: when it's full, it opens up and everything comes out again at once. The more it has swallowed, the bigger the bang.
 */
class FPawnShopAct : public FTripArmAct
{
	struct FBox { FShot W; FVector At = FVector::ZeroVector, From = FVector::ZeroVector, To = FVector::ZeroVector; int32 Target = 0, Full = 0; float T = 0, Hop = 0, Yaw = 0, Burp = -1.f; FPropMemo Memo; };
	TArray<FBox> Boxes;
	FPropMemo Carried;
	static constexpr int32 Most = 6;
	static constexpr float HopFor = 0.38f, BurpFor = 0.45f;

public:
	virtual TArray<FName> Pieces() const override { return { "WeedyChest", "Xp_Sack" }; }
	virtual void Forget() override { Boxes.Reset(); }

	virtual bool Fire(const FShot& W) override
	{
		if (!Car() || Boxes.Num() >= Most) return false;
		const TArray<FSurfer*> List = Near(CarFlat(), W.Reach, W);
		if (List.IsEmpty() && !Always()) return false;
		for (int32 k = 0; k < FMath::Max(W.Count, 1) && Boxes.Num() < Most; ++k)
		{
			FBox B; B.W = W; B.At = B.From = Grounded(Seat().GetLocation()); Aim(B, List);
			Boxes.Add(B);
		}
		Say("trip_lost_rummage", CarAt(), 1.3f, 0.8f);
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		if (Level() == 0) { Forget(); return; }
		for (int32 i = Boxes.Num() - 1; i >= 0; --i)
		{
			FBox& B = Boxes[i];
			B.T += Dt;
			const FShot W = B.W;
			if (B.Burp >= 0.f)
			{
				if ((B.Burp += Dt) < BurpFor) continue;
				const FVector At = B.At; const int32 Full = B.Full; const bool bOver = B.T > W.Seconds;
				if (bOver) Boxes.RemoveAtSwap(i);
				else { B.Burp = -1.f; B.Full = 0; B.Hop = 0.f; B.From = At; Aim(B, Near(At, W.Reach * 0.7f, W)); }
				Say("trip_pawn_burp", At, FMath::Min(0.7f + 0.01f * Full, 1.f), 1.15f - 0.005f * FMath::Min(Full, 40)); Shake(At, 0.35f); Fx().Confetti(At + Skyward(160), 18);
				if (!Blast(At, Far(TEXT("Metres")), W.Damage * Effect(TEXT("Damage")) * (1.f + Effect(TEXT("Each")) * Full), W, Sun, 820.f, 950.f)) return;
				continue;
			}
			if ((B.Hop += Dt) < HopFor) { if (const FSurfer* S = Who(B.Target); S && !S->bDead) B.To = S->Pos; B.At = Arc(B.From, B.To, B.Hop / HopFor, 240.f); continue; }
			B.At = B.From = Grounded(B.To); B.Hop = 0.f;
			const FVector At = B.At;
			const bool bEnd = B.T > W.Seconds;
			int32 Hits = 0;
			TArray<int32, TInlineAllocator<64>> Ids;
			for (const FSurfer* S : Near(At, W.Radius + BossBody, W)) if (!S->bDead && FVector::Dist2D(S->Pos, At) <= W.Radius + BodyOf(*S)) Ids.Add(S->Id);
			B.Full = FMath::Min(B.Full + Ids.Num(), FMath::RoundToInt(Effect(TEXT("Room"))));
			if (EffectOn() && (B.Full >= FMath::RoundToInt(Effect(TEXT("Room"))) || (bEnd && B.Full > 0))) B.Burp = 0.f;
			else if (bEnd) Boxes.RemoveAtSwap(i);
			else Aim(B, FVector::Dist2D(At, CarAt()) < 3000. ? Near(At, 2200.f, W) : Near(CarFlat() + FVector2f(float(Ahead().X), float(Ahead().Y)) * 1200.f, 1800.f, W)); // it doesn't lose the car
			Say("trip_pawn_chomp", At); Fx().Ring(At, W.Radius, Sun, 0.22f); Fx().Burst(At + Skyward(70), 4, 0.7f, Sun, Dirt, 0.3f);
			// Whoever it snaps at is pulled in, not pushed away.
			if (!SmackThese(Ids, W.Damage, W, [&](const FSurfer& S) { FBlow Blow; Blow.End = ESurferClip::Swatted; Blow.Kick = (At - S.Pos) * 1.3 + Skyward(520); return Blow; }, &Hits)) return;
		}
	}

	virtual void Draw() override
	{
		OnCar("WeedyChest", 0.3f, 60.f, Carried);
		for (FBox& B : Boxes)
		{
			const float Fat = 1.f + 0.5f * B.Full / FMath::Max(Effect(TEXT("Room")), 1.f), Size = 2.2f * B.W.Look * Fat;
			FVector Scale(Size);
			float Tilt = 0.f;
			if (B.Burp >= 0.f) { const float S = FMath::Sin(B.Burp * 60.f) * 0.09f + 0.5f * B.Burp / BurpFor; Scale = FVector(Size * (1.f + S), Size * (1.f + S), Size * (1.f - 0.4f * S)); }
			else { const float U = B.Hop / HopFor, Squash = 0.28f * FMath::Square(1.f - FMath::Sin(U * PI)); Scale = FVector(Size * (1.f + Squash), Size * (1.f + Squash), Size * (1.f - Squash)); Tilt = 0.5f * FMath::Cos(U * PI); }
			Put("WeedyChest", FTransform(FPropArt::Facing(B.Yaw) * FQuat(FVector::ForwardVector, Tilt), B.At + Skyward(70.f * Scale.Z), Scale), NAME_None, 0.f, &B.Memo, 1.f, B.Burp >= 0.f ? 0.5f : 0.f);
			Fx().Disc(Grounded(B.Burp >= 0.f ? B.At : B.To, 12.f), B.Burp >= 0.f ? Far(TEXT("Metres")) : B.W.Radius, B.Burp >= 0.f ? Fiery : Sun, B.Burp >= 0.f ? 0.35f * B.Burp / BurpFor : 0.45f);
			if (B.Burp < 0.f) FWeaponStage::Tail(Fx(), B.At + Skyward(90), (B.To - B.From).GetSafeNormal2D(), 620.f, 150.f, Sun, Froth);
		}
	}

private:
	void Aim(FBox& B, const TArray<FSurfer*>& List) const
	{
		const FSurfer* S = Choose(List, 8, [&](const FSurfer& O) { return O.Id == B.Target ? -100.f : float(Around(O.Flat(), B.W.Radius)) * (InView(O.Pos) ? 2.5f : 1.f) + (O.Info->bBoss ? 6.f : 0.f) - float(FVector::Dist2D(O.Pos, B.At)) / 500.f; });
		B.Target = S ? S->Id : 0; B.To = S ? S->Pos : Grounded(B.At + Ahead() * 700.);
		if (FVector::Dist2D(B.To, B.At) > 10.) B.Yaw = YawAlong(B.To - B.At);
	}
};

static TTripArm<FPawnShopAct> PawnShop(TEXT("PawnShop"), TEXT("Chests"));
static FMergeEffect PawnShopEffect(TEXT("PawnShop"), TEXT("No Returns"));
