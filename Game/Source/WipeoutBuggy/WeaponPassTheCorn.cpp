#include "TripArms.h"

/**
 * Pass the corn. A corn cob straight from the fire, and nobody wants to hold it: whoever catches it burns their fingers and throws it to the next one.
 * With every pass it gets hotter and bigger, and in the end it pops. So it's weak where few people are, and terrible in a full crowd.
 *
 * Its last trick, Second Helping: what pops is three more small ones.
 */
class FPassTheCornAct : public FTripArmAct
{
	struct FCob
	{
		FShot W;
		FVector From = FVector::ZeroVector, To = FVector::ZeroVector;
		int32 Target = 0, Left = 0, Passes = 0;
		float T = 0, Flight = 0.4f, Small = 1.f, Pops = -1.f;
		bool bOut = false, bHome = true;
		TArray<int32, TInlineAllocator<16>> Had;
		FPropMemo Memo;
	};
	TArray<FCob> Cobs;
	FPropMemo Carried;
	static constexpr int32 Most = 36, Seen = 14;
	static constexpr float PopFor = 0.16f;

public:
	static inline FTrickNumber PassHit = FTrickNumber(TEXT("PassHit"), 0.3f); // burnt fingers, next to the blast
	static inline FTrickNumber PassGrow = FTrickNumber(TEXT("PassGrow"), 0.22f); // so much harder with every pass
	static inline FTrickNumber PassWide = FTrickNumber(TEXT("PassWide"), 0.08f);
	static inline FTrickNumber PassFor = FTrickNumber(TEXT("PassFor"), 0.24f); // s from one to the next
	static inline FTrickNumber PassFar = FTrickNumber(TEXT("PassFar"), 9.f);
	static inline FTrickNumber Helpings = FTrickNumber(TEXT("Helpings"), 3.f);
	static inline FTrickNumber HelpingHit = FTrickNumber(TEXT("HelpingHit"), 0.45f);

	virtual TArray<FName> Pieces() const override { return { "HotEar", "Pop_Burst", "ButterFlake" }; }
	virtual void Forget() override { Cobs.Reset(); }

	virtual bool Fire(const FShot& W0) override
	{
		if (!Car()) return false;
		const FShot W = IsOn() && !W0.bEvolved ? FTricks::Stronger(W0) : W0;
		const TArray<FSurfer*> List = Near(CarFlat(), W.Reach, W);
		if (List.IsEmpty() && !Always()) return false;
		for (int32 i = 0; i < FMath::Max(W.Count, 1); ++i)
		{
			const FSurfer* S = Choose(List, 8, [this](const FSurfer& O) { return float(Around(O.Flat(), 900.f)); });
			Toss(W, Seat().GetLocation() + Skyward(70), S, CarAt() + Ahead() * 1500., W.Bounces, 0, 1.f, -0.13f * i, true, {});
		}
		Say("trip_corn_throw", Seat().GetLocation());
		return true;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		for (int32 i = Cobs.Num() - 1; i >= 0; --i)
		{
			FCob& C = Cobs[i];
			C.T += Dt;
			if (C.T < 0.f) continue;
			if (!C.bOut) { C.bOut = true; if (C.bHome) C.From = Seat().GetLocation() + Skyward(70); }
			if (C.Pops >= 0.f)
			{
				if ((C.Pops += Dt) < PopFor) continue;
				const FCob Done = C;
				Cobs.RemoveAtSwap(i);
				if (!Pop(Done)) return;
				continue;
			}
			if (const FSurfer* S = Who(C.Target); S && !S->bDead) C.To = S->Pos + Skyward(165.f * S->Size);
			if (C.T < C.Flight) continue;
			if (!Pass(i)) return;
		}
	}

	virtual void Draw() override
	{
		const float Idle = FMath::Max(ClipSeconds("HotEar", "HotEar_Idle"), 0.1f), Pops = ClipSeconds("HotEar", "HotEar_Pop");
		OnCar("HotEar", 0.4f, 0.f, Carried, "HotEar_Idle", FMath::Fmod(Clock(), Idle));
		int32 Drawn = 0;
		for (FCob& C : Cobs)
		{
			if (!C.bOut || ++Drawn > Seen) continue;
			const float U = FMath::Clamp(C.T / C.Flight, 0.f, 1.f), Hot = FMath::Min(C.Passes / 8.f, 1.f), Size = 0.62f * C.Small * Grown(C.W, 0.8f) * (1.f + 0.09f * C.Passes);
			const bool bPops = C.Pops >= 0.f;
			const FVector At = bPops ? C.To : Arc(C.From, C.To, U, 260.f), Way = (C.To - C.From).GetSafeNormal();
			Put("HotEar", FTransform(FPropArt::Facing(YawAlong(Way)) * FQuat(FVector::ForwardVector, bPops ? 0.f : -U * 2.f * PI), At - Skyward(70.f * Size), FVector(Size * (bPops ? 1.f + 2.5f * C.Pops : 1.f))), bPops ? FName("HotEar_Pop") : FName("HotEar_Idle"), bPops ? FMath::Min(C.Pops / PopFor, 0.95f) * Pops : FMath::Fmod(Clock(), Idle), &C.Memo, 1.f, Hot * 0.35f);
			if (!bPops) FWeaponStage::Tail(Fx(), At, Way, 300.f + 260.f * Hot, 42.f + 40.f * Hot, FMath::Lerp(Sun, Fiery, Hot), Sun);
			// The circle on the ground is the blast it would make now.
			Fx().Disc(Grounded(C.To, 12.f), Wide(C), FMath::Lerp(Sun, Fiery, Hot), 0.1f + 0.28f * Hot);
		}
	}

private:
	float Wide(const FCob& C) const { return C.W.Radius * FMath::Lerp(0.6f, 1.f, C.Small) * (1.f + Tuned(PassWide) * C.Passes); }

	void Toss(const FShot& W, const FVector& From, const FSurfer* S, const FVector& Or, int32 Left, int32 Passes, float Small, float Delay, bool bHome, const TArray<int32, TInlineAllocator<16>>& Had)
	{
		if (Cobs.Num() >= Most) return;
		FCob C; C.W = W; C.From = From; C.Target = S ? S->Id : 0; C.To = S ? S->Pos + Skyward(165.f * S->Size) : Grounded(Or, 60.f);
		C.Left = S ? Left : 0; C.Passes = Passes; C.Small = Small; C.T = Delay; C.bHome = bHome; C.Had = Had;
		C.Flight = bHome ? FMath::Clamp(float(FVector::Dist(C.From, C.To)) / 2700.f, 0.2f, 0.9f) : Tuned(PassFor);
		if (S) C.Had.Add(S->Id);
		Cobs.Add(C);
	}

	/** Somebody has it in their hands. */
	bool Pass(int32 i)
	{
		FCob& C = Cobs[i];
		const FShot W = C.W;
		const FVector At = C.To;
		const int32 Id = C.Target;
		const float Hurts = W.Damage * C.Small * Tuned(PassHit) * (1.f + Tuned(PassGrow) * C.Passes);
		const FSurfer* Next = nullptr;
		if (C.Left > 0)
		{
			// Rather to somebody further away, so it wanders through the crowd.
			float Best = -1.f;
			for (const FSurfer* O : Near(At, Tuned(PassFar) * 100.f, W))
			{
				if (O->bDead || C.Had.Contains(O->Id)) continue;
				const float Worth = float(FVector::Dist2D(O->Pos, At)) * Dice().FRandRange(0.4f, 1.f) + (O->Info->bBoss ? 2000.f : 0.f);
				if (Worth > Best) { Best = Worth; Next = O; }
			}
		}
		if (Next)
		{
			--C.Left; ++C.Passes; C.Had.Add(Next->Id); C.Target = Next->Id; C.From = At; C.To = Next->Pos + Skyward(165.f * Next->Size);
			C.T = 0.f; C.Flight = Tuned(PassFor); C.bHome = false;
		}
		else { C.Pops = 0.f; C.Target = 0; }
		Say("trip_corn_ouch", At, 0.9f, FMath::Min(0.95f + 0.07f * C.Passes, 1.7f));
		Fx().Burst(At, 4, 0.5f, Fiery, Sun, 1.5f);
		const int32 Was = Life;
		if (FSurfer* S = Who(Id); S && !S->bDead)
		{
			FBlow Blow; Blow.bAlone = true; Blow.End = ESurferClip::HotFeet; Blow.Kick = Skyward(260);
			Strike(*S, Hurts, W, Blow);
		}
		return Life == Was;
	}

	bool Pop(const FCob& C)
	{
		const FVector At = Grounded(C.To);
		const float Far = Wide(C), Hurts = C.W.Damage * C.Small * (1.f + Tuned(PassGrow) * C.Passes);
		Say("trip_corn_pop", At, FMath::Min(0.55f + 0.07f * C.Passes, 1.f) * C.Small, FMath::Max(1.15f - 0.04f * C.Passes, 0.75f) / FMath::Lerp(0.7f, 1.f, C.Small)); Shake(At, 0.08f + 0.03f * C.Passes);
		Show("Pop_Burst", "Pop_Burst", FTransform(FPropArt::Facing(Dice().FRandRange(0.f, 360.f)), At + Skyward(40), FVector(FMath::Clamp(Far / 350.f, 0.6f, 2.f))), ClipSeconds("Pop_Burst", "Pop_Burst"), 0.1f);
		Fx().Burst(At + Skyward(80), 8 + C.Passes * 2, 1.2f, FLinearColor(1.f, 0.93f, 0.65f), Sun, 0.8f); Fx().Ring(At, Far, Sun, 0.35f);
		const int32 Was = Life;
		if (!Smack(At, Far, Hurts, C.W, [&](const FSurfer& S) { return Away(S, At, 560.f, 720.f); })) return false;
		if (IsOn() && C.Small > 0.99f && Level() > 0)
		{
			const TArray<FSurfer*> List = Near(At, Tuned(PassFar) * 150.f, C.W);
			for (int32 k = 0; k < FMath::RoundToInt(Tuned(Helpings)); ++k)
				Toss(C.W, At + Skyward(120), Any(List), At + Toward(120.f * k) * 500., FMath::Max(C.W.Bounces / 2, 1), 0, Tuned(HelpingHit), 0.f, false, {});
		}
		return Life == Was;
	}
};

static TTripArm<FPassTheCornAct> PassTheCorn(TEXT("PassTheCorn"), TEXT("Corn cobs"));

static FTripArmLines PassTheCornLines([](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Pass the corn: damage to the fingers, next to the blast"), TEXT(""), TEXT("PassTheCorn"), FPassTheCornAct::PassHit, 0.05, 0, 3, 2);
	FTricks::Line(P, TEXT("Pass the corn: harder with every pass"), TEXT(""), TEXT("PassTheCorn"), FPassTheCornAct::PassGrow, 0.02, 0, 2, 2);
	FTricks::Line(P, TEXT("Pass the corn: wider with every pass"), TEXT(""), TEXT("PassTheCorn"), FPassTheCornAct::PassWide, 0.01, 0, 1, 2);
	FTricks::Line(P, TEXT("Pass the corn: one pass takes"), TEXT("s"), TEXT("PassTheCorn"), FPassTheCornAct::PassFor, 0.02, 0.06, 2, 2);
	FTricks::Line(P, TEXT("Pass the corn: how far they throw it"), TEXT("m"), TEXT("PassTheCorn"), FPassTheCornAct::PassFar, 0.5, 2, 30, 1);
	FTricks::Line(P, TEXT("Pass the corn, Second Helping: how many more"), TEXT(""), TEXT("PassTheCorn"), FPassTheCornAct::Helpings, 1, 0, 8, 0);
	FTricks::Line(P, TEXT("Pass the corn, Second Helping: how strong they are"), TEXT(""), TEXT("PassTheCorn"), FPassTheCornAct::HelpingHit, 0.05, 0, 0.95, 2);
});
