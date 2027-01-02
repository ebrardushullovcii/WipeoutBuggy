#include "WeaponTrick.h"

/**
 * Dizzy Board, the mini evolution of the boomerang surfboard. At the far end he unfolds two more arms and thinks he's a helicopter.
 * His wind bats away everybody who comes near, until he feels it himself and staggers home.
 */
class FDizzyBoardAct : public FTrickAct
{
	enum class EStep : uint8 { Out, Unfold, Hover, TurnSick, Sick, Home, Gone };
	struct FCopter
	{
		FShot W;
		FVector From, Far, At;
		EStep Step = EStep::Out;
		/** Power is the damage he has left, and Wind goes from 0 to 1. */
		float T = 0, Flight = 0.8f, Power = 0, Wind = 0, Check = 0, Sway = 1;
		TSet<int32> Done;
		TMap<int32, double> Blown;
		FPropMemo Memo, WindMemo;
	};
	TArray<FCopter> Copters;
	/** Damage of the shots while they were all out. */
	float Saved = 0;

	/** From the art, in cm: the board is made for a radius of 2.3 m and hovers this high, and the rings of the wind reach this far. */
	static constexpr float ArtRadius = 230.f, Height = 300.f, WindWide = 500.f;

public:
	static inline FTrickNumber HoverFor = FTrickNumber(TEXT("HoverFor"), 2.4f);
	/** Seconds until the wind takes the same surfer again. */
	static inline FTrickNumber Again = FTrickNumber(TEXT("Again"), 1.f);
	static inline FTrickNumber Gust = FTrickNumber(TEXT("Gust"), 9.f);
	static inline FTrickNumber Size = FTrickNumber(TEXT("Size"), 1.f);
	/** A board at level 5 usually hits this many on its way out and back. */
	static inline FTrickNumber Crowded = FTrickNumber(TEXT("Crowded"), 6.f);
	/** Damage of one gust, in hits of a board. He flies much less often than the old one. */
	static inline FTrickNumber GustHit = FTrickNumber(TEXT("GustHit"), 2.5f);
	/** Shots that pile up for the next boards at most. */
	static inline FTrickNumber Queue = FTrickNumber(TEXT("Queue"), 4.f);

	virtual TArray<FName> Pieces() const override { return { "DizzyBoard", "DizzyWind" }; }
	virtual void Clear() override { Copters.Reset(); Saved = 0; }

	virtual bool Fire(const FShot& W) override
	{
		const TArray<FSurfer*> List = Near(CarFlat(), W.Reach, W);
		if (List.IsEmpty() && !Always()) return false;
		const float Worth = W.Damage * W.Count * Tuned(Crowded);
		Saved = FMath::Min(Saved + Worth, Worth * Tuned(Queue));
		const int32 N = W.Count - Copters.Num();
		if (N <= 0) return true;
		const FVector From = Glove();
		const float Each = Saved / N;
		Saved = 0.f;
		for (int32 i = 0; i < N; ++i)
		{
			// Every board takes its own group
			const FSurfer* S = Choose(List, 14, [this](const FSurfer& O)
			{
				float Taken = 0.f;
				for (const FCopter& C : Copters) Taken += FVector::DistSquared2D(C.Far, O.Pos) < FMath::Square(900.f) ? 4.f : 0.f;
				return (float)Around(O.Flat(), WindWide) - Taken;
			});
			FCopter C;
			C.W = W; C.From = C.At = From; C.Power = Each; C.T = -0.1f * i; C.Sway = i % 2 ? -1.f : 1.f;
			C.Far = S ? Lead(*S, 1.2f) : From + Ahead() * (W.Reach * 0.5f);
			const FVector Way = (C.Far - From).GetSafeNormal2D();
			C.Far = From + (Way.IsNearlyZero() ? Ahead() : Way) * FMath::Clamp(float(FVector::Dist2D(C.Far, From)), 600.f, FMath::Max(W.Reach, 600.f));
			C.Far.Z = Floor(FVector2f(C.Far.X, C.Far.Y), S ? S->Pos.Z : CarAt().Z) + Height;
			C.Flight = FMath::Clamp(float(FVector::Dist2D(C.Far, From)) / 3300.f, 0.4f, 1.f);
			Copters.Add(MoveTemp(C));
		}
		Say("BoardThrow", From);
		return true;
	}

	virtual void Move(float Dt) override
	{
		float Best = MAX_flt; FVector Closest = CarAt();
		bool bWind = false;
		for (int32 k = 0; k < Copters.Num(); ++k)
		{
			FCopter& C = Copters[k];
			C.T += Dt;
			if (C.T < 0.f) { C.At = C.From = Glove(); continue; }
			const FVector Side = FVector(-(C.Far - C.From).Y, (C.Far - C.From).X, 0).GetSafeNormal2D() * C.Sway;
			switch (C.Step)
			{
			case EStep::Out:
			{
				const FVector Prev = C.At;
				const float A = FMath::Min(C.T / C.Flight, 1.f), Along = FMath::Sin(A * PI * 0.5f);
				C.At = FMath::Lerp(C.From, C.Far, Along) + Side * (FMath::Sin(A * PI) * 250.f);
				if (A < 0.85f) C.At.Z = FMath::Max(Floor(FVector2f(C.At.X, C.At.Y), C.At.Z) + 115.f, FMath::Lerp(float(C.From.Z), float(C.Far.Z), FMath::Square(Along)));
				if (!Cut(k, Prev)) return;
				if (A >= 1.f) { Next(C, EStep::Unfold); Say("dizzy_unfold", C.At); }
				break;
			}
			case EStep::Unfold: if (C.T >= ClipSeconds("DizzyBoard", "Dizzy_Unfold")) Next(C, EStep::Hover); break;
			case EStep::Hover:
			{
				// Whole loops only, so that the eyes don't jump
				const float Loop = ClipSeconds("DizzyBoard", "Dizzy_Hover");
				if (C.T >= FMath::CeilToInt(Tuned(HoverFor) / Loop) * Loop) { Next(C, EStep::TurnSick); Say("dizzy_sick", C.At); }
				break;
			}
			case EStep::TurnSick: if (C.T >= ClipSeconds("DizzyBoard", "Dizzy_TurnSick")) Next(C, EStep::Sick); break;
			case EStep::Sick: if (C.T >= 0.5f) { Next(C, EStep::Home); C.Done.Reset(); } break;
			case EStep::Home:
			{
				const FVector Prev = C.At;
				const FVector Home = Glove();
				const float A = FMath::Min(C.T / (C.Flight * 1.3f), 1.f);
				C.At = FMath::Lerp(C.Far, Home, A * A) + Side * (FMath::Sin(A * PI * 3.f) * 130.f * (1.f - A)); // not quite straight
				C.At.Z = FMath::Max(float(C.At.Z), Floor(FVector2f(C.At.X, C.At.Y), C.At.Z) + 115.f);
				if (!Cut(k, Prev)) return;
				if (A >= 1.f)
				{
					C.Step = EStep::Gone;
					Saved += C.Power; // what he didn't need is for the next one
					Say("BoardCatch", Home);
				}
				break;
			}
			default: break;
			}
			const bool bBlows = C.Step == EStep::Hover || C.Step == EStep::TurnSick || (C.Step == EStep::Unfold && C.T > 0.45f);
			C.Wind = FMath::FInterpConstantTo(C.Wind, bBlows ? 1.f : 0.f, Dt, bBlows ? 3.3f : 2.f);
			if (C.Wind > 0.5f && bBlows)
			{
				bWind = true;
				if (const float D = FVector::DistSquared(C.At, CarAt()); D < Best) { Best = D; Closest = C.At; }
				C.Check -= Dt;
				if (C.Check <= 0.f)
				{
					C.Check = FMath::Max(C.Check + 0.1f, 0.f);
					if (!Blow(k)) return;
				}
			}
			else if (!bWind && (C.Step == EStep::Out || C.Step == EStep::Home)) { if (const float D = FVector::DistSquared(C.At, CarAt()); D < Best) { Best = D; Closest = C.At; } }
		}
		Copters.RemoveAll([](const FCopter& C) { return C.Step == EStep::Gone; });
		if (Best < MAX_flt) Hum(bWind ? "dizzy_loop" : "boomerang_loop", Closest);
	}

	virtual void Draw() override
	{
		static const FName Clips[] = { "Dizzy_Fly", "Dizzy_Unfold", "Dizzy_Hover", "Dizzy_TurnSick", "Dizzy_Sick", "Dizzy_Home" };
		const FVector Eye = Car() ? Car()->CameraPlace().GetLocation() : CarAt();
		for (FCopter& C : Copters)
		{
			if (C.T < 0.f) continue;
			const FName Clip = Clips[(int32)C.Step];
			const bool bOnce = C.Step == EStep::Unfold || C.Step == EStep::TurnSick;
			// Flat while he flies. In the air he leans towards the driver, chin first, or he would only be a line.
			const FVector Look = (Eye - C.At).GetSafeNormal2D();
			const float Lean = C.Step == EStep::Out ? 12.f : C.Step == EStep::Unfold ? FMath::Lerp(12.f, 45.f, Eased(C.T / 0.3f)) : C.Step == EStep::Home ? FMath::Lerp(45.f, 12.f, Eased(C.T / 0.3f)) : 45.f;
			const float Sine = FMath::Sin(FMath::DegreesToRadians(Lean)), Cosine = FMath::Cos(FMath::DegreesToRadians(Lean));
			const FQuat Turn = FRotationMatrix::MakeFromZY(Look * Sine + Skyward(Cosine), Look * Cosine - Skyward(Sine)).ToQuat();
			Put("DizzyBoard", FTransform(Turn, C.At, FVector(Scale(C))), Clip, bOnce ? C.T : FMath::Fmod(C.T, ClipSeconds("DizzyBoard", Clip)), &C.Memo);
			if (C.Wind > 0.02f)
			{
				const FVector Low = Ground(C);
				Put("DizzyWind", FTransform(OnSlope(Low, 0.f), Low, FVector(Scale(C) * C.Wind)), "Wind_Blow", FMath::Fmod(Clock(), ClipSeconds("DizzyWind", "Wind_Blow")), &C.WindMemo);
			}
		}
	}

private:
	static void Next(FCopter& C, EStep Step) { C.Step = Step; C.T = 0.f; }
	FVector Glove() const { return PartPlace().TransformPosition(FVector(0, 0, 90)); }
	float Scale(const FCopter& C) const { return FMath::Max(C.W.Radius, 60.f) / ArtRadius * Tuned(Size); }
	FVector Ground(const FCopter& C) const { return FVector(C.At.X, C.At.Y, C.At.Z - Height); }

	/** Whoever is in the way on the way out and back, like before. False if that ended the round. */
	bool Cut(int32 k, const FVector& Prev)
	{
		FCopter& C = Copters[k];
		const FShot W = C.W;
		const FVector Go = (C.Step == EStep::Home ? CarAt() - C.At : C.Far - C.From).GetSafeNormal2D();
		const FVector2f A(float(Prev.X), float(Prev.Y)), B(float(C.At.X), float(C.At.Y)), Seg = B - A;
		const float HitR = W.Radius + 50.f, LenSq = Seg.SizeSquared() < FMath::Square(1500.f) ? Seg.SizeSquared() : 0.f; // further than 15 m in one step is a jump with a rescued car, not a flight
		const AArsenal::FNearList InWay = LenSq > 1.f ? Near(FVector((A.X + B.X) * 0.5f, (A.Y + B.Y) * 0.5f, C.At.Z), 0.5f * FMath::Sqrt(LenSq) + HitR, W) : Near(C.At, HitR, W);
		for (FSurfer* S : InWay)
		{
			if (S->bDead || C.Done.Contains(S->Id)) continue;
			if (LenSq > 1.f)
			{
				const float U = FMath::Clamp(FVector2f::DotProduct(S->Flat() - A, Seg) / LenSq, 0.f, 1.f);
				if (FVector2f::DistSquared(S->Flat(), A + Seg * U) > HitR * HitR) continue;
			}
			C.Done.Add(S->Id);
			const float Bite = FMath::Min(W.Damage, C.Power * 0.25f);
			C.Power -= Bite;
			FBlow Hit; Hit.End = ESurferClip::Spun; Hit.bAlone = C.Step == EStep::Home; Hit.Kick = Go * Dice().FRandRange(500.f, 800.f) + Skyward(Dice().FRandRange(550.f, 850.f));
			Strike(*S, Bite, W, Hit);
			if (!Copters.IsValidIndex(k)) return false;
		}
		return true;
	}

	/** Away with everybody, bottom first. Bosses and vans are too heavy and only feel it. */
	bool Blow(int32 k)
	{
		FCopter& C = Copters[k];
		const FShot W = C.W;
		const FVector Mid = Ground(C);
		const double T = Now();
		for (FSurfer* S : Near(Mid, WindWide * Scale(C), W))
		{
			if (S->bDead || S->Mood == ESurferMood::Held || S->Mood == ESurferMood::Fly || T < C.Blown.FindOrAdd(S->Id)) continue;
			C.Blown.Add(S->Id, T + Tuned(Again));
			const int32 Id = S->Id;
			const bool bFlies = !TooHeavy(*S) && Crowd().CanStop(*S);
			const float Bite = FMath::Min(W.Damage * Tuned(GustHit), C.Power * 0.15f);
			C.Power -= Bite;
			FVector Away = (S->Pos - Mid).GetSafeNormal2D();
			if (Away.IsNearlyZero()) Away = Toward(Dice().FRandRange(0.f, 360.f));
			FBlow Hit; Hit.End = ESurferClip::Spun; Hit.Kick = Away * (Tuned(Gust) * 100.f) + Skyward(Dice().FRandRange(450.f, 650.f));
			Say("dizzy_blown", S->Pos);
			Strike(*S, Bite, W, Hit);
			if (!Copters.IsValidIndex(k)) return false;
			if (FSurfer* V = bFlies ? Who(Id) : nullptr) Crowd().KnockDown(*V, Hit.Kick);
		}
		return true;
	}
};

static TWeaponAct<TLateAct<FDizzyBoardAct>> DizzyBoard(TEXT("BoomerangSurfboard+"), TEXT("Boards"));

static FTunePageMaker DizzyBoardLines(TEXT("Mini evolutions"), 46, [](FTunePage& P, UTunePanel&)
{
	FTricks::Line(P, TEXT("Boomerang, Dizzy Board: he hovers for"), TEXT("s"), TEXT("BoomerangSurfboard"), FDizzyBoardAct::HoverFor, 0.8, 0.8, 8, 1);
	FTricks::Line(P, TEXT("Boomerang, Dizzy Board: how hard the wind blows"), TEXT("m/s"), TEXT("BoomerangSurfboard"), FDizzyBoardAct::Gust, 1, 0, 25, 0);
	FTricks::Line(P, TEXT("Boomerang, Dizzy Board: damage of one gust"), TEXT("times a board's"), TEXT("BoomerangSurfboard"), FDizzyBoardAct::GustHit, 0.25, 0, 10, 2);
	FTricks::Line(P, TEXT("Boomerang, Dizzy Board: it takes the same surfer again after"), TEXT("s"), TEXT("BoomerangSurfboard"), FDizzyBoardAct::Again, 0.1, 0.3, 5, 1);
	FTricks::Line(P, TEXT("Boomerang, Dizzy Board: size of him and his wind"), TEXT("times"), TEXT("BoomerangSurfboard"), FDizzyBoardAct::Size, 0.05, 0.5, 2, 2);
}, FTricks::Shown);
