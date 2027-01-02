#include "TripArms.h"
#include "ChosenFurniture.h"

/**
 * Moving day. Somebody up there is moving out, and the furniture goes down the quick way: always onto the strongest surfer around. The shadow shows where, and the piece gets bigger with every level.
 * It falls seldom and hits one spot like nothing else does.
 *
 * Its last trick, House Warming: the furniture stays. Everybody comes to have a look at it, and the next piece lands exactly there.
 */
class FMovingDayAct : public FTripArmAct
{
	struct FDrop { FShot W; int32 Target = 0, Piece = 0, House = -1; FVector At = FVector::ZeroVector; float T = 0, Spin = 0, Yaw = 0; FPropMemo Memo, Shade; };
	struct FHouse { FShot W; FVector At = FVector::ZeroVector; int32 Piece = 0, Lure = 0, Id = 0; float T = 0, Yaw = 0; FPropMemo Memo; };
	/** What has landed stands there for a moment, so that you see what hit them. */
	struct FLanded { FVector At = FVector::ZeroVector; int32 Piece = 0; float T = 0, Yaw = 0, Size = 1; FPropMemo Memo; };
	TArray<FDrop> Drops;
	TArray<FLanded> Landed;
	TArray<FHouse> Houses;
	int32 Next = 0, LastHouse = 0;
	FPropMemo Carried;
	static constexpr float FallFor = 0.45f, High = 3600.f, StandsFor = 1.1f;
	static constexpr int32 Most = 12;

public:
	static inline FTrickNumber Warning = FTrickNumber(TEXT("Warning"), 0.55f); // s the shadow grows before it's really on its way
	static inline FTrickNumber Edge = FTrickNumber(TEXT("Edge"), 0.35f); // what those beside it get
	static inline FTrickNumber EdgeWide = FTrickNumber(TEXT("EdgeWide"), 2.f); // how far that goes, in radii
	static inline FTrickNumber Stays = FTrickNumber(TEXT("Stays"), 4.5f);
	static inline FTrickNumber Guests = FTrickNumber(TEXT("Guests"), 24.f);
	static inline FTrickNumber GuestsFrom = FTrickNumber(TEXT("GuestsFrom"), 15.f); // m
	static inline FTrickNumber HousesAtOnce = FTrickNumber(TEXT("HousesAtOnce"), 2.f);

	virtual TArray<FName> Pieces() const override { TArray<FName> All; for (const FFurniture& F : FFurniture::All()) All.Add(F.Piece); All.Append({ "Burp_Shadow" }); return All; }
	virtual void Forget() override { Drops.Reset(); Landed.Reset(); Houses.Reset(); Next = 0; }

	virtual bool Fire(const FShot& W0) override
	{
		const FShot W = IsOn() && !W0.bEvolved ? FTricks::Stronger(W0) : W0;
		const int32 Count = FMath::Max(W.Count, 1);
		int32 Out = 0;
		for (int32 i = 0; i < Count && Drops.Num() < Most; ++i)
		{
			FDrop D; D.W = W; D.T = -0.22f * i; D.Yaw = Dice().FRandRange(0.f, 360.f); D.Spin = Dice().FRandRange(-1.f, 1.f);
			// A house that is standing comes first, as long as nothing is on its way there and people have had time to come.
			for (int32 h = 0; h < Houses.Num() && D.House < 0; ++h)
				if (Houses[h].T > 1.3f && Houses[h].T < Tuned(Stays) - 0.3f && Around(FVector2f(Houses[h].At.X, Houses[h].At.Y), W.Radius * 2.f) > 1 && !Drops.ContainsByPredicate([&](const FDrop& O) { return O.House == Houses[h].Id; })) { D.House = Houses[h].Id; D.At = Houses[h].At; }
			if (D.House < 0)
			{
				const FSurfer* S = Toughest(CarFlat(), W.Reach, W, [this](const FSurfer& O) { return Drops.ContainsByPredicate([&O](const FDrop& X) { return X.Target == O.Id; }); });
				if (!S && !Always()) break;
				D.Target = S ? S->Id : 0;
				D.At = S ? Meet(*S, 0.5f) : Grounded(CarAt() + Ahead() * 1500.);
			}
			// The bigger pieces come with the levels.
			const int32 May = Level() >= 5 ? FFurniture::All().Num() : FMath::Clamp(2 + Level() / 2, 2, FFurniture::All().Num());
			D.Piece = Next++ % May;
			Drops.Add(D); ++Out;
		}
		if (Out) Say("trip_move_falls", Drops.Last().At);
		return Out > 0;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		for (int32 i = Landed.Num() - 1; i >= 0; --i) if ((Landed[i].T += Dt) > StandsFor) Landed.RemoveAtSwap(i);
		for (int32 i = Houses.Num() - 1; i >= 0; --i)
		{
			FHouse& H = Houses[i];
			H.T += Dt;
			if (H.T < Tuned(Stays)) continue;
			if (H.Lure) Crowd().StopAttracting(H.Lure);
			Houses.RemoveAtSwap(i);
		}
		for (int32 i = Drops.Num() - 1; i >= 0; --i)
		{
			FDrop& D = Drops[i];
			D.T += Dt;
			// The shadow follows until the piece is really on its way.
			if (const FSurfer* S = Who(D.Target); S && !S->bDead && D.T < Tuned(Warning)) D.At = FMath::VInterpTo(D.At, Meet(*S, FallFor), Dt, 9.f);
			if (D.T < Tuned(Warning) + FallFor) continue;
			const FDrop Down = D;
			Drops.RemoveAtSwap(i);
			if (!Land(Down)) return;
		}
	}

	virtual void Draw() override
	{
		OnCar("Fridge", 0.34f, 120.f, Carried);
		for (FDrop& D : Drops)
		{
			if (D.T < 0.f) continue;
			const float Warn = Tuned(Warning), U = FMath::Clamp(D.T / (Warn + FallFor), 0.f, 1.f), Size = SizeOf(D.W);
			Put("Burp_Shadow", FTransform(OnSlope(D.At, D.Yaw), Grounded(D.At, 14.f), FVector(D.W.Radius / 400.f * FMath::Lerp(0.35f, 1.25f, U))), NAME_None, 0.f, &D.Shade, FMath::Lerp(0.35f, 0.95f, U));
			Fx().Disc(Grounded(D.At, 12.f), D.W.Radius, Fiery, 0.12f + 0.25f * U);
			if (D.T < Warn) continue;
			const float F = (D.T - Warn) / FallFor;
			const FVector At = Grounded(D.At, 110.f * Size) + Skyward(High * (1.f - F * F));
			Put(FFurniture::All()[D.Piece].Piece, FTransform(FPropArt::Facing(D.Yaw) * FQuat(FVector::ForwardVector, D.Spin * 1.6f * (1.f - F)) * FQuat(FVector::RightVector, D.Spin * 2.2f * (1.f - F)), At, FVector(Size)), NAME_None, 0.f, &D.Memo);
			FWeaponStage::Tail(Fx(), At + Skyward(60), -FVector::UpVector, 700.f, 110.f * Size, Sun, Froth);
		}
		for (FLanded& L : Landed)
		{
			const float Squash = 1.f - 0.3f * FMath::Exp(-L.T * 12.f) * FMath::Cos(L.T * 34.f), Gone = FMath::Clamp((StandsFor - L.T) / 0.25f, 0.05f, 1.f);
			Put(FFurniture::All()[L.Piece].Piece, FTransform(FPropArt::Facing(L.Yaw), Grounded(L.At, FFurniture::All()[L.Piece].Half * L.Size * Squash), FVector(L.Size, L.Size, L.Size * Squash) * Gone), NAME_None, 0.f, &L.Memo);
		}
		for (FHouse& H : Houses)
		{
			const float Size = SizeOf(H.W), Left = Tuned(Stays) - H.T, Squash = H.T < 0.3f ? 1.f - 0.25f * FMath::Exp(-H.T * 14.f) * FMath::Cos(H.T * 34.f) : 1.f, Gone = FMath::Clamp(Left / 0.25f, 0.05f, 1.f);
			Put(FFurniture::All()[H.Piece].Piece, FTransform(FPropArt::Facing(H.Yaw), Grounded(H.At, FFurniture::All()[H.Piece].Half * Size * Squash), FVector(Size, Size, Size * Squash) * Gone), NAME_None, 0.f, &H.Memo);
			FWeaponStage::Spot(Fx(), Grounded(H.At), H.W.Radius * 1.3f, 900.f, Sun);
		}
	}

private:
	static float SizeOf(const FShot& W) { return 0.95f * Grown(W, 0.7f) * FMath::Clamp(W.Radius / 300.f, 0.8f, 1.6f); }

	bool Land(const FDrop& D)
	{
		const FVector At = Grounded(D.At);
		Say(FFurniture::All()[D.Piece].Lands, At, 1.f, Dice().FRandRange(0.9f, 1.1f)); Shake(At, 0.55f);
		Fx().Foam(At, 1.1f); Fx().Burst(At + Skyward(60), 14, 1.2f, FLinearColor(0.6f, 0.36f, 0.16f), Froth, 0.2f);
		Fx().Ring(At, D.W.Radius * Tuned(EdgeWide), Sun, 0.4f);
		const int32 Was = Life;
		bool bHouse = false;
		// A new house where the old one stood, or a first one.
		if (IsOn() && Level() > 0)
		{
			const int32 Old = Houses.IndexOfByPredicate([&D](const FHouse& H) { return H.Id == D.House; });
			if (Old != INDEX_NONE) { if (Houses[Old].Lure) Crowd().StopAttracting(Houses[Old].Lure); Houses.RemoveAtSwap(Old); }
			if (Houses.Num() < FMath::RoundToInt(Tuned(HousesAtOnce))) { Warm(D, At); bHouse = true; }
		}
		if (!bHouse) { FLanded L; L.At = At; L.Piece = D.Piece; L.Yaw = D.Yaw; L.Size = SizeOf(D.W); Landed.Add(L); }
		if (!Smack(At, D.W.Radius, D.W.Damage, D.W, [&](const FSurfer& S) { FBlow Blow = Away(S, At, 260.f, 420.f); Blow.bFlat = !TooHeavy(S) && !Crowd().InAir(S) && S.Mood != ESurferMood::Held; Blow.bAlone = true; return Blow; })) return false;
		TArray<int32, TInlineAllocator<64>> Rim;
		for (const FSurfer* S : Near(At, D.W.Radius * Tuned(EdgeWide), D.W)) if (!S->bDead && FVector::Dist2D(S->Pos, At) > D.W.Radius) Rim.Add(S->Id);
		SmackThese(Rim, D.W.Damage * Tuned(Edge), D.W, [&](const FSurfer& S) { return Away(S, At, 620.f, 640.f); });
		return Life == Was;
	}

	void Warm(const FDrop& D, const FVector& At)
	{
		FHouse H; H.W = D.W; H.At = At; H.Piece = D.Piece; H.Yaw = D.Yaw; H.Id = ++LastHouse;
		FAttraction A;
		A.Kind = "House"; A.At = At; A.Reach = Tuned(GuestsFrom); A.Ring = 2.2f; A.Holds = FMath::RoundToInt(Tuned(Guests)); A.Speed = 2.2f; A.Stay = Tuned(Stays); A.Rest = 3.f; A.Walk = 4.f; A.bHunters = true; A.Clip = ESurferClip::Cheer;
		H.Lure = Crowd().Attract(MoveTemp(A));
		Houses.Add(H);
	}
};

static TTripArm<FMovingDayAct> MovingDay(TEXT("MovingDay"), TEXT("Furniture"));

static FTripArmLines MovingDayLines([](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Moving day: the shadow comes so long before the furniture"), TEXT("s"), TEXT("MovingDay"), FMovingDayAct::Warning, 0.05, 0, 3, 2);
	FTricks::Line(P, TEXT("Moving day: damage beside it"), TEXT(""), TEXT("MovingDay"), FMovingDayAct::Edge, 0.05, 0, 1, 2);
	FTricks::Line(P, TEXT("Moving day: how far that goes, in sizes of the shadow"), TEXT(""), TEXT("MovingDay"), FMovingDayAct::EdgeWide, 0.1, 1, 5, 1);
	FTricks::Line(P, TEXT("Moving day, House Warming: furniture stays"), TEXT("s"), TEXT("MovingDay"), FMovingDayAct::Stays, 0.5, 1, 15, 1);
	FTricks::Line(P, TEXT("Moving day, House Warming: guests"), TEXT(""), TEXT("MovingDay"), FMovingDayAct::Guests, 2, 0, 100, 0);
	FTricks::Line(P, TEXT("Moving day, House Warming: they come from"), TEXT("m"), TEXT("MovingDay"), FMovingDayAct::GuestsFrom, 1, 2, 40, 0);
	FTricks::Line(P, TEXT("Moving day, House Warming: how many stand at once"), TEXT(""), TEXT("MovingDay"), FMovingDayAct::HousesAtOnce, 1, 0, 6, 0);
});
