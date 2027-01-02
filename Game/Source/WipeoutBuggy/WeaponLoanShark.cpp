#include "TripArms.h"

/**
 * Loan shark. Mr. Please lends the toughest surfer around everything that hurts: whatever hits the debtor is written down, and when the time is up he comes to collect it once more, with interest.
 * So he is as good as the rest of the car, and the best there is against a boss. If the debtor is beaten before that, those who stand around pay the base.
 *
 * His last trick, Family Plan: debts don't end with the debtor. They move on to the next two of the family.
 */
class FLoanSharkAct : public FTripArmAct
{
	struct FDebt
	{
		FShot W;
		int32 Id = 0, Heirs = 0;
		float Left = 0, Long = 1, Owes = 0, Was = 0, Walk = -1.f, Yaw = 0;
		FVector At = FVector::ZeroVector;
		float Tall = 1.f;
		bool bBitten = false;
		FPropMemo Paper, Shark, Over;
	};
	TArray<FDebt> Debts;
	FPropMemo Carried;
	static constexpr int32 SharksSeen = 5, PapersSeen = 14, Most = 40;
	/** The case snaps shut here in his clip, and that's how long before the end he turns up. */
	static constexpr float BiteAt = 0.62f;

public:
	static inline FTrickNumber Interest = FTrickNumber(TEXT("Interest"), 0.5f); // the share of what hit the debtor
	static inline FTrickNumber Limit = FTrickNumber(TEXT("Limit"), 14.f); // at most so many times his own damage
	static inline FTrickNumber ShareOut = FTrickNumber(TEXT("ShareOut"), 0.6f); // what bystanders pay
	static inline FTrickNumber Heirs = FTrickNumber(TEXT("Heirs"), 2.f);
	static inline FTrickNumber HeirsDeep = FTrickNumber(TEXT("HeirsDeep"), 2.f); // how often a debt moves on

	virtual TArray<FName> Pieces() const override { return { "Loan_Shark", "Contract", "Xp_Sack" }; }
	virtual void Forget() override { Debts.Reset(); }

	virtual bool Fire(const FShot& W0) override
	{
		const FShot W = IsOn() && !W0.bEvolved ? FTricks::Stronger(W0) : W0;
		int32 Signed = 0;
		for (int32 i = 0; i < FMath::Max(W.Count, 1) && Debts.Num() < Most; ++i)
			if (FSurfer* S = Toughest(CarFlat(), W.Reach, W, [this](const FSurfer& O) { return Owes(O.Id); })) { Sign(*S, W, 0, 0.f); ++Signed; }
		if (Signed) Say("trip_shark_signs", PartSpot());
		return Signed > 0;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		for (int32 i = Debts.Num() - 1; i >= 0; --i)
		{
			FDebt& D = Debts[i];
			D.Left -= Dt;
			if (D.Walk >= 0.f) D.Walk += Dt;
			FSurfer* S = Who(D.Id);
			const bool bHere = S && !S->bDead;
			if (bHere)
			{
				D.At = S->Pos; D.Tall = S->Size * (S->Info->bBoss ? 2.2f : 1.f);
				if (S->Health < D.Was) D.Owes += D.Was - S->Health;
				D.Was = S->Health;
			}
			if (D.Left <= 0.f)
			{
				if (D.bBitten) { if (D.Left < -0.8f) Debts.RemoveAtSwap(i); continue; }
				D.bBitten = true;
				if (!Collect(i)) return;
				continue;
			}
			if (!bHere && D.Walk < 0.f) { if (!Inherit(i)) return; continue; }
			if (D.Walk < 0.f && D.Left <= BiteAt) { D.Walk = 0.f; D.Yaw = bHere ? S->Yaw + 90.f : 0.f; }
		}
	}

	virtual void Draw() override
	{
		const float Bite = ClipSeconds("Loan_Shark", "Shark_Bite"), Walk = ClipSeconds("Loan_Shark", "Shark_Walk");
		const FGunTimes T = Times();
		OnCar("Loan_Shark", 0.42f, 0.f, Carried, T.Since < Bite ? FName("Shark_Bite") : FName("Shark_Walk"), T.Since < Bite ? T.Since : FMath::Fmod(Clock(), FMath::Max(Walk, 0.1f)));
		int32 Sharks = 0, Papers = 0;
		for (FDebt& D : Debts)
		{
			if (D.Walk < 0.f || D.Left > 0.f)
			{
				if (++Papers > PapersSeen) continue;
				// The contract is wrapped around them, and turns faster the sooner it's due.
				const float Hurry = 1.f - FMath::Clamp(D.Left / D.Long, 0.f, 1.f), New = FMath::Min((D.Long - D.Left) / 0.25f, 1.f);
				Put("Contract", FTransform(FRotator(0, Clock() * (90.f + 500.f * Hurry * Hurry), 0), D.At + Skyward(95.f * D.Tall), FVector(D.Tall * 1.15f * FMath::Lerp(2.2f, 1.f, New))), NAME_None, 0.f, &D.Paper);
				Fx().Disc(Grounded(D.At, 12.f), 150.f * D.Tall, Fiery, 0.3f + 0.4f * Hurry);
				// A second one over the head, where it can be read in any crowd.
				if (Papers <= 8) Put("Contract", FTransform(FPropArt::Facing(YawAlong(CarAt() - D.At)), D.At + Skyward(250.f * D.Tall + 14.f * FMath::Sin(Clock() * 7.f)), FVector(1.7f + 0.5f * Hurry)), NAME_None, 0.f, &D.Over, 1.f, 0.25f * Hurry);
			}
			if (D.Walk >= 0.f && ++Sharks <= SharksSeen)
			{
				const float Size = 0.85f * Grown(D.W, 0.75f), Out = D.Left < -0.5f ? FMath::Max(1.f - (-D.Left - 0.5f) / 0.3f, 0.05f) : FMath::Min(D.Walk / 0.18f, 1.f);
				const FVector Beside = Grounded(D.At + Toward(D.Yaw) * (150. + 70. * D.Tall) * FMath::Lerp(1.6, 1.0, double(FMath::Min(D.Walk / 0.3f, 1.f))));
				Put("Loan_Shark", FTransform(FPropArt::Facing(D.Yaw + 180.f), Beside, FVector(Size * Out)), "Shark_Bite", FMath::Min(D.Walk, Bite - 0.02f), &D.Shark);
			}
		}
	}

private:
	struct FGunTimes { float Since = 100.f; };
	double SignedAt = -100.;
	FGunTimes Times() const { const float S = float(Now() - SignedAt); return { S >= 0.f ? S : 100.f }; }
	FVector PartSpot() const { return Seat().GetLocation() + Skyward(60); }
	bool Owes(int32 Id) const { for (const FDebt& D : Debts) if (D.Id == Id) return true; return false; }

	void Sign(FSurfer& S, const FShot& W, int32 Deep, float Owes2)
	{
		FDebt D; D.W = W; D.Id = S.Id; D.Heirs = Deep; D.Left = D.Long = FMath::Max(W.Seconds, 0.8f); D.Was = S.Health; D.Owes = Owes2; D.At = S.Pos; D.Tall = S.Size * (S.Info->bBoss ? 2.2f : 1.f);
		Debts.Add(D);
		SignedAt = Now();
		FWeaponStage::Ray(Fx(), Seat().GetLocation() + Skyward(60), S.Pos + Skyward(100), 22.f, Fiery, 0.35f);
	}

	/** The debtor is gone. */
	bool Inherit(int32 i)
	{
		const FDebt D = Debts[i];
		if (!IsOn() || D.Heirs >= FMath::RoundToInt(Tuned(HeirsDeep)) || Level() == 0) { Debts[i].Left = 0.f; Debts[i].Walk = BiteAt; return true; } // he collects right away from whoever stands there
		Debts.RemoveAtSwap(i);
		int32 Found = 0;
		const int32 Want = FMath::RoundToInt(Tuned(Heirs));
		for (int32 k = 0; k < Want && Debts.Num() < Most; ++k)
			if (FSurfer* S = Toughest(FVector2f(D.At.X, D.At.Y), 1400.f, D.W, [this](const FSurfer& O) { return Owes(O.Id); }))
			{
				Sign(*S, D.W, D.Heirs + 1, D.Owes);
				FWeaponStage::Ray(Fx(), D.At + Skyward(110), S->Pos + Skyward(110), 30.f, Sun, 0.5f);
				++Found;
			}
		if (!Found) { Debts.Add(D); Debts.Last().Left = 0.f; Debts.Last().Walk = BiteAt; } // nobody left to pay it, so he collects on the spot
		return true;
	}

	bool Collect(int32 i)
	{
		const FDebt D = Debts[i];
		// His own bite isn't part of the next debt: this one is over.
		const float Hurts = D.W.Damage + FMath::Min(D.Owes * Tuned(Interest), D.W.Damage * Tuned(Limit));
		Say("trip_shark_collects", D.At);
		Fx().Burst(D.At + Skyward(110), 10, 0.9f, Sun, FLinearColor(0.5f, 0.2f, 1.f), 1.2f);
		Fx().Ring(D.At, D.W.Radius, Sun, 0.3f); Shake(D.At, 0.15f);
		// The money goes home.
		for (int32 k = 1; k <= 5; ++k) Fx().Burst(FMath::Lerp(D.At + Skyward(130), PartSpot(), k / 6.0) + Skyward(160.f * FMath::Sin(k / 6.f * PI)), 3, 0.7f, Sun, FLinearColor(1.f, 0.9f, 0.3f), 0.5f);
		FWeaponStage::Ray(Fx(), D.At + Skyward(130), PartSpot(), 60.f, Sun, 0.5f);
		const int32 Was = Life;
		if (FSurfer* S = Who(D.Id); S && !S->bDead)
		{
			FBlow Blow; Blow.bAlone = true; Blow.End = ESurferClip::Blasted; Blow.Kick = Toward(D.Yaw + 180.f) * 700. + Skyward(650);
			Strike(*S, Hurts, D.W, Blow);
			if (Life != Was) return false;
		}
		return Smack(D.At, D.W.Radius, Hurts * Tuned(ShareOut), D.W, [&](const FSurfer& S) { return Away(S, D.At, 480.f, 560.f); }, D.Id);
	}
};

static TTripArm<FLoanSharkAct> LoanShark(TEXT("LoanShark"), TEXT("Contracts"));

static FTripArmLines LoanSharkLines([](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Loan shark: interest, as a share of what hit the debtor"), TEXT(""), TEXT("LoanShark"), FLoanSharkAct::Interest, 0.05, 0, 5, 2);
	FTricks::Line(P, TEXT("Loan shark: at most so many times his own bite"), TEXT(""), TEXT("LoanShark"), FLoanSharkAct::Limit, 1, 0, 100, 0);
	FTricks::Line(P, TEXT("Loan shark: what bystanders pay of it"), TEXT(""), TEXT("LoanShark"), FLoanSharkAct::ShareOut, 0.05, 0, 2, 2);
	FTricks::Line(P, TEXT("Loan shark, Family Plan: how many take over a debt"), TEXT(""), TEXT("LoanShark"), FLoanSharkAct::Heirs, 1, 1, 6, 0);
	FTricks::Line(P, TEXT("Loan shark, Family Plan: how often it moves on"), TEXT(""), TEXT("LoanShark"), FLoanSharkAct::HeirsDeep, 1, 0, 8, 0);
});
