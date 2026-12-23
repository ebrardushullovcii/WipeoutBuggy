#include "BuggyPawn.h"
#include "FxField.h"
#include "WeaponTwinPart.h"

/**
 * Frost exhaust. A snowman with a cold sits on the warm exhaust, looks back, and sneezes at everybody who drives up too close.
 * One big cloud rolls over whoever is behind the car. They get slow, and from level 3 on they stand in a block of ice for a moment.
 */
class FFrostAct : public FTwinPartAct
{
	/** One sneeze. T counts from the "aah", and the cloud comes with the "choo". From then on it stays where it is, and the car drives away from it. */
	struct FSneeze { FShot W; FVector At = FVector::ZeroVector; float T = 0, Back = 0; bool bOut = false, bSeen = true; TArray<FTransform> Slices; TSet<int32> Done; };
	/** The ice around somebody, for as long as they are frozen. */
	struct FBlock { int32 Id = 0; double Born = 0; FTransform At; FPropMemo Memo; };
	TArray<FSneeze> Sneezes;
	TArray<FBlock> Blocks;
	FPropMemo Second;

	/** From the art, at 24 a second: he lets go on frame 11 of the sneeze, and the cloud is as long as it gets on its frame 9. */
	static constexpr float Rate = 1.5f, Choo = 10 / 24.f / Rate, Rolls = 8 / 24.f;
	/** One slice of the cloud is this wide and this long at size 1. */
	static constexpr float SliceDegrees = 28.f, SliceLong = 1000.f;
	/** More than these still count, but unseen. */
	static constexpr int32 CloudsSeen = 2, BlocksSeen = 24;
	static inline const FLinearColor Icy = FLinearColor(0.6f, 0.9f, 1.f);

public:
	virtual TArray<FName> Pieces() const override { return { "Snowman", "FrostCloud", "IceBlock" }; }
	virtual FPartClips Part() const override { return { TEXT("Snowman_Sniffle"), TEXT("Snowman_Sneeze"), Rate }; }
	virtual void Clear() override { Sneezes.Reset(); Blocks.Reset(); }

	virtual bool Fire(const FShot& W) override
	{
		if (!Always())
		{
			const FVector C = CarAt();
			const float Back = YawAlong(-Ahead());
			if (!Near(C, W.Reach, W).ContainsByPredicate([&](const FSurfer* S) { return Behind(*S, C, Back, W); })) return false;
		}
		FSneeze K;
		K.W = W;
		Sneezes.Add(MoveTemp(K));
		Say("frost_sneeze", PartPlace().GetLocation());
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		for (int32 k = 0; k < Sneezes.Num(); ++k)
		{
			FSneeze& K = Sneezes[k];
			K.T += Dt;
			if (K.T < Choo) continue;
			if (!K.bOut) LetOut(K);
			const float Age = K.T - Choo;
			if (Age > Rolls + 0.1f) continue;
			// Everybody gets it when the cloud gets to them, and only once.
			const FShot W = K.W; const FVector At = K.At; const float Back = K.Back;
			for (FSurfer* S : Near(At, W.Reach * FMath::Min(Age / Rolls, 1.f), W))
			{
				if (Sneezes[k].Done.Contains(S->Id) || !Behind(*S, At, Back, W)) continue;
				Sneezes[k].Done.Add(S->Id);
				Chilled(*S, At, W);
				if (!Sneezes.IsValidIndex(k)) return;
			}
		}
		Sneezes.RemoveAll([this](const FSneeze& K) { return K.T > Choo + ClipSeconds("FrostCloud", "Frost_Blast"); });

		const double T = Now();
		for (int32 i = Blocks.Num() - 1; i >= 0; --i)
		{
			const FSurfer* S = Who(Blocks[i].Id);
			if (S && T < S->FrozenUntil) { Blocks[i].At = IceOn(*S); continue; }
			// Thawed, or somebody hit them out of it.
			Show("IceBlock", "Ice_Burst", Blocks[i].At, ClipSeconds("IceBlock", "Ice_Burst"), 0.1f);
			Say("frost_break", Blocks[i].At.GetLocation());
			Blocks.RemoveAtSwap(i);
		}
	}

	virtual void Draw() override
	{
		for (const FSneeze& K : Sneezes)
			if (K.bOut && K.bSeen) for (const FTransform& P : K.Slices) Put("FrostCloud", P, "Frost_Blast", K.T - Choo);
		const float Grown = ClipSeconds("IceBlock", "Ice_Grow"), Whole = FMath::Max(ClipSeconds("IceBlock", "Ice_Shake"), 0.1f);
		for (FBlock& B : Blocks)
		{
			const float Age = float(Now() - B.Born);
			if (Age < Grown) Put("IceBlock", B.At, "Ice_Grow", Age, &B.Memo);
			else Put("IceBlock", B.At, "Ice_Shake", FMath::Fmod(Age - Grown, Whole), &B.Memo);
		}
		if (!TwoOfThem() || !PartShown()) return;
		// His brother has caught it from him, so he sneezes a moment later.
		const float Since = float(Now() - Arms->FiredAt(Weapon) - 0.08) * Rate;
		const bool bSneezes = Since >= 0.f && Since < ClipSeconds("Snowman", "Snowman_Sneeze");
		Put("Snowman", OtherSide(PartNow()), bSneezes ? "Snowman_Sneeze" : "Snowman_Sniffle", bSneezes ? Since : FMath::Fmod(Clock() + 1.3f, FMath::Max(ClipSeconds("Snowman", "Snowman_Sniffle"), 0.1f)), &Second);
	}

private:
	/** Only there to ask where the part of another weapon sits. */
	struct FNeighbor : public FWeaponAct
	{
		FNeighbor(AArsenal* A, FName Name) { Arms = A; Weapon = Name; }
		virtual bool Fire(const FShot&) override { return false; }
		FVector Place() const { return PartPlace().GetLocation(); }
	};

	/** At the last level there is one on each exhaust, as long as nothing else needs the other one. */
	bool TwoOfThem() const
	{
		if (Level() < 5 || !Car()) return false;
		const FVector There = OtherSide(PartPlace()).GetLocation();
		// What the list of places says is in the way of the second exhaust, and only when it is right there.
		static const FName Wide[] = { "FireTrail", "FireTornado", "RoofTower", "LightningLink", "StormGrid" };
		for (const FName N : Wide) if (Arms->Load.WeaponLevel(N) > 0 && FVector::Dist(FNeighbor(Arms, N).Place(), There) < 100. * FMath::Max(Car()->GetSize(), 0.1f)) return false;
		return true;
	}

	/** Inside the part of the circle that the table gives, which looks backwards. */
	static bool Behind(const FSurfer& S, const FVector& At, float Back, const FShot& W)
	{
		return FMath::Abs(FMath::FindDeltaAngleDegrees(Back, YawAlong(S.Pos - At))) <= W.L->Arc * 0.5f;
	}

	/** Choo. The cloud lies on the ground, one slice next to the other, exactly as far and as wide as it hits. */
	void LetOut(FSneeze& K)
	{
		int32 Out = 0;
		for (const FSneeze& O : Sneezes) Out += O.bOut && O.bSeen;
		K.bOut = true; K.bSeen = Out < CloudsSeen;
		K.At = CarAt(); K.Back = YawAlong(-Ahead());
		const float Ground = Floor(CarFlat(), K.At.Z);
		// In a jump he sneezes up there, and nobody below gets anything.
		const bool bLow = K.At.Z - Ground < 250.f;
		if (bLow) K.At.Z = Ground;
		if (!K.bSeen) return;
		const int32 Count = FMath::Max(FMath::RoundToInt(K.W.L->Arc / SliceDegrees), 1);
		const float Step = K.W.L->Arc / Count, Long = K.W.Reach / SliceLong;
		for (int32 i = 0; i < Count; ++i)
		{
			const FVector Way = Toward(K.Back + Step * (i - (Count - 1) * 0.5f));
			FVector Far = K.At + Way * K.W.Reach * 0.7f;
			if (bLow) Far.Z = FMath::Clamp(Floor(FVector2f(Far.X, Far.Y), K.At.Z), float(K.At.Z) - K.W.Reach * 0.3f, float(K.At.Z) + K.W.Reach * 0.3f);
			// The art blows towards -Y. Wide enough to close the gap to the next one, and lower for a small snowman.
			K.Slices.Add(FTransform(Along(K.At - Far), K.At + Skyward(10), FVector(Long * Step / SliceDegrees, Long, Long * FMath::Lerp(0.6f, 1.f, FMath::Min(K.W.Look, 1.f)))));
		}
		const FVector Nose = PartPlace().GetLocation() + Skyward(60);
		for (int32 i = 0; i < 5; ++i) Fx().Puff(Nose, 40.f, Froth, 0.45f, 0.7f, 0.2f, Toward(K.Back + 14.f * (i - 2)) * 1100. + Skyward(60.f * (i % 2)));
	}

	void Chilled(FSurfer& S, const FVector& From, const FShot& W)
	{
		const int32 Id = S.Id;
		const FVector At = S.Pos;
		// Frozen first. The usual stop that comes with the hit then finds that they already stand still.
		if (W.L->StopSeconds > 0.f && S.Mood != ESurferMood::Held && S.Mood != ESurferMood::Fly) Crowd().Stop(S, W.L->StopSeconds, true);
		FBlow Hit; Hit.End = ESurferClip::Blasted; Hit.Kick = (At - From).GetSafeNormal2D() * 420. + Skyward(Dice().FRandRange(500.f, 750.f));
		Strike(S, W.Damage, W, Hit);
		if (Dice().FRand() < 0.2f) Say("surfer_voice_cold", At);
		const FSurfer* V = Who(Id);
		if (!V || V->Info->bBoss || Now() >= V->FrozenUntil || Blocks.Num() >= BlocksSeen || Blocks.ContainsByPredicate([Id](const FBlock& B) { return B.Id == Id; })) return;
		FBlock B;
		B.Id = Id; B.Born = Now(); B.At = IceOn(*V);
		Blocks.Add(MoveTemp(B));
		Fx().Burst(At + Skyward(100), 4, 0.5f, Icy, Froth, 0.4f);
	}

	/** The block fits a surfer. The others need a bigger or a smaller one. */
	static FTransform IceOn(const FSurfer& S)
	{
		static const TMap<FName, float> Sizes = { { "SmallSurfer", 0.7f }, { "TowerBreaker", 1.55f }, { "CarHunter", 1.5f }, { "CrowdCarrier", 2.1f } };
		const float* Own = Sizes.Find(S.Info->Name);
		return FTransform(FPropArt::Facing(S.Yaw), S.Pos, FVector(S.Size * (Own ? *Own : 1.f)));
	}
};

static TWeaponAct<FFrostAct> FrostExhaust(TEXT("FrostExhaust"), TEXT("Sneezes"));
