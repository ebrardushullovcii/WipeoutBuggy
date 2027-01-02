#include "TripArms.h"

/**
 * Pyramid scheme: the loan shark and the flip-flop launcher. Mr. Please talks the strongest one into it. That one talks two others into it, each of them two more, and a moment later half the crowd is in.
 * Then it falls apart from the bottom up, and everybody pays.
 *
 * Its effect, The Top Pays: whoever started it pays a share for every single one below. So it's made for bosses.
 */
class FPyramidSchemeAct : public FTripArmAct
{
	struct FMember { int32 Id = 0, Above = INDEX_NONE, Row = 0; FVector At = FVector::ZeroVector; bool bPaid = false; };
	struct FScheme { FShot W; TArray<FMember> In; float T = 0, Next = 0; int32 Row = 0; bool bFalls = false; };
	TArray<FScheme> Schemes;
	FPropMemo Carried;
	static constexpr int32 Most = 4, MostIn = 127;

public:
	virtual TArray<FName> Pieces() const override { return { "Loan_Shark", "Contract", "Xp_Sack" }; }
	virtual void Forget() override { Schemes.Reset(); }

	virtual bool Fire(const FShot& W) override
	{
		bool bAny = false;
		for (int32 i = 0; i < FMath::Max(W.Count, 1) && Schemes.Num() < Most; ++i)
		{
			const FSurfer* S = Toughest(CarFlat(), W.Reach, W, [this](const FSurfer& O) { return IsIn(O.Id); });
			if (!S) break;
			FScheme P; P.W = W; P.Next = 0.3f; FMember M; M.Id = S->Id; M.At = S->Pos; P.In.Add(M);
			Schemes.Add(MoveTemp(P)); bAny = true;
			Say("trip_shark_signs", S->Pos);
		}
		return bAny;
	}

	virtual void Move(float Dt) override
	{
		WatchPart();
		if (Level() == 0) { Forget(); return; }
		for (int32 i = Schemes.Num() - 1; i >= 0; --i)
		{
			FScheme& P = Schemes[i];
			P.T += Dt;
			for (FMember& M : P.In) if (const FSurfer* S = Who(M.Id); S && !S->bDead) M.At = S->Pos;
			if (!Every(P.Next, Dt, P.bFalls ? 0.13f : 0.24f)) continue;
			const FShot W = P.W;
			if (!P.bFalls)
			{
				const int32 Num = P.In.Num();
				for (int32 k = 0; k < Num && P.In.Num() < MostIn; ++k)
				{
					if (P.In[k].Row != P.Row) continue;
					const FVector At = P.In[k].At;
					TArray<FSurfer*> List = Near(At, W.Radius, W);
					for (int32 n = 0; n < 2; ++n)
					{
						const FSurfer* S = Choose(List, 8, [&](const FSurfer& O) { return O.bDead || IsIn(O.Id) ? -1e9f : -float(FVector::Dist2D(O.Pos, At)) * Dice().FRandRange(0.5f, 1.f); });
						if (!S || S->bDead || IsIn(S->Id)) break;
						FMember M; M.Id = S->Id; M.Above = k; M.Row = P.Row + 1; M.At = S->Pos; P.In.Add(M);
					}
				}
				++P.Row;
				Say("trip_scheme_up", P.In[0].At, 1.f, FMath::Pow(2.f, FMath::Min(P.Row - 1, 6) / 6.f));
				if (P.In.Num() == Num || P.Row >= W.Bounces || P.In.Num() >= MostIn) { P.bFalls = true; P.Row = P.In.Last().Row; }
				continue;
			}
			// From the bottom up. The lower somebody is, the less there is to lose.
			TArray<int32, TInlineAllocator<64>> Ids;
			const int32 Row = P.Row, All = P.In.Num();
			for (FMember& M : P.In) if (M.Row == Row) { Ids.Add(M.Id); M.bPaid = true; if (Row) Fx().Burst(M.At + Skyward(100), 2, 0.5f, Sun, Froth, 0.6f); }
			const FVector Top = P.In[0].At;
			--P.Row;
			if (P.Row < 0) Schemes.RemoveAtSwap(i);
			if (Row > 0)
			{
				Say("trip_scheme_down", Top, 1.f, 0.8f + 0.1f * FMath::Min(Row, 7));
				if (!SmackThese(Ids, W.Damage, W, [&](const FSurfer& S) { return Away(S, Top, 420.f, 560.f); })) return;
				continue;
			}
			Say("trip_scheme_pays", Top); Shake(Top, 0.35f); Fx().Confetti(Top + Skyward(200), 24);
			const float Share2 = EffectOn() ? Effect(TEXT("Each")) * (All - 1) : 0.f;
			if (!SmackThese(Ids, W.Damage * (1.f + Share2), W, [](const FSurfer& S) { FBlow Blow; Blow.End = ESurferClip::Blasted; Blow.Kick = Skyward(900); Blow.bAlone = true; return Blow; })) return;
			if (!Blast(Top, 420.f, W.Damage, W, Sun)) return;
		}
	}

	virtual void Draw() override
	{
		OnCar("Loan_Shark", 0.42f, 0.f, Carried, "Shark_Walk", FMath::Fmod(Clock(), FMath::Max(ClipSeconds("Loan_Shark", "Shark_Walk"), 0.1f)));
		int32 Drawn = 0;
		for (const FScheme& P : Schemes)
		{
			for (const FMember& M : P.In)
			{
				if (M.bPaid || ++Drawn > 160) continue;
				const float High = 260.f;
				if (M.Above >= 0) Fx().Beam(P.In[M.Above].At + Skyward(High), M.At + Skyward(High - 60.f), 30.f - 4.f * M.Row, P.bFalls ? Fiery : Sun, 0.9f);
				Fx().Disc(Grounded(M.At, 12.f), M.Row ? 110.f : 260.f, P.bFalls ? Fiery : Sun, 0.6f);
				if (M.Row < 3) Put("Contract", FTransform(FPropArt::Facing(YawAlong(CarAt() - M.At)), M.At + Skyward(High + 40.f + 12.f * FMath::Sin(Clock() * 6.f + M.Id)), FVector(1.5f - 0.3f * M.Row)));
			}
			if (P.In.IsEmpty()) continue;
			// Over the one who started it stands the pyramid itself, one row of money sacks for every row of people. It shrinks the way it grew.
			const FVector Top = P.In[0].At; const float Yaw = YawAlong(CarAt() - Top); const FVector Side = Toward(Yaw + 90.f);
			const int32 Rows = FMath::Clamp(P.Row + 1, 1, 5);
			for (int32 r = 0; r < Rows; ++r) for (int32 k = 0; k <= r; ++k)
				Put("Xp_Sack", FTransform(FPropArt::Facing(Yaw), Top + Skyward(330.f + (Rows - 1 - r) * 125.f + 10.f * FMath::Sin(Clock() * 8.f + k)) + Side * (k - r * 0.5f) * 150.f + Side * (P.bFalls ? 12.f * FMath::Sin(Clock() * 55.f + 2.f * k + r) : 0.f), FVector(1.5f * P.W.Look)), NAME_None, 0.f, nullptr, 1.f, P.bFalls ? 0.35f : 0.f);
			FWeaponStage::Ray(Fx(), Top, Top + Skyward(1500), 80.f, Sun);
		}
	}

private:
	bool IsIn(int32 Id) const { for (const FScheme& P : Schemes) for (const FMember& M : P.In) if (M.Id == Id) return true; return false; }
};

static TTripArm<FPyramidSchemeAct> PyramidScheme(TEXT("PyramidScheme"), TEXT("Schemes"));
static FMergeEffect PyramidSchemeEffect(TEXT("PyramidScheme"), TEXT("The Top Pays"));
