#include "TripArms.h"

/**
 * Crater mice. They dig their holes where the crowd is about to be, and then they wait. Whoever steps on one gets a hard hat from below, and everybody around goes up in the air.
 * The holes stay where they are. So they are at their best where you come by again and again, and around a boss who has nowhere else to go.
 *
 * Their last trick, Whack a Human: when one comes up, all the others do, one after the other.
 */
class FCraterMiceAct : public FTripArmAct
{
	struct FHole { FShot W; FVector At = FVector::ZeroVector; float T = 0, Up = 10.f, Rest = 0, Yaw = 0, Chain = -1.f; int32 Left = 1; FPropMemo Memo, Mouse; };
	TArray<FHole> Holes;
	FPropMemo Carried;
	double NextChain = 0;
	static constexpr int32 Most = 44, MiceSeen = 12;

public:
	static inline FTrickNumber DigFor = FTrickNumber(TEXT("DigFor"), 0.45f);
	static inline FTrickNumber StepOn = FTrickNumber(TEXT("StepOn"), 1.5f); // m
	static inline FTrickNumber RestFor = FTrickNumber(TEXT("RestFor"), 1.f); // s between two times of one mouse
	static inline FTrickNumber ChainEvery = FTrickNumber(TEXT("ChainEvery"), 2.2f);
	static inline FTrickNumber ChainStep = FTrickNumber(TEXT("ChainStep"), 0.07f);
	static inline FTrickNumber ChainHit = FTrickNumber(TEXT("ChainHit"), 1.f);

	virtual TArray<FName> Pieces() const override { return { "MouseBurrow", "CraterMouse" }; }
	virtual void Forget() override { Holes.Reset(); NextChain = 0; }

	virtual bool Fire(const FShot& W0) override
	{
		if (!Car()) return false;
		const FShot W = IsOn() && !W0.bEvolved ? FTricks::Stronger(W0) : W0;
		const TArray<FSurfer*> List = Seen(Near(CarFlat(), W.Reach, W));
		if (List.IsEmpty() && !Always()) return false;
		for (int32 i = 0; i < FMath::Max(W.Count, 1); ++i)
		{
			const FSurfer* S = Choose(List, 6, [this](const FSurfer& O) { float Sum = float(Around(O.Flat(), 500.f)) + (O.Info->bBoss ? 10.f : 0.f); for (const FHole& H : Holes) if (FVector::DistSquared2D(H.At, O.Pos) < FMath::Square(420.)) Sum -= 9.f; return Sum; });
			FHole H; H.W = W; H.T = -0.09f * i; H.Left = FMath::Max(W.Bounces, 1); H.Yaw = Dice().FRandRange(0.f, 360.f);
			H.At = S ? Meet(*S, Tuned(DigFor)) : CarAt() + Toward(Dice().FRandRange(0.f, 360.f)) * 1200.;
			H.At = Grounded(H.At + Toward(Dice().FRandRange(0.f, 360.f)) * Dice().FRandRange(0.f, 160.f));
			if (Holes.Num() >= Most) Holes.RemoveAt(0);
			Holes.Add(H);
		}
		Say("trip_mice_dig", Holes.Last().At);
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		for (int32 i = Holes.Num() - 1; i >= 0; --i)
		{
			FHole& H = Holes[i];
			H.T += Dt; H.Up += Dt; H.Rest -= Dt;
			if (!Level()) H.Left = 0; // off the car, so nobody digs any more
			const bool bOver = H.T > H.W.Seconds || H.Left <= 0;
			if (bOver && H.Up > 0.6f) { Holes.RemoveAtSwap(i); continue; }
			if (H.T < Tuned(DigFor) || bOver) continue;
			if (H.Chain >= 0.f && (H.Chain -= Dt) < 0.f) { if (!Pop(i, Tuned(ChainHit), false)) return; continue; }
			if (H.Rest > 0.f || (GFrameCounter + i) % 3) continue;
			bool bSteps = false;
			for (const FSurfer* S : Near(H.At, Tuned(StepOn) * 100.f + BossBody, H.W)) if (FVector::Dist2D(S->Pos, H.At) <= Tuned(StepOn) * 100.f + BodyOf(*S) && !S->bDead && !Crowd().InAir(*S) && S->Mood != ESurferMood::Held && S->Mood != ESurferMood::Fly) { bSteps = true; break; }
			if (bSteps && !Pop(i, 1.f, true)) return;
		}
	}

	virtual void Draw() override
	{
		const float Idle = FMath::Max(ClipSeconds("CraterMouse", "Mouse_Idle"), 0.1f), Bonk = ClipSeconds("CraterMouse", "Mouse_Bonk");
		OnCar("CraterMouse", 0.55f, 0.f, Carried, "Mouse_Idle", FMath::Fmod(Clock(), Idle));
		int32 Mice = 0;
		for (FHole& H : Holes)
		{
			if (H.T < 0.f) continue;
			const float Size = 1.05f * Grown(H.W, 0.8f), In = FMath::Clamp(H.T / Tuned(DigFor), 0.05f, 1.f), Out = FMath::Clamp((H.W.Seconds - H.T) / 0.4f, 0.05f, 1.f);
			Put("MouseBurrow", FTransform(OnSlope(H.At, H.Yaw), Grounded(H.At, 3.f), FVector(Size * In * Out)), NAME_None, 0.f, &H.Memo);
			Fx().Disc(Grounded(H.At, 9.f), H.W.Radius * In, Sun, (H.Rest > 0.f ? 0.07f : 0.16f) * Out, OnSlope(H.At, 0.f));
			if (H.Up > Bonk && (!InView(H.At) || ++Mice > MiceSeen)) continue; // those you can't see anyway don't use up the twelve
			// Between two times only the hard hat looks out.
			const float Rise = H.Up < Bonk ? 1.f : 0.f;
			if (H.T > Tuned(DigFor)) Put("CraterMouse", FTransform(FPropArt::Facing(H.Yaw), Grounded(H.At, (Rise > 0.f ? 0.f : -78.f) * Size), FVector(Size * Out * (Rise > 0.f ? 1.35f : 1.f))), Rise > 0.f ? FName("Mouse_Bonk") : FName("Mouse_Idle"), Rise > 0.f ? H.Up : FMath::Fmod(Clock() + H.Yaw, Idle), &H.Mouse);
		}
	}

private:
	bool Pop(int32 i, float Share2, bool bStarts)
	{
		FHole& H = Holes[i];
		H.Up = 0.f; H.Rest = Tuned(RestFor) / FMath::Max(RateNow(), 0.2f);
		if (bStarts) --H.Left;
		const FVector At = H.At; const FShot W = H.W;
		Say("trip_mice_bonk", At, 1.f, Dice().FRandRange(0.95f, 1.1f));
		Fx().Burst(At + Skyward(20), 7, 0.9f, Dirt, FLinearColor(0.75f, 0.75f, 0.8f), 0.05f); Fx().Ring(At, W.Radius, Sun, 0.25f);
		if (bStarts && IsOn() && Level() > 0 && Now() >= NextChain)
		{
			// The closest hear it first.
			NextChain = Now() + Tuned(ChainEvery);
			TArray<TPair<double, int32>> Order;
			for (int32 k = 0; k < Holes.Num(); ++k) if (k != i && Holes[k].T > Tuned(DigFor)) Order.Add({ FVector::DistSquared2D(Holes[k].At, At), k });
			Order.Sort([](const auto& A, const auto& B) { return A.Key < B.Key; });
			for (int32 k = 0; k < Order.Num(); ++k) Holes[Order[k].Value].Chain = Tuned(ChainStep) * (k + 1);
			Say("trip_mice_all", At);
		}
		return Smack(At, W.Radius, W.Damage * Share2, W, [&](const FSurfer& S) { return Away(S, At, 170.f, 1050.f); });
	}
};

static TTripArm<FCraterMiceAct> CraterMice(TEXT("CraterMice"), TEXT("Mice"));

static FTripArmLines CraterMiceLines([](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Crater mice: they dig for"), TEXT("s"), TEXT("CraterMice"), FCraterMiceAct::DigFor, 0.05, 0.05, 3, 2);
	FTricks::Line(P, TEXT("Crater mice: how close somebody has to step"), TEXT("m"), TEXT("CraterMice"), FCraterMiceAct::StepOn, 0.1, 0.3, 6, 1);
	FTricks::Line(P, TEXT("Crater mice: one mouse rests for"), TEXT("s"), TEXT("CraterMice"), FCraterMiceAct::RestFor, 0.1, 0.1, 6, 1);
	FTricks::Line(P, TEXT("Crater mice, Whack a Human: all of them come up at most every"), TEXT("s"), TEXT("CraterMice"), FCraterMiceAct::ChainEvery, 0.2, 0.2, 12, 1);
	FTricks::Line(P, TEXT("Crater mice, Whack a Human: time from one to the next"), TEXT("s"), TEXT("CraterMice"), FCraterMiceAct::ChainStep, 0.01, 0, 0.6, 2);
	FTricks::Line(P, TEXT("Crater mice, Whack a Human: damage"), TEXT(""), TEXT("CraterMice"), FCraterMiceAct::ChainHit, 0.1, 0, 6, 1);
});
